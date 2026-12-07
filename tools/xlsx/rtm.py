"""Traceability_Matrix.xlsx dosyasını gereksinimler.yaml ve test_cases.yaml dosyalarından üretir.

Kullanım: py -3.11 tools/xlsx/rtm.py
Hiç testi olmayan gereksinim varsa uyarı yazar. Excel elle değiştirilmez.
"""
import sys
from collections import defaultdict
from pathlib import Path

import yaml
from openpyxl import Workbook

from ortak import son_sonuclar, sonuc_boya, tablo_yaz
from test_cases import oku as testleri_oku

KOK = Path(__file__).resolve().parents[2]
KAYNAK = KOK / "02_Test_Planning" / "kaynak" / "gereksinimler.yaml"
CIKTI = KOK / "02_Test_Planning" / "Traceability_Matrix.xlsx"

ALANLAR = ("id", "tur", "baslik", "oncelik", "dogrulama", "us", "ac", "uc")
SEVIYE_SIRASI = ("Birim", "Entegrasyon", "Sistem", "Performans", "Güvenlik", "Kullanılabilirlik")


def gereksinimleri_oku(yol=KAYNAK):
    with open(yol, encoding="utf-8") as dosya:
        gereksinimler = yaml.safe_load(dosya)["gereksinimler"]
    gorulen = set()
    for g in gereksinimler:
        eksik = [a for a in ALANLAR if a not in g]
        if eksik:
            raise ValueError(f"{g.get('id', '?')}: eksik alan {eksik}")
        if g["id"] in gorulen:
            raise ValueError(f"{g['id']}: tekrarlanan gereksinim ID")
        gorulen.add(g["id"])
    return gereksinimler


def eslestir(gereksinimler, testler):
    """Gereksinim ID'sinden testlere eşleme; bilinmeyen gereksinime bağlı test hata verir."""
    bilinen = {g["id"] for g in gereksinimler}
    eslesme = defaultdict(list)
    for tc in testler:
        for gid in tc["gereksinimler"]:
            if gid not in bilinen:
                raise ValueError(f"{tc['id']}: gereksinimler.yaml'da olmayan {gid}")
            eslesme[gid].append(tc)
    return eslesme


def story_ac(g):
    if not g["us"]:
        return "N/A"
    return ", ".join(g["us"]) + (" / " + ", ".join(g["ac"]) if g["ac"] else "")


def seviyeler(testler):
    var = {tc["seviye"] for tc in testler}
    return ", ".join(s for s in SEVIYE_SIRASI if s in var)


def gereksinim_sonucu(tclar, sonuclar):
    """Biri Fail ise Fail; en az biri Pass ve Fail yoksa Pass; hiçbiri yürütülmediyse Not Run."""
    satirlar = [sonuclar[tc["id"]] for tc in tclar if tc["id"] in sonuclar]
    durumlar = {s["durum"] for s in satirlar}
    durum = "Fail" if "Fail" in durumlar else "Pass" if "Pass" in durumlar else "Not Run"
    gecen = sum(s["durum"] == "Pass" for s in satirlar)
    bug = ", ".join(sorted({s["bug_id"] for s in satirlar if s["bug_id"]}))
    surum = ", ".join(sorted({s["surum"] for s in satirlar})) or "v1.0"
    kanit = f"{gecen}/{len(tclar)} test Pass" if tclar else ""
    return surum, durum, bug, kanit


def ileri_satirlar(gereksinimler, eslesme):
    sonuclar = son_sonuclar()
    satirlar = []
    for g in gereksinimler:
        tclar = eslesme.get(g["id"], [])
        surum, durum, bug, kanit = gereksinim_sonucu(tclar, sonuclar)
        satirlar.append([g["id"], g["baslik"], g["oncelik"], story_ac(g),
                         ", ".join(tc["id"] for tc in tclar) or "TEST YOK", seviyeler(tclar),
                         surum, durum, bug, "", kanit])
    return satirlar


def ileri_sayfa(sayfa, satirlar):
    basliklar = ["Req ID", "Başlık", "Öncelik", "Story ve AC", "Test ID'leri", "Test seviyesi", "Sürüm",
                 "Sonuç", "Bug ID", "Retest", "Kanıt"]
    tablo_yaz(sayfa, basliklar, satirlar, [9, 30, 9, 30, 40, 22, 8, 10, 10, 10, 25])
    for satir in sayfa.iter_rows(min_row=2, min_col=8, max_col=8):
        sonuc_boya(satir[0])


def geri_sayfa(sayfa, testler, gereksinimler):
    us_ac = {g["id"]: g for g in gereksinimler}
    sonuclar = son_sonuclar()
    satirlar = [[tc["id"], tc["amac"], tc["seviye"], ", ".join(tc["gereksinimler"]),
                 ", ".join(tc["kabul_kriterleri"]) or "",
                 ", ".join(sorted({u for gid in tc["gereksinimler"] for u in us_ac[gid]["us"]})) or "N/A",
                 sonuclar.get(tc["id"], {}).get("durum", "Not Run")] for tc in testler]
    tablo_yaz(sayfa, ["Test ID", "Amaç", "Seviye", "Gereksinimler", "Kabul kriterleri", "User Story", "Sonuç"],
              satirlar, [11, 50, 13, 24, 22, 18, 10])
    for satir in sayfa.iter_rows(min_row=2, min_col=7, max_col=7):
        sonuc_boya(satir[0])


def kapsam(gereksinimler, eslesme, tur):
    grup = [g for g in gereksinimler if g["tur"] == tur]
    testli = sum(1 for g in grup if eslesme.get(g["id"]))
    return len(grup), testli


def kapsam_sayfa(sayfa, gereksinimler, eslesme, testler):
    satirlar = []
    for tur in ("FR", "NFR", "BR"):
        toplam, testli = kapsam(gereksinimler, eslesme, tur)
        oran = f"%{testli * 100 // toplam}" if toplam else "N/A"
        satirlar.append([tur, toplam, testli, toplam - testli, oran])
    toplam = sum(s[1] for s in satirlar)
    testli = sum(s[2] for s in satirlar)
    satirlar.append(["Toplam", toplam, testli, toplam - testli, f"%{testli * 100 // toplam}"])
    tum_ac = sorted({a for g in gereksinimler for a in g["ac"]})
    testli_ac = {a for tc in testler for a in tc["kabul_kriterleri"]}
    ac_testli = sum(1 for a in tum_ac if a in testli_ac)
    satirlar.append(["Kabul kriteri", len(tum_ac), ac_testli, len(tum_ac) - ac_testli,
                     f"%{ac_testli * 100 // len(tum_ac)}"])
    tablo_yaz(sayfa, ["Grup", "Toplam", "En az bir testi olan", "Testi olmayan", "Kapsam"], satirlar,
              [16, 10, 20, 15, 10])
    sayfa.append([])
    sayfa.append(["Not: Test edilmiş olmak başarılı olmak demek değildir. "
                  "Sonuç sütunları yürütmeden sonra doldurulur."])


def main():
    gereksinimler = gereksinimleri_oku()
    testler, _ = testleri_oku()
    eslesme = eslestir(gereksinimler, testler)

    kitap = Workbook()
    kitap.active.title = "İleri İzlenebilirlik"
    ileri_sayfa(kitap.active, ileri_satirlar([g for g in gereksinimler if g["tur"] != "BR"], eslesme))
    ileri_sayfa(kitap.create_sheet("İş Kuralları"),
                ileri_satirlar([g for g in gereksinimler if g["tur"] == "BR"], eslesme))
    geri_sayfa(kitap.create_sheet("Geri İzlenebilirlik"), testler, gereksinimler)
    kapsam_sayfa(kitap.create_sheet("Kapsam Özeti"), gereksinimler, eslesme, testler)
    kitap.save(CIKTI)

    print(f"{CIKTI.relative_to(KOK)} yazıldı")
    for tur in ("FR", "NFR", "BR"):
        toplam, testli = kapsam(gereksinimler, eslesme, tur)
        print(f"  {tur}: {testli}/{toplam}")
    testsiz = [g["id"] for g in gereksinimler if not eslesme.get(g["id"])]
    if testsiz:
        print(f"UYARI: hiç testi olmayan gereksinimler: {', '.join(testsiz)}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError) as hata:
        sys.exit(f"Hata: {hata}")

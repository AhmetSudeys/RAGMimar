"""Test_Cases.xlsx dosyasını 02_Test_Planning/kaynak/test_cases.yaml dosyasından üretir.

Kullanım: py -3.11 tools/xlsx/test_cases.py
Excel elle değiştirilmez; değişiklik test_cases.yaml'da yapılır ve betik yeniden çalıştırılır.
"""
import re
import sys
from collections import Counter
from pathlib import Path

import yaml
from openpyxl import Workbook

from ortak import sonuc_boya, tablo_yaz, yurutme_kaydi

KOK = Path(__file__).resolve().parents[2]
KAYNAK = KOK / "02_Test_Planning" / "kaynak" / "test_cases.yaml"
CIKTI = KOK / "02_Test_Planning" / "Test_Cases.xlsx"

ALANLAR = ("id", "gereksinimler", "kabul_kriterleri", "amac", "seviye", "teknik", "tur", "on_kosul",
           "test_verisi", "adimlar", "beklenen_sonuc", "oncelik", "otomasyon")
SEVIYELER = ("Birim", "Entegrasyon", "Sistem", "Performans", "Güvenlik", "Kullanılabilirlik")
TEKNIKLER = ("EP", "BVA", "Karar tablosu", "Durum geçişi", "Hata tahmini", "Gereksinim tabanlı")
ID_ONEKI = {"Birim": "TC-UT", "Entegrasyon": "TC-IT", "Sistem": "TC-ST", "Performans": "TC-PT",
            "Güvenlik": "TC-SEC", "Kullanılabilirlik": "TC-US"}
UAT_ALANLAR = ("id", "baslik", "kabul_kriterleri", "gereksinimler", "given", "when", "then", "adimlar",
               "beklenen_sonuc")


def _denetle(tc, gorulen):
    """Bir test case'in alanlarını, değer kümelerini ve ID biçimini denetler."""
    tid = tc.get("id", "?")
    eksik = [a for a in ALANLAR if a not in tc]
    if eksik:
        raise ValueError(f"{tid}: eksik alan {eksik}")
    if tid in gorulen:
        raise ValueError(f"{tid}: tekrarlanan test ID")
    gorulen.add(tid)
    if tc["seviye"] not in SEVIYELER:
        raise ValueError(f"{tid}: bilinmeyen seviye {tc['seviye']!r}")
    if tc["teknik"] not in TEKNIKLER:
        raise ValueError(f"{tid}: bilinmeyen teknik {tc['teknik']!r}")
    if tc["tur"] not in ("Pozitif", "Negatif"):
        raise ValueError(f"{tid}: tur Pozitif veya Negatif olmalı")
    if tc["oncelik"] not in ("Yüksek", "Orta", "Düşük"):
        raise ValueError(f"{tid}: bilinmeyen öncelik {tc['oncelik']!r}")
    if not re.fullmatch(ID_ONEKI[tc["seviye"]] + r"-\d{2}", tid):
        raise ValueError(f"{tid}: ID seviyeye uymuyor, {ID_ONEKI[tc['seviye']]}-nn bekleniyordu")


def oku(yol=KAYNAK):
    """YAML'ı okur ve alanları, değer kümelerini, ID biçimini denetler."""
    with open(yol, encoding="utf-8") as dosya:
        veri = yaml.safe_load(dosya)
    testler, uat = veri["test_cases"], veri.get("uat_senaryolari", [])
    gorulen = set()
    for tc in testler:
        _denetle(tc, gorulen)
    for senaryo in uat:
        eksik = [a for a in UAT_ALANLAR if a not in senaryo]
        if eksik:
            raise ValueError(f"{senaryo.get('id', '?')}: eksik alan {eksik}")
    return testler, uat


def liste(deger):
    return ", ".join(deger) if deger else ""


def numarali(adimlar):
    return "\n".join(f"{i}. {adim}" for i, adim in enumerate(adimlar, start=1))


def test_sayfasi(sayfa, testler):
    basliklar = ["Test ID", "Gereksinimler", "Kabul kriterleri", "Amaç", "Seviye", "Teknik", "Tür",
                 "Ön koşul", "Test verisi", "Adımlar", "Beklenen sonuç", "Öncelik", "Otomasyon", "Not"]
    satirlar = [[tc["id"], liste(tc["gereksinimler"]), liste(tc["kabul_kriterleri"]), tc["amac"],
                 tc["seviye"], tc["teknik"], tc["tur"], tc["on_kosul"], tc["test_verisi"],
                 numarali(tc["adimlar"]), tc["beklenen_sonuc"], tc["oncelik"], tc["otomasyon"],
                 tc.get("not", "")] for tc in testler]
    tablo_yaz(sayfa, basliklar, satirlar, [11, 16, 14, 40, 13, 16, 9, 30, 30, 50, 50, 9, 34, 30])


def yurutme_sayfasi(sayfa):
    basliklar = ["Test ID", "Sürüm", "Commit", "Tarih", "Gerçek sonuç", "Durum", "Kanıt", "Bug ID"]
    # tools/xlsx/sonuc_isle.py'nin yazdığı yürütme kaydından; her sürümün sonucu ayrı satırdır.
    satirlar = [[k["id"], k["surum"], k["commit"], k["tarih"], k["gercek_sonuc"], k["durum"], k["kanit"],
                 k["bug_id"]] for k in yurutme_kaydi()]
    tablo_yaz(sayfa, basliklar, satirlar, [11, 9, 12, 12, 50, 10, 30, 10])
    for satir in sayfa.iter_rows(min_row=2, min_col=6, max_col=6):
        sonuc_boya(satir[0])


def uat_sayfasi(sayfa, uat):
    basliklar = ["Senaryo ID", "Başlık", "Kabul kriterleri", "Gereksinimler", "Given", "When", "Then",
                 "Adımlar", "Beklenen sonuç", "Gerçek sonuç", "Durum", "Geri bildirim"]
    satirlar = [[s["id"], s["baslik"], liste(s["kabul_kriterleri"]), liste(s["gereksinimler"]),
                 s["given"], s["when"], s["then"], numarali(s["adimlar"]), s["beklenen_sonuc"],
                 "", "Not Run", ""] for s in uat]
    tablo_yaz(sayfa, basliklar, satirlar, [11, 30, 18, 18, 30, 30, 34, 50, 50, 30, 10, 30])
    for satir in sayfa.iter_rows(min_row=2, min_col=11, max_col=11):
        sonuc_boya(satir[0])


def ozet_sayfasi(sayfa, testler, uat):
    seviye = Counter(tc["seviye"] for tc in testler)
    teknik = Counter(tc["teknik"] for tc in testler)
    tur = Counter(tc["tur"] for tc in testler)
    satirlar = [["Seviye", s, seviye.get(s, 0)] for s in SEVIYELER]
    satirlar += [["Teknik", t, teknik.get(t, 0)] for t in TEKNIKLER]
    satirlar += [["Tür", t, tur.get(t, 0)] for t in ("Pozitif", "Negatif")]
    satirlar += [["Otomasyon", "Elle", sum(tc["otomasyon"] == "Elle" for tc in testler)],
                 ["Toplam", "Test case", len(testler)],
                 ["Toplam", "UAT senaryosu", len(uat)]]
    tablo_yaz(sayfa, ["Grup", "Değer", "Sayı"], satirlar, [14, 22, 10])


def main():
    testler, uat = oku()
    kitap = Workbook()
    test_sayfasi(kitap.active, testler)
    kitap.active.title = "Test Cases"
    yurutme_sayfasi(kitap.create_sheet("Yürütme Kaydı"))
    uat_sayfasi(kitap.create_sheet("UAT Senaryoları"), uat)
    ozet_sayfasi(kitap.create_sheet("Özet"), testler, uat)
    kitap.save(CIKTI)
    sayilar = Counter(tc["seviye"] for tc in testler)
    print(f"{CIKTI.relative_to(KOK)} yazıldı: {len(testler)} test case, {len(uat)} UAT senaryosu")
    print("  " + ", ".join(f"{s} {sayilar.get(s, 0)}" for s in SEVIYELER))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError) as hata:
        sys.exit(f"Hata: {hata}")

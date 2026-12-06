"""Risk_Analysis.xlsx dosyasını 02_Test_Planning/kaynak/risks.yaml dosyasından üretir.

Kullanım: py -3.11 tools/xlsx/risk_analysis.py
Excel elle değiştirilmez; değişiklik risks.yaml'da yapılır ve betik yeniden çalıştırılır.
"""
import sys
from pathlib import Path

import yaml
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from ortak import tablo_yaz

KOK = Path(__file__).resolve().parents[2]
KAYNAK = KOK / "02_Test_Planning" / "kaynak" / "risks.yaml"
CIKTI = KOK / "02_Test_Planning" / "Risk_Analysis.xlsx"

ALANLAR = ("id", "tur", "aciklama", "ilgili_gereksinimler", "olasilik", "etki",
           "onlem", "sorumlu", "test_onceligi")
SEVIYE_RENK = {"Yüksek": "FFC7CE", "Orta": "FFEB9C", "Düşük": "C6EFCE"}
TURLER = ("Ürün", "Proje")
ONCELIKLER = ("P1", "P2", "P3")


def seviye(skor):
    """15 ve üstü Yüksek, 8-14 Orta, altı Düşük."""
    if skor >= 15:
        return "Yüksek"
    if skor >= 8:
        return "Orta"
    return "Düşük"


def taban_oncelik(skor):
    """Skordan gelen taban test önceliği: 15 ve üstü P1, 8-14 P2, altı P3."""
    if skor >= 15:
        return "P1"
    if skor >= 8:
        return "P2"
    return "P3"


def oncelik_denetle(risk):
    """Öncelik kuralını denetler: ürün riski tabandan en fazla bir üste çıkar, gerekçe şarttır; alta inmez."""
    rid, oncelik = risk["id"], risk["test_onceligi"]
    if risk["tur"] == "Proje":
        if oncelik != "N/A":
            raise ValueError(f"{rid}: proje riskinin test önceliği N/A olmalı")
        return
    if oncelik not in ONCELIKLER:
        raise ValueError(f"{rid}: test önceliği P1, P2 veya P3 olmalı, {oncelik!r} verildi")
    taban = taban_oncelik(risk["skor"])
    fark = ONCELIKLER.index(taban) - ONCELIKLER.index(oncelik)
    if fark < 0:
        raise ValueError(f"{rid}: öncelik {oncelik}, skordan gelen {taban} önceliğinin altına indirilemez")
    if fark > 1:
        raise ValueError(f"{rid}: öncelik {taban} tabanından en fazla bir üste çıkarılabilir")
    if fark == 1 and not risk.get("oncelik_gerekcesi"):
        raise ValueError(f"{rid}: {taban} yerine {oncelik} verildiği için oncelik_gerekcesi zorunlu")


def riskleri_oku(yol):
    """YAML'daki riskleri okur, alanları, değer kümelerini ve öncelik kuralını denetler, skoru ekler."""
    with open(yol, encoding="utf-8") as dosya:
        riskler = yaml.safe_load(dosya)["riskler"]
    gorulen = set()
    for risk in riskler:
        eksik = [alan for alan in ALANLAR if alan not in risk]
        if eksik:
            raise ValueError(f"{risk.get('id', '?')}: eksik alan {eksik}")
        if risk["id"] in gorulen:
            raise ValueError(f"{risk['id']}: tekrarlanan risk ID")
        gorulen.add(risk["id"])
        for alan in ("olasilik", "etki"):
            deger = risk[alan]
            if not isinstance(deger, int) or not 1 <= deger <= 5:
                raise ValueError(f"{risk['id']}: {alan} 1-5 arası tam sayı olmalı, {deger!r} verildi")
        if risk["tur"] not in TURLER:
            raise ValueError(f"{risk['id']}: tür Ürün veya Proje olmalı, {risk['tur']!r} verildi")
        risk["skor"] = risk["olasilik"] * risk["etki"]
        risk["seviye"] = seviye(risk["skor"])
        oncelik_denetle(risk)
    # Skora göre azalan, eşitlikte ID'ye göre artan sıra; çıktı her çalıştırmada aynı olur.
    return sorted(riskler, key=lambda r: (-r["skor"], r["id"]))


def risk_sayfasi(sayfa, riskler):
    basliklar = ["Risk ID", "Tür", "Açıklama", "İlgili gereksinimler", "Olasılık", "Etki",
                 "Skor", "Seviye", "Önlem", "Sorumlu", "Test önceliği", "Öncelik gerekçesi"]
    satirlar = [
        [r["id"], r["tur"], r["aciklama"], ", ".join(r["ilgili_gereksinimler"]),
         r["olasilik"], r["etki"], r["skor"], r["seviye"], r["onlem"], r["sorumlu"],
         r["test_onceligi"], r.get("oncelik_gerekcesi", "")]
        for r in riskler
    ]
    tablo_yaz(sayfa, basliklar, satirlar,
              genislikler=[9, 9, 55, 22, 9, 7, 7, 9, 55, 20, 10, 45])
    for satir in sayfa.iter_rows(min_row=2, min_col=8, max_col=8):
        hucre = satir[0]
        hucre.fill = PatternFill("solid", fgColor=SEVIYE_RENK[hucre.value])


def isi_haritasi(sayfa, riskler):
    """Satırlar olasılık 5'ten 1'e, sütunlar etki 1'den 5'e; hücrelerde risk ID'leri."""
    basliklar = ["Olasılık / Etki", "1", "2", "3", "4", "5"]
    satirlar = []
    for olasilik in range(5, 0, -1):
        satir = [olasilik]
        for etki in range(1, 6):
            idler = [r["id"] for r in riskler if r["olasilik"] == olasilik and r["etki"] == etki]
            satir.append("\n".join(sorted(idler)))
        satirlar.append(satir)
    tablo_yaz(sayfa, basliklar, satirlar, genislikler=[16, 14, 14, 14, 14, 14])
    sayfa.auto_filter.ref = None
    for satir_no, olasilik in enumerate(range(5, 0, -1), start=2):
        sayfa.row_dimensions[satir_no].height = 62
        sayfa.cell(row=satir_no, column=1).font = Font(name="Calibri", size=11, bold=True)
        for etki in range(1, 6):
            hucre = sayfa.cell(row=satir_no, column=etki + 1)
            hucre.fill = PatternFill("solid", fgColor=SEVIYE_RENK[seviye(olasilik * etki)])
            hucre.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
    not_satiri = 8
    sayfa.cell(row=not_satiri, column=1,
               value="Satır olasılığı, sütun etkiyi gösterir. Hücre rengi olasılık x etki skoruna göredir: "
                     "kırmızı 15 ve üstü Yüksek, sarı 8-14 Orta, yeşil 1-7 Düşük.")
    sayfa.merge_cells(start_row=not_satiri, start_column=1, end_row=not_satiri, end_column=6)
    sayfa.cell(row=not_satiri, column=1).alignment = Alignment(wrap_text=True, vertical="top")
    sayfa.row_dimensions[not_satiri].height = 32


def main():
    riskler = riskleri_oku(KAYNAK)
    kitap = Workbook()
    risk_sayfasi(kitap.active, riskler)
    kitap.active.title = "Risk Analizi"
    isi_haritasi(kitap.create_sheet("Isı Haritası"), riskler)
    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    kitap.save(CIKTI)
    sayac = {s: sum(1 for r in riskler if r["seviye"] == s) for s in SEVIYE_RENK}
    print(f"{CIKTI.relative_to(KOK)} üretildi: {len(riskler)} risk, "
          f"Yüksek {sayac['Yüksek']}, Orta {sayac['Orta']}, Düşük {sayac['Düşük']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

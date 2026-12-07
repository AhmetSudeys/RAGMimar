"""Excel dosyaları için ortak biçim yardımcıları.

Bütün xlsx betikleri bu modülü kullanır, böylece teslim edilen tabloların görünümü aynı olur.
"""
import sys

from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

INCE = Side(style="thin", color="000000")
KENAR = Border(left=INCE, right=INCE, top=INCE, bottom=INCE)
BASLIK_DOLGU = PatternFill("solid", fgColor="E7E6E6")
BASLIK_YAZI = Font(name="Calibri", size=11, bold=True)
NORMAL_YAZI = Font(name="Calibri", size=11)
SARMALA = Alignment(wrap_text=True, vertical="top")

SONUC_RENK = {
    "Pass": "C6EFCE",
    "Fail": "FFC7CE",
    "Blocked": "FFEB9C",
    "Not Run": "EDEDED",
}


# Windows konsolunda Türkçe karakterler bozulmasın; dosyalar zaten UTF-8 yazılır.
for _akis in (sys.stdout, sys.stderr):
    if hasattr(_akis, "reconfigure"):
        _akis.reconfigure(encoding="utf-8")


def tablo_yaz(sayfa, basliklar, satirlar, genislikler=None, baslangic_satiri=1):
    """Başlık satırı ve veri satırlarını kenarlıklı ve sarmalı biçimde yazar.

    baslangic_satiri ile tablo sayfanın ortasından başlayabilir (örneğin bir özet başlığının altından).
    """
    satirlar = [list(s) for s in satirlar]
    for sutun, deger in enumerate(basliklar, start=1):
        hucre = sayfa.cell(row=baslangic_satiri, column=sutun, value=deger)
        hucre.font = BASLIK_YAZI
        hucre.fill = BASLIK_DOLGU
        hucre.border = KENAR
        hucre.alignment = SARMALA
    for i, satir in enumerate(satirlar, start=baslangic_satiri + 1):
        for sutun, deger in enumerate(satir, start=1):
            hucre = sayfa.cell(row=i, column=sutun, value=deger)
            hucre.font = NORMAL_YAZI
            hucre.border = KENAR
            hucre.alignment = SARMALA
    if genislikler:
        for i, genislik in enumerate(genislikler, start=1):
            sayfa.column_dimensions[get_column_letter(i)].width = genislik
    son_sutun = get_column_letter(max(len(basliklar), 1))
    son_satir = baslangic_satiri + len(satirlar)
    sayfa.freeze_panes = f"A{baslangic_satiri + 1}"
    sayfa.auto_filter.ref = f"A{baslangic_satiri}:{son_sutun}{son_satir}"


def sonuc_boya(hucre):
    """Pass, Fail, Blocked ve Not Run hücrelerini renklendirir."""
    renk = SONUC_RENK.get(str(hucre.value or "").strip())
    if renk:
        hucre.fill = PatternFill("solid", fgColor=renk)


def yurutme_kaydi():
    """02_Test_Planning/kaynak/yurutme_kaydi.yaml satırları; dosya yoksa boş liste (sonuc_isle.py üretir)."""
    from pathlib import Path

    import yaml

    yol = Path(__file__).resolve().parents[2] / "02_Test_Planning" / "kaynak" / "yurutme_kaydi.yaml"
    return yaml.safe_load(yol.read_text("utf-8"))["kayitlar"] if yol.exists() else []


def son_sonuclar():
    """Test ID -> en son sürümdeki yürütme satırı."""
    return {k["id"]: k for k in yurutme_kaydi()}

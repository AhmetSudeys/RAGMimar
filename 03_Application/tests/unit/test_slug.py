"""Dosya adı slug'ı (FR-16, FR-21, Y-17, Y-24)."""
import re

import pytest

from app.services.slug import BOS_SLUG, slugify

pytestmark = pytest.mark.unit


@pytest.mark.tc("TC-UT-58")
@pytest.mark.parametrize(("ad", "slug"), [
    ("Hukuk Asistanı", "hukuk-asistani"),
    ("Mevzuat Asistanı", "mevzuat-asistani"),
    ("ÇĞİÖŞÜ çğıöşü", "cgiosu-cgiosu"),
    ("  Çok   Boşluk  ", "cok-bosluk"),
    ("Proje #1 (Taslak)!", "proje-1-taslak"),
    ("a--b", "a-b"),
])
def test_slug_ornekleri(ad, slug):
    sonuc = slugify(ad)
    assert sonuc == slug
    assert re.fullmatch(r"[a-z0-9-]+", sonuc)
    assert "--" not in sonuc


@pytest.mark.parametrize("ad", ["!!!", "???", "  ", "#-#"])
def test_bos_kalan_slug_proje_olur(ad):
    # Y-24: yalnızca özel karakterden oluşan ad boş slug vermez.
    assert slugify(ad) == BOS_SLUG == "proje"


def test_bastaki_ve_sondaki_tireler_atilir_aksanlar_indirilir():
    assert slugify("-Âlâ Café-") == "ala-cafe"
    assert slugify("İSTANBUL") == "istanbul"

"""Hazır şablonların kullanılabilirliği (FR-19, FR-18). Veritabanı kullanılmaz."""
import pytest

from app.routers.presets import unavailable_nodes
from app.seed.yukle import KATALOG_DOSYASI, SABLON_DOSYASI, json_oku

pytestmark = pytest.mark.unit


@pytest.mark.tc("TC-UT-75")
def test_pasif_bilesenli_sablon_kullanilamaz():
    katalog = json_oku(KATALOG_DOSYASI)["bilesenler"]
    kimlikler = {b["name"]: sira for sira, b in enumerate(katalog, start=1)}
    durumlar = {sira: "aktif" for sira in kimlikler.values()}
    # Yalnızca Minimum – Hızlı Başlangıç şablonunda geçen bileşen. yaml'daki N5 (Benzerlik araması)
    # İngilizce – Bulut API'de de geçtiği için "diğerleri kullanılabilir" beklentisini bozardı.
    durumlar[kimlikler["Metin ve Markdown Yükleyici (TextLoader)"]] = "pasif"

    sonuc = {}
    for sablon in json_oku(SABLON_DOSYASI)["sablonlar"]:
        nodes = {d: None if ad is None else {"component_id": kimlikler[ad]} for d, ad in sablon["nodes"].items()}
        sonuc[sablon["name"]] = unavailable_nodes(nodes, durumlar)

    assert sonuc == {"Türkçe – Tamamen Yerel": [], "İngilizce – Bulut API": [], "Minimum – Hızlı Başlangıç": ["N1"]}

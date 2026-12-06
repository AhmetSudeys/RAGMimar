"""Seed dosyaları: catalog.json ve presets.json yapısı (GELISTIRME.md 6.2 ve 7). Veritabanı kullanmaz."""
import re
from collections import Counter
from pathlib import Path

import pytest

from app.models import DAGITIM_TURLERI, DILLER, DUGUMLER, FORMATLAR
from app.seed.yukle import KATALOG_DOSYASI, SABLON_DOSYASI, json_oku

pytestmark = pytest.mark.unit

ATTRIBUTE_ALANLARI = {
    "N1": {"formats"},
    "N2": {"splitter_kind"},
    "N3": {"languages", "dimension", "max_token", "model"},
    "N4": {"max_vectors", "max_dimension"},
    "N5": {"retriever_type"},
    "N6": {"languages", "model"},
    "N7": {"languages", "context_window", "model"},
}
TAM_SAYI_ALANLARI = {"dimension", "max_token", "max_vectors", "max_dimension", "context_window"}
PIP_BICIMI = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._\-\[\]]*==[0-9][A-Za-z0-9.\-+]*$")


def _oku(yol):
    if not yol.exists():
        pytest.skip(f"{yol.name} henüz yok (seed verisi ayrı adımda yazılıyor)")
    return json_oku(yol)


@pytest.fixture(scope="module")
def katalog():
    return _oku(KATALOG_DOSYASI)["bilesenler"]


@pytest.fixture(scope="module")
def sablonlar():
    return _oku(SABLON_DOSYASI)["sablonlar"]


@pytest.mark.tc("TC-UT-73")
def test_katalog_yapisi_her_dugumde_en_az_iki_aktif(katalog):
    aktif = Counter(b["node_type"] for b in katalog if b["status"] == "aktif")
    assert {d: aktif[d] for d in DUGUMLER if aktif[d] < 2} == {}


@pytest.mark.tc("TC-UT-73")
def test_katalog_pip_paketi_ad_esittir_surum(katalog):
    assert [b["name"] for b in katalog if not PIP_BICIMI.match(b["pip_package"])] == []


@pytest.mark.tc("TC-UT-73")
def test_katalog_node_type_ve_deployment_gecerli(katalog):
    for b in katalog:
        assert b["node_type"] in DUGUMLER, b["name"]
        assert b["deployment"] in DAGITIM_TURLERI, b["name"]
        assert b["status"] in ("aktif", "pasif"), b["name"]
        assert isinstance(b["env_vars"], list), b["name"]
        assert b["langchain_class"], b["name"]


@pytest.mark.tc("TC-UT-73")
def test_katalog_n1_n2_n5_yerel(katalog):
    assert [b["name"] for b in katalog if b["node_type"] in ("N1", "N2", "N5") and b["deployment"] != "yerel"] == []


@pytest.mark.tc("TC-UT-73")
def test_katalog_attributes_alanlari_6_2_tablosuyla_uyumlu(katalog):
    for b in katalog:
        nitelik = b["attributes"]
        assert set(nitelik) == ATTRIBUTE_ALANLARI[b["node_type"]], b["name"]
        for alan in TAM_SAYI_ALANLARI & set(nitelik):
            assert isinstance(nitelik[alan], int) and nitelik[alan] > 0, (b["name"], alan)
        if "formats" in nitelik:
            assert nitelik["formats"] and set(nitelik["formats"]) <= set(FORMATLAR), b["name"]
        if "retriever_type" in nitelik:
            assert nitelik["retriever_type"] in ("dense", "sparse", "hybrid"), b["name"]


@pytest.mark.tc("TC-UT-73")
def test_katalog_dil_listeleri_y04_uygun(katalog):
    for b in katalog:
        diller = b["attributes"].get("languages")
        if diller is None:
            continue
        assert diller and set(diller) <= set(DILLER), b["name"]
        assert len(diller) == len(set(diller)), b["name"]
        # 6.2: çok dilli bileşenin listesi ["en", "multi", "tr"]
        if "multi" in diller:
            assert diller == ["en", "multi", "tr"], b["name"]


@pytest.mark.tc("TC-UT-73")
def test_katalog_adlar_benzersiz(katalog):
    assert [ad for ad, sayi in Counter(b["name"] for b in katalog).items() if sayi > 1] == []


@pytest.mark.tc("TC-UT-74")
def test_sablon_bilesenleri_katalogda_aktif_ve_dogru_turde(katalog, sablonlar):
    turler = {b["name"]: (b["node_type"], b["status"]) for b in katalog}
    for sablon in sablonlar:
        assert set(sablon["nodes"]) == set(DUGUMLER), sablon["name"]
        for dugum, ad in sablon["nodes"].items():
            if ad is not None:
                assert turler.get(ad) == (dugum, "aktif"), (sablon["name"], dugum, ad)


@pytest.mark.tc("TC-UT-74")
def test_sablon_parametreleri_512_50_5(sablonlar):
    assert len(sablonlar) == 3
    for sablon in sablonlar:
        assert sablon["params"] == {"chunk_size": 512, "chunk_overlap": 50, "top_k": 5}, sablon["name"]


@pytest.mark.tc("TC-UT-74")
def test_sablon_kabul_kriterleri(katalog, sablonlar):
    """AC-03.1 ve AC-03.3: Türkçe – Tamamen Yerel GEÇERLİ; İngilizce – Bulut API'de BR-01 ve BR-03 Kritik."""
    from app.services.rules import GECERLI, GECERSIZ, KRITIK, Bilesen, Kunye, Sema, evaluate

    # Künye TC-UT-74 test verisi; belge sayısı ve sayfa Test_Data/json_ice_aktarma/gecerli.json ile aynı.
    kunye = Kunye(language="tr", formats=frozenset({"pdf", "docx"}), doc_count=5000, avg_pages=20,
                  privacy="yüksek")
    bilesenler = {kayit["name"]: Bilesen(id=sira, name=kayit["name"], node_type=kayit["node_type"],
                                         attributes=kayit["attributes"], deployment=kayit["deployment"],
                                         status=kayit["status"])
                  for sira, kayit in enumerate(katalog, 1)}

    def degerlendir(ad):
        sablon = next(s for s in sablonlar if s["name"] == ad)
        nodes = {dugum: bilesen and bilesenler[bilesen] for dugum, bilesen in sablon["nodes"].items()}
        return evaluate(kunye, Sema(nodes=nodes, params=sablon["params"]))

    yerel = degerlendir("Türkçe – Tamamen Yerel")
    assert yerel.status == GECERLI, yerel.findings

    bulut = degerlendir("İngilizce – Bulut API")
    kritik_kurallar = {b.rule_id for b in bulut.findings if b.severity == KRITIK}
    assert {"BR-01", "BR-03"} <= kritik_kurallar, bulut.findings
    assert bulut.status == GECERSIZ

TEST_VERISI = Path(__file__).resolve().parents[3] / "02_Test_Planning" / "Test_Data" / "json_ice_aktarma"


@pytest.mark.parametrize("dosya", ["gecerli.json", "format_v2.json", "bilinmeyen_bilesen.json"])
def test_test_verisi_kimlikleri_katalog_sirasiyla_uyumlu(katalog, dosya):
    """Test_Data'daki component_id değerleri seed sırasına bağlı; catalog.json sırası değişirse bu test kırılır."""
    for dugum, secim in json_oku(TEST_VERISI / dosya)["schema"]["nodes"].items():
        if secim is None:
            continue
        kimlik = secim["component_id"]
        if kimlik == 999:  # bilinmeyen_bilesen.json'daki bilerek geçersiz kimlik
            assert kimlik > len(katalog)
            continue
        bilesen = katalog[kimlik - 1]
        assert (bilesen["name"], bilesen["node_type"]) == (secim["component_name"], dugum), f"{dosya} {dugum}"

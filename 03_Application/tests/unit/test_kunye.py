"""Proje künyesi doğrulaması (FR-05, FR-06). Veritabanı kullanılmaz."""
import pytest

from app.services.kunye import validate_kunye

pytestmark = pytest.mark.unit

GECERLI = {
    "name": "Hukuk Asistanı",
    "description": "Mahkeme kararları ve mevzuat metinleri üzerinde soru cevap yapan kurum içi bir RAG asistanı.",
    "language": "tr",
    "formats": ["pdf", "docx"],
    "doc_count": 5000,
    "avg_pages": 20,
    "privacy": "yüksek",
}


def _hatalar(**degisiklik):
    return validate_kunye({**GECERLI, **degisiklik})[1]


def _alanlar(hatalar):
    return [h["field"] for h in hatalar]


def test_gecerli_kunye():
    temiz, hatalar = validate_kunye(GECERLI)
    assert hatalar == []
    assert temiz == {**GECERLI, "formats": ["pdf", "docx"]}


@pytest.mark.tc("TC-UT-59")
def test_metin_uzunluk_sinirlari():
    for uzunluk, gecerli in ((2, False), (3, True), (80, True), (81, False)):
        hatalar = _hatalar(name="a" * uzunluk)
        assert (hatalar == []) is gecerli, uzunluk
        if hatalar:
            assert _alanlar(hatalar) == ["name"]
            assert hatalar[0]["allowed"] == "3-80 karakter"
            assert "3" in hatalar[0]["message"] and "80" in hatalar[0]["message"]
    for uzunluk, gecerli in ((49, False), (50, True), (2000, True), (2001, False)):
        hatalar = _hatalar(description="a" * uzunluk)
        assert (hatalar == []) is gecerli, uzunluk
        if hatalar:
            assert _alanlar(hatalar) == ["description"]
            # AC-01.2: açıklamanın en az 50 karakter olması gerektiği belirtilir.
            assert "en az 50" in hatalar[0]["message"]
            assert hatalar[0]["allowed"] == "50-2000 karakter"


@pytest.mark.tc("TC-UT-60")
def test_sayi_sinirlari():
    for deger, gecerli in ((0, False), (1, True), (1_000_000, True), (1_000_001, False), (10.5, False), ("10", False)):
        hatalar = _hatalar(doc_count=deger)
        assert (hatalar == []) is gecerli, deger
        if hatalar:
            assert _alanlar(hatalar) == ["doc_count"]
            # AC-01.3: 1-1.000.000 aralığı belirtilir.
            assert "1.000.000" in hatalar[0]["message"]
            assert hatalar[0]["allowed"] == "1-1.000.000"
    for deger, gecerli in ((0, False), (1, True), (500, True), (501, False), (True, False)):
        hatalar = _hatalar(avg_pages=deger)
        assert (hatalar == []) is gecerli, deger
        if hatalar:
            assert _alanlar(hatalar) == ["avg_pages"]
            assert hatalar[0]["allowed"] == "1-500"


@pytest.mark.tc("TC-UT-61")
def test_secim_alanlari():
    for dil in ("tr", "en", "multi"):
        assert _hatalar(language=dil) == []
    for dil in ("de", "", None):
        assert _alanlar(_hatalar(language=dil)) == ["language"]
    for formatlar in (["pdf"], ["pdf", "txt", "md", "html", "docx"]):
        assert _hatalar(formats=formatlar) == []
    for formatlar in ([], ["xlsx"], "pdf", None):
        assert _alanlar(_hatalar(formats=formatlar)) == ["formats"]
    temiz, hatalar = validate_kunye({**GECERLI, "formats": ["pdf", "pdf"]})
    assert hatalar == [] and temiz["formats"] == ["pdf"]
    for seviye in ("düşük", "orta", "yüksek"):
        assert _hatalar(privacy=seviye) == []
    assert _alanlar(_hatalar(privacy="kritik")) == ["privacy"]


def test_butun_hatalar_tek_listede_ve_bos_govde():
    hatalar = _hatalar(description="kısa", doc_count=0)
    assert _alanlar(hatalar) == ["description", "doc_count"]
    assert {h["rule"] for h in hatalar} == {"FR-05"}
    assert _alanlar(validate_kunye({})[1]) == ["name", "description", "language", "formats", "doc_count",
                                                "avg_pages", "privacy"]


def test_formatlar_sabit_sirayla_saklanir_ve_bosluklu_ad_reddedilir():
    temiz, _ = validate_kunye({**GECERLI, "formats": ["docx", "md", "pdf"]})
    assert temiz["formats"] == ["pdf", "md", "docx"]
    assert _alanlar(_hatalar(name="   ")) == ["name"]

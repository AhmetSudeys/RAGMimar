"""Parametre aralıkları (BR-04, BR-06, FR-10). Hatalar API'de 422 olur."""
import pytest

from app.services.rules import validate_params

pytestmark = pytest.mark.unit


def _hatalar(**degisiklik):
    params = {"chunk_size": 512, "chunk_overlap": 50, "top_k": 5}
    params.update(degisiklik)
    return validate_params(params)


def _alanlar(hatalar):
    return [h["field"] for h in hatalar]


@pytest.mark.tc("TC-UT-84")
def test_varsayilan_parametreler_gecerli():
    assert _hatalar() == []


@pytest.mark.tc("TC-UT-06")
def test_chunk_size_alt_sinir():
    hatalar = _hatalar(chunk_size=99)
    assert _alanlar(hatalar) == ["chunk_size"]
    assert (hatalar[0]["rule"], hatalar[0]["allowed"]) == ("BR-04", "100-2048")
    assert "100" in hatalar[0]["message"] and "2048" in hatalar[0]["message"]
    assert _hatalar(chunk_size=100) == []
    assert _hatalar(chunk_size=101) == []


@pytest.mark.tc("TC-UT-07")
def test_chunk_size_ust_sinir():
    assert _hatalar(chunk_size=2047) == []
    assert _hatalar(chunk_size=2048) == []
    hatalar = _hatalar(chunk_size=2049)
    assert _alanlar(hatalar) == ["chunk_size"]
    assert (hatalar[0]["rule"], hatalar[0]["allowed"]) == ("BR-04", "100-2048")


@pytest.mark.tc("TC-UT-08")
def test_chunk_overlap_sinirlari():
    for overlap in (-1, 257):
        hatalar = _hatalar(chunk_overlap=overlap)
        assert _alanlar(hatalar) == ["chunk_overlap"]
        assert (hatalar[0]["rule"], hatalar[0]["allowed"]) == ("BR-04", "0-256")
    assert _hatalar(chunk_overlap=0) == []
    assert _hatalar(chunk_overlap=256) == []
    # Tek sayılı chunk_size'da üst sınır aşağı yuvarlanır: 101 // 2 = 50.
    assert _hatalar(chunk_size=101, chunk_overlap=50) == []
    hatalar = _hatalar(chunk_size=101, chunk_overlap=51)
    assert _alanlar(hatalar) == ["chunk_overlap"]
    assert hatalar[0]["allowed"] == "0-50"


@pytest.mark.tc("TC-UT-09")
@pytest.mark.parametrize(("alan", "deger"), [
    ("chunk_size", 512.5),
    ("chunk_size", "abc"),
    ("chunk_size", None),
    ("top_k", 5.0),
    ("chunk_overlap", True),
])
def test_tam_sayi_olmayan_degerler(alan, deger):
    assert alan in _alanlar(_hatalar(**{alan: deger}))


@pytest.mark.tc("TC-UT-12")
def test_top_k_alt_sinir():
    hatalar = _hatalar(top_k=0)
    assert _alanlar(hatalar) == ["top_k"]
    assert (hatalar[0]["rule"], hatalar[0]["allowed"]) == ("BR-06", "1-50")
    assert _hatalar(top_k=1) == []
    assert _hatalar(top_k=2) == []


@pytest.mark.tc("TC-UT-13")
def test_top_k_ust_sinir():
    assert _hatalar(top_k=49) == []
    assert _hatalar(top_k=50) == []
    hatalar = _hatalar(top_k=51)
    assert _alanlar(hatalar) == ["top_k"]
    assert hatalar[0]["rule"] == "BR-06"


@pytest.mark.tc("TC-UT-85")
def test_eksik_alanlar_ve_birden_fazla_hata_tek_listede():
    assert _alanlar(validate_params({})) == ["chunk_size", "chunk_overlap", "top_k"]
    assert _alanlar(_hatalar(chunk_size=99, chunk_overlap=-1, top_k=51)) == ["chunk_size", "chunk_overlap", "top_k"]


@pytest.mark.tc("TC-UT-86")
def test_chunk_size_gecersizken_overlap_yalnizca_negatiflik_icin_kontrol_edilir():
    # chunk_size bilinmediğinde üst sınır uygulanamaz; geçerli bir tam sayı ek hata üretmez.
    assert _alanlar(_hatalar(chunk_size=5000, chunk_overlap=1000)) == ["chunk_size"]
    hatalar = _hatalar(chunk_size=5000, chunk_overlap="x")
    assert _alanlar(hatalar) == ["chunk_size", "chunk_overlap"]

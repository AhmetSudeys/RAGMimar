"""Tahmini vektör sayısı ve indeks boyutu (BR-02, BR-12, FR-20)."""
import pytest

from app.services.estimate import (
    GB_BAYT,
    HESAPLANAMADI,
    YEREL_UYARI_SINIRI_BAYT,
    ceil_div,
    estimate,
    format_gb,
    index_size_bytes,
    vector_count,
)
from app.services.rules import BILGI, evaluate
from tests.unit.sema_yardimci import bilesen, kunye, kurala_gore, sema, v_kunye, v_sema

pytestmark = pytest.mark.unit


@pytest.mark.tc("TC-UT-05")
@pytest.mark.parametrize(("doc_count", "avg_pages", "chunk_size", "beklenen"), [
    (1000, 10, 512, 10_000),
    (1000, 1, 500, 1_000),
    (1000, 1, 499, 2_000),
    (1_000_000, 500, 100, 2_500_000_000),
])
def test_v_formulu_tavan_bolme(doc_count, avg_pages, chunk_size, beklenen):
    v = vector_count(doc_count, avg_pages, chunk_size)
    assert v == beklenen
    assert isinstance(v, int)


@pytest.mark.tc("TC-UT-30")
def test_br12_0_76_gb():
    assert index_size_bytes(200_000, 1024) == 819_200_000
    assert format_gb(819_200_000) == "0,76 GB"
    tahmin = estimate(v_kunye(200_000), v_sema())
    assert (tahmin.hesaplandi, tahmin.v, tahmin.dimension, tahmin.bayt) == (True, 200_000, 1024, 819_200_000)
    assert tahmin.metin == "Tahmini indeks boyutu: 0,76 GB"
    bulgular = kurala_gore(evaluate(v_kunye(200_000), v_sema()).findings, "BR-12")
    assert [(b.severity, b.node, b.measured) for b in bulgular] == [(BILGI, "N4", "0,76 GB")]


@pytest.mark.tc("TC-UT-31")
def test_br12_2_29_gb():
    tahmin = estimate(v_kunye(200_000), v_sema(N3=bilesen("N3", dimension=3072)))
    assert tahmin.bayt == 2_457_600_000
    assert tahmin.gb == "2,29 GB"
    assert tahmin.metin == "Tahmini indeks boyutu: 2,29 GB"


@pytest.mark.tc("TC-UT-34")
@pytest.mark.parametrize("bos_dugumler", [{"N3": None}, {"N4": None}, {"N3": None, "N4": None}])
def test_hesaplanamadi(bos_dugumler):
    s = sema(**bos_dugumler)
    tahmin = estimate(kunye(), s)
    assert tahmin.hesaplandi is False
    assert tahmin.metin == HESAPLANAMADI == "Hesaplanamadı: embedding ve vektör deposu seçin"
    assert (tahmin.v, tahmin.bayt, tahmin.gb) == (None, None, None)
    assert kurala_gore(evaluate(kunye(), s).findings, "BR-12") == []


@pytest.mark.tc("TC-UT-82")
@pytest.mark.parametrize(("bayt", "metin"), [
    (0, "0,00 GB"),
    (GB_BAYT, "1,00 GB"),
    (YEREL_UYARI_SINIRI_BAYT, "16,00 GB"),
    # 0,005 GB = 5.368.709,12 bayt: altı aşağı, üstü yukarı yuvarlanır.
    (GB_BAYT // 200, "0,00 GB"),
    (GB_BAYT // 200 + 1, "0,01 GB"),
    (1234 * GB_BAYT, "1.234,00 GB"),
])
def test_gb_metni_yuvarlama_ve_binlik_ayirici(bayt, metin):
    assert format_gb(bayt) == metin


@pytest.mark.tc("TC-UT-83")
def test_tavan_bolme():
    assert [ceil_div(a, 5) for a in (1, 5, 6, 10)] == [1, 1, 2, 2]
    assert YEREL_UYARI_SINIRI_BAYT == 17_179_869_184

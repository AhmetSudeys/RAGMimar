"""Uyumlu alternatif listesi (FR-12, Y-02)."""
import pytest

from app.services.alternatives import BULUNAMADI, compatible_alternatives, turkish_sort_key
from tests.unit.sema_yardimci import bilesen, kunye, sema

pytestmark = pytest.mark.unit

# İçerik dili tr; N3'teki model yalnızca İngilizce olduğu için N3'te BR-01 Kritik var.
KUNYE = kunye(language="tr")
SEMA = sema(N3=bilesen("N3", "English Only", languages=["en"]))


def _adlar(adaylar):
    return [a.name for a in adaylar]


@pytest.mark.tc("TC-UT-47")
def test_en_fazla_bes_alfabetik():
    adlar = ["Zeta", "Beta", "Epsilon", "Alfa", "Delta", "Gama"]
    adaylar = [bilesen("N3", ad, languages=["tr"]) for ad in adlar]
    bes = compatible_alternatives(KUNYE, SEMA, "N3", adaylar[:5])
    assert _adlar(bes) == ["Alfa", "Beta", "Delta", "Epsilon", "Zeta"]
    alti = compatible_alternatives(KUNYE, SEMA, "N3", adaylar)
    assert _adlar(alti) == ["Alfa", "Beta", "Delta", "Epsilon", "Gama"]


@pytest.mark.tc("TC-UT-48")
def test_bos_liste():
    adaylar = [bilesen("N3", ad, languages=["en"]) for ad in ("MiniLM", "Cohere English")]
    assert compatible_alternatives(KUNYE, SEMA, "N3", adaylar) == []
    assert BULUNAMADI == "Uyumlu bileşen bulunamadı"


@pytest.mark.tc("TC-UT-49")
def test_baska_dugum_ve_pasif():
    a = bilesen("N3", "A", languages=["tr"], dimension=1024)
    # B'nin boyutu N4 sınırını aşar; BR-05 bulgusu N4'te doğar ve N3 listesini etkilemez.
    b = bilesen("N3", "B", languages=["tr"], dimension=5000)
    c = bilesen("N3", "C", languages=["tr"], status="pasif")
    assert _adlar(compatible_alternatives(KUNYE, SEMA, "N3", [c, b, a])) == ["A", "B"]


@pytest.mark.tc("TC-UT-89")
def test_farkli_dugum_turundeki_adaylar_elenir():
    adaylar = [bilesen("N7", "Yanlış Tür", languages=["tr"]), bilesen("N3", "Doğru Tür", languages=["tr"])]
    assert _adlar(compatible_alternatives(KUNYE, SEMA, "N3", adaylar)) == ["Doğru Tür"]


@pytest.mark.tc("TC-UT-90")
def test_dugumun_kendi_kurali_degerlendirilir():
    # N2 için Kritik, chunk_size'ın N3 max_token değerini aşmasından doğar (BR-04, düğüm N2).
    s = sema(params={"chunk_size": 1024}, N3=bilesen("N3", max_token=512))
    adaylar = [bilesen("N2", "Token Splitter"), bilesen("N2", "Recursive")]
    # Parçalayıcıyı değiştirmek chunk_size'ı değiştirmez; N2'deki Kritik sürer, aday yoktur.
    assert compatible_alternatives(kunye(), s, "N2", adaylar) == []


@pytest.mark.tc("TC-UT-91")
def test_bilinmeyen_dugum_hata_verir():
    with pytest.raises(ValueError):
        compatible_alternatives(KUNYE, SEMA, "N8", [])


@pytest.mark.tc("TC-UT-92")
def test_asil_sema_degismez():
    aday = bilesen("N3", "Türkçe Model", languages=["tr"])
    compatible_alternatives(KUNYE, SEMA, "N3", [aday])
    assert SEMA.nodes["N3"].name == "English Only"


@pytest.mark.tc("TC-UT-93")
def test_turkce_alfabetik_siralama():
    adlar = ["Ölçek", "Ozan", "Çapa", "Cohere", "Dense", "ırmak", "İnce", "BM25", "bge", "Qdrant", "Rerank"]
    assert sorted(adlar, key=turkish_sort_key) == ["bge", "BM25", "Cohere", "Çapa", "Dense", "ırmak", "İnce",
                                                   "Ozan", "Ölçek", "Qdrant", "Rerank"]

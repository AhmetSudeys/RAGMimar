"""Proje durumu ve geçişleri (FR-11, BR-07, SRS 3.4 T1-T9)."""
import pytest

from app.services.rules import (
    BILGI,
    GECERLI,
    GECERSIZ,
    KOD_URETILDI,
    KRITIK,
    TASLAK,
    UYARI,
    Bulgu,
    Olay,
    compute_status,
    evaluate,
    generation_blockers,
    next_status,
)
from tests.unit.sema_yardimci import kunye, sema

pytestmark = pytest.mark.unit

KRITIK_BULGU = Bulgu("BR-01", KRITIK, "N3", "Dil uyumsuz. en, tr", "en", "tr")
UYARI_BULGU = Bulgu("BR-02", UYARI, "N4", "Kapasite 800.001 800.000", "800.001", "800.000")
BILGI_BULGU = Bulgu("BR-12", BILGI, "N4", "0,76 GB sınır uygulanmaz", "0,76 GB", "sınır uygulanmaz")
DEGISIKLIKLER = (Olay.SEMA_KAYDI, Olay.KUNYE_DEGISIKLIGI)


@pytest.mark.tc("TC-UT-38")
def test_eksik_dugum_taslak():
    eksik_n4 = evaluate(kunye(), sema(N4=None))
    assert (eksik_n4.status, eksik_n4.missing) == (TASLAK, ["N4"])
    n6_bos = evaluate(kunye(), sema(N6=None))
    assert (n6_bos.status, n6_bos.missing) == (GECERLI, [])


@pytest.mark.tc("TC-UT-39")
def test_kritik_gecersiz_uyari_gecerli():
    assert compute_status(False, [KRITIK_BULGU]) == GECERSIZ
    assert compute_status(False, [UYARI_BULGU, UYARI_BULGU, BILGI_BULGU]) == GECERLI
    assert compute_status(True, [KRITIK_BULGU]) == TASLAK


@pytest.mark.tc("TC-UT-40")
def test_t1_t2():
    t1 = next_status(TASLAK, Olay.SEMA_KAYDI, [UYARI_BULGU], [])
    assert (t1.durum, t1.izinli, t1.gecis_id) == (GECERLI, True, "T1")
    t2 = next_status(TASLAK, Olay.SEMA_KAYDI, [KRITIK_BULGU], [])
    assert (t2.durum, t2.gecis_id) == (GECERSIZ, "T2")
    # Eksik düğüm sürerken şema kaydı ve künye güncellemesi durumu TASLAK bırakır.
    for olay in DEGISIKLIKLER:
        kalir = next_status(TASLAK, olay, [KRITIK_BULGU], ["N7"])
        assert (kalir.durum, kalir.izinli, kalir.gecis_id) == (TASLAK, True, None)


@pytest.mark.tc("TC-UT-41")
@pytest.mark.parametrize("olay", DEGISIKLIKLER)
def test_t3_t4(olay):
    t3 = next_status(GECERLI, olay, [KRITIK_BULGU], [])
    assert (t3.durum, t3.gecis_id) == (GECERSIZ, "T3")
    t4 = next_status(GECERSIZ, olay, [UYARI_BULGU], [])
    assert (t4.durum, t4.gecis_id) == (GECERLI, "T4")


@pytest.mark.tc("TC-UT-42")
def test_t5_t6():
    t5 = next_status(GECERLI, Olay.KOD_URET, [UYARI_BULGU, BILGI_BULGU], [])
    assert (t5.durum, t5.izinli, t5.gecis_id, t5.engeller) == (KOD_URETILDI, True, "T5", [])
    t6 = next_status(KOD_URETILDI, Olay.KOD_URET, [], [])
    assert (t6.durum, t6.izinli, t6.gecis_id) == (KOD_URETILDI, True, "T6")


@pytest.mark.tc("TC-UT-43")
@pytest.mark.parametrize("olay", DEGISIKLIKLER)
def test_t7_t8(olay):
    t7 = next_status(KOD_URETILDI, olay, [BILGI_BULGU], [])
    assert (t7.durum, t7.gecis_id) == (GECERLI, "T7")
    t8 = next_status(KOD_URETILDI, olay, [KRITIK_BULGU], [])
    assert (t8.durum, t8.gecis_id) == (GECERSIZ, "T8")


@pytest.mark.tc("TC-UT-44")
@pytest.mark.parametrize("onceki", [GECERLI, GECERSIZ, KOD_URETILDI])
def test_t9(onceki):
    t9 = next_status(onceki, Olay.GERI_YUKLEME, [], ["N1", "N2", "N3", "N4", "N5", "N7"])
    assert (t9.durum, t9.izinli, t9.gecis_id) == (TASLAK, True, "T9")


@pytest.mark.tc("TC-UT-45")
@pytest.mark.parametrize(("onceki", "bulgular", "eksik"), [
    (TASLAK, [], ["N4"]),
    (GECERSIZ, [KRITIK_BULGU], []),
])
def test_izin_verilmeyen_gecisler(onceki, bulgular, eksik):
    sonuc = next_status(onceki, Olay.KOD_URET, bulgular, eksik)
    assert (sonuc.durum, sonuc.izinli, sonuc.gecis_id) == (onceki, False, None)
    assert sonuc.engeller


@pytest.mark.tc("TC-UT-46")
@pytest.mark.parametrize(("onceki", "eksik", "bulgular", "izinli"), [
    (TASLAK, ["N4"], [KRITIK_BULGU], False),
    (TASLAK, ["N4"], [], False),
    (GECERSIZ, [], [KRITIK_BULGU], False),
    (GECERLI, [], [UYARI_BULGU], True),
])
def test_br07_karar_tablosu(onceki, eksik, bulgular, izinli):
    sonuc = next_status(onceki, Olay.KOD_URET, bulgular, eksik)
    assert sonuc.izinli is izinli
    engel_dugumleri = [(e["node"], e["rule"]) for e in sonuc.engeller]
    beklenen = [(d, "BR-07") for d in eksik] + [(b.node, b.rule_id) for b in bulgular if b.severity == KRITIK]
    assert engel_dugumleri == beklenen
    assert sonuc.engeller == generation_blockers(eksik, bulgular)
    for engel in sonuc.engeller:
        assert engel["message"]


@pytest.mark.tc("TC-UT-87")
def test_durum_kayit_tutarsizsa_kod_uretimi_reddedilir():
    # Durum GEÇERLİ görünse de güncel değerlendirmede Kritik varsa BR-07 üretime izin vermez.
    sonuc = next_status(GECERLI, Olay.KOD_URET, [KRITIK_BULGU], [])
    assert (sonuc.durum, sonuc.izinli) == (GECERLI, False)


@pytest.mark.tc("TC-UT-88")
def test_tabloda_olmayan_kendine_donus_gecisi():
    sonuc = next_status(GECERLI, Olay.SEMA_KAYDI, [UYARI_BULGU], [])
    assert (sonuc.durum, sonuc.gecis_id) == (GECERLI, None)
    taslaktan_geri_yukleme = next_status(TASLAK, Olay.GERI_YUKLEME, [], [])
    assert (taslaktan_geri_yukleme.durum, taslaktan_geri_yukleme.gecis_id) == (GECERLI, "T1")

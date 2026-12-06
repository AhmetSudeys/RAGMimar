"""Parola kuralı, bcrypt ve kilit süresi (BR-09, BR-11, NFR-06). Veritabanı kullanılmaz."""
from datetime import UTC, datetime, timedelta

import pytest

from app.services.auth import KILIT_SURESI, hash_password, password_violations, remaining_lock_minutes, verify_password

pytestmark = pytest.mark.unit


@pytest.mark.tc("TC-UT-50")
@pytest.mark.parametrize(("uzunluk", "gecerli"), [(7, False), (8, True), (64, True), (65, False)])
def test_parola_uzunluk_siniri(uzunluk, gecerli):
    parola = "Aa1" + "x" * (uzunluk - 3)
    ihlaller = password_violations(parola)
    assert (ihlaller == []) is gecerli
    if not gecerli:
        assert [i["allowed"] for i in ihlaller] == ["8-64 karakter"]


@pytest.mark.tc("TC-UT-51")
@pytest.mark.parametrize(("parola", "eksik"), [
    ("admin123", ["buyuk_harf"]),
    ("ADMIN123", ["kucuk_harf"]),
    ("Adminadmin", ["rakam"]),
    ("Admin1234", []),
])
def test_parola_karakter_siniflari(parola, eksik):
    assert [i["code"] for i in password_violations(parola)] == eksik


@pytest.mark.tc("TC-UT-52")
def test_bcrypt_maliyet_12():
    ozet = hash_password("Admin1234")
    assert ozet.startswith("$2b$12$")
    assert "Admin1234" not in ozet
    assert verify_password("Admin1234", ozet) is True
    assert verify_password("Admin1235", ozet) is False


@pytest.mark.tc("TC-UT-55")
def test_kilit_suresi_siniri():
    kilit_baslangici = datetime(2026, 12, 6, 12, 0, tzinfo=UTC)
    bitis = kilit_baslangici + KILIT_SURESI
    assert remaining_lock_minutes(bitis, kilit_baslangici) == 15
    assert remaining_lock_minutes(bitis, kilit_baslangici + timedelta(minutes=14, seconds=59)) == 1
    assert remaining_lock_minutes(bitis, kilit_baslangici + timedelta(minutes=15)) is None
    assert remaining_lock_minutes(None, kilit_baslangici) is None

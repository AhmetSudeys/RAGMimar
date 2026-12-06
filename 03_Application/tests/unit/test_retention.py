"""Saklama süresi hesapları (BR-10, FR-23, Y-07). Veritabanı kullanılmaz."""
from datetime import UTC, datetime, timedelta

import pytest

from app.services.retention import is_expired, remaining_days

pytestmark = pytest.mark.unit

DEGISIKLIK = datetime(2026, 12, 6, 12, 0, 0, tzinfo=UTC)


@pytest.mark.tc("TC-UT-56")
@pytest.mark.parametrize(("gecen", "kalan"), [
    (timedelta(0), 30),
    (timedelta(days=10), 20),
    (timedelta(days=10, hours=23, minutes=59), 20),
    (timedelta(days=29, hours=23, minutes=59), 1),
])
def test_kalan_gun(gecen, kalan):
    assert remaining_days(DEGISIKLIK, DEGISIKLIK + gecen) == kalan


@pytest.mark.tc("TC-UT-57")
def test_30_gun_siniri():
    assert is_expired(DEGISIKLIK, DEGISIKLIK + timedelta(days=29, hours=23, minutes=59)) is False
    assert is_expired(DEGISIKLIK, DEGISIKLIK + timedelta(days=30)) is True


def test_saat_kaynagi_clock_now(saat):
    saat.ayarla(DEGISIKLIK + timedelta(days=10))
    assert remaining_days(DEGISIKLIK) == 20
    assert is_expired(DEGISIKLIK) is False
    saat.ilerlet(days=20)
    assert is_expired(DEGISIKLIK) is True

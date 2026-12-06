"""Tek saat kaynağı ve testlerdeki sabit saat fikstürü."""
from datetime import UTC, datetime

import pytest

from app import clock

pytestmark = pytest.mark.unit


def test_gercek_saat_utc_doner():
    assert clock.now().tzinfo is UTC


def test_saat_fikstur_zamani_sabitler_ve_ilerletir(saat):
    assert clock.now() == datetime(2026, 12, 6, 12, 0, tzinfo=UTC)
    saat.ilerlet(days=29, hours=23, minutes=59)
    assert clock.now() == datetime(2027, 1, 5, 11, 59, tzinfo=UTC)

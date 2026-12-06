"""Uygulamanın tek saat kaynağı.

Zamana bağlı bütün servisler (saklama süresi, hesap kilidi, JWT) "şimdi" değerini yalnızca
`clock.now()` üzerinden alır. Testler bu fonksiyonu sabitleyerek BR-09 ve BR-10 sınırlarını
dakikası dakikasına dener. Kullanım: `from app import clock` ve `clock.now()`.
"""
from datetime import UTC, datetime


def now() -> datetime:
    """Saat dilimi UTC olan şu anki zaman."""
    return datetime.now(UTC)

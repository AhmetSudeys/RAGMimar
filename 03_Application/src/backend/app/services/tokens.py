"""Proje belirteci (NFR-12, GELISTIRME.md 6.7).

- Belirteç `secrets.token_urlsafe(32)` ile üretilir: 32 bayt (256 bit) rastgele değer, 43 karakter URL güvenli Base64.
- Veritabanına yalnızca SHA-256 özeti yazılır; belirtecin kendisi hiçbir yerde saklanmaz.
- Loglarda belirtecin en fazla ilk 6 karakteri görünür.
"""
import hashlib
import re
import secrets

BELIRTEC_BAYT = 32
# Loglarda belirtecin en fazla ilk 6 karakteri görünür (NFR-12).
GORUNUR_KARAKTER = 6
MASKE = "***"

_PROJE_YOLU = re.compile(rf"(/api/p/[^/?#]{{{GORUNUR_KARAKTER}}})[^/?#]+")


def generate_token() -> str:
    """Yeni proje belirteci: 43 karakter, [A-Za-z0-9_-] kümesinden."""
    return secrets.token_urlsafe(BELIRTEC_BAYT)


def hash_token(belirtec: str) -> str:
    """Belirtecin SHA-256 özeti, 64 karakter onaltılık. projects.token_hash alanına yazılan değer budur."""
    return hashlib.sha256(belirtec.encode("utf-8")).hexdigest()


def mask_token_in_path(path: str) -> str:
    """`/api/p/<belirteç>/...` yolunda belirtecin ilk 6 karakterinden sonrasını maskeler.

    >>> mask_token_in_path("/api/p/abcdefghijk/schema")
    '/api/p/abcdef***/schema'
    """
    return _PROJE_YOLU.sub(lambda m: m.group(1) + MASKE, path)

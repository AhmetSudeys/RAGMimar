"""Proje belirteci yardımcıları (NFR-12).

Bu adımda yalnızca log maskeleme var. Belirteç üretimi ve SHA-256 özeti proje API'siyle birlikte eklenecek.
"""
import re

# Loglarda belirtecin en fazla ilk 6 karakteri görünür (NFR-12).
GORUNUR_KARAKTER = 6
MASKE = "***"

_PROJE_YOLU = re.compile(rf"(/api/p/[^/?#]{{{GORUNUR_KARAKTER}}})[^/?#]+")


def mask_token_in_path(path: str) -> str:
    """`/api/p/<belirteç>/...` yolunda belirtecin ilk 6 karakterinden sonrasını maskeler.

    >>> mask_token_in_path("/api/p/abcdefghijk/schema")
    '/api/p/abcdef***/schema'
    """
    return _PROJE_YOLU.sub(lambda m: m.group(1) + MASKE, path)

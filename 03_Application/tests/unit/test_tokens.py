"""Proje belirteci: üretim, SHA-256 özeti ve log maskeleme (NFR-12)."""
import hashlib
import re
import secrets

import pytest

from app.services.tokens import MASKE, generate_token, hash_token, mask_token_in_path

pytestmark = pytest.mark.unit


@pytest.mark.tc("TC-UT-53")
def test_belirtec_uretimi_10000():
    belirtecler = [generate_token() for _ in range(10_000)]
    assert all(len(b) == 43 and re.fullmatch(r"[A-Za-z0-9_-]{43}", b) for b in belirtecler)
    assert len(set(belirtecler)) == 10_000
    ozet = hash_token(belirtecler[0])
    assert re.fullmatch(r"[0-9a-f]{64}", ozet)
    assert ozet == hashlib.sha256(belirtecler[0].encode()).hexdigest()
    assert belirtecler[0] not in ozet


@pytest.mark.tc("TC-UT-54")
def test_log_maskeleme():
    belirtec = secrets.token_urlsafe(32)
    assert len(belirtec) == 43
    yollar = [
        f"/api/p/{belirtec}/schema",
        f"/api/p/{belirtec}",
        f"/api/p/{belirtec}/files/rag/query.py",
    ]
    for yol in yollar:
        cikti = mask_token_in_path(yol)
        assert f"/api/p/{belirtec[:6]}{MASKE}" in cikti
        # 7. karakter ve sonrası hiçbir çıktıda görünmez.
        assert belirtec[:7] not in cikti
        assert belirtec[6:] not in cikti
    assert mask_token_in_path(yollar[0]).endswith("/schema")
    assert mask_token_in_path(yollar[2]).endswith("/files/rag/query.py")


@pytest.mark.parametrize("yol", ["/api/health", "/api/catalog", "/api/projects", "/api/p/abc", "/api/p/abcdef"])
def test_belirtec_olmayan_veya_kisa_yol_degismez(yol):
    assert mask_token_in_path(yol) == yol

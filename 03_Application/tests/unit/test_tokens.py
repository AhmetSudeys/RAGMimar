"""Proje belirteci yardımcıları: log maskeleme (NFR-12)."""
import secrets

import pytest

from app.services.tokens import MASKE, mask_token_in_path

pytestmark = pytest.mark.unit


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

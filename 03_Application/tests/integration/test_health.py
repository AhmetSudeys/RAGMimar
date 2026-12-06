"""Sağlık kontrolü, gerçek veritabanıyla."""
import pytest

pytestmark = pytest.mark.integration


def test_health_200(db, istemci):
    yanit = istemci.get("/api/health")
    assert yanit.status_code == 200
    assert yanit.json() == {"status": "ok", "database": "ok"}

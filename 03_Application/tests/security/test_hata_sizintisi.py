"""Hata yanıtlarında yığın izi, SQL ifadesi veya iç yol bilgisi sızmaz (NFR-07, NFR-08)."""
import pytest
from sqlalchemy.orm import Session

from app.db import get_db, motor_olustur
from tests.integration.conftest import HUKUK

pytestmark = pytest.mark.security

SIZINTILAR = ("Traceback", "SELECT", "INSERT", "File \"", "/app/", "site-packages", ".py", "psycopg", "sqlalchemy")


def _temiz(yanit, kod: int, hata_kodu: str) -> None:
    assert (yanit.status_code, yanit.json()["error_code"]) == (kod, hata_kodu), yanit.text
    assert [s for s in SIZINTILAR if s in yanit.text] == []


@pytest.mark.tc("TC-SEC-09")
def test_hata_govdesinde_sizinti_yok(uygulama, api, proje_olustur, sema_kaydet, monkeypatch):
    belirtec = proje_olustur()
    sema_kaydet(belirtec)

    def bozuk(*_a, **_k):
        raise RuntimeError("SELECT * FROM projects -- /app/app/codegen/generator.py")

    monkeypatch.setattr("app.routers.codegen.generate", bozuk)
    _temiz(api.post(f"/api/p/{belirtec}/generate"), 500, "INTERNAL_ERROR")
    _temiz(api.post("/api/projects", json={**HUKUK, "doc_count": 10**30}), 422, "VALIDATION_ERROR")

    motor = motor_olustur("postgresql+psycopg://kullanici:parola@127.0.0.1:1/yok")

    def ulasilamayan_db():
        oturum = Session(bind=motor)
        try:
            yield oturum
        finally:
            oturum.close()

    uygulama.dependency_overrides[get_db] = ulasilamayan_db
    try:
        _temiz(api.get(f"/api/p/{belirtec}"), 503, "DB_UNAVAILABLE")
    finally:
        uygulama.dependency_overrides.clear()
        motor.dispose()

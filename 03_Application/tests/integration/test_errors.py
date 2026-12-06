"""Standart hata gövdesi uç noktalar üzerinden (NFR-08, GELISTIRME.md 6.4)."""
import pytest
from sqlalchemy.orm import Session

from app.db import get_db, motor_olustur
from tests.integration.conftest import YONETICI_EPOSTA

pytestmark = pytest.mark.integration

GOVDE_ALANLARI = {"error_code", "message", "details"}


def _standart(yanit, kod: int, hata_kodu: str) -> None:
    assert yanit.status_code == kod, yanit.text
    govde = yanit.json()
    assert set(govde) == GOVDE_ALANLARI and isinstance(govde["details"], list)
    assert govde["error_code"] == hata_kodu


@pytest.mark.tc("TC-IT-29")
def test_standart_hata_govdesi(api, yonetici, proje_olustur):
    belirtec = proje_olustur()
    _standart(api.post("/api/catalog", json={}), 401, "UNAUTHORIZED")
    _standart(api.post(f"/api/p/{belirtec}/generate"), 409, "GENERATION_BLOCKED")
    _standart(api.get("/api/p/" + "x" * 43), 404, "NOT_FOUND")
    _standart(api.get("/api/projects"), 405, "METHOD_NOT_ALLOWED")
    buyuk = b" " * 1_048_577
    _standart(api.post("/api/projects/import", files={"file": ("a.json", buyuk, "application/json")}),
              413, "FILE_TOO_LARGE")
    _standart(api.put(f"/api/p/{belirtec}/schema", json={}), 422, "VALIDATION_ERROR")
    for _ in range(4):
        api.post("/api/admin/login", json={"email": YONETICI_EPOSTA, "password": "Yanlis1234"})
    _standart(api.post("/api/admin/login", json={"email": YONETICI_EPOSTA, "password": "Yanlis1234"}),
              423, "ACCOUNT_LOCKED")


def test_veritabani_yokken_proje_istegi_503(uygulama, api, proje_olustur):
    belirtec = proje_olustur()
    motor = motor_olustur("postgresql+psycopg://kullanici:parola@127.0.0.1:1/yok")

    def ulasilamayan_db():
        oturum = Session(bind=motor)
        try:
            yield oturum
        finally:
            oturum.close()

    uygulama.dependency_overrides[get_db] = ulasilamayan_db
    try:
        for yanit in (api.get(f"/api/p/{belirtec}"), api.get("/api/health"), api.get("/api/catalog")):
            _standart(yanit, 503, "DB_UNAVAILABLE")
            for sizinti in ("127.0.0.1", "parola", "psycopg", "SELECT", "Traceback"):
                assert sizinti not in yanit.text
    finally:
        uygulama.dependency_overrides.clear()
        motor.dispose()


def test_sablon_isleme_hatasi_500_yigin_izi_yok(api, proje_olustur, sema_kaydet, monkeypatch, caplog):
    # UC-03 3a: şablon işleme hatası 500 ve standart gövde; yığın izi yanıtta değil, logda.
    def bozuk_uretim(*_args, **_kwargs):
        raise RuntimeError("templates/components.py.j2 satır 42: gizli ayrıntı")

    belirtec = proje_olustur()
    sema_kaydet(belirtec)
    monkeypatch.setattr("app.routers.codegen.generate", bozuk_uretim)
    yanit = api.post(f"/api/p/{belirtec}/generate")
    _standart(yanit, 500, "INTERNAL_ERROR")
    for sizinti in ("Traceback", "components.py.j2", "gizli ayrıntı", "RuntimeError"):
        assert sizinti not in yanit.text
    assert "gizli ayrıntı" in caplog.text
    assert api.get(f"/api/p/{belirtec}").json()["status"] == "GEÇERLİ"

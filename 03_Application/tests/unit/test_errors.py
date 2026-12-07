"""Standart hata yanıtı biçimi (NFR-08, GELISTIRME.md 6.4). Bu testler veritabanı istemez."""
import pytest
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db import get_db, motor_olustur

pytestmark = pytest.mark.unit

ULASILAMAYAN_DB = "postgresql+psycopg://kullanici:parola@127.0.0.1:1/yok"


def standart_govde_mi(govde: dict) -> bool:
    return set(govde) == {"error_code", "message", "details"} and isinstance(govde["details"], list)


class OrnekGirdi(BaseModel):
    ad: str = Field(min_length=3, max_length=80)
    adet: int = Field(ge=1, le=1_000_000)


@pytest.fixture
def ornek_routeler(uygulama):
    """Hata yakalayıcıları denemek için teste özel route'lar."""

    @uygulama.post("/api/_test/girdi")
    def girdi(veri: OrnekGirdi) -> dict:
        return veri.model_dump()

    @uygulama.get("/api/_test/patla")
    def patla() -> dict:
        raise RuntimeError("SELECT * FROM admins WHERE password_hash = 'x' /home/app/gizli.py")

    return uygulama


def test_bilinmeyen_yol_404_standart_govde(istemci):
    yanit = istemci.get("/api/olmayan/yol")
    assert yanit.status_code == 404
    govde = yanit.json()
    assert standart_govde_mi(govde)
    assert govde["error_code"] == "NOT_FOUND"


def test_desteklenmeyen_metot_405_standart_govde(ornek_routeler, istemci):
    yanit = istemci.get("/api/_test/girdi")
    assert yanit.status_code == 405
    govde = yanit.json()
    assert standart_govde_mi(govde)
    assert govde["error_code"] == "METHOD_NOT_ALLOWED"


def test_dogrulama_hatasi_422_alan_bazli(ornek_routeler, istemci):
    yanit = istemci.post("/api/_test/girdi", json={"ad": "ab", "adet": 0})
    assert yanit.status_code == 422
    govde = yanit.json()
    assert standart_govde_mi(govde)
    assert govde["error_code"] == "VALIDATION_ERROR"
    alanlar = {detay["field"] for detay in govde["details"]}
    assert alanlar == {"ad", "adet"}
    for detay in govde["details"]:
        assert detay["rule"] and detay["message"]


def test_gecersiz_json_govdesi_422(ornek_routeler, istemci):
    yanit = istemci.post("/api/_test/girdi", content=b"{bozuk", headers={"content-type": "application/json"})
    assert yanit.status_code == 422
    assert yanit.json()["error_code"] == "VALIDATION_ERROR"


def test_utf8_olmayan_govde_422(ornek_routeler, istemci):
    # Test tasarımı H8: Windows-1254 kodlu Türkçe metin 400 veya 500 değil, standart 422 döner.
    yanit = istemci.post("/api/_test/girdi", content='{"ad": "Iğdır"}'.encode("cp1254"),
                         headers={"content-type": "application/json"})
    assert yanit.status_code == 422
    assert standart_govde_mi(yanit.json())
    assert yanit.json()["error_code"] == "VALIDATION_ERROR"
    assert yanit.json()["details"][0]["field"] == "body"


def test_beklenmeyen_hata_500_ayrinti_sizdirmaz(ornek_routeler, istemci):
    yanit = istemci.get("/api/_test/patla")
    assert yanit.status_code == 500
    govde = yanit.json()
    assert standart_govde_mi(govde)
    assert govde["error_code"] == "INTERNAL_ERROR"
    for sizinti in ("Traceback", "SELECT", "admins", "/home/app", "RuntimeError", ".py"):
        assert sizinti not in yanit.text


def test_veritabani_yokken_health_503(uygulama, istemci):
    motor = motor_olustur(ULASILAMAYAN_DB)

    def ulasilamayan_db():
        oturum = Session(bind=motor)
        try:
            yield oturum
        finally:
            oturum.close()

    uygulama.dependency_overrides[get_db] = ulasilamayan_db
    yanit = istemci.get("/api/health")
    motor.dispose()
    assert yanit.status_code == 503
    govde = yanit.json()
    assert standart_govde_mi(govde)
    assert govde["error_code"] == "DB_UNAVAILABLE"
    for sizinti in ("127.0.0.1", "parola", "psycopg", "SELECT"):
        assert sizinti not in yanit.text


def test_kilitlenme_503_degil_500(uygulama, istemci):
    # N-11: işlem kilitlenmeyle geri alındığında veritabanı ulaşılamaz değildir; 503 yerine 500 dönmeli.
    from psycopg.errors import DeadlockDetected
    from sqlalchemy.exc import OperationalError

    @uygulama.get("/api/_test/kilitlenme")
    def kilitlenme() -> dict:
        raise OperationalError("UPDATE projects SET ...", {}, DeadlockDetected("deadlock detected"))

    yanit = istemci.get("/api/_test/kilitlenme")
    assert yanit.status_code == 500
    govde = yanit.json()
    assert standart_govde_mi(govde)
    assert govde["error_code"] == "INTERNAL_ERROR"
    assert "UPDATE" not in yanit.text and "deadlock" not in yanit.text

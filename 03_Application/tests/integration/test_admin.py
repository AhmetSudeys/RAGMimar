"""Yönetici girişi, kilitleme, parola değiştirme ve create-admin komutu (FR-01, FR-02, FR-03, BR-09, BR-11)."""
import logging

import jwt
import pytest
from sqlalchemy import select, text

from app.models import Admin, Base
from tests.integration.conftest import YONETICI_EPOSTA, YONETICI_PAROLA

pytestmark = pytest.mark.integration


def _giris(api, parola, email=YONETICI_EPOSTA):
    return api.post("/api/admin/login", json={"email": email, "password": parola})


@pytest.mark.tc("TC-IT-21")
def test_giris(api, db, yonetici, caplog):
    with caplog.at_level(logging.DEBUG):
        dogru = _giris(api, YONETICI_PAROLA)
        yanlis_parola = _giris(api, "Yanlis1234")
        bilinmeyen = _giris(api, YONETICI_PAROLA, email="yok@ragmimar.test")

    assert dogru.status_code == 200
    belirtec = dogru.json()["access_token"]
    assert jwt.get_unverified_header(belirtec)["alg"] == "HS256"
    yuk = jwt.decode(belirtec, options={"verify_signature": False})
    assert yuk["exp"] - yuk["iat"] == 3600
    for yanit in (yanlis_parola, bilinmeyen):
        assert (yanit.status_code, yanit.json()["error_code"]) == (401, "UNAUTHORIZED")
    assert yanlis_parola.json()["message"] == bilinmeyen.json()["message"]

    # NFR-06: düz parola ne veritabanında ne de loglarda.
    assert db.scalar(select(Admin.password_hash)).startswith("$2b$12$")
    for tablo in Base.metadata.sorted_tables:
        satirlar = [str(tuple(s)) for s in db.execute(select(tablo))]
        assert not any(YONETICI_PAROLA in s for s in satirlar), tablo.name
    assert YONETICI_PAROLA not in caplog.text and "Yanlis1234" not in caplog.text


@pytest.mark.tc("TC-IT-22")
def test_kilitleme(api, db, yonetici, saat):
    for _ in range(4):
        assert _giris(api, "Yanlis1234").status_code == 401
    besinci = _giris(api, "Yanlis1234")
    assert (besinci.status_code, besinci.json()["error_code"]) == (423, "ACCOUNT_LOCKED")
    assert besinci.json()["details"][0]["remaining_minutes"] == 15

    saat.ilerlet(minutes=14, seconds=59)
    kilitli = _giris(api, YONETICI_PAROLA)
    assert (kilitli.status_code, kilitli.json()["details"][0]["remaining_minutes"]) == (423, 1)
    saat.ilerlet(seconds=1)
    assert _giris(api, YONETICI_PAROLA).status_code == 200

    # Başarılı giriş sayacı sıfırlar: 3 hata, başarı, 4 hata kilitlemez.
    for _ in range(3):
        _giris(api, "Yanlis1234")
    assert _giris(api, YONETICI_PAROLA).status_code == 200
    assert [_giris(api, "Yanlis1234").status_code for _ in range(4)] == [401] * 4


@pytest.mark.tc("TC-IT-23")
def test_parola_degistirme(api, yetki):
    zayif = api.put("/api/admin/password", headers=yetki,
                    json={"current_password": YONETICI_PAROLA, "new_password": "admin123"})
    assert zayif.status_code == 422
    assert "buyuk_harf" in [d.get("code") for d in zayif.json()["details"]]
    yanlis = api.put("/api/admin/password", headers=yetki,
                     json={"current_password": "Yanlis1234", "new_password": "YeniParola99"})
    assert yanlis.status_code == 422
    assert _giris(api, YONETICI_PAROLA).status_code == 200

    tamam = api.put("/api/admin/password", headers=yetki,
                    json={"current_password": YONETICI_PAROLA, "new_password": "YeniParola99"})
    assert tamam.status_code == 200
    assert _giris(api, YONETICI_PAROLA).status_code == 401
    assert _giris(api, "YeniParola99").status_code == 200
    assert api.put("/api/admin/password", json={"current_password": "x", "new_password": "y"}).status_code == 401


def test_create_admin_komutu(db, monkeypatch, capsys):
    from app.cli import main

    parolalar = iter(["Kurulum123", "Kurulum123"])
    monkeypatch.setattr("getpass.getpass", lambda _istem="": next(parolalar))
    assert main(["create-admin", "--email", "Kurulum@RAGMimar.test"]) == 0
    assert "Kurulum123" not in capsys.readouterr().out
    admin = db.scalar(select(Admin).where(Admin.email == "kurulum@ragmimar.test"))
    assert admin.password_hash.startswith("$2b$12$")

    monkeypatch.setattr("getpass.getpass", lambda _istem="": "zayif")
    assert main(["create-admin", "--email", "baska@ragmimar.test"]) == 2
    assert db.execute(text("SELECT count(*) FROM admins")).scalar() == 1

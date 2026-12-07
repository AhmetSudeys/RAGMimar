"""Belirteç ve parola gizliliği: veritabanı ve loglarda açık değer yok (NFR-06, NFR-12)."""
import logging
import re

import pytest

from app.services.tokens import generate_token, hash_token
from tests.integration.conftest import YONETICI_EPOSTA, YONETICI_PAROLA
from tests.security.conftest import veritabani_dokumu

pytestmark = pytest.mark.security


def _proje_uc_noktalari(api, belirtec: str, govde: dict) -> None:
    p = f"/api/p/{belirtec}"
    for yanit in (api.get(p), api.put(f"{p}/schema", json=govde), api.get(f"{p}/schema"), api.get(f"{p}/findings"),
                  api.get(f"{p}/nodes/N3/alternatives"), api.get(f"{p}/schema/versions"),
                  api.get(f"{p}/schema/versions/1"), api.post(f"{p}/schema/versions/1/restore"),
                  api.post(f"{p}/presets/1/apply"), api.put(f"{p}/schema", json=govde), api.get(f"{p}/export"),
                  api.post(f"{p}/generate"), api.get(f"{p}/files"), api.get(f"{p}/files/README.md"),
                  api.get(f"{p}/download")):
        assert yanit.status_code < 500, yanit.text


@pytest.mark.tc("TC-SEC-02")
def test_belirtec_db_ve_log(api, db, proje_olustur, sema_govdesi, caplog):
    caplog.set_level(logging.DEBUG)
    belirtecler = [proje_olustur(name=f"Gizlilik {i}") for i in range(5)]
    for b in belirtecler:
        _proje_uc_noktalari(api, b, sema_govdesi())
    # httpx test istemcisinin kendi logu tam URL'i yazar; o uygulamanın logu değildir.
    log = "\n".join(r.getMessage() for r in caplog.records if not r.name.startswith("httpx"))
    assert "ragmimar.access" in {r.name for r in caplog.records}  # erişim logu gerçekten yakalandı

    dokum = veritabani_dokumu(db)
    for b in belirtecler:
        assert b not in dokum
        assert hash_token(b) in dokum
        # Loglarda belirtecin ilk 6 karakterinden uzun hiçbir parçası yok.
        assert not [b[i:i + 7] for i in range(len(b) - 6) if b[i:i + 7] in log], b[:6]


@pytest.mark.tc("TC-SEC-02")
def test_10000_belirtecte_cakisma_yok():
    belirtecler = [generate_token() for _ in range(10_000)]
    assert len(set(belirtecler)) == 10_000
    assert all(re.fullmatch(r"[A-Za-z0-9_-]{43}", b) for b in belirtecler)


@pytest.mark.tc("TC-SEC-03")
def test_parola_duz_metin_yok(api, db, yonetici, caplog):
    caplog.set_level(logging.DEBUG)
    yeni = "YeniGuvenli42"
    assert api.post("/api/admin/login", json={"email": YONETICI_EPOSTA, "password": "Yanlis1234"}).status_code == 401
    jeton = api.post("/api/admin/login", json={"email": YONETICI_EPOSTA, "password": YONETICI_PAROLA}).json()
    yanit = api.put("/api/admin/password", headers={"Authorization": f"Bearer {jeton['access_token']}"},
                    json={"current_password": YONETICI_PAROLA, "new_password": yeni})
    assert yanit.status_code == 200

    dokum = veritabani_dokumu(db)
    log = "\n".join(r.getMessage() for r in caplog.records)
    for parola in (YONETICI_PAROLA, yeni, "Yanlis1234"):
        assert parola not in dokum
        assert parola not in log
    db.refresh(yonetici)
    surum, maliyet = re.match(r"^\$(2[aby])\$(\d{2})\$", yonetici.password_hash).groups()
    assert surum == "2b" and int(maliyet) >= 12

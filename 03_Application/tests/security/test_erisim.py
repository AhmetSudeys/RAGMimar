"""Erişim güvenliği: belirteç tahmini, kaba kuvvet kilidi ve sahte JWT (FR-04, NFR-12, BR-09)."""
import base64
import json
import secrets
from datetime import timedelta

import jwt
import pytest
from sqlalchemy import func, select, update

from app.models import CatalogItem, Project
from tests.integration.conftest import YONETICI_EPOSTA, YONETICI_PAROLA
from tests.integration.test_catalog import YENI_N3, jwt_yanlis_anahtarla

pytestmark = pytest.mark.security


def _giris(api, parola: str):
    return api.post("/api/admin/login", json={"email": YONETICI_EPOSTA, "password": parola})


@pytest.mark.tc("TC-SEC-01")
def test_belirtec_tahmini(api, db, saat, proje_olustur):
    aktif = proje_olustur()
    silinen = proje_olustur()
    assert api.delete(f"/api/p/{silinen}").status_code == 204
    suresi_dolan = proje_olustur()
    db.execute(update(Project).where(Project.id == db.scalar(select(func.max(Project.id))))
               .values(last_modified_at=saat() - timedelta(days=31)))
    db.commit()

    adaylar = [secrets.token_urlsafe(32) for _ in range(100)]
    adaylar += [aktif.swapcase(), aktif[:-1], aktif + "A", silinen, suresi_dolan]
    yanitlar = {(y.status_code, y.content) for b in adaylar
                for y in (api.get(f"/api/p/{b}"), api.get(f"/api/p/{b}/schema"))}
    assert len(yanitlar) == 1, yanitlar  # varlığı ayırt ettiren hiçbir fark yok
    assert next(iter(yanitlar))[0] == 404
    assert api.get(f"/api/p/{aktif}").status_code == 200
    assert api.get("/api/projects").status_code == 405  # projeleri listeleyen uç nokta yok


@pytest.mark.tc("TC-SEC-07")
def test_kaba_kuvvet_kilidi(api, yonetici, saat):
    sozluk = ["123456", "password", "admin", "qwerty", "Parola123", "letmein", "Admin2026", "yonetici",
              "111111", "Deneme123"]
    yanlislar = [_giris(api, p) for p in sozluk]
    assert [y.status_code for y in yanlislar] == [401] * 4 + [423] * 6
    dogru = _giris(api, YONETICI_PAROLA)
    assert dogru.status_code == 423
    assert all("access_token" not in y.text for y in [*yanlislar, dogru])


def _payload_degistir(belirtec: str) -> str:
    bas, govde, imza = belirtec.split(".")
    veri = json.loads(base64.urlsafe_b64decode(govde + "=" * (-len(govde) % 4)))
    veri["sub"] = str(int(veri["sub"]) + 1)
    yeni = base64.urlsafe_b64encode(json.dumps(veri).encode()).rstrip(b"=").decode()
    return f"{bas}.{yeni}.{imza}"


@pytest.mark.tc("TC-SEC-08")
def test_sahte_jwt(api, db, yonetici, saat):
    gecerli = _giris(api, YONETICI_PAROLA).json()["access_token"]
    imzasiz = jwt.encode({"sub": str(yonetici.id), "exp": 9_999_999_999}, None, algorithm="none")
    basliklar = {
        "alg none": {"Authorization": f"Bearer {imzasiz}"},
        "payload değişmiş": {"Authorization": f"Bearer {_payload_degistir(gecerli)}"},
        "başka anahtar": {"Authorization": f"Bearer {jwt_yanlis_anahtarla()}"},
        "Bearer öneki yok": {"Authorization": gecerli},
    }
    sayi = db.scalar(select(func.count()).select_from(CatalogItem))
    parola = {"current_password": YONETICI_PAROLA, "new_password": "SaldirganParola9"}

    def dene():
        for ad, baslik in basliklar.items():
            for yanit in (api.post("/api/catalog", json=YENI_N3, headers=baslik),
                          api.put("/api/admin/password", json=parola, headers=baslik)):
                assert (yanit.status_code, yanit.json()["error_code"]) == (401, "UNAUTHORIZED"), ad

    dene()
    saat.ilerlet(minutes=61)
    basliklar = {"süresi dolmuş": {"Authorization": f"Bearer {gecerli}"}}
    dene()
    assert db.scalar(select(func.count()).select_from(CatalogItem)) == sayi
    assert _giris(api, YONETICI_PAROLA).status_code == 200  # parola değişmedi

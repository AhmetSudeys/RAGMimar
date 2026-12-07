"""Girdi güvenliği: 11 SQL injection ve 9 XSS yükü künye, katalog ve JSON içe aktarmada (NFR-07).

Arayüzde betik çalışmadığı TC-SEC-05'te Playwright ile ayrıca gösterilir: tests/system/ui/test_ui.py::test_xss_calismaz.
"""
import json
from pathlib import Path

import pytest
from sqlalchemy import func, select

from app.models import Admin, Base
from tests.integration.conftest import HUKUK
from tests.integration.test_catalog import YENI_N3

pytestmark = pytest.mark.security

TEST_VERISI = Path(__file__).resolve().parents[3] / "02_Test_Planning" / "Test_Data"
YUKLER = [y["yuk"] for y in json.loads((TEST_VERISI / "guvenlik_yukleri.json").read_text("utf-8"))["yukler"]]
DOLGU = " açıklamanın kalanı, künye kuralındaki en az uzunluğu sağlamak için eklenen düz metin."
B_ISARETI = "B-PROJESI-GIZLI-ISARET"


def _sayilar(db) -> dict[str, int]:
    db.commit()
    return {t.name: db.scalar(select(func.count()).select_from(t)) for t in Base.metadata.sorted_tables}


@pytest.mark.tc("TC-SEC-04")
def test_sql_injection_ve_xss_yukleri(api, db, yetki, proje_olustur):
    assert len(YUKLER) == 20
    a = proje_olustur()
    b = proje_olustur(name="B projesi", description=f"{B_ISARETI}{DOLGU}")
    gecerli = json.loads((TEST_VERISI / "json_ice_aktarma" / "gecerli.json").read_text("utf-8"))
    once = _sayilar(db)
    yanitlar = []

    for i, yuk in enumerate(YUKLER):
        kunye = {**HUKUK, "name": yuk[:100], "description": f"{yuk}{DOLGU}"}
        y = api.put(f"/api/p/{a}", json=kunye)
        yanitlar.append(y)
        if y.status_code == 200:  # kabul edilen değer gönderildiği gibi metin olarak saklanır
            assert api.get(f"/api/p/{a}").json()["description"] == kunye["description"]
        yanitlar.append(api.post("/api/projects", json=kunye))

        bilesen = {**YENI_N3, "name": f"{yuk} {i}", "env_vars": [yuk],
                   "attributes": {**YENI_N3["attributes"], "model": yuk}}
        y = api.post("/api/catalog", json=bilesen, headers=yetki)
        yanitlar.append(y)
        if y.status_code == 201:
            assert bilesen["name"] in [k["name"] for k in api.get("/api/catalog", params={"node": "N3"}).json()]
        yanitlar.append(api.post("/api/catalog", json={**YENI_N3, "name": f"{yuk} sade {i}"}, headers=yetki))

        belge = {**gecerli, "project": {**gecerli["project"], "name": yuk[:100], "description": f"{yuk}{DOLGU}"}}
        y = api.post("/api/projects/import",
                     files={"file": ("sema.json", json.dumps(belge).encode(), "application/json")})
        yanitlar.append(y)
        if y.status_code == 201:
            assert api.get(f"/api/p/{y.json()['token']}").json()["name"] == yuk[:100]

    assert [y.status_code for y in yanitlar if y.status_code >= 500] == []
    assert [y.text for y in yanitlar if B_ISARETI in y.text] == []
    sonra = _sayilar(db)
    assert all(sonra[t] >= once[t] for t in once), (once, sonra)  # hiçbir tablo silinmedi veya boşalmadı
    assert sonra[Admin.__tablename__] == once[Admin.__tablename__]
    assert api.get(f"/api/p/{b}").json()["description"].startswith(B_ISARETI)

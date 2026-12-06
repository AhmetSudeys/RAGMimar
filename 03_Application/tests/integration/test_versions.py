"""Şema sürüm geçmişi ve geri yükleme (FR-13, UC-05, SRS 3.4 T9)."""
import pytest
from sqlalchemy import func, select

from app.models import CatalogItem, SchemaVersion
from tests.integration.conftest import kurallar

pytestmark = pytest.mark.integration


@pytest.mark.tc("TC-IT-09")
def test_geri_yukleme(api, db, proje_olustur, sema_kaydet):
    belirtec = proje_olustur()
    sema_kaydet(belirtec)  # sürüm 2: bütün düğümler dolu
    for top_k in (6, 7, 8):  # sürüm 3, 4, 5
        sema_kaydet(belirtec, {"top_k": top_k})

    liste = api.get(f"/api/p/{belirtec}/schema/versions").json()
    assert liste["current"] == 5
    assert [s["version"] for s in liste["versions"]] == [1, 2, 3, 4, 5]
    assert all(s["source"] == "manuel" and s["created_at"] for s in liste["versions"])

    # UC-05 adım 2: seçilen sürümün düğüm seçimleri görüntülenir.
    surum3_icerik = api.get(f"/api/p/{belirtec}/schema/versions/3").json()
    assert (surum3_icerik["version"], surum3_icerik["params"]["top_k"]) == (3, 6)
    assert surum3_icerik["nodes"]["N4"]["name"] == "Chroma"
    assert api.get(f"/api/p/{belirtec}/schema/versions/99").status_code == 404

    # AC-09.1: sürüm 3 geri yüklenince sürüm 3'ün içeriğiyle sürüm 6 oluşur, 1-5 geçmişte kalır.
    alti = api.post(f"/api/p/{belirtec}/schema/versions/3/restore")
    assert alti.status_code == 200
    surum3 = db.scalar(select(SchemaVersion).where(SchemaVersion.version_no == 3))
    surum6 = db.scalar(select(SchemaVersion).where(SchemaVersion.version_no == 6))
    assert (surum6.nodes, surum6.params, surum6.source) == (surum3.nodes, surum3.params, "geri yükleme")
    assert (alti.json()["version"], alti.json()["params"]["top_k"], alti.json()["status"]) == (6, 6, "GEÇERLİ")
    assert db.scalar(select(func.count()).select_from(SchemaVersion)) == 6

    # T9: eksik düğümlü sürüm 1'in geri yüklenmesi TASLAK yapar.
    yedi = api.post(f"/api/p/{belirtec}/schema/versions/1/restore").json()
    assert (yedi["version"], yedi["status"]) == (7, "TASLAK")
    assert yedi["missing"] == ["N1", "N2", "N3", "N4", "N5", "N7"]
    liste = api.get(f"/api/p/{belirtec}/schema/versions").json()
    assert [s["version"] for s in liste["versions"]] == [1, 2, 3, 4, 5, 6, 7]
    assert [s["source"] for s in liste["versions"]][-2:] == ["geri yükleme", "geri yükleme"]


def test_pasif_bilesenli_surum_geri_yuklenir_ve_bilgi_bulgusu_gorunur(api, db, proje_olustur, sema_kaydet, kimlik):
    # UC-05 4a.
    belirtec = proje_olustur()
    sema_kaydet(belirtec)
    sema_kaydet(belirtec, N5="Benzerlik araması")
    db.get(CatalogItem, kimlik("Hibrit, BM25 ve benzerlik")).status = "pasif"
    db.commit()

    yanit = api.post(f"/api/p/{belirtec}/schema/versions/2/restore")
    assert yanit.status_code == 200
    assert yanit.json()["version"] == 4
    assert ("FR-18", "N5") in kurallar(yanit.json(), "Bilgi")
    assert yanit.json()["status"] == "GEÇERLİ"


def test_olmayan_surum_404(api, proje_olustur):
    belirtec = proje_olustur()
    yanit = api.post(f"/api/p/{belirtec}/schema/versions/9/restore")
    assert yanit.status_code == 404
    assert yanit.json()["error_code"] == "NOT_FOUND"
    assert api.post(f"/api/p/{belirtec}/schema/versions/abc/restore").status_code == 422


def test_kod_uretildi_sonrasi_t7_ve_geri_yukleme_t9(api, db, proje_olustur, sema_kaydet):
    from app.models import Project

    belirtec = proje_olustur()
    sema_kaydet(belirtec)
    db.execute(Project.__table__.update().values(status="KOD_ÜRETİLDİ"))
    db.commit()
    assert sema_kaydet(belirtec, {"top_k": 6}).json()["status"] == "GEÇERLİ"  # T7

    db.execute(Project.__table__.update().values(status="KOD_ÜRETİLDİ"))
    db.commit()
    assert api.post(f"/api/p/{belirtec}/schema/versions/1/restore").json()["status"] == "TASLAK"  # T9

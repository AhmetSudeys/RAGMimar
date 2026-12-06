"""Kod üretim, önizleme ve ZIP uç noktaları (FR-14, FR-15, FR-16, BR-07, Y-15, Y-27)."""
import io
import zipfile

import pytest
from sqlalchemy import func, select

from app.codegen.generator import DOSYALAR
from app.models import CatalogItem, GeneratedArtifact, Project

pytestmark = pytest.mark.integration


def _son_degisiklik(db):
    db.expire_all()
    return db.scalar(select(Project.last_modified_at))


@pytest.mark.tc("TC-IT-17")
def test_uretim_409_ve_basari(api, db, proje_olustur, sema_kaydet, saat):
    taslak = proje_olustur()
    yanit = api.post(f"/api/p/{taslak}/generate")
    assert (yanit.status_code, yanit.json()["error_code"]) == (409, "GENERATION_BLOCKED")
    assert {d["node"] for d in yanit.json()["details"]} == {"N1", "N2", "N3", "N4", "N5", "N7"}
    assert api.get(f"/api/p/{taslak}").json()["status"] == "TASLAK"
    # Kodu üretilmemiş projede indirme 409, dosya listesi boş (Y-27).
    assert api.get(f"/api/p/{taslak}/download").status_code == 409
    assert api.get(f"/api/p/{taslak}/files").json()["generated"] is False

    gecersiz = proje_olustur()
    sema_kaydet(gecersiz, N3="Cohere embed-english-v3.0")
    yanit = api.post(f"/api/p/{gecersiz}/generate")
    assert yanit.status_code == 409
    assert ("BR-01", "N3") in {(d["rule"], d["node"]) for d in yanit.json()["details"]}
    assert api.get(f"/api/p/{gecersiz}").json()["status"] == "GEÇERSİZ"
    assert db.scalar(select(func.count()).select_from(GeneratedArtifact)) == 0

    gecerli = proje_olustur()
    sema_kaydet(gecerli)
    saat.ilerlet(minutes=5)
    ilk = api.post(f"/api/p/{gecerli}/generate")
    assert ilk.status_code == 200, ilk.text
    assert (ilk.json()["status"], ilk.json()["current"], ilk.json()["files"]) == ("KOD_ÜRETİLDİ", True, list(DOSYALAR))
    db.expire_all()
    proje = db.scalar(select(Project).where(Project.status == "KOD_ÜRETİLDİ"))
    assert proje.last_modified_at == saat.simdi

    # T6: ikinci üretim de başarılı, sürüm başına tek satır.
    assert api.post(f"/api/p/{gecerli}/generate").status_code == 200
    assert db.scalar(select(func.count()).select_from(GeneratedArtifact)) == 1


@pytest.mark.tc("TC-IT-18")
def test_dosyalar_ve_guncel_degil(api, proje_olustur, sema_kaydet):
    belirtec = proje_olustur()
    sema_kaydet(belirtec)
    api.post(f"/api/p/{belirtec}/generate")

    agac = api.get(f"/api/p/{belirtec}/files").json()
    assert (agac["generated"], agac["current"], agac["files"]) == (True, True, list(DOSYALAR))
    dosya = api.get(f"/api/p/{belirtec}/files/rag/query.py")
    assert dosya.status_code == 200 and dosya.json()["content"]
    assert api.get(f"/api/p/{belirtec}/files/yok.py").status_code == 404

    sema_kaydet(belirtec, {"top_k": 6})
    assert api.get(f"/api/p/{belirtec}/files").json()["current"] is False
    assert api.get(f"/api/p/{belirtec}").json()["status"] == "GEÇERLİ"


@pytest.mark.tc("TC-IT-19")
def test_zip_adi_ve_icerigi(api, db, proje_olustur, sema_kaydet, saat):
    belirtec = proje_olustur()  # sürüm 1
    sema_kaydet(belirtec)  # sürüm 2
    sema_kaydet(belirtec, {"top_k": 6})  # sürüm 3
    sema_kaydet(belirtec, {"top_k": 7})  # sürüm 4
    api.post(f"/api/p/{belirtec}/generate")
    once = _son_degisiklik(db)
    saat.ilerlet(minutes=5)

    yanit = api.get(f"/api/p/{belirtec}/download")
    assert yanit.status_code == 200
    assert 'filename="hukuk-asistani_v4.zip"' in yanit.headers["content-disposition"]
    with zipfile.ZipFile(io.BytesIO(yanit.content)) as zf:
        assert sorted(zf.namelist()) == sorted(DOSYALAR)
        for yol in DOSYALAR:
            assert zf.read(yol).decode("utf-8") == api.get(f"/api/p/{belirtec}/files/{yol}").json()["content"]
    assert _son_degisiklik(db) == once


@pytest.mark.tc("TC-IT-20")
def test_pasif_bilesenle_uretim(api, db, proje_olustur, sema_kaydet, kimlik):
    belirtec = proje_olustur()
    sema_kaydet(belirtec)
    db.get(CatalogItem, kimlik("Hibrit, BM25 ve benzerlik")).status = "pasif"
    db.commit()

    bulgular = api.get(f"/api/p/{belirtec}/findings").json()["findings"]
    assert {"rule_id": "FR-18", "severity": "Bilgi", "node": "N5"}.items() <= next(
        b for b in bulgular if b["rule_id"] == "FR-18").items()
    yanit = api.post(f"/api/p/{belirtec}/generate")
    assert (yanit.status_code, yanit.json()["status"]) == (200, "KOD_ÜRETİLDİ")

"""Proje oluşturma, erişim, künye güncelleme ve silme (FR-04, FR-05, FR-06, NFR-12)."""
import hashlib
import secrets

import pytest
from sqlalchemy import func, select

from app.models import Base, Finding, GeneratedArtifact, Project, SchemaVersion
from tests.integration.conftest import HUKUK, kurallar

pytestmark = pytest.mark.integration


def _satir_sayisi(db, model) -> int:
    return db.scalar(select(func.count()).select_from(model))


@pytest.mark.tc("TC-IT-01")
def test_proje_olusturma(api, db):
    yanit = api.post("/api/projects", json=HUKUK)

    assert yanit.status_code == 201
    govde = yanit.json()
    belirtec = govde["token"]
    assert len(belirtec) == 43
    assert govde["path"] == f"/p/{belirtec}"
    proje = govde["project"]
    assert (proje["status"], proje["remaining_days"]) == ("TASLAK", 30)
    assert proje["retention_info"] == "Son değişiklikten 30 gün sonra silinir"
    assert "token" not in proje

    sema = api.get(f"/api/p/{belirtec}/schema").json()
    assert sema["version"] == 1
    assert sema["nodes"] == dict.fromkeys(("N1", "N2", "N3", "N4", "N5", "N6", "N7"))
    assert sema["params"] == {"chunk_size": 512, "chunk_overlap": 50, "top_k": 5}
    assert sema["status"] == "TASLAK"

    # Veritabanında yalnızca SHA-256 özeti var; belirtecin kendisi hiçbir tabloda geçmiyor (NFR-12).
    kayit = db.scalar(select(Project))
    assert kayit.token_hash == hashlib.sha256(belirtec.encode()).hexdigest()
    for tablo in Base.metadata.sorted_tables:
        satirlar = [str(tuple(satir)) for satir in db.execute(select(tablo))]
        assert not any(belirtec in satir for satir in satirlar), tablo.name


@pytest.mark.tc("TC-IT-02")
def test_gecersiz_kunye_422(api, db):
    kisa = api.post("/api/projects", json={**HUKUK, "description": "a" * 49})
    assert kisa.status_code == 422
    assert kisa.json()["error_code"] == "VALIDATION_ERROR"
    [detay] = kisa.json()["details"]
    assert detay["field"] == "description" and "en az 50 karakter" in detay["message"]

    sifir = api.post("/api/projects", json={**HUKUK, "doc_count": 0})
    [detay] = sifir.json()["details"]
    assert (sifir.status_code, detay["field"], detay["allowed"]) == (422, "doc_count", "1-1.000.000")
    assert "1.000.000" in detay["message"]

    ikisi = api.post("/api/projects", json={**HUKUK, "description": "a" * 49, "doc_count": 0})
    assert [d["field"] for d in ikisi.json()["details"]] == ["description", "doc_count"]
    assert _satir_sayisi(db, Project) == 0


@pytest.mark.tc("TC-IT-03")
def test_belirtec_dogrulama(api, proje_olustur):
    belirtec = proje_olustur()
    assert api.get(f"/api/p/{belirtec}").status_code == 200

    son_karakter = "A" if belirtec[-1] != "A" else "B"
    bozuklar = [belirtec[:-1] + son_karakter, belirtec + " ", belirtec.upper(), secrets.token_urlsafe(32), "abc"]
    for bozuk in bozuklar:
        yanit = api.get(f"/api/p/{bozuk}")
        assert yanit.status_code == 404, bozuk
        assert yanit.json() == {"error_code": "NOT_FOUND", "message": "Proje bulunamadı", "details": []}
        assert HUKUK["name"] not in yanit.text

    # FR-04: bütün proje uç noktaları, okuma ve yazma, bozuk belirteçte aynı 404'ü döndürür.
    bozuk = belirtec[:-1] + son_karakter
    istekler = [
        ("PUT", "", HUKUK), ("DELETE", "", None), ("GET", "/schema", None), ("PUT", "/schema", {}),
        ("GET", "/findings", None), ("GET", "/nodes/N3/alternatives", None), ("GET", "/schema/versions", None),
        ("GET", "/schema/versions/1", None), ("POST", "/schema/versions/1/restore", None),
        ("POST", "/presets/1/apply", None), ("GET", "/export", None), ("POST", "/generate", None),
        ("GET", "/files", None), ("GET", "/files/README.md", None), ("GET", "/download", None),
    ]
    for metot, yol, govde in istekler:
        yanit = api.request(metot, f"/api/p/{bozuk}{yol}", json=govde)
        assert (yanit.status_code, yanit.json()["message"]) == (404, "Proje bulunamadı"), (metot, yol)
    assert api.get(f"/api/p/{belirtec}").status_code == 200  # gerçek proje silinmedi, değişmedi

    # Projeleri listeleyen herkese açık uç nokta yok (FR-04, Y-23).
    liste = api.get("/api/projects")
    assert liste.status_code == 405
    assert HUKUK["name"] not in liste.text


@pytest.mark.tc("TC-IT-04")
def test_kunye_guncelleme_ve_silme(api, db, proje_olustur, sema_kaydet):
    belirtec = proje_olustur()
    assert sema_kaydet(belirtec).json()["status"] == "GEÇERLİ"
    proje = db.scalar(select(Project))
    surum = db.scalar(select(SchemaVersion).order_by(SchemaVersion.version_no.desc()))
    proje.status = "KOD_ÜRETİLDİ"  # Kod üretimi P08/P12'de; durum doğrudan ayarlanır.
    db.add(GeneratedArtifact(schema_version_id=surum.id, files={"README.md": "# deneme"}))
    db.commit()

    # V = 60.000 x ceil(20 x 500 / 512) = 60.000 x 20 = 1.200.000 > Chroma 1.000.000
    yanit = api.put(f"/api/p/{belirtec}", json={**HUKUK, "doc_count": 60_000})
    assert yanit.status_code == 200
    assert (yanit.json()["status"], yanit.json()["doc_count"]) == ("GEÇERSİZ", 60_000)
    bulgular = api.get(f"/api/p/{belirtec}/findings").json()
    assert ("BR-02", "N4") in kurallar(bulgular, "Kritik")

    assert api.delete(f"/api/p/{belirtec}").status_code == 204
    assert api.get(f"/api/p/{belirtec}").status_code == 404
    assert api.delete(f"/api/p/{belirtec}").status_code == 404
    db.expire_all()
    for model in (Project, SchemaVersion, Finding, GeneratedArtifact):
        assert _satir_sayisi(db, model) == 0, model.__name__


def test_gecersiz_kunyeyle_guncelleme_degisiklik_yapmaz(api, proje_olustur):
    belirtec = proje_olustur()
    yanit = api.put(f"/api/p/{belirtec}", json={**HUKUK, "privacy": "kritik", "avg_pages": 501})
    assert yanit.status_code == 422
    assert [d["field"] for d in yanit.json()["details"]] == ["avg_pages", "privacy"]
    assert api.get(f"/api/p/{belirtec}").json()["privacy"] == "yüksek"


def test_kunye_govdesi_nesne_degilse_422(api):
    yanit = api.post("/api/projects", json=["liste"])
    assert yanit.status_code == 422
    assert yanit.json()["error_code"] == "VALIDATION_ERROR"

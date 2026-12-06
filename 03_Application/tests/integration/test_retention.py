"""Saklama süresi, son değişiklik zamanı ve temizlik (BR-10, FR-23, Y-07, Y-08, Y-20)."""
import pytest
from sqlalchemy import func, select

from app.models import Finding, GeneratedArtifact, Project, SchemaVersion
from tests.integration.conftest import HUKUK

pytestmark = pytest.mark.integration


def _kalan_gun(api, belirtec) -> int:
    return api.get(f"/api/p/{belirtec}").json()["remaining_days"]


def _son_degisiklik(db) -> object:
    db.expire_all()
    return db.scalar(select(Project.last_modified_at))


@pytest.mark.tc("TC-IT-27")
def test_saklama_suresi_ve_temizlik(api, db, saat, proje_olustur, sema_kaydet):
    belirtec = proje_olustur()
    sema_kaydet(belirtec)
    assert api.post(f"/api/p/{belirtec}/generate").status_code == 200

    # AC-02.1: 10 gün sonra kalan 20 gün; görüntüleme süreyi uzatmaz.
    saat.ilerlet(days=10)
    once = _son_degisiklik(db)
    assert _kalan_gun(api, belirtec) == 20
    # Görüntüleme, dışa aktarma, önizleme ve ZIP indirme süreyi uzatmaz (Y-08).
    for yol in ("", "/schema", "/findings", "/schema/versions", "/nodes/N3/alternatives", "/export", "/files",
                "/files/README.md", "/download"):
        assert api.get(f"/api/p/{belirtec}{yol}").status_code == 200, yol
    assert _son_degisiklik(db) == once
    assert _kalan_gun(api, belirtec) == 20

    # 29 g 23 sa 59 dk erişilebilir; 30 g 00 sa 00 dk 404 (AC-02.3), temizlikten önce de.
    saat.ilerlet(days=19, hours=23, minutes=59)
    assert api.get(f"/api/p/{belirtec}").status_code == 200
    saat.ilerlet(minutes=1)
    yanit = api.get(f"/api/p/{belirtec}")
    assert (yanit.status_code, yanit.json()["error_code"]) == (404, "NOT_FOUND")
    assert api.put(f"/api/p/{belirtec}", json=HUKUK).status_code == 404

    # Süresi dolmamış başka bir proje temizlikten etkilenmez.
    taze = proje_olustur(name="Taze Proje")
    eski_surum_id = db.scalar(select(SchemaVersion.id).order_by(SchemaVersion.id))
    db.add(GeneratedArtifact(schema_version_id=eski_surum_id, files={"README.md": "# eski"}))
    db.commit()

    from app.services.retention import cleanup

    assert cleanup(db) == 1
    db.expire_all()
    assert db.scalar(select(func.count()).select_from(Project)) == 1
    assert db.scalar(select(Project.name)) == "Taze Proje"
    assert db.scalar(select(func.count()).select_from(SchemaVersion)) == 1
    assert db.scalar(select(func.count()).select_from(GeneratedArtifact)) == 0
    eski_bulgu = select(func.count()).select_from(Finding).where(Finding.schema_version_id == eski_surum_id)
    assert db.scalar(eski_bulgu) == 0
    assert api.get(f"/api/p/{taze}").status_code == 200


@pytest.mark.tc("TC-IT-28")
def test_sureyi_yenileyen_islemler(api, db, saat, proje_olustur, sema_kaydet):
    belirtec = proje_olustur()
    sablon = next(s["id"] for s in api.get("/api/presets").json() if s["name"] == "Türkçe – Tamamen Yerel")
    islemler = [
        ("künye güncelleme", lambda: api.put(f"/api/p/{belirtec}", json={**HUKUK, "doc_count": 4000})),
        ("şema kaydı", lambda: sema_kaydet(belirtec)),
        ("sürüm geri yükleme", lambda: api.post(f"/api/p/{belirtec}/schema/versions/1/restore")),
        ("şablon uygulama", lambda: api.post(f"/api/p/{belirtec}/presets/{sablon}/apply")),
        ("kod üretimi", lambda: api.post(f"/api/p/{belirtec}/generate")),
    ]
    for ad, islem in islemler:
        saat.ilerlet(days=10)
        assert _kalan_gun(api, belirtec) == 20, ad
        assert islem().status_code == 200, ad
        assert _kalan_gun(api, belirtec) == 30, ad


def test_cleanup_komutu(db, saat, capsys):
    from app import clock
    from app.cli import main

    proje = Project(token_hash="a" * 64, name="Eski", description="x" * 50, language="tr", formats=["pdf"],
                    doc_count=1, avg_pages=1, privacy="düşük", status="TASLAK",
                    created_at=clock.now(), last_modified_at=clock.now())
    db.add(proje)
    db.commit()
    saat.ilerlet(days=30)

    assert main(["cleanup"]) == 0
    assert "1 proje silindi" in capsys.readouterr().out
    db.expire_all()
    assert db.scalar(select(func.count()).select_from(Project)) == 0

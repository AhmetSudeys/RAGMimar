"""Veri modeli ve göç: SRS 3.5 tabloları, kısıtlar ve silme zinciri."""
import pytest
from sqlalchemy import func, inspect, select
from sqlalchemy.exc import IntegrityError

from app.models import Base, Finding, GeneratedArtifact, Project, SchemaVersion

pytestmark = pytest.mark.integration

BOS_DUGUMLER = {f"N{i}": None for i in range(1, 8)}
VARSAYILAN_PARAMETRELER = {"chunk_size": 512, "chunk_overlap": 50, "top_k": 5}


def ornek_proje(token_hash: str = "a" * 64) -> Project:
    return Project(token_hash=token_hash, name="Hukuk Asistanı", description="x" * 50, language="tr",
                   formats=["pdf", "docx"], doc_count=1000, avg_pages=20, privacy="yüksek")


def test_goc_srs_3_5_tablolarini_olusturur(db):
    tablolar = set(inspect(db.get_bind()).get_table_names())
    beklenen = {"admins", "projects", "schema_versions", "findings", "catalog_items", "presets",
                "generated_artifacts"}
    assert beklenen <= tablolar
    assert beklenen == set(Base.metadata.tables)


def test_yeni_proje_varsayilan_durumu_taslak(db):
    proje = ornek_proje()
    db.add(proje)
    db.commit()
    db.refresh(proje)
    assert proje.status == "TASLAK"
    assert proje.created_at is not None and proje.last_modified_at is not None


def test_proje_silinince_iliskili_kayitlar_silinir(db):
    proje = ornek_proje()
    surum = SchemaVersion(version_no=1, nodes=BOS_DUGUMLER, params=VARSAYILAN_PARAMETRELER, source="manuel")
    surum.findings.append(Finding(rule_id="BR-12", severity="Bilgi", node="N4", message="Tahmini indeks boyutu"))
    surum.artifact = GeneratedArtifact(files={"README.md": "# deneme\n"})
    proje.versions.append(surum)
    db.add(proje)
    db.commit()

    # Veritabanı düzeyindeki ON DELETE CASCADE denenir; ORM ilişkileri devre dışı.
    db.execute(Project.__table__.delete().where(Project.id == proje.id))
    db.commit()
    for model in (SchemaVersion, Finding, GeneratedArtifact):
        assert db.scalar(select(func.count()).select_from(model)) == 0


def test_ayni_projede_ayni_surum_numarasi_reddedilir(db):
    proje = ornek_proje()
    proje.versions.append(SchemaVersion(version_no=1, nodes=BOS_DUGUMLER, params=VARSAYILAN_PARAMETRELER,
                                        source="manuel"))
    db.add(proje)
    db.commit()
    db.add(SchemaVersion(project_id=proje.id, version_no=1, nodes=BOS_DUGUMLER,
                         params=VARSAYILAN_PARAMETRELER, source="manuel"))
    with pytest.raises(IntegrityError):
        db.commit()


def test_belirtec_ozeti_benzersiz(db):
    db.add(ornek_proje("b" * 64))
    db.commit()
    db.add(ornek_proje("b" * 64))
    with pytest.raises(IntegrityError):
        db.commit()


@pytest.mark.parametrize("alan,deger", [
    ("status", "BILINMEYEN"),
    ("language", "de"),
    ("privacy", "kritik"),
    ("doc_count", 0),
    ("avg_pages", 501),
    ("formats", []),
])
def test_proje_kisitlari_gecersiz_degeri_reddeder(db, alan, deger):
    proje = ornek_proje()
    setattr(proje, alan, deger)
    db.add(proje)
    with pytest.raises(IntegrityError):
        db.commit()

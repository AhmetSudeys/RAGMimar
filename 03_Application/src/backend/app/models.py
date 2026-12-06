"""Veritabanı tabloları. SRS 3.5'teki varlıklar ve alan adları birebir uygulanır.

Notlar (GELISTIRME.md bölüm 6.2):
- projects.token_hash belirtecin SHA-256 özetidir; belirtecin kendisi saklanmaz (NFR-12).
- schema_versions yalnızca ekleme yapılan bir tablodur; satırlar güncellenmez.
- Proje silinince şema sürümleri, bulgular ve üretilen dosyalar veritabanı düzeyinde de silinir.
"""
from datetime import datetime
from typing import Any

from sqlalchemy import (
    ARRAY,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

# Durum ve değer kümeleri. Metinler SRS'teki yazımla aynıdır.
PROJE_DURUMLARI = ("TASLAK", "GEÇERSİZ", "GEÇERLİ", "KOD_ÜRETİLDİ")
DILLER = ("tr", "en", "multi")  # Y-04: künyedeki "çok dilli" = multi
FORMATLAR = ("pdf", "txt", "md", "html", "docx")
GIZLILIK_SEVIYELERI = ("düşük", "orta", "yüksek")
SURUM_KAYNAKLARI = ("manuel", "şablon", "içe aktarma", "geri yükleme")
BULGU_SEVIYELERI = ("Kritik", "Uyarı", "Bilgi")
DUGUMLER = ("N1", "N2", "N3", "N4", "N5", "N6", "N7")
DAGITIM_TURLERI = ("api", "yerel")
BILESEN_DURUMLARI = ("aktif", "pasif")

# Kısıt adları her ortamda aynı çıksın diye adlandırma kuralı; Alembic göçleri bu adları kullanır.
ADLANDIRMA = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


def _icinde(sutun: str, degerler: tuple[str, ...]) -> str:
    """CHECK kısıtı için `sutun IN ('a', 'b')` ifadesi. Değerler bu modüldeki sabit kümelerdir."""
    liste = ", ".join(f"'{deger}'" for deger in degerler)
    return f"{sutun} IN ({liste})"


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=ADLANDIRMA)


class Admin(Base):
    __tablename__ = "admins"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str] = mapped_column(String(100))
    failed_attempts: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        CheckConstraint(_icinde("language", DILLER), name="language"),
        CheckConstraint(_icinde("privacy", GIZLILIK_SEVIYELERI), name="privacy"),
        CheckConstraint(_icinde("status", PROJE_DURUMLARI), name="status"),
        CheckConstraint("doc_count BETWEEN 1 AND 1000000", name="doc_count"),
        CheckConstraint("avg_pages BETWEEN 1 AND 500", name="avg_pages"),
        CheckConstraint("cardinality(formats) >= 1", name="formats_bos_degil"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    name: Mapped[str] = mapped_column(String(80))
    description: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(5))
    formats: Mapped[list[str]] = mapped_column(ARRAY(String(4)))
    doc_count: Mapped[int] = mapped_column(Integer)
    avg_pages: Mapped[int] = mapped_column(Integer)
    privacy: Mapped[str] = mapped_column(String(6))
    status: Mapped[str] = mapped_column(String(12), default="TASLAK", server_default="TASLAK")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    # BR-10: saklama süresi bu alandan hesaplanır; temizlik görevi bu alana göre arar.
    last_modified_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

    versions: Mapped[list["SchemaVersion"]] = relationship(
        back_populates="project", cascade="all, delete-orphan", passive_deletes=True,
        order_by="SchemaVersion.version_no",
    )


class SchemaVersion(Base):
    __tablename__ = "schema_versions"
    __table_args__ = (
        UniqueConstraint("project_id", "version_no", name="uq_schema_versions_project_id_version_no"),
        CheckConstraint(_icinde("source", SURUM_KAYNAKLARI), name="source"),
        CheckConstraint("version_no >= 1", name="version_no"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    version_no: Mapped[int] = mapped_column(Integer)
    # {"N1": {"component_id": 3}, ..., "N6": null}
    nodes: Mapped[dict[str, Any]] = mapped_column(JSONB)
    # {"chunk_size": 512, "chunk_overlap": 50, "top_k": 5}
    params: Mapped[dict[str, Any]] = mapped_column(JSONB)
    source: Mapped[str] = mapped_column(String(16))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    project: Mapped[Project] = relationship(back_populates="versions")
    findings: Mapped[list["Finding"]] = relationship(
        back_populates="schema_version", cascade="all, delete-orphan", passive_deletes=True
    )
    artifact: Mapped["GeneratedArtifact | None"] = relationship(
        back_populates="schema_version", cascade="all, delete-orphan", passive_deletes=True
    )


class Finding(Base):
    __tablename__ = "findings"
    __table_args__ = (
        CheckConstraint(_icinde("severity", BULGU_SEVIYELERI), name="severity"),
        CheckConstraint(f"node IS NULL OR {_icinde('node', DUGUMLER)}", name="node"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    schema_version_id: Mapped[int] = mapped_column(
        ForeignKey("schema_versions.id", ondelete="CASCADE"), index=True
    )
    rule_id: Mapped[str] = mapped_column(String(10))
    severity: Mapped[str] = mapped_column(String(6))
    node: Mapped[str | None] = mapped_column(String(2))
    message: Mapped[str] = mapped_column(Text)
    measured: Mapped[str | None] = mapped_column(Text)
    allowed: Mapped[str | None] = mapped_column(Text)

    schema_version: Mapped[SchemaVersion] = relationship(back_populates="findings")


class CatalogItem(Base):
    __tablename__ = "catalog_items"
    __table_args__ = (
        CheckConstraint(_icinde("node_type", DUGUMLER), name="node_type"),
        CheckConstraint(_icinde("deployment", DAGITIM_TURLERI), name="deployment"),
        CheckConstraint(_icinde("status", BILESEN_DURUMLARI), name="status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    node_type: Mapped[str] = mapped_column(String(2), index=True)
    attributes: Mapped[dict[str, Any]] = mapped_column(JSONB)
    deployment: Mapped[str] = mapped_column(String(5))
    langchain_class: Mapped[str] = mapped_column(String(200))
    pip_package: Mapped[str] = mapped_column(String(200))
    env_vars: Mapped[list[str]] = mapped_column(ARRAY(String(100)), default=list, server_default="{}")
    status: Mapped[str] = mapped_column(String(5), default="aktif", server_default="aktif")


class Preset(Base):
    __tablename__ = "presets"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)
    description: Mapped[str] = mapped_column(Text)
    nodes: Mapped[dict[str, Any]] = mapped_column(JSONB)
    params: Mapped[dict[str, Any]] = mapped_column(JSONB)


class GeneratedArtifact(Base):
    __tablename__ = "generated_artifacts"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Şema sürümü başına yalnızca en güncel üretim tutulur.
    schema_version_id: Mapped[int] = mapped_column(
        ForeignKey("schema_versions.id", ondelete="CASCADE"), unique=True
    )
    # {"README.md": "...", "rag/query.py": "..."}
    files: Mapped[dict[str, str]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    schema_version: Mapped[SchemaVersion] = relationship(back_populates="artifact")

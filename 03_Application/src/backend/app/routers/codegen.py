"""Kod üretimi, dosya önizleme ve ZIP (FR-14, FR-15, FR-16, BR-07, Y-15, Y-27).

Üretim sürüm başına tek satırdır: aynı şema sürümü için yeniden üretim eski satırın üzerine yazar.
Önizleme ve indirme projenin en son üretimini verir; şema sonradan değiştiyse `current` false olur.
"""
import io
import logging
import zipfile
from typing import Any

from fastapi import APIRouter, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.codegen.generator import DOSYALAR, generate
from app.errors import GENERATION_BLOCKED, INTERNAL_ERROR, NOT_FOUND, ApiError
from app.models import CatalogItem, GeneratedArtifact, Project, SchemaVersion
from app.routers.deps import DbOturumu, OkunanProje, YazilanProje
from app.services import versions
from app.services.retention import touch
from app.services.rules import DUGUMLER, Olay, next_status
from app.services.slug import slugify

router = APIRouter()
log = logging.getLogger("ragmimar.codegen")

URETIM_YOK = "Bu proje için henüz kod üretilmedi."


def _bilesen(kayit: CatalogItem | None) -> dict[str, Any] | None:
    if kayit is None:
        return None
    return {"name": kayit.name, "attributes": kayit.attributes, "langchain_class": kayit.langchain_class,
            "deployment": kayit.deployment, "env_vars": kayit.env_vars, "pip_package": kayit.pip_package}


def _son_uretim(db: Session, proje: Project) -> GeneratedArtifact | None:
    return db.scalar(select(GeneratedArtifact).join(SchemaVersion)
                     .where(SchemaVersion.project_id == proje.id)
                     .order_by(SchemaVersion.version_no.desc()).limit(1))


def _uretim_veya_409(db: Session, proje: Project) -> GeneratedArtifact:
    # 404 yerine 409: arayüz her 404'ü "Proje bulunamadı" sayfasına çevirir, proje ise vardır (Y-27).
    uretim = _son_uretim(db, proje)
    if uretim is None:
        raise ApiError(409, GENERATION_BLOCKED, URETIM_YOK)
    return uretim


def _ozet(db: Session, proje: Project, uretim: GeneratedArtifact) -> dict[str, Any]:
    guncel = versions.current_version(db, proje)
    return {"generated": True, "version": uretim.schema_version.version_no,
            "current": uretim.schema_version_id == guncel.id, "status": proje.status,
            "files": [yol for yol in DOSYALAR if yol in uretim.files]}


@router.post("/p/{belirtec}/generate")
def kod_uret(proje: YazilanProje, db: DbOturumu) -> dict[str, Any]:
    """BR-07: eksik zorunlu düğüm veya Kritik bulgu varsa 409, durum değişmez. Değilse KOD_ÜRETİLDİ (T5, T6)."""
    durum = versions.refresh(db, proje)
    gecis = next_status(proje.status, Olay.KOD_URET, durum.degerlendirme.findings, durum.degerlendirme.missing)
    if not gecis.izinli:
        raise ApiError(409, GENERATION_BLOCKED, "Kod üretilemez: zorunlu düğüm eksik veya Kritik bulgu var.",
                       gecis.engeller)
    surum = durum.surum
    kayitlar = versions.katalog_kayitlari(db, surum.nodes)
    bilesenler = {d: _bilesen(kayitlar.get(versions.secilen_kimlik(surum.nodes.get(d)))) for d in DUGUMLER}
    try:
        dosyalar = generate(proje.name, surum.version_no, bilesenler, surum.params)
    except Exception:
        log.exception("Şablon işlenemedi (proje %s, sürüm %s)", proje.id, surum.version_no)
        raise ApiError(500, INTERNAL_ERROR, "Kod üretilirken beklenmeyen bir hata oluştu.") from None
    if surum.artifact is None:
        surum.artifact = GeneratedArtifact(files=dosyalar)
    else:
        surum.artifact.files = dosyalar
    proje.status = gecis.durum
    touch(proje)
    db.commit()
    return _ozet(db, proje, surum.artifact)


@router.get("/p/{belirtec}/files")
def dosyalar(proje: OkunanProje, db: DbOturumu) -> dict[str, Any]:
    """Dosya ağacı; üretim yoksa generated false. current false ise arayüz 'Kod güncel değil' gösterir."""
    uretim = _son_uretim(db, proje)
    if uretim is None:
        return {"generated": False, "version": None, "current": False, "status": proje.status, "files": []}
    return _ozet(db, proje, uretim)


@router.get("/p/{belirtec}/files/{yol:path}")
def dosya(yol: str, proje: OkunanProje, db: DbOturumu) -> dict[str, str]:
    uretim = _uretim_veya_409(db, proje)
    if yol not in uretim.files:
        raise ApiError(404, NOT_FOUND, "Dosya bulunamadı.")
    return {"path": yol, "content": uretim.files[yol]}


@router.get("/p/{belirtec}/download")
def indir(proje: OkunanProje, db: DbOturumu) -> Response:
    """FR-16: '<slug>_v<sürüm>.zip', 8 dosya aynı klasör yapısıyla (Y-15). Son değişiklik zamanı değişmez."""
    uretim = _uretim_veya_409(db, proje)
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w", zipfile.ZIP_DEFLATED) as zf:
        for yol in DOSYALAR:
            if yol in uretim.files:
                zf.writestr(yol, uretim.files[yol])
    ad = f"{slugify(proje.name)}_v{uretim.schema_version.version_no}.zip"
    return Response(tampon.getvalue(), media_type="application/zip",
                    headers={"Content-Disposition": f'attachment; filename="{ad}"'})

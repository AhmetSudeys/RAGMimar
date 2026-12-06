"""Şema, bulgular, uyumlu alternatifler ve sürümler (FR-08-FR-13, FR-20).

Her geçerli şema kaydı yeni bir sürüm olur, bulgular o sürüm için yazılır ve proje durumu SRS 3.4'e göre
güncellenir. Görüntüleme uç noktaları da doğrulamayı yeniden çalıştırır, çünkü katalog sonradan değişmiş
olabilir (UC-06 3a); bunlar son değişiklik zamanını güncellemez (Y-08).
"""
from typing import Annotated, Any

from fastapi import APIRouter, Body
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import NOT_FOUND, VALIDATION_ERROR, ApiError
from app.models import CatalogItem, Project
from app.routers.deps import DbOturumu, OkunanProje, YazilanProje
from app.routers.yanitlar import bilesen_json, durum_json, surum_ozeti
from app.services import versions
from app.services.alternatives import BULUNAMADI, compatible_alternatives
from app.services.rules import AKTIF, DUGUMLER, KRITIK, Olay

router = APIRouter()

SemaGovdesi = Annotated[dict[str, Any], Body(description="Düğüm seçimleri (nodes) ve parametreler (params)")]


@router.get("/p/{belirtec}/schema")
def sema_getir(proje: OkunanProje, db: DbOturumu) -> dict[str, Any]:
    durum = versions.refresh(db, proje)
    db.commit()
    return durum_json(proje, durum)


@router.put("/p/{belirtec}/schema")
def sema_kaydet(govde: SemaGovdesi, proje: YazilanProje, db: DbOturumu) -> dict[str, Any]:
    """Seçimleri ve parametreleri kaydeder (FR-09, FR-10, FR-11, FR-13). Geçersiz girdide kayıt yapılmaz (422)."""
    mevcut = versions.current_version(db, proje)
    nodes, params, hatalar = versions.validate_schema_input(db, govde, mevcut)
    if hatalar:
        raise ApiError(422, VALIDATION_ERROR, "Şema kaydedilemedi.", hatalar)
    if versions.is_same_as(mevcut, nodes, params):
        # Y-26: içerik değişmediyse yeni sürüm açılmaz, durum ve süre değişmez.
        durum = versions.refresh(db, proje)
    else:
        versions.add_version(db, proje, nodes, params, versions.KAYNAK_MANUEL)
        durum = versions.apply_change(db, proje, Olay.SEMA_KAYDI)
    db.commit()
    return durum_json(proje, durum)


@router.get("/p/{belirtec}/findings")
def bulgular(proje: OkunanProje, db: DbOturumu) -> dict[str, Any]:
    """Güncel bulgular, durum ve depolama tahmini (FR-11, FR-20). Her istekte yeniden hesaplanır."""
    durum = versions.refresh(db, proje)
    db.commit()
    yanit = durum_json(proje, durum)
    return {anahtar: yanit[anahtar] for anahtar in ("version", "status", "missing", "findings", "estimate")}


@router.get("/p/{belirtec}/nodes/{node}/alternatives")
def alternatifler(node: str, proje: OkunanProje, db: DbOturumu) -> dict[str, Any]:
    """FR-12 ve Y-02. Liste yalnızca Kritik bulgusu olan düğüm için hesaplanır (Y-25)."""
    if node not in DUGUMLER:
        raise ApiError(404, NOT_FOUND, f"Bilinmeyen düğüm: {node}.")
    durum = versions.refresh(db, proje)
    db.commit()
    kritik_var = any(b.node == node and b.severity == KRITIK for b in durum.degerlendirme.findings)
    adaylar = _uyumlu_adaylar(db, proje, durum, node) if kritik_var else []
    return {
        "node": node,
        "has_critical": kritik_var,
        "alternatives": [bilesen_json(k) for k in adaylar],
        "message": BULUNAMADI if kritik_var and not adaylar else None,
    }


def _uyumlu_adaylar(db: Session, proje: Project, durum: versions.Durum, node: str) -> list[CatalogItem]:
    """Düğüm türündeki aktif bileşenlerden FR-12'ye uyanlar, katalog kaydı olarak."""
    kayitlar = {k.id: k for k in db.scalars(
        select(CatalogItem).where(CatalogItem.node_type == node, CatalogItem.status == AKTIF))}
    uygun = compatible_alternatives(versions.kunye_of(proje), durum.sema, node,
                                    [versions.bilesen_of(k) for k in kayitlar.values()])
    return [kayitlar[b.id] for b in uygun]


@router.get("/p/{belirtec}/schema/versions")
def surumler(proje: OkunanProje, db: DbOturumu) -> dict[str, Any]:
    """Sürüm geçmişi: numara, tarih ve kaynak (FR-13, UC-05)."""
    liste = versions.list_versions(db, proje)
    return {"current": liste[-1].version_no, "versions": [surum_ozeti(s) for s in liste]}


@router.get("/p/{belirtec}/schema/versions/{version_no}")
def surum_getir(version_no: int, proje: OkunanProje, db: DbOturumu) -> dict[str, Any]:
    """UC-05 adım 2: seçilen sürümün düğüm seçimleri ve parametreleri. Görüntüleme süreyi uzatmaz (Y-08)."""
    surum = versions.get_version(db, proje, version_no)
    if surum is None:
        raise ApiError(404, NOT_FOUND, f"Sürüm {version_no} bulunamadı.")
    sema = versions.sema_of(db, surum.nodes, surum.params)
    nodes = {d: None if b is None else {"component_id": b.id, "name": b.name, "status": b.status}
             for d, b in sema.nodes.items()}
    return {**surum_ozeti(surum), "nodes": nodes, "params": dict(surum.params)}


@router.post("/p/{belirtec}/schema/versions/{version_no}/restore")
def geri_yukle(version_no: int, proje: YazilanProje, db: DbOturumu) -> dict[str, Any]:
    """Eski sürümün içeriğiyle yeni sürüm oluşturur; geçmiş silinmez (FR-13). Eksik düğüm varsa TASLAK (T9)."""
    eski = versions.get_version(db, proje, version_no)
    if eski is None:
        raise ApiError(404, NOT_FOUND, f"Sürüm {version_no} bulunamadı.")
    versions.add_version(db, proje, eski.nodes, eski.params, versions.KAYNAK_GERI_YUKLEME)
    durum = versions.apply_change(db, proje, Olay.GERI_YUKLEME)
    db.commit()
    return durum_json(proje, durum)

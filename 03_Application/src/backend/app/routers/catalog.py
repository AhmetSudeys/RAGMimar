"""Bileşen kataloğu (FR-04, FR-09, FR-17, FR-18, Y-16, Y-19).

Okuma herkese açıktır ve yalnızca aktif bileşenleri döndürür. include_inactive=true geçerli yönetici JWT'siyle
gelirse pasifler de listelenir. Yazma uç noktaları yönetici JWT'si ister, yoksa 401.
"""
from typing import Annotated, Any

from fastapi import APIRouter, Body, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.errors import NOT_FOUND, VALIDATION_ERROR, ApiError
from app.models import DUGUMLER, CatalogItem, Preset, SchemaVersion
from app.routers.deps import DbOturumu
from app.routers.yanitlar import bilesen_json
from app.services.auth import SecmeliYonetici, YoneticiKimligi
from app.services.katalog import validate_component
from app.services.rules import AKTIF, PASIF

router = APIRouter()

BilesenGovdesi = Annotated[dict[str, Any], Body(description="Katalog bileşeni (FR-17)")]


@router.get("/catalog")
def katalog(db: DbOturumu, admin_id: SecmeliYonetici,
            node: Annotated[str | None, Query(description="Düğüm türü, örnek: N3")] = None,
            include_inactive: bool = False) -> list[dict[str, Any]]:
    """Kimlik sırasıyla bileşenler. Pasifler yalnızca yönetici include_inactive=true isterse döner (Y-19)."""
    sorgu = select(CatalogItem).order_by(CatalogItem.id)
    if not (include_inactive and admin_id is not None):
        sorgu = sorgu.where(CatalogItem.status == AKTIF)
    if node is not None:
        if node not in DUGUMLER:
            raise ApiError(422, VALIDATION_ERROR, "Geçersiz düğüm türü.",
                           [{"field": "node", "rule": "FR-09", "message": "node N1-N7 değerlerinden biri olmalıdır.",
                             "allowed": ", ".join(DUGUMLER)}])
        sorgu = sorgu.where(CatalogItem.node_type == node)
    return [bilesen_json(k) for k in db.scalars(sorgu)]


def _dogrula(govde: dict[str, Any]) -> dict[str, Any]:
    kayit, hatalar = validate_component(govde)
    if hatalar:
        raise ApiError(422, VALIDATION_ERROR, "Bileşen kaydı geçersiz.", hatalar)
    return kayit


def _bilesen(db: Session, bilesen_id: int) -> CatalogItem:
    kayit = db.get(CatalogItem, bilesen_id)
    if kayit is None:
        raise ApiError(404, NOT_FOUND, "Bileşen bulunamadı.")
    return kayit


@router.post("/catalog", status_code=status.HTTP_201_CREATED)
def bilesen_ekle(govde: BilesenGovdesi, _: YoneticiKimligi, db: DbOturumu) -> dict[str, Any]:
    """Yeni bileşen her zaman aktif kaydedilir (AC-11.1)."""
    kayit = CatalogItem(**{**_dogrula(govde), "status": AKTIF})
    db.add(kayit)
    db.commit()
    return bilesen_json(kayit)


@router.put("/catalog/{bilesen_id}")
def bilesen_guncelle(bilesen_id: int, govde: BilesenGovdesi, _: YoneticiKimligi, db: DbOturumu) -> dict[str, Any]:
    """Bileşeni günceller. Kullanan projelerde doğrulama bir sonraki erişimde yeniden çalışır (UC-06 3a)."""
    kayit = _bilesen(db, bilesen_id)
    for alan, deger in _dogrula(govde).items():
        setattr(kayit, alan, deger)
    db.commit()
    return bilesen_json(kayit)


def _kullaniliyor(db: Session, bilesen_id: int) -> bool:
    """Herhangi bir projenin herhangi bir şema sürümünde veya bir hazır şablonda geçiyor mu (Y-16)."""
    kimlik = str(bilesen_id)
    for model in (SchemaVersion, Preset):
        kosul = or_(*(model.nodes[d]["component_id"].astext == kimlik for d in DUGUMLER))
        if db.scalar(select(model.id).where(kosul).limit(1)) is not None:
            return True
    return False


@router.delete("/catalog/{bilesen_id}")
def bilesen_sil(bilesen_id: int, _: YoneticiKimligi, db: DbOturumu) -> dict[str, Any]:
    """Kullanılan bileşen pasif yapılır, kullanılmayan kalıcı silinir; yanıt hangisinin olduğunu söyler."""
    kayit = _bilesen(db, bilesen_id)
    if _kullaniliyor(db, bilesen_id):
        kayit.status = PASIF
        db.commit()
        return {"id": bilesen_id, "result": "pasif",
                "message": "Bileşen bir şemada veya hazır şablonda kullanıldığı için silinmedi, pasif yapıldı."}
    db.delete(kayit)
    db.commit()
    return {"id": bilesen_id, "result": "silindi", "message": "Bileşen kalıcı olarak silindi."}

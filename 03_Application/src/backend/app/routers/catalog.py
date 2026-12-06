"""Bileşen kataloğu (FR-09, FR-17, FR-18).

Okuma herkese açıktır ve yalnızca aktif bileşenleri döndürür. Yönetici için pasifleri de gösteren
include_inactive (Y-19) ve yazma uç noktaları P11'de eklenecek.
"""
from typing import Annotated, Any

from fastapi import APIRouter, Query
from sqlalchemy import select

from app.errors import VALIDATION_ERROR, ApiError
from app.models import DUGUMLER, CatalogItem
from app.routers.deps import DbOturumu
from app.routers.yanitlar import bilesen_json
from app.services.rules import AKTIF

router = APIRouter()


@router.get("/catalog")
def katalog(db: DbOturumu, node: Annotated[str | None, Query(description="Düğüm türü, örnek: N3")] = None
            ) -> list[dict[str, Any]]:
    """Aktif bileşenler, kimlik sırasıyla. node verilirse yalnızca o düğüm türü."""
    sorgu = select(CatalogItem).where(CatalogItem.status == AKTIF).order_by(CatalogItem.id)
    if node is not None:
        if node not in DUGUMLER:
            raise ApiError(422, VALIDATION_ERROR, "Geçersiz düğüm türü.",
                           [{"field": "node", "rule": "FR-09", "message": "node N1-N7 değerlerinden biri olmalıdır.",
                             "allowed": ", ".join(DUGUMLER)}])
        sorgu = sorgu.where(CatalogItem.node_type == node)
    return [bilesen_json(k) for k in db.scalars(sorgu)]

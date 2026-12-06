"""Hazır şablonlar (FR-19, SRS 2.9).

Pasif bileşen içeren şablon 'Kullanılamaz' olarak listelenir ve uygulanamaz (422). Şemada seçim varken
onay penceresi arayüzde açılır (Y-21); API onay parametresi almaz.
"""
from collections.abc import Mapping
from typing import Any

from fastapi import APIRouter
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import NOT_FOUND, VALIDATION_ERROR, ApiError
from app.models import CatalogItem, Preset
from app.routers.deps import DbOturumu, YazilanProje
from app.routers.yanitlar import durum_json
from app.services import versions
from app.services.rules import AKTIF, DUGUMLER, Olay

router = APIRouter()

KULLANILAMAZ = "Kullanılamaz"
KAYNAK_SABLON = "şablon"


def unavailable_nodes(nodes: Mapping[str, Any], durumlar: Mapping[int, str]) -> list[str]:
    """Şablonda pasif veya katalogda olmayan bileşen içeren düğümler. Boş liste: şablon kullanılabilir."""
    return [d for d in DUGUMLER
            if nodes.get(d) is not None and durumlar.get(nodes[d]["component_id"]) != AKTIF]


def _katalog(db: Session) -> dict[int, CatalogItem]:
    return {k.id: k for k in db.scalars(select(CatalogItem))}


def _sablon_json(sablon: Preset, katalog: Mapping[int, CatalogItem]) -> dict[str, Any]:
    eksik = unavailable_nodes(sablon.nodes, {k: v.status for k, v in katalog.items()})
    nodes = {}
    for dugum in DUGUMLER:
        secim = sablon.nodes.get(dugum)
        kayit = katalog.get(secim["component_id"]) if secim else None
        nodes[dugum] = None if secim is None else {
            "component_id": secim["component_id"], "name": kayit.name if kayit else None}
    return {"id": sablon.id, "name": sablon.name, "description": sablon.description, "nodes": nodes,
            "params": dict(sablon.params), "available": not eksik, "unavailable_nodes": eksik,
            "status_text": KULLANILAMAZ if eksik else None}


@router.get("/presets")
def sablonlar(db: DbOturumu) -> list[dict[str, Any]]:
    katalog = _katalog(db)
    return [_sablon_json(s, katalog) for s in db.scalars(select(Preset).order_by(Preset.id))]


@router.post("/p/{belirtec}/presets/{preset_id}/apply")
def sablon_uygula(preset_id: int, proje: YazilanProje, db: DbOturumu) -> dict[str, Any]:
    """7 düğüm ve 3 parametre şablondan doldurulur, yeni sürüm (kaynak şablon) oluşur, FR-11 çalışır."""
    sablon = db.get(Preset, preset_id)
    if sablon is None:
        raise ApiError(404, NOT_FOUND, "Şablon bulunamadı.")
    eksik = unavailable_nodes(sablon.nodes, {k: v.status for k, v in _katalog(db).items()})
    if eksik:
        raise ApiError(422, VALIDATION_ERROR, f"Şablon {KULLANILAMAZ.lower()}: pasif bileşen içeriyor.",
                       [{"node": d, "rule": "FR-19", "message": f"{d} düğümündeki bileşen pasif."} for d in eksik])
    versions.add_version(db, proje, sablon.nodes, sablon.params, KAYNAK_SABLON)
    durum = versions.apply_change(db, proje, Olay.SEMA_KAYDI)
    db.commit()
    return durum_json(proje, durum)

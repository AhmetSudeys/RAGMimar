"""Proje oluşturma, künye, silme, JSON dışa ve içe aktarma (FR-04, FR-05, FR-06, FR-21, FR-22, FR-23).

Projeleri listeleyen herkese açık bir uç nokta yoktur (FR-04): GET /api/projects 405 döner (Y-23).
"""
from collections.abc import Mapping
from typing import Annotated, Any

from fastapi import APIRouter, Body, Response, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import clock
from app.errors import FILE_TOO_LARGE, VALIDATION_ERROR, ApiError
from app.models import CatalogItem, Project
from app.routers.deps import DbOturumu, OkunanProje, YazilanProje
from app.routers.yanitlar import proje_json
from app.services import json_io, versions
from app.services.kunye import validate_kunye
from app.services.rules import TASLAK, Olay
from app.services.tokens import generate_token, hash_token

router = APIRouter()

KunyeGovdesi = Annotated[dict[str, Any], Body(description="Proje künyesi (FR-05)")]


def _kunye_veya_422(govde: dict[str, Any]) -> dict[str, Any]:
    kunye, hatalar = validate_kunye(govde)
    if hatalar:
        raise ApiError(422, VALIDATION_ERROR, "Künye alanları geçersiz.", hatalar)
    return kunye


def _proje_kaydet(db: Session, kunye: Mapping[str, Any], nodes: Mapping[str, Any], params: Mapping[str, Any],
                  kaynak: str) -> dict[str, Any]:
    """Yeni proje ve şema sürüm 1. Doğrulama çalışır, durum hesaplanır. Belirteç yalnızca bu yanıtta görünür."""
    belirtec = generate_token()
    simdi = clock.now()
    proje = Project(token_hash=hash_token(belirtec), status=TASLAK, created_at=simdi, last_modified_at=simdi,
                    **kunye)
    db.add(proje)
    db.flush()
    versions.add_version(db, proje, nodes, params, kaynak)
    versions.apply_change(db, proje, Olay.SEMA_KAYDI)
    db.commit()
    return {"token": belirtec, "path": f"/p/{belirtec}", "project": proje_json(proje)}


@router.post("/projects", status_code=status.HTTP_201_CREATED)
def proje_olustur(govde: KunyeGovdesi, db: DbOturumu) -> dict[str, Any]:
    """Proje TASLAK durumunda, boş şema sürüm 1 ile oluşur (FR-05, Y-18)."""
    return _proje_kaydet(db, _kunye_veya_422(govde), versions.BOS_DUGUMLER, versions.VARSAYILAN_PARAMS,
                         versions.KAYNAK_MANUEL)


@router.post("/projects/import", status_code=status.HTTP_201_CREATED)
async def ice_aktar(file: UploadFile, db: DbOturumu) -> dict[str, Any]:
    """FR-22, BR-13: 1 MiB'den büyük dosya 413 (Y-12); diğer bütün hatalar tek 422 yanıtında."""
    ham = await file.read(json_io.EN_FAZLA_BAYT + 1)
    if len(ham) > json_io.EN_FAZLA_BAYT:
        raise ApiError(413, FILE_TOO_LARGE, "Dosya en fazla 1.048.576 bayt (1 MiB) olabilir.",
                       [{"field": "file", "rule": "BR-13", "message": "Dosya 1 MiB sınırını aşıyor.",
                         "allowed": "1.048.576 bayt"}])
    katalog = {k.id: k.node_type for k in db.scalars(select(CatalogItem))}
    veri, hatalar = json_io.parse_import(ham, katalog)
    if hatalar:
        raise ApiError(422, VALIDATION_ERROR, json_io.GECERSIZ_DOSYA, hatalar)
    return _proje_kaydet(db, veri["kunye"], veri["nodes"], veri["params"], "içe aktarma")


@router.get("/p/{belirtec}/export")
def disa_aktar(proje: OkunanProje, db: DbOturumu) -> Response:
    """FR-21: '<slug>_v<sürüm>.json'. Son değişiklik zamanını güncellemez (Y-08)."""
    surum = versions.current_version(db, proje)
    adlar = {k.id: k.name for k in versions.katalog_kayitlari(db, surum.nodes).values()}
    kunye = {alan: getattr(proje, alan) for alan in json_io.KUNYE_ALANLARI}
    icerik = json_io.export_document(kunye, surum.nodes, adlar, surum.params)
    dosya = json_io.export_filename(proje.name, surum.version_no)
    return Response(icerik, media_type="application/json; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{dosya}"'})


@router.get("/p/{belirtec}")
def proje_getir(proje: OkunanProje, db: DbOturumu) -> dict[str, Any]:
    """Künye, durum ve kalan saklama süresi. Görüntüleme süreyi uzatmaz (Y-08)."""
    versions.refresh(db, proje)
    db.commit()
    return proje_json(proje)


@router.put("/p/{belirtec}")
def proje_guncelle(govde: KunyeGovdesi, proje: YazilanProje, db: DbOturumu) -> dict[str, Any]:
    """Künyeyi FR-05 kurallarıyla günceller; ardından doğrulama yeniden çalışır ve durum güncellenir (FR-06)."""
    kunye = _kunye_veya_422(govde)
    if all(getattr(proje, alan) == deger for alan, deger in kunye.items()):
        # Y-26 gibi: künye değişmediyse durum (KOD_ÜRETİLDİ dahil) ve süre korunur.
        versions.refresh(db, proje)
    else:
        for alan, deger in kunye.items():
            setattr(proje, alan, deger)
        versions.apply_change(db, proje, Olay.KUNYE_DEGISIKLIGI)
    db.commit()
    return proje_json(proje)


@router.delete("/p/{belirtec}", status_code=status.HTTP_204_NO_CONTENT)
def proje_sil(proje: YazilanProje, db: DbOturumu) -> Response:
    """Projeyi bütün sürümleri, bulguları ve üretilen dosyalarıyla kalıcı olarak siler (FR-06)."""
    db.delete(proje)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

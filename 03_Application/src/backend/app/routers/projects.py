"""Proje oluşturma, künye görüntüleme, güncelleme ve silme (FR-04, FR-05, FR-06, FR-23).

Projeleri listeleyen herkese açık bir uç nokta yoktur (FR-04): GET /api/projects 405 döner (Y-23).
JSON içe aktarma (POST /api/projects/import, FR-22) P09'da eklenecek.
"""
from typing import Annotated, Any

from fastapi import APIRouter, Body, Response, status

from app import clock
from app.errors import VALIDATION_ERROR, ApiError
from app.models import Project
from app.routers.deps import DbOturumu, OkunanProje, YazilanProje
from app.routers.yanitlar import proje_json
from app.services import versions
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


@router.post("/projects", status_code=status.HTTP_201_CREATED)
def proje_olustur(govde: KunyeGovdesi, db: DbOturumu) -> dict[str, Any]:
    """Proje TASLAK durumunda, boş şema sürüm 1 ile oluşur (FR-05, Y-18). Belirteç yalnızca bu yanıtta görünür."""
    kunye = _kunye_veya_422(govde)
    belirtec = generate_token()
    simdi = clock.now()
    proje = Project(token_hash=hash_token(belirtec), status=TASLAK, created_at=simdi, last_modified_at=simdi,
                    **kunye)
    db.add(proje)
    db.flush()
    versions.add_version(db, proje, versions.BOS_DUGUMLER, versions.VARSAYILAN_PARAMS, versions.KAYNAK_MANUEL)
    db.commit()
    return {"token": belirtec, "path": f"/p/{belirtec}", "project": proje_json(proje)}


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

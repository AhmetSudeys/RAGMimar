"""Proje belirteci bağımlılığı (FR-04, NFR-12, BR-10).

Yoldaki belirtecin SHA-256 özetiyle proje aranır. Belirteç biçimsizse, proje yoksa veya saklama süresi
dolmuşsa her durumda aynı 404 NOT_FOUND yanıtı döner; yanıt projenin var olup olmadığını açığa vurmaz.
Belirteç olduğu gibi kullanılır: kırpılmaz, harf büyüklüğü değiştirilmez.
"""
import re
from typing import Annotated

from fastapi import Depends, Path
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.errors import NOT_FOUND, ApiError
from app.models import Project
from app.services.retention import is_expired
from app.services.tokens import hash_token

BULUNAMADI_MESAJI = "Proje bulunamadı"
_BELIRTEC_BICIMI = re.compile(r"[A-Za-z0-9_-]{43}")


def proje_bulunamadi() -> ApiError:
    return ApiError(404, NOT_FOUND, BULUNAMADI_MESAJI)


def find_project(db: Session, belirtec: str, kilitle: bool = False) -> Project:
    """Belirteçle projeyi bulur; bulunamazsa 404. kilitle True ise satır FOR UPDATE ile kilitlenir."""
    if not _BELIRTEC_BICIMI.fullmatch(belirtec):
        raise proje_bulunamadi()
    sorgu = select(Project).where(Project.token_hash == hash_token(belirtec))
    if kilitle:
        sorgu = sorgu.with_for_update()
    proje = db.scalar(sorgu)
    if proje is None or is_expired(proje.last_modified_at):
        raise proje_bulunamadi()
    return proje


BelirtecYolu = Annotated[str, Path(description="Proje belirteci (43 karakter)")]
DbOturumu = Annotated[Session, Depends(get_db)]


def okunan_proje(belirtec: BelirtecYolu, db: DbOturumu) -> Project:
    """Okuma uç noktaları için proje."""
    return find_project(db, belirtec)


def yazilan_proje(belirtec: BelirtecYolu, db: DbOturumu) -> Project:
    """Yazma uç noktaları için proje; eşzamanlı kayıtlar sürüm numarasında çakışmasın diye satır kilitlenir."""
    return find_project(db, belirtec, kilitle=True)


OkunanProje = Annotated[Project, Depends(okunan_proje)]
YazilanProje = Annotated[Project, Depends(yazilan_proje)]

"""Yönetici girişi ve parola değiştirme (FR-01, FR-02, FR-03, BR-09, BR-11).

Hatalı girişte hangi alanın yanlış olduğu söylenmez (FR-01). İstek gövdeleri loglanmaz.
"""
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import clock
from app.errors import ACCOUNT_LOCKED, UNAUTHORIZED, VALIDATION_ERROR, ApiError
from app.models import Admin
from app.routers.deps import DbOturumu
from app.services import auth

router = APIRouter()

GENEL_HATA = "E-posta veya parola hatalı."


class GirisGovdesi(BaseModel):
    email: str
    password: str


class ParolaGovdesi(BaseModel):
    current_password: str
    new_password: str


def _kilitli(dakika: int) -> ApiError:
    return ApiError(423, ACCOUNT_LOCKED, f"Hesap kilitli. {dakika} dakika sonra tekrar deneyin.",
                    [{"field": "email", "rule": "BR-09", "remaining_minutes": dakika}])


def _basarisiz_deneme(db: Session, admin: Admin) -> ApiError:
    """Sayaç artar; 5. denemede hesap 15 dakika kilitlenir ve yanıt doğrudan 423 olur (Y-13)."""
    admin.failed_attempts += 1
    if admin.failed_attempts >= auth.KILIT_ESIGI:
        admin.failed_attempts = 0
        admin.locked_until = clock.now() + auth.KILIT_SURESI
        db.commit()
        return _kilitli(auth.remaining_lock_minutes(admin.locked_until) or 0)
    db.commit()
    return ApiError(401, UNAUTHORIZED, GENEL_HATA)


@router.post("/admin/login")
def giris(govde: GirisGovdesi, db: DbOturumu) -> dict[str, Any]:
    admin = db.scalar(select(Admin).where(func.lower(Admin.email) == govde.email.strip().lower()).with_for_update())
    if admin is None:
        raise ApiError(401, UNAUTHORIZED, GENEL_HATA)
    kalan = auth.remaining_lock_minutes(admin.locked_until)
    if kalan is not None:
        raise _kilitli(kalan)
    if not auth.verify_password(govde.password, admin.password_hash):
        raise _basarisiz_deneme(db, admin)
    admin.failed_attempts = 0
    admin.locked_until = None
    db.commit()
    return {"access_token": auth.create_token(admin.id), "token_type": "bearer",
            "expires_in": int(auth.JWT_SURESI.total_seconds())}


@router.put("/admin/password")
def parola_degistir(govde: ParolaGovdesi, admin_id: auth.YoneticiKimligi, db: DbOturumu) -> dict[str, str]:
    """Mevcut parola doğrulanır, yeni parola BR-11'e uymalıdır (FR-03)."""
    admin = db.get(Admin, admin_id)
    if admin is None:
        raise ApiError(401, UNAUTHORIZED, "Yönetici oturumu gerekli veya süresi dolmuş.")
    if not auth.verify_password(govde.current_password, admin.password_hash):
        raise ApiError(422, VALIDATION_ERROR, "Mevcut parola hatalı.",
                       [{"field": "current_password", "rule": "FR-03", "message": "Mevcut parola hatalı."}])
    ihlaller = auth.password_violations(govde.new_password)
    if ihlaller:
        raise ApiError(422, VALIDATION_ERROR, "Yeni parola kurallara uymuyor.",
                       [{**i, "field": "new_password"} for i in ihlaller])
    admin.password_hash = auth.hash_password(govde.new_password)
    db.commit()
    return {"message": "Parola değiştirildi."}

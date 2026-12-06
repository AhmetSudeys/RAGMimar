"""Yönetici kimlik doğrulaması (FR-01-FR-04, BR-09, BR-11, NFR-06, GELISTIRME.md 6.7).

- Parola bcrypt ile, maliyet 12. Düz parola hiçbir tabloda ve logda tutulmaz.
- JWT HS256, 60 dakika, anahtar JWT_SECRET. Süre kontrolü uygulamanın saatiyle (clock.now) yapılır.
- BR-09: art arda 5 başarısız denemede hesap 15 dakika kilitlenir; 5. denemenin yanıtı doğrudan 423 (Y-13).
"""
import math
import re
from datetime import datetime, timedelta
from typing import Annotated

import bcrypt
import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app import clock
from app.config import get_settings
from app.errors import UNAUTHORIZED, ApiError

BCRYPT_MALIYET = 12
# bcrypt yalnızca ilk 72 baytı kullanır; bcrypt 5 fazlasında hata verdiği için açıkça kesilir.
BCRYPT_EN_FAZLA_BAYT = 72
JWT_ALGORITMA = "HS256"
JWT_SURESI = timedelta(minutes=60)
KILIT_ESIGI = 5
KILIT_SURESI = timedelta(minutes=15)
PAROLA_MIN, PAROLA_MAX = 8, 64

_KARAKTER_KURALLARI = (
    (re.compile(r"[A-ZÇĞİÖŞÜ]"), "buyuk_harf", "Parola en az bir büyük harf içermelidir."),
    (re.compile(r"[a-zçğıöşü]"), "kucuk_harf", "Parola en az bir küçük harf içermelidir."),
    (re.compile(r"[0-9]"), "rakam", "Parola en az bir rakam içermelidir."),
)


def password_violations(parola: str) -> list[dict[str, str]]:
    """BR-11: ihlal edilen bütün kurallar. Boş liste parolanın geçerli olduğunu gösterir."""
    ihlaller = []
    if not PAROLA_MIN <= len(parola) <= PAROLA_MAX:
        ihlaller.append({"field": "password", "rule": "BR-11",
                         "message": f"Parola {PAROLA_MIN} ile {PAROLA_MAX} karakter arasında olmalıdır.",
                         "allowed": f"{PAROLA_MIN}-{PAROLA_MAX} karakter"})
    for desen, kod, mesaj in _KARAKTER_KURALLARI:
        if not desen.search(parola):
            ihlaller.append({"field": "password", "rule": "BR-11", "code": kod, "message": mesaj})
    return ihlaller


def _bayt(parola: str) -> bytes:
    return parola.encode("utf-8")[:BCRYPT_EN_FAZLA_BAYT]


def hash_password(parola: str) -> str:
    return bcrypt.hashpw(_bayt(parola), bcrypt.gensalt(BCRYPT_MALIYET)).decode("ascii")


def verify_password(parola: str, ozet: str) -> bool:
    return bcrypt.checkpw(_bayt(parola), ozet.encode("ascii"))


def create_token(admin_id: int, simdi: datetime | None = None) -> str:
    an = simdi or clock.now()
    yuk = {"sub": str(admin_id), "iat": int(an.timestamp()), "exp": int((an + JWT_SURESI).timestamp())}
    return jwt.encode(yuk, get_settings().jwt_secret, algorithm=JWT_ALGORITMA)


def decode_token(belirtec: str) -> int | None:
    """Geçerli ve süresi dolmamış JWT'nin yönetici kimliği; değilse None."""
    try:
        yuk = jwt.decode(belirtec, get_settings().jwt_secret, algorithms=[JWT_ALGORITMA],
                         options={"verify_exp": False, "require": ["sub", "exp"]})
        if clock.now().timestamp() >= yuk["exp"]:
            return None
        return int(yuk["sub"])
    except (jwt.InvalidTokenError, ValueError):
        return None


def remaining_lock_minutes(locked_until: datetime | None, simdi: datetime | None = None) -> int | None:
    """Kilitliyse kalan dakika (yukarı yuvarlanır, 14 dk 59 sn sonra 1); kilitli değilse None."""
    an = simdi or clock.now()
    if locked_until is None or an >= locked_until:
        return None
    return math.ceil((locked_until - an).total_seconds() / 60)


_bearer = HTTPBearer(auto_error=False)
Kimlik = Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)]


def optional_admin_id(kimlik: Kimlik) -> int | None:
    """Authorization başlığındaki geçerli yönetici JWT'sinin kimliği; yoksa veya geçersizse None."""
    return decode_token(kimlik.credentials) if kimlik else None


def require_admin_id(kimlik: Kimlik) -> int:
    """FR-04: yönetici JWT'si yoksa, geçersizse veya süresi dolmuşsa 401."""
    admin_id = optional_admin_id(kimlik)
    if admin_id is None:
        raise ApiError(401, UNAUTHORIZED, "Yönetici oturumu gerekli veya süresi dolmuş.")
    return admin_id


YoneticiKimligi = Annotated[int, Depends(require_admin_id)]
SecmeliYonetici = Annotated[int | None, Depends(optional_admin_id)]

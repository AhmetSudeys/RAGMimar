"""Standart hata yanıtı (NFR-08, SRS 4.3, GELISTIRME.md bölüm 6.4).

Bütün 4xx ve 5xx yanıtları şu gövdeyi döndürür:
    {"error_code": "...", "message": "...", "details": [...]}
5xx yanıtlarında yığın izi ve SQL ifadesi bulunmaz; ayrıntı yalnızca loglara yazılır.
"""
import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import InterfaceError, OperationalError
from starlette.exceptions import HTTPException as StarletteHTTPException

log = logging.getLogger("ragmimar.errors")
# Sunucu kapanıyor veya bağlantı kabul etmiyor: bunlar da "veritabanına ulaşılamıyor" sayılır.
BAGLANTI_KODLARI = frozenset({"57P01", "57P02", "57P03"})

# GELISTIRME.md bölüm 6.4'teki hata kodları.
UNAUTHORIZED = "UNAUTHORIZED"
NOT_FOUND = "NOT_FOUND"
METHOD_NOT_ALLOWED = "METHOD_NOT_ALLOWED"
GENERATION_BLOCKED = "GENERATION_BLOCKED"
FILE_TOO_LARGE = "FILE_TOO_LARGE"
VALIDATION_ERROR = "VALIDATION_ERROR"
ACCOUNT_LOCKED = "ACCOUNT_LOCKED"
INTERNAL_ERROR = "INTERNAL_ERROR"
DB_UNAVAILABLE = "DB_UNAVAILABLE"
# CR-01 Deneme Alanı (GELISTIRME.md 6.4 ve 15.3).
TRIAL_NOT_ALLOWED = "TRIAL_NOT_ALLOWED"
TRIAL_NOT_READY = "TRIAL_NOT_READY"
TRIAL_PROVIDER_ERROR = "TRIAL_PROVIDER_ERROR"
TRIAL_FULL = "TRIAL_FULL"

# Çerçevenin kendi ürettiği HTTP hataları için kod ve kullanıcı mesajı.
_HTTP_KODLARI = {
    401: (UNAUTHORIZED, "Yönetici kimliği doğrulanamadı."),
    404: (NOT_FOUND, "İstenen kaynak bulunamadı."),
    405: (METHOD_NOT_ALLOWED, "Bu adres bu istek türünü desteklemiyor."),
    413: (FILE_TOO_LARGE, "Dosya çok büyük."),
    422: (VALIDATION_ERROR, "Girdi doğrulanamadı."),
}


class ApiError(Exception):
    """Servislerin ve router'ların fırlattığı, standart gövdeye çevrilen hata."""

    def __init__(self, status_code: int, error_code: str, message: str,
                 details: list[dict[str, Any]] | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        self.details = details or []


def hata_yaniti(status_code: int, error_code: str, message: str,
                details: list[dict[str, Any]] | None = None,
                headers: dict[str, str] | None = None) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error_code": error_code, "message": message, "details": details or []},
        headers=headers,
    )


def _alan_adi(konum: tuple[Any, ...]) -> str:
    """Pydantic hata konumunu alan adına çevirir: ("body", "formats", 0) -> "formats.0"."""
    parcalar = [str(p) for p in konum]
    if parcalar and parcalar[0] in ("body", "query", "path", "header", "cookie"):
        parcalar = parcalar[1:]
    return ".".join(parcalar) or "body"


def dogrulama_detaylari(hata: RequestValidationError) -> list[dict[str, Any]]:
    return [
        {"field": _alan_adi(tuple(e.get("loc", ()))), "rule": e.get("type", "invalid"), "message": e.get("msg", "")}
        for e in hata.errors()
    ]


async def _api_hatasi(_: Request, hata: ApiError) -> JSONResponse:
    return hata_yaniti(hata.status_code, hata.error_code, hata.message, hata.details)


async def _dogrulama_hatasi(_: Request, hata: RequestValidationError) -> JSONResponse:
    return hata_yaniti(422, VALIDATION_ERROR, "Girdi doğrulanamadı.", dogrulama_detaylari(hata))


async def _http_hatasi(_: Request, hata: StarletteHTTPException) -> JSONResponse:
    if hata.status_code == 400:
        # FastAPI, UTF-8 olmayan JSON gövdesinde 400 fırlatır. 6.4 tablosunda 400 yoktur; girdi hatası 422'dir.
        return hata_yaniti(422, VALIDATION_ERROR, "İstek gövdesi UTF-8 kodlu geçerli bir JSON değil.",
                           [{"field": "body", "rule": "json_invalid", "message": "Gövde UTF-8 olarak okunamadı."}])
    kod, mesaj = _HTTP_KODLARI.get(hata.status_code, (INTERNAL_ERROR, "İstek işlenemedi."))
    return hata_yaniti(hata.status_code, kod, mesaj, headers=getattr(hata, "headers", None))


def _baglanti_hatasi_mi(hata: Exception) -> bool:
    """Yalnızca veritabanına ulaşılamadığında True. psycopg sunucudan gelen işlem hatalarını (kilitlenme, sorgu
    zaman aşımı gibi) OperationalError'ın alt sınıflarıyla bildirir; bunlar 503 değil, beklenmeyen hatadır (N-11)."""
    if isinstance(hata, InterfaceError) or getattr(hata, "connection_invalidated", False):
        return True
    # İstemci tarafındaki bağlantı hatalarının SQLSTATE kodu yoktur; 08 sınıfı bağlantı, 57P0x sunucu kapanması.
    sqlstate = getattr(getattr(hata, "orig", None), "sqlstate", None)
    return sqlstate is None or sqlstate.startswith("08") or sqlstate in BAGLANTI_KODLARI


async def _veritabani_hatasi(istek: Request, hata: Exception) -> JSONResponse:
    if not _baglanti_hatasi_mi(hata):
        return await _beklenmeyen_hata(istek, hata)
    # Ayrıntı (bağlantı adresi, SQL) yalnızca loga yazılır, gövdeye konmaz.
    log.error("Veritabanına erişilemiyor: %s", type(hata).__name__)
    return hata_yaniti(503, DB_UNAVAILABLE, "Veritabanına şu anda erişilemiyor. Lütfen daha sonra tekrar deneyin.")


async def _beklenmeyen_hata(_: Request, hata: Exception) -> JSONResponse:
    log.error("Beklenmeyen hata: %s", type(hata).__name__, exc_info=hata)
    return hata_yaniti(500, INTERNAL_ERROR, "Beklenmeyen bir hata oluştu.")


def hata_yakalayicilari_ekle(app: FastAPI) -> None:
    app.add_exception_handler(ApiError, _api_hatasi)
    app.add_exception_handler(RequestValidationError, _dogrulama_hatasi)
    app.add_exception_handler(StarletteHTTPException, _http_hatasi)
    app.add_exception_handler(OperationalError, _veritabani_hatasi)
    app.add_exception_handler(InterfaceError, _veritabani_hatasi)
    app.add_exception_handler(Exception, _beklenmeyen_hata)

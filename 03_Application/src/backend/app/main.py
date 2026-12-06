"""FastAPI uygulaması: hata yakalayıcılar, router'lar ve belirteci maskeleyen istek logu."""
import logging
import time

from fastapi import FastAPI
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.config import get_settings
from app.errors import hata_yakalayicilari_ekle
from app.routers import admin, catalog, codegen, health, presets, projects, schema
from app.services.tokens import mask_token_in_path

erisim_logu = logging.getLogger("ragmimar.access")


class MaskeliErisimLogu:
    """Uvicorn'un erişim logunun yerine geçer. Yoldaki proje belirtecini maskeleyerek yazar (NFR-12).

    Sorgu dizesi loga yazılmaz. İstek gövdesi hiçbir zaman loglanmaz.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        baslangic = time.perf_counter()
        durum = {"kod": 500}

        async def gonder(mesaj: Message) -> None:
            if mesaj["type"] == "http.response.start":
                durum["kod"] = mesaj["status"]
            await send(mesaj)

        try:
            await self.app(scope, receive, gonder)
        finally:
            sure_ms = (time.perf_counter() - baslangic) * 1000
            erisim_logu.info("%s %s %d %.1fms", scope["method"], mask_token_in_path(scope["path"]),
                             durum["kod"], sure_ms)


def loglamayi_ayarla(seviye: str) -> None:
    logging.basicConfig(level=seviye, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    logging.getLogger("ragmimar").setLevel(seviye)
    # Uvicorn'un erişim logu yolu olduğu gibi yazar; belirteç sızmasın diye kapatılır.
    logging.getLogger("uvicorn.access").disabled = True


def create_app() -> FastAPI:
    loglamayi_ayarla(get_settings().log_level)
    # API belgesi /api altında sunulur; böylece nginx üzerinden de açılır. Gizli bilgi içermez.
    app = FastAPI(title="RAGMimar API", version="1.0.0", docs_url="/api/docs", redoc_url=None,
                  openapi_url="/api/openapi.json")
    hata_yakalayicilari_ekle(app)
    for modul in (health, admin, projects, schema, catalog, presets, codegen):
        app.include_router(modul.router, prefix="/api")
    app.add_middleware(MaskeliErisimLogu)
    return app


app = create_app()

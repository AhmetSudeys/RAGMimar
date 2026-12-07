"""FastAPI uygulaması: hata yakalayıcılar, router'lar, belirteci maskeleyen istek logu ve temizlik zamanlayıcısı."""
import logging
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from fastapi import FastAPI
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.config import get_settings
from app.errors import hata_yakalayicilari_ekle
from app.routers import admin, catalog, codegen, deneme, health, presets, projects, schema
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


def temizlik_gorevi() -> None:
    """Zamanlayıcının çalıştırdığı günlük temizlik (Y-20). Hata loglanır, uygulama durmaz."""
    from app.db import get_sessionmaker
    from app.services.retention import cleanup

    try:
        with get_sessionmaker()() as oturum:
            cleanup(oturum)
    except Exception:  # noqa: BLE001 - zamanlayıcı iş parçacığı hatayla ölmemeli
        logging.getLogger("ragmimar.retention").exception("Temizlik görevi başarısız oldu")


def deneme_temizligi() -> None:
    """Süresi dolan deneme oturumlarını kapatır (BR-15)."""
    from app.services.deneme.oturumlar import yonetici

    yonetici.temizle()


def zamanlayici_olustur(saat: int) -> BackgroundScheduler:
    """Her gün CLEANUP_HOUR saatinde (UTC) temizlik görevini çalıştıran zamanlayıcı (FR-23, Y-20)."""
    zamanlayici = BackgroundScheduler(timezone="UTC")
    zamanlayici.add_job(temizlik_gorevi, CronTrigger(hour=saat, minute=0, timezone="UTC"), id="temizlik",
                        coalesce=True, max_instances=1)
    # BR-15: 30 dakika işlem yapılmayan deneme oturumları dakikada bir silinir.
    zamanlayici.add_job(deneme_temizligi, IntervalTrigger(minutes=1), id="deneme-temizlik", coalesce=True,
                        max_instances=1)
    return zamanlayici


def create_app(zamanlayici: bool = True) -> FastAPI:
    """zamanlayici False ise günlük temizlik başlatılmaz; testler temizliği doğrudan çağırır."""
    ayarlar = get_settings()
    loglamayi_ayarla(ayarlar.log_level)

    @asynccontextmanager
    async def yasam_dongusu(_: FastAPI) -> AsyncIterator[None]:
        gorev = zamanlayici_olustur(ayarlar.cleanup_hour) if zamanlayici else None
        if gorev:
            gorev.start()
        try:
            yield
        finally:
            if gorev:
                gorev.shutdown(wait=False)

    # API belgesi /api altında sunulur; böylece nginx üzerinden de açılır. Gizli bilgi içermez.
    app = FastAPI(title="RAGMimar API", version="1.0.0", docs_url="/api/docs", redoc_url=None,
                  openapi_url="/api/openapi.json", lifespan=yasam_dongusu)
    hata_yakalayicilari_ekle(app)
    for modul in (health, admin, projects, schema, catalog, presets, codegen, deneme):
        app.include_router(modul.router, prefix="/api")
    app.add_middleware(MaskeliErisimLogu)
    return app


app = create_app()

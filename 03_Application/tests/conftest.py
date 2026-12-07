"""Ortak test ayarları ve fikstürler.

- Backend paketi (src/backend) import yoluna eklenir.
- Testler hiçbir zaman geliştirme veritabanına dokunmaz: DATABASE_URL her zaman TEST_DATABASE_URL olur.
- Birim testleri veritabanı istemez. Entegrasyon testleri `db` fikstürüyle temiz tablolarla başlar.
- `saat` fikstürü uygulamanın tek saat kaynağı olan `app.clock.now` fonksiyonunu sabitler.
"""
import os
import secrets
import sys
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

UYGULAMA_KLASORU = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(UYGULAMA_KLASORU / "src" / "backend"))

TEST_DB_VARSAYILAN = "postgresql+psycopg://ragmimar:ragmimar@localhost:5433/ragmimar_test"
os.environ.setdefault("TEST_DATABASE_URL", TEST_DB_VARSAYILAN)
os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]
# İmza anahtarı her test oturumunda rastgele üretilir; repoda sabit bir gizli değer bulunmaz.
os.environ.setdefault("JWT_SECRET", secrets.token_urlsafe(48))
os.environ.setdefault("LOG_LEVEL", "INFO")
# CR-01: testler hiçbir zaman gerçek deneme sağlayıcısına istek atmaz (GELISTIRME.md 15.3).
os.environ["DENEME_SAGLAYICI"] = "sahte"


@pytest.fixture(autouse=True)
def _test_case_id_kaydet(request: pytest.FixtureRequest, record_property) -> None:
    """tc işaretli testlerin ID'sini JUnit XML'e yazar; yürütme kaydı bu alandan doldurulur."""
    isaret = request.node.get_closest_marker("tc")
    if isaret:
        for test_id in isaret.args:
            record_property("tc", test_id)


@pytest.fixture
def uygulama():
    """Her test için yeni bir FastAPI uygulaması; teste özel route eklenebilir."""
    from app.main import create_app

    return create_app(zamanlayici=False)


@pytest.fixture
def istemci(uygulama):
    """Beklenmeyen hatalarda istisna fırlatmak yerine 500 yanıtını döndüren test istemcisi."""
    from fastapi.testclient import TestClient

    with TestClient(uygulama, raise_server_exceptions=False) as istemci:
        yield istemci


class Saat:
    """Sabit saat. `ayarla` ile zaman verilir, `ilerlet` ile ileri alınır."""

    def __init__(self, baslangic: datetime) -> None:
        self.simdi = baslangic

    def ayarla(self, zaman: datetime) -> None:
        self.simdi = zaman

    def ilerlet(self, **sure: float) -> None:
        self.simdi += timedelta(**sure)

    def __call__(self) -> datetime:
        return self.simdi


@pytest.fixture
def saat(monkeypatch: pytest.MonkeyPatch) -> Saat:
    from app import clock

    sabit = Saat(datetime(2026, 12, 6, 12, 0, 0, tzinfo=UTC))
    monkeypatch.setattr(clock, "now", sabit)
    return sabit


def _veritabanini_hazirla(url: str) -> None:
    """Test veritabanı yoksa oluşturur ve göçleri uygular."""
    import psycopg
    from sqlalchemy.engine import make_url

    adres = make_url(url)
    try:
        with psycopg.connect(host=adres.host, port=adres.port, user=adres.username, password=adres.password,
                             dbname="postgres", autocommit=True, connect_timeout=5) as baglanti:
            var = baglanti.execute("SELECT 1 FROM pg_database WHERE datname = %s", (adres.database,)).fetchone()
            if not var:
                baglanti.execute(f'CREATE DATABASE "{adres.database}"')
    except psycopg.OperationalError as hata:
        pytest.fail(
            "Entegrasyon testleri için PostgreSQL'e bağlanılamadı. 03_Application klasöründe "
            f"'docker compose up -d db' çalıştırın veya TEST_DATABASE_URL ayarlayın. Hata: {type(hata).__name__}",
            pytrace=False,
        )

    from app.cli import migrate

    migrate(None)


@pytest.fixture(scope="session")
def test_veritabani():
    from app.db import get_engine

    _veritabanini_hazirla(os.environ["TEST_DATABASE_URL"])
    motor = get_engine()
    yield motor
    motor.dispose()


@pytest.fixture
def db(test_veritabani) -> Iterator:
    """Bütün tabloları boşaltılmış veritabanında açık bir oturum."""
    from sqlalchemy import text

    from app.db import get_sessionmaker
    from app.models import Base

    tablolar = ", ".join(tablo.name for tablo in Base.metadata.sorted_tables)
    with test_veritabani.begin() as baglanti:
        baglanti.execute(text(f"TRUNCATE TABLE {tablolar} RESTART IDENTITY CASCADE"))
    oturum = get_sessionmaker()()
    try:
        yield oturum
    finally:
        oturum.rollback()
        oturum.close()

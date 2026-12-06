"""SQLAlchemy motoru ve istek başına veritabanı oturumu."""
from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import get_settings

# Veritabanına ulaşılamadığında isteğin uzun süre asılı kalmaması için (NFR-08, 503).
BAGLANTI_ZAMAN_ASIMI_SN = 5


def motor_olustur(url: str) -> Engine:
    return create_engine(
        url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": BAGLANTI_ZAMAN_ASIMI_SN},
    )


@lru_cache
def get_engine() -> Engine:
    return motor_olustur(get_settings().database_url)


@lru_cache
def get_sessionmaker() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(), autoflush=False, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    """FastAPI bağımlılığı: istek boyunca açık kalan oturum. Hata olursa işlem geri alınır."""
    oturum = get_sessionmaker()()
    try:
        yield oturum
    except Exception:
        oturum.rollback()
        raise
    finally:
        oturum.close()

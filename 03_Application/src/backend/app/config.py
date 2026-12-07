"""Ortam değişkenlerinden okunan uygulama ayarları.

Ayarlar ilk kullanıldıklarında okunur. Böylece `python -m app.cli --help` gibi komutlar
ortam değişkeni olmadan da çalışır.
"""
from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=None, extra="ignore")

    database_url: str = Field(description="SQLAlchemy bağlantı adresi, örnek: postgresql+psycopg://...")
    jwt_secret: str = Field(min_length=32, description="Yönetici JWT imza anahtarı (HS256)")
    cleanup_hour: int = Field(default=3, ge=0, le=23, description="Günlük temizlik görevinin saati (Y-20)")
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    # CR-01: testlerde "sahte" verilir, gerçek sağlayıcıya hiç istek gitmez (GELISTIRME.md 15.3).
    deneme_saglayici: Literal["gercek", "sahte"] = "gercek"


@lru_cache
def get_settings() -> Settings:
    return Settings()

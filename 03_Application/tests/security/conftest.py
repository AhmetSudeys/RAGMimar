"""Güvenlik testleri (TC-SEC): uygulama süreç içinde, TEST_DATABASE_URL'deki PostgreSQL ile çalışır.

Yalnızca ekibin kendi ortamında çalıştırılır (GELISTIRME.md bölüm 10). Fikstürler entegrasyon testleriyle ortaktır.
"""
from sqlalchemy import text

from tests.integration.conftest import *  # noqa: F403  api, proje_olustur, sema_kaydet, yonetici, yetki


def veritabani_dokumu(db) -> str:
    """Bütün tabloların bütün satırları tek metin olarak; belirteç ve parola taraması için."""
    from app.models import Base

    db.commit()
    # Tablo adları kullanıcıdan değil, modellerden gelir.
    sorgu = "SELECT row_to_json(t)::text FROM {} t"
    return "\n".join(satir for tablo in Base.metadata.sorted_tables
                     for satir in db.scalars(text(sorgu.format(tablo.name))))  # noqa: S608

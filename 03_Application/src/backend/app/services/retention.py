"""Proje saklama süresi ve temizlik (BR-10, FR-23, Y-07, Y-08, Y-20).

- Bir proje son değişiklikten 30 x 24 saat sonra erişilemez olur (404), temizlikten önce de.
- Kalan gün = 30 - geçen tam gün sayısı (Y-07). 10 gün önce değişen projede 20.
- Son değişiklik zamanını yalnızca değişiklik yapan işlemler günceller (Y-08); görüntüleme güncellemez.
- Temizlik görevi süresi dolan projeleri bütün ilişkili kayıtlarıyla siler. Şema sürümleri, bulgular ve
  üretilen dosyalar veritabanındaki ON DELETE CASCADE ile birlikte silinir.

Saat yalnızca `app.clock.now()` üzerinden okunur; testler bu fonksiyonu sabitler.
"""
import logging
from datetime import datetime, timedelta

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app import clock
from app.models import Project

SAKLAMA_GUN = 30
SAKLAMA_SURESI = timedelta(days=SAKLAMA_GUN)

log = logging.getLogger("ragmimar.retention")


def remaining_days(last_modified_at: datetime, simdi: datetime | None = None) -> int:
    """Kalan saklama süresi, gün. Süresi dolmuş projede 0 veya daha küçük olur."""
    gecen = (simdi or clock.now()) - last_modified_at
    return SAKLAMA_GUN - gecen.days


def is_expired(last_modified_at: datetime, simdi: datetime | None = None) -> bool:
    """30 x 24 saat dolduysa True. Tam sınırda (30 g 00 sa 00 dk) süre dolmuş sayılır."""
    return (simdi or clock.now()) - last_modified_at >= SAKLAMA_SURESI


def touch(proje: Project) -> None:
    """Değişiklik yapan işlemlerde son değişiklik zamanını şimdiye çeker (Y-08)."""
    proje.last_modified_at = clock.now()


def cleanup(oturum: Session) -> int:
    """Süresi dolan projeleri siler ve commit eder. Silinen proje sayısını döndürür."""
    sinir = clock.now() - SAKLAMA_SURESI
    sonuc = oturum.execute(delete(Project).where(Project.last_modified_at <= sinir))
    oturum.commit()
    silinen = sonuc.rowcount or 0
    log.info("Temizlik: %d proje silindi", silinen)
    return silinen

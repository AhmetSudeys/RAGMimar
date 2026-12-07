"""Deneme oturumları (BR-15, NFR-13).

Oturumlar api sürecinin belleğinde tutulur; bu yüzden api tek Uvicorn işçisiyle çalışır.
- Aynı anda en fazla 3 açık oturum; HATA veya KAPANDI durumundaki oturumlar sayılmaz.
- Bir projede en fazla 1 oturum: yeni oturum aynı projenin eski oturumunu kapatır.
- 30 dakika işlem yapılmayan oturum kapatılır (zamanlayıcı dakikada bir temizler; erişimde de kontrol edilir).
- Kapatılan oturumun anahtarları, hattı (indeks ve parçalar) bellekten silinir.
Saat yalnızca app.clock.now() üzerinden okunur.
"""
import logging
import secrets
import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from app import clock
from app.services.deneme import saglayicilar

EN_FAZLA_OTURUM = 3
BOSTA_KALMA = timedelta(minutes=30)
DOLU_MESAJI = "Deneme alanı şu anda dolu, birkaç dakika sonra tekrar deneyin"
BEKLENMEYEN_MESAJ = "Kurulum sırasında beklenmeyen bir hata oluştu."

HAZIRLANIYOR = "HAZIRLANIYOR"
HAZIR = "HAZIR"
HATA = "HATA"
KAPANDI = "KAPANDI"

log = logging.getLogger("ragmimar.deneme")


class DenemeDolu(Exception):
    """BR-15: aynı anda açık oturum sınırı aşıldı."""


@dataclass
class Oturum:
    kimlik: str
    proje_id: int
    surum_no: int
    son_islem: datetime
    anahtarlar: dict[str, str] = field(repr=False)
    bilgiler: list[str] = field(default_factory=list)
    durum: str = HAZIRLANIYOR
    adim: str | None = None
    hata: str | None = None
    parca_sayisi: int = 0
    hat: Any = field(default=None, repr=False)

    def bellegi_temizle(self) -> None:
        """Anahtarları ve hattı bellekten siler (NFR-13, BR-15)."""
        self.anahtarlar.clear()
        self.hat = None


class OturumYoneticisi:
    def __init__(self, en_fazla: int = EN_FAZLA_OTURUM, bosta: timedelta = BOSTA_KALMA) -> None:
        self.en_fazla = en_fazla
        self.bosta = bosta
        self._oturumlar: dict[str, Oturum] = {}
        self._kilit = threading.RLock()
        self._havuz = ThreadPoolExecutor(max_workers=en_fazla, thread_name_prefix="deneme")

    def _suresi_doldu(self, oturum: Oturum, simdi: datetime) -> bool:
        return simdi - oturum.son_islem >= self.bosta

    def _aktif_sayisi(self) -> int:
        return sum(1 for o in self._oturumlar.values() if o.durum in (HAZIRLANIYOR, HAZIR))

    def ac(self, proje_id: int, surum_no: int, anahtarlar: dict[str, str], bilgiler: list[str]) -> Oturum:
        with self._kilit:
            self.temizle()
            for eski in [o for o in self._oturumlar.values() if o.proje_id == proje_id]:
                self._kapat(eski)
            if self._aktif_sayisi() >= self.en_fazla:
                raise DenemeDolu(DOLU_MESAJI)
            oturum = Oturum(secrets.token_urlsafe(32), proje_id, surum_no, clock.now(), dict(anahtarlar), bilgiler)
            self._oturumlar[oturum.kimlik] = oturum
            return oturum

    def baslat(self, oturum: Oturum, kurulum: Callable[[Oturum], Any]) -> None:
        """Kurulumu arka planda başlatır."""
        self._havuz.submit(self._kur, oturum, kurulum)

    def _kur(self, oturum: Oturum, kurulum: Callable[[Oturum], Any]) -> None:
        try:
            hat, parca_sayisi = kurulum(oturum)
        except saglayicilar.YetkisizAnahtar:
            self._hataya_gec(oturum, saglayicilar.YETKISIZ_MESAJI)
            return
        except Exception as hata:  # noqa: BLE001 - mesaj anahtar içerebilir; yalnızca türü loglanır (NFR-13)
            log.error("Deneme kurulumu başarısız: %s", type(hata).__name__)
            self._hataya_gec(oturum, BEKLENMEYEN_MESAJ)
            return
        with self._kilit:
            if oturum.durum == HAZIRLANIYOR:
                oturum.hat, oturum.parca_sayisi, oturum.durum = hat, parca_sayisi, HAZIR

    def _hataya_gec(self, oturum: Oturum, mesaj: str) -> None:
        """FR-27: anahtar reddedilirse mesaj gösterilir ve oturum kapanır; durum okunabilsin diye kayıt kalır."""
        with self._kilit:
            oturum.bellegi_temizle()
            oturum.durum, oturum.hata = HATA, mesaj

    def getir(self, kimlik: str, proje_id: int) -> Oturum | None:
        """Oturumu döndürür ve son işlem zamanını yeniler; yoksa, başka projenin veya süresi dolmuşsa None."""
        with self._kilit:
            oturum = self._oturumlar.get(kimlik)
            if oturum is None or oturum.proje_id != proje_id:
                return None
            if self._suresi_doldu(oturum, clock.now()):
                self._kapat(oturum)
                return None
            oturum.son_islem = clock.now()
            return oturum

    def _kapat(self, oturum: Oturum) -> None:
        oturum.bellegi_temizle()
        oturum.durum = KAPANDI
        self._oturumlar.pop(oturum.kimlik, None)

    def kapat(self, kimlik: str, proje_id: int) -> bool:
        with self._kilit:
            oturum = self._oturumlar.get(kimlik)
            if oturum is None or oturum.proje_id != proje_id:
                return False
            self._kapat(oturum)
            return True

    def temizle(self) -> int:
        """30 dakika işlem yapılmamış oturumları kapatır; kapatılan sayıyı döndürür."""
        with self._kilit:
            simdi = clock.now()
            eskiler = [o for o in self._oturumlar.values() if self._suresi_doldu(o, simdi)]
            for oturum in eskiler:
                self._kapat(oturum)
            return len(eskiler)

    def hepsini_kapat(self) -> None:
        with self._kilit:
            for oturum in list(self._oturumlar.values()):
                self._kapat(oturum)


yonetici = OturumYoneticisi()

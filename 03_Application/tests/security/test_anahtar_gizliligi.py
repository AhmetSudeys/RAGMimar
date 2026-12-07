"""NFR-13 anahtar gizliliği (CR-01): deneme anahtarı log, veritabanı, disk ve yanıtlarda bulunmaz.

Bilinen bir anahtar değeriyle oturum açılır, soru sorulur, oturum kapatılır. Ardından yakalanan bütün loglar,
veritabanının bütün tabloları, sistemin geçici klasöründe test sırasında oluşan veya değişen dosyalar ve bütün
yanıtlar bu değer için taranır; 0 eşleşme beklenir. Ayrıca sağlayıcı 401 taklidinde de değer hiçbir yere sızmaz.
"""
import logging
import tempfile
import time
from pathlib import Path

import pytest

from tests.integration.conftest import deneme_ac, durum_bekle
from tests.security.conftest import veritabani_dokumu

pytestmark = pytest.mark.security

ANAHTAR = "sk-nfr13-bilinen-deneme-anahtari-7f3a9c"
GECERSIZ = "gecersiz-nfr13-reddedilen-anahtar-4b2e"


def _degisen_dosyalar(baslangic: float) -> list[Path]:
    """Test başladıktan sonra geçici klasörde oluşan veya değişen dosyalar (en fazla 2 düzey)."""
    kok = Path(tempfile.gettempdir())
    adaylar = list(kok.glob("*")) + list(kok.glob("*/*"))
    sonuc = []
    for yol in adaylar:
        try:
            if yol.is_file() and yol.stat().st_mtime >= baslangic and yol.stat().st_size < 50_000_000:
                sonuc.append(yol)
        except OSError:
            continue
    return sonuc


@pytest.mark.tc("TC-SEC-10")
def test_anahtar_hicbir_yerde_bulunmaz(api, db, deneme_projesi, caplog):
    baslangic = time.time() - 1
    yanitlar = []
    with caplog.at_level(logging.DEBUG):
        belirtec = deneme_projesi()
        acilis = deneme_ac(api, belirtec, anahtar=ANAHTAR)
        oturum = acilis.json()["oturum"]
        durum = durum_bekle(api, belirtec, oturum)
        assert durum["durum"] == "HAZIR"
        soru = api.post(f"/api/p/{belirtec}/deneme/{oturum}/soru", json={"soru": "Akvaryum suyu ne zaman değişir?"})
        kapat = api.delete(f"/api/p/{belirtec}/deneme/{oturum}")
        yanitlar += [acilis.text, str(durum), soru.text, kapat.text]

        reddedilen = deneme_ac(api, belirtec, anahtar=GECERSIZ)
        hata = durum_bekle(api, belirtec, reddedilen.json()["oturum"])
        assert hata["durum"] == "HATA"
        yanitlar += [reddedilen.text, str(hata)]

    dokum = veritabani_dokumu(db)
    for deger in (ANAHTAR, GECERSIZ):
        assert deger not in caplog.text, "anahtar logda"
        assert deger not in dokum, "anahtar veritabanında"
        assert not any(deger in y for y in yanitlar), "anahtar yanıtta"
        for dosya in _degisen_dosyalar(baslangic):
            try:
                assert deger.encode() not in dosya.read_bytes(), f"anahtar diskte: {dosya.name}"
            except OSError:
                continue

    from app.services.deneme.oturumlar import yonetici

    assert all(not o.anahtarlar for o in yonetici._oturumlar.values())

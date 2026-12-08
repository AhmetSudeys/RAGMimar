"""Deneme uygunluğu (BR-14, FR-24, FR-26).

- Proje GEÇERLİ veya KOD_ÜRETİLDİ durumunda olmalı (FR-24).
- N3 ve N7'nin dağıtımı api olmalı; N6 boş ya da api olmalı. Yerel model içeren şema denenemez.
- N4 yerel bir depo ise deneme bellek içi FAISS ile çalışır ve bu bilgi gösterilir; N4 api ise deneme desteklenmez.
- Deneme hattı yalnızca saglayicilar.IZINLI_SINIFLAR içindeki sınıflarla çalışır.
- Gerekli anahtarlar N3, N6 ve N7'nin env_vars listelerinin birleşimidir; N4 FAISS'e döndüğü için onun
  değişkenleri istenmez (Y-28).
- OpenRouter seçeneği: OpenRouter'da karşılığı olan N3 ve N7 için kendi anahtarı yerine tek OPENROUTER_API_KEY
  yeter. openrouter_anahtarlari bu durumda istenecek listedir; seçenek yoksa boştur.
"""
from collections.abc import Mapping
from dataclasses import dataclass, field

from app.services import openrouter
from app.services.deneme.saglayicilar import EMBEDDING, LLM, RERANKER, DenemeBileseni, desteklenen_sinif
from app.services.rules import DUGUM_ADLARI, GECERLI, KOD_URETILDI

API = "api"
YEREL_MODEL_MESAJI = ("Bu şema yerel model içerdiği için deneme alanında çalıştırılamaz. "
                      "ZIP'i indirip kendi bilgisayarınızda çalıştırın.")
FAISS_BILGISI = "Deneme sırasında bellek içi FAISS kullanılacak."
MODEL_DUGUMLERI = {"N3": EMBEDDING, "N6": RERANKER, "N7": LLM}


@dataclass
class Uygunluk:
    uygun: bool
    nedenler: list[str] = field(default_factory=list)
    bilgiler: list[str] = field(default_factory=list)
    gerekli_anahtarlar: list[str] = field(default_factory=list)
    openrouter_anahtarlari: list[str] = field(default_factory=list)


def _model_nedenleri(bilesenler: Mapping[str, DenemeBileseni | None]) -> tuple[list[str], bool]:
    """N3, N6 ve N7 için nedenler ve yerel model olup olmadığı."""
    nedenler, yerel_var = [], False
    for dugum, tur in MODEL_DUGUMLERI.items():
        b = bilesenler.get(dugum)
        if b is None:
            if dugum != "N6":
                nedenler.append(f"{dugum} ({DUGUM_ADLARI[dugum]}) seçilmemiş.")
            continue
        if b.deployment != API:
            yerel_var = True
            nedenler.append(f"{dugum} ({DUGUM_ADLARI[dugum]}) '{b.ad}' yerel çalışan bir model.")
        elif not desteklenen_sinif(b.sinif, tur):
            nedenler.append(f"{dugum} ({DUGUM_ADLARI[dugum]}) '{b.ad}' deneme alanında desteklenmiyor.")
    return nedenler, yerel_var


def evaluate(bilesenler: Mapping[str, DenemeBileseni | None], proje_durumu: str) -> Uygunluk:
    """BR-14 ve FR-24. Her ihlal ayrı bir neden olarak döner."""
    nedenler, yerel_var = _model_nedenleri(bilesenler)
    if yerel_var:
        nedenler.insert(0, YEREL_MODEL_MESAJI)
    bilgiler = []
    depo = bilesenler.get("N4")
    if depo is None:
        nedenler.append("N4 (Vektör Deposu) seçilmemiş.")
    elif depo.deployment == API:
        nedenler.append(f"N4 (Vektör Deposu) '{depo.ad}' api dağıtımlı; deneme alanında desteklenmez.")
    else:
        bilgiler.append(FAISS_BILGISI)
    if proje_durumu not in (GECERLI, KOD_URETILDI):
        nedenler.insert(0, f"Proje GEÇERLİ veya KOD_ÜRETİLDİ durumunda olmalı; şu an {proje_durumu}.")
    api_bilesenleri = [b for d in MODEL_DUGUMLERI if (b := bilesenler.get(d)) and b.deployment == API]
    gerekli = sorted({v for b in api_bilesenleri for v in b.env_vars})
    return Uygunluk(not nedenler, nedenler, bilgiler, gerekli, _openrouter_anahtarlari(api_bilesenleri, gerekli))


def _openrouter_anahtarlari(api_bilesenleri: list[DenemeBileseni], gerekli: list[str]) -> list[str]:
    """OpenRouter seçilirse istenecek anahtarlar; seçenek bir şey değiştirmiyorsa boş liste."""
    if not any(openrouter.model_adi(b.env_vars, b.model) for b in api_bilesenleri):
        return []
    liste = sorted({openrouter.ANAHTAR} | {v for b in api_bilesenleri
                                          if not openrouter.model_adi(b.env_vars, b.model) for v in b.env_vars})
    return [] if liste == gerekli else liste

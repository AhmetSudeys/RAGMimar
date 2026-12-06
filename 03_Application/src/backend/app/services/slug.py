"""Dosya adı slug'ı (FR-16, FR-21, Y-17, Y-24).

Türkçe karakterler ASCII karşılığına çevrilir, küçük harfe geçilir, boşluklar '-' olur, harf, rakam ve tire
dışındaki karakterler atılır, art arda tireler teke indirilir. Baştaki ve sondaki tireler atılır.
Sonuç boş kalırsa 'proje' kullanılır (Y-24): "!!!" adlı projenin ZIP'i 'proje_v1.zip' olur.
"""
import re
import unicodedata

BOS_SLUG = "proje"

# str.lower() "İ" harfini "i" + birleşik nokta yapar; bu yüzden çeviri küçük harfe geçmeden önce yapılır.
_TURKCE = str.maketrans("çÇğĞıİöÖşŞüÜ", "cCgGiIoOsSuU")
_BOSLUK = re.compile(r"\s+")
_IZINSIZ = re.compile(r"[^a-z0-9-]")
_TIRELER = re.compile(r"-{2,}")


def slugify(ad: str) -> str:
    """'Hukuk Asistanı' -> 'hukuk-asistani'."""
    metin = ad.translate(_TURKCE)
    # â, é gibi diğer aksanlı harfler temel harfe indirilir; ASCII olmayan geri kalan her şey atılır.
    metin = unicodedata.normalize("NFKD", metin).encode("ascii", "ignore").decode("ascii").lower()
    metin = _BOSLUK.sub("-", metin.strip())
    metin = _IZINSIZ.sub("", metin)
    metin = _TIRELER.sub("-", metin).strip("-")
    return metin or BOS_SLUG

"""Proje künyesi doğrulaması (FR-05, FR-06).

Kurallar SRS FR-05'teki gibidir:
- name 3-80 karakter, description 50-2000 karakter
- language tr, en veya multi (Y-04: "çok dilli" = multi)
- formats pdf, txt, md, html, docx kümesinden en az 1; tekrarlar atılır, sabit sırayla saklanır
- doc_count 1-1.000.000 tam sayı, avg_pages 1-500 tam sayı
- privacy düşük, orta veya yüksek

Bütün hatalar tek listede, alan bazında döner; API bunu 422 VALIDATION_ERROR'a çevirir.
"""
from collections.abc import Mapping
from typing import Any

from app.models import DILLER, FORMATLAR, GIZLILIK_SEVIYELERI

KURAL = "FR-05"
AD_MIN, AD_MAX = 3, 80
ACIKLAMA_MIN, ACIKLAMA_MAX = 50, 2000
DOC_COUNT_MIN, DOC_COUNT_MAX = 1, 1_000_000
AVG_PAGES_MIN, AVG_PAGES_MAX = 1, 500
ALANLAR = ("name", "description", "language", "formats", "doc_count", "avg_pages", "privacy")


def _hata(alan: str, mesaj: str, izin: str) -> dict[str, Any]:
    return {"field": alan, "rule": KURAL, "message": mesaj, "allowed": izin}


def _metin(deger: Any, alan: str, etiket: str, alt: int, ust: int) -> dict[str, Any] | None:
    izin = f"{alt}-{ust} karakter"
    if not isinstance(deger, str) or not deger.strip():
        return _hata(alan, f"{etiket} zorunludur ve {alt} ile {ust} karakter arasında olmalıdır.", izin)
    if not alt <= len(deger) <= ust:
        return _hata(alan, f"{etiket} en az {alt} karakter, en fazla {ust} karakter olmalıdır. Girilen: {len(deger)}.",
                     izin)
    return None


def _tam_sayi(deger: Any, alan: str, etiket: str, alt: int, ust: int, alt_metin: str, ust_metin: str):
    gecerli = isinstance(deger, int) and not isinstance(deger, bool) and alt <= deger <= ust
    if gecerli:
        return None
    return _hata(alan, f"{etiket} {alt_metin} ile {ust_metin} arasında bir tam sayı olmalıdır.",
                 f"{alt_metin}-{ust_metin}")


def _secim(deger: Any, alan: str, etiket: str, secenekler: tuple[str, ...]) -> dict[str, Any] | None:
    if isinstance(deger, str) and deger in secenekler:
        return None
    izin = ", ".join(secenekler)
    return _hata(alan, f"{etiket} şu değerlerden biri olmalıdır: {izin}.", izin)


def _formatlar(deger: Any) -> tuple[list[str] | None, dict[str, Any] | None]:
    izin = ", ".join(FORMATLAR)
    if not isinstance(deger, list) or not deger:
        return None, _hata("formats", f"En az bir doküman formatı seçilmelidir: {izin}.", izin)
    gecersiz = [f for f in deger if not isinstance(f, str) or f not in FORMATLAR]
    if gecersiz:
        return None, _hata("formats", f"Doküman formatları şu kümeden olmalıdır: {izin}.", izin)
    return [f for f in FORMATLAR if f in deger], None


def validate_kunye(govde: Mapping[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Künyeyi doğrular. Hata yoksa (temiz künye, []) döner; varsa ({}, hatalar).

    Temiz künyede formats tekrarsız ve sabit sıradadır. Tanımsız alanlar yok sayılır.
    """
    hatalar = [h for h in (
        _metin(govde.get("name"), "name", "Proje adı", AD_MIN, AD_MAX),
        _metin(govde.get("description"), "description", "Açıklama", ACIKLAMA_MIN, ACIKLAMA_MAX),
        _secim(govde.get("language"), "language", "İçerik dili", DILLER),
    ) if h]
    formatlar, format_hatasi = _formatlar(govde.get("formats"))
    if format_hatasi:
        hatalar.append(format_hatasi)
    hatalar += [h for h in (
        _tam_sayi(govde.get("doc_count"), "doc_count", "Tahmini doküman sayısı",
                  DOC_COUNT_MIN, DOC_COUNT_MAX, "1", "1.000.000"),
        _tam_sayi(govde.get("avg_pages"), "avg_pages", "Ortalama sayfa sayısı",
                  AVG_PAGES_MIN, AVG_PAGES_MAX, "1", "500"),
        _secim(govde.get("privacy"), "privacy", "Gizlilik seviyesi", GIZLILIK_SEVIYELERI),
    ) if h]
    if hatalar:
        return {}, hatalar
    temiz = {alan: govde[alan] for alan in ALANLAR}
    temiz["formats"] = formatlar
    return temiz, []

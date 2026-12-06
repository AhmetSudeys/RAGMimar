"""Tahmini vektör sayısı ve indeks boyutu (SRS 1.3, BR-02, BR-12, FR-20).

    V = doc_count * ceil(avg_pages * 500 / chunk_size)
    S = V * dimension * 4 bayt (float32)

Bütün hesaplar tam sayı aritmetiğiyle yapılır; ondalık sayı karşılaştırması yoktur (GELISTIRME.md bölüm 6.5).
GB değeri yalnızca gösterim içindir; 16 GB karşılaştırması yuvarlanmamış bayt değeriyle yapılır.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # Yalnızca tip ipucu; çalışma anında rules modülüne bağımlılık yoktur.
    from app.services.rules import Kunye, Sema

# A-01: 1 sayfa yaklaşık 500 token.
SAYFA_BASINA_TOKEN = 500
FLOAT32_BAYT = 4
GB_BAYT = 1_073_741_824
# BR-12: yerel vektör deposunda bu değerin aşılması Uyarı üretir (tam 16 GB).
YEREL_UYARI_SINIRI_BAYT = 16 * GB_BAYT

HESAPLANAMADI = "Hesaplanamadı: embedding ve vektör deposu seçin"
TAHMIN_ONEKI = "Tahmini indeks boyutu: "


def ceil_div(pay: int, payda: int) -> int:
    """Pozitif tam sayılar için yukarı yuvarlanmış bölme: ceil(a/b) = (a + b - 1) // b."""
    return (pay + payda - 1) // payda


def vector_count(doc_count: int, avg_pages: int, chunk_size: int) -> int:
    """Tahmini vektör sayısı V."""
    return doc_count * ceil_div(avg_pages * SAYFA_BASINA_TOKEN, chunk_size)


def index_size_bytes(v: int, dimension: int) -> int:
    """Tahmini indeks boyutu S, bayt cinsinden."""
    return v * dimension * FLOAT32_BAYT


def format_int(sayi: int) -> str:
    """Tam sayıyı Türkçe binlik ayırıcıyla yazar: 4194305 -> '4.194.305'."""
    return f"{sayi:,}".replace(",", ".")


def format_gb(bayt: int) -> str:
    """Bayt değerini iki ondalıklı, Türkçe ondalık virgüllü GB metnine çevirir: 819200000 -> '0,76 GB'.

    Yuvarlama tam sayılarla yapılır: yüzde birler basamağı en yakın değere, yarım değer yukarı.
    """
    yuzdelik = (bayt * 100 + GB_BAYT // 2) // GB_BAYT
    tam, kesir = divmod(yuzdelik, 100)
    return f"{format_int(tam)},{kesir:02d} GB"


@dataclass(frozen=True)
class Tahmin:
    """FR-20 depolama tahmini. Hesaplanamadığında sayısal alanlar None olur."""

    hesaplandi: bool
    v: int | None
    dimension: int | None
    bayt: int | None
    gb: str | None
    metin: str


def estimate(kunye: Kunye, sema: Sema) -> Tahmin:
    """Şema ekranında gösterilecek depolama tahmini. N3 veya N4 boşsa hesaplanamadı sonucu döner."""
    embedding = sema.nodes.get("N3")
    if embedding is None or sema.nodes.get("N4") is None:
        return Tahmin(False, None, None, None, None, HESAPLANAMADI)
    v = vector_count(kunye.doc_count, kunye.avg_pages, sema.params["chunk_size"])
    dimension = embedding.attributes["dimension"]
    bayt = index_size_bytes(v, dimension)
    gb = format_gb(bayt)
    return Tahmin(True, v, dimension, bayt, gb, TAHMIN_ONEKI + gb)

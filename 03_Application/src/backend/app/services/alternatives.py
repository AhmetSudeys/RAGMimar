"""Uyumlu alternatif listesi (FR-12, Y-02).

Bir düğüm için aynı düğüm türündeki aktif bileşenler tek tek o düğüme konur ve bütün kurallar çalıştırılır.
O düğümde hiç Kritik bulgu yoksa aday listeye girer. Başka düğümde doğan bulgular listeyi etkilemez.
Liste bir öneri değil, kısıt filtresidir: en fazla 5 aday, ada göre alfabetik.
Liste boşsa arayüz 'Uyumlu bileşen bulunamadı' mesajını gösterir.
"""
from collections.abc import Iterable

from app.services.rules import AKTIF, DUGUMLER, KRITIK, Bilesen, Kunye, Sema, evaluate

EN_FAZLA_ADAY = 5
BULUNAMADI = "Uyumlu bileşen bulunamadı"

# Türk alfabesi sırası; listede olmayan karakterler (rakam, boşluk, noktalama) bu harflerden önce gelir.
_ALFABE = "abcçdefgğhıijklmnoöpqrsştuüvwxyz"
_SIRA = {harf: i for i, harf in enumerate(_ALFABE)}


def _kucuk_harf(metin: str) -> str:
    """Türkçe kurala göre küçük harf: I -> ı, İ -> i."""
    return metin.replace("I", "ı").replace("İ", "i").lower()


def turkish_sort_key(ad: str) -> tuple[tuple[int, int], ...]:
    """Ada göre alfabetik sıralama anahtarı. 'Çapa' 'Cohere' sonrasında, 'Dense' öncesinde yer alır."""
    return tuple((1, _SIRA[c]) if c in _SIRA else (0, ord(c)) for c in _kucuk_harf(ad))


def _dugumde_kritik_yok(kunye: Kunye, sema: Sema, dugum: str) -> bool:
    return not any(b.node == dugum and b.severity == KRITIK for b in evaluate(kunye, sema).findings)


def compatible_alternatives(kunye: Kunye, sema: Sema, dugum: str, adaylar: Iterable[Bilesen]) -> list[Bilesen]:
    """dugum için uyumlu aktif bileşenleri döndürür (en fazla 5, ada göre alfabetik, eşitlikte id sırası).

    adaylar katalog kayıtlarıdır; farklı düğüm türündeki ve pasif kayıtlar elenir.
    """
    if dugum not in DUGUMLER:
        raise ValueError(f"Bilinmeyen düğüm: {dugum}")
    uygun = [
        aday for aday in adaylar
        if aday.node_type == dugum and aday.status == AKTIF
        and _dugumde_kritik_yok(kunye, sema.with_node(dugum, aday), dugum)
    ]
    uygun.sort(key=lambda b: (turkish_sort_key(b.name), b.id))
    return uygun[:EN_FAZLA_ADAY]

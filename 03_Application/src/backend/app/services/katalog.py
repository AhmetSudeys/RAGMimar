"""Katalog bileşeni doğrulaması (FR-17, FR-18, GELISTIRME.md 6.2).

- Zorunlu alanlar: name, node_type, attributes, deployment, langchain_class, pip_package; env_vars isteğe bağlı.
- attributes düğüm türüne göre tam olarak 6.2 tablosundaki alanları taşır.
- Sayısal alanlar pozitif tam sayı, dil listesi en az 1 eleman, pip paketi 'ad==sürüm' biçiminde.
- N1, N2 ve N5 bileşenleri yerel kaydedilir (Y-06).
Bütün hatalar tek listede, alan bazında döner; API bunu 422'ye çevirir.
"""
import re
from collections.abc import Mapping
from typing import Any

from app.models import BILESEN_DURUMLARI, DAGITIM_TURLERI, DILLER, DUGUMLER, FORMATLAR

KURAL = "FR-18"
OZELLIKLER = {
    "N1": ("formats",),
    "N2": ("splitter_kind",),
    "N3": ("languages", "dimension", "max_token", "model"),
    "N4": ("max_vectors", "max_dimension"),
    "N5": ("retriever_type",),
    "N6": ("languages", "model"),
    "N7": ("languages", "context_window", "model"),
}
TAM_SAYILAR = {"dimension", "max_token", "max_vectors", "max_dimension", "context_window"}
METINLER = {"splitter_kind", "model"}
RETRIEVER_TURLERI = ("dense", "sparse", "hybrid")
YEREL_DUGUMLER = ("N1", "N2", "N5")
PIP_BICIMI = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._\-\[\]]*==[0-9][A-Za-z0-9.\-+]*$")
SINIF_YOLU = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)+$")
ORTAM_DEGISKENI = re.compile(r"^[A-Z_][A-Z0-9_]*$")


def _hata(alan: str, mesaj: str, izin: str | None = None) -> dict[str, Any]:
    hata = {"field": alan, "rule": KURAL, "message": mesaj}
    if izin:
        hata["allowed"] = izin
    return hata


def _liste_hatasi(alan: str, deger: Any, kume: tuple[str, ...], etiket: str) -> dict[str, Any] | None:
    izin = ", ".join(kume)
    if not isinstance(deger, list) or not deger:
        return _hata(alan, f"{etiket} en az 1 eleman içermelidir.", izin)
    if any(not isinstance(e, str) or e not in kume for e in deger) or len(set(deger)) != len(deger):
        return _hata(alan, f"{etiket} şu değerlerden tekrarsız oluşmalıdır: {izin}.", izin)
    return None


def _tam_sayi_hatasi(alan: str, ad: str, deger: Any) -> dict[str, Any] | None:
    if isinstance(deger, int) and not isinstance(deger, bool) and deger > 0:
        return None
    return _hata(alan, f"{ad} pozitif bir tam sayı olmalıdır.")


def _ozellik_hatasi(ad: str, deger: Any) -> dict[str, Any] | None:
    alan = f"attributes.{ad}"
    if ad in TAM_SAYILAR:
        return _tam_sayi_hatasi(alan, ad, deger)
    if ad in METINLER:
        return None if isinstance(deger, str) and deger.strip() else _hata(alan, f"{ad} boş olamaz.")
    if ad in ("languages", "formats"):
        kume, etiket = (DILLER, "Dil listesi") if ad == "languages" else (FORMATLAR, "Format listesi")
        return _liste_hatasi(alan, deger, kume, etiket)
    if deger in RETRIEVER_TURLERI:
        return None
    return _hata(alan, "retriever_type dense, sparse veya hybrid olmalıdır.", ", ".join(RETRIEVER_TURLERI))


def _ozellik_hatalari(dugum: str, ozellikler: Any) -> list[dict[str, Any]]:
    beklenen = OZELLIKLER[dugum]
    if not isinstance(ozellikler, Mapping):
        return [_hata("attributes", f"attributes {', '.join(beklenen)} alanlarını içeren bir nesne olmalıdır.")]
    hatalar = [_hata(f"attributes.{a}", f"{dugum} bileşeninde {a} alanı kullanılmaz.")
               for a in ozellikler if a not in beklenen]
    for ad in beklenen:
        if ad not in ozellikler:
            hatalar.append(_hata(f"attributes.{ad}", f"{ad} zorunludur."))
        elif hata := _ozellik_hatasi(ad, ozellikler[ad]):
            hatalar.append(hata)
    return hatalar


def _ad_hatasi(govde: Mapping[str, Any]) -> dict[str, Any] | None:
    ad = govde.get("name")
    if isinstance(ad, str) and ad.strip() and len(ad) <= 120:
        return None
    return _hata("name", "Ad zorunludur ve en fazla 120 karakter olabilir.")


def _dagitim_hatasi(govde: Mapping[str, Any]) -> dict[str, Any] | None:
    if govde.get("deployment") not in DAGITIM_TURLERI:
        return _hata("deployment", "Dağıtım türü api veya yerel olmalıdır.", "api, yerel")
    if govde.get("node_type") in YEREL_DUGUMLER and govde["deployment"] != "yerel":
        return _hata("deployment", "N1, N2 ve N5 bileşenleri yerel kaydedilir (Y-06).", "yerel")
    return None


def _bicim_hatasi(govde: Mapping[str, Any], alan: str, desen: re.Pattern[str], mesaj: str,
                  izin: str | None = None) -> dict[str, Any] | None:
    deger = govde.get(alan)
    return None if isinstance(deger, str) and desen.match(deger) else _hata(alan, mesaj, izin)


def _ortam_hatasi(govde: Mapping[str, Any]) -> dict[str, Any] | None:
    degiskenler = govde.get("env_vars", [])
    if isinstance(degiskenler, list) and all(isinstance(d, str) and ORTAM_DEGISKENI.match(d) for d in degiskenler):
        return None
    return _hata("env_vars", "Ortam değişkeni adları büyük harf, rakam ve alt çizgiden oluşmalıdır.")


def _durum_hatasi(govde: Mapping[str, Any]) -> dict[str, Any] | None:
    if "status" not in govde or govde["status"] in BILESEN_DURUMLARI:
        return None
    return _hata("status", "Durum aktif veya pasif olmalıdır.", "aktif, pasif")


def _temel_hatalar(govde: Mapping[str, Any]) -> list[dict[str, Any]]:
    hatalar = (
        _ad_hatasi(govde),
        _dagitim_hatasi(govde),
        _bicim_hatasi(govde, "langchain_class", SINIF_YOLU,
                      "LangChain sınıf yolu 'paket.modul.Sinif' biçiminde olmalıdır."),
        _bicim_hatasi(govde, "pip_package", PIP_BICIMI, "Pip paketi 'ad==sürüm' biçiminde olmalıdır.", "ad==sürüm"),
        _ortam_hatasi(govde),
        _durum_hatasi(govde),
    )
    return [h for h in hatalar if h]


def validate_component(govde: Mapping[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Bileşen kaydını doğrular. Hata yoksa (temiz kayıt, []) döner; varsa ({}, hatalar)."""
    hatalar = _temel_hatalar(govde)
    dugum = govde.get("node_type")
    if dugum not in DUGUMLER:
        hatalar.append(_hata("node_type", "Düğüm türü N1-N7 değerlerinden biri olmalıdır.", ", ".join(DUGUMLER)))
    else:
        hatalar += _ozellik_hatalari(dugum, govde.get("attributes"))
    if hatalar:
        return {}, hatalar
    temiz = {alan: govde[alan] for alan in ("name", "node_type", "deployment", "langchain_class", "pip_package")}
    temiz["attributes"] = {a: govde["attributes"][a] for a in OZELLIKLER[dugum]}
    temiz["env_vars"] = list(govde.get("env_vars", []))
    if "status" in govde:
        temiz["status"] = govde["status"]
    return temiz, []

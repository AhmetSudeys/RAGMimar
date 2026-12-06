"""JSON dışa ve içe aktarma (FR-21, FR-22, BR-13, Y-12, Y-14).

Dosya biçimi (Y-14): sabit anahtar sırası, 2 boşluk girinti, ensure_ascii=False, UTF-8, sonda tek satır sonu.
Belirteç, zaman damgası ve sürüm geçmişi yazılmaz. Böylece dışa aktar, içe aktar, tekrar dışa aktar zinciri
bayt bazında aynı dosyayı verir.

İçe aktarma doğrulaması veritabanından bağımsızdır: katalog, kimlik -> düğüm türü eşlemesi olarak verilir.
"""
import json
from collections.abc import Mapping
from typing import Any

from app.services.kunye import ALANLAR as KUNYE_ALANLARI
from app.services.kunye import validate_kunye
from app.services.rules import DUGUMLER, validate_params
from app.services.slug import slugify

FORMAT_VERSION = 1
EN_FAZLA_BAYT = 1_048_576  # BR-13: 1 MiB
GECERSIZ_DOSYA = "Dosya geçerli bir RAGMimar şeması değil"
PARAMETRELER = ("chunk_size", "chunk_overlap", "top_k")
KURAL = "BR-13"


def export_filename(ad: str, surum: int) -> str:
    """FR-21: '<proje-adı-slug>_v<şema-sürümü>.json'."""
    return f"{slugify(ad)}_v{surum}.json"


def export_document(kunye: Mapping[str, Any], nodes: Mapping[str, Any], adlar: Mapping[int, str],
                    params: Mapping[str, Any]) -> bytes:
    """Dışa aktarma dosyasının baytları. adlar: bileşen kimliği -> katalogdaki ad."""
    dugumler: dict[str, Any] = {}
    for dugum in DUGUMLER:
        secim = nodes.get(dugum)
        dugumler[dugum] = None if secim is None else {
            "component_id": secim["component_id"], "component_name": adlar[secim["component_id"]]}
    belge = {
        "format_version": FORMAT_VERSION,
        "project": {alan: kunye[alan] for alan in KUNYE_ALANLARI},
        "schema": {"nodes": dugumler, "params": {p: params[p] for p in PARAMETRELER}},
    }
    return (json.dumps(belge, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _hata(alan: str, mesaj: str, **ek: Any) -> dict[str, Any]:
    return {"field": alan, "rule": KURAL, "message": mesaj, **ek}


def _cozumle(ham: bytes) -> tuple[Any, dict[str, Any] | None]:
    """UTF-8 ve JSON sözdizimi. Hata mesajı hatanın yerini içerir (AC-10.3)."""
    try:
        metin = ham.decode("utf-8")
    except UnicodeDecodeError as hata:
        return None, _hata("file", f"{GECERSIZ_DOSYA}: dosya UTF-8 kodlu değil (bayt {hata.start}).",
                           position=hata.start)
    try:
        return json.loads(metin), None
    except json.JSONDecodeError as hata:
        return None, _hata("file", f"{GECERSIZ_DOSYA}: satır {hata.lineno}, sütun {hata.colno}.",
                           line=hata.lineno, column=hata.colno)


def _yapi_hatalari(belge: Any) -> list[dict[str, Any]]:
    """Üst düzey yapı: nesneler, format_version ve bilinmeyen alanlar (test tasarımı H5)."""
    if not isinstance(belge, dict):
        return [_hata("file", f"{GECERSIZ_DOSYA}: kök bir JSON nesnesi olmalıdır.")]
    hatalar = []
    surum = belge.get("format_version")
    if isinstance(surum, bool) or surum != FORMAT_VERSION:
        hatalar.append(_hata("format_version", f"format_version 1 olmalıdır, dosyada: {surum!r}.", allowed="1"))
    beklenen = {"": {"format_version", "project", "schema"}, "schema": {"nodes", "params"}}
    for yol, anahtarlar in beklenen.items():
        nesne = belge.get(yol) if yol else belge
        if not isinstance(nesne, dict):
            hatalar.append(_hata(yol, f"{GECERSIZ_DOSYA}: '{yol}' bir nesne olmalıdır."))
            continue
        hatalar += [_hata(f"{yol}.{a}".lstrip("."), f"Bilinmeyen alan: {a}.") for a in nesne if a not in anahtarlar]
    if not isinstance(belge.get("project"), dict):
        hatalar.append(_hata("project", f"{GECERSIZ_DOSYA}: 'project' bir nesne olmalıdır."))
    return hatalar


def _secim_hatasi(dugum: str, secim: Any, katalog: Mapping[int, str]) -> dict[str, Any] | None:
    """Tek düğümün seçimi: tam sayı kimlik, katalogda var (aktif veya pasif) ve türü doğru olmalı."""
    kimlik = secim.get("component_id") if isinstance(secim, dict) else None
    if not isinstance(kimlik, int) or isinstance(kimlik, bool):
        return {"node": dugum, "rule": KURAL, "message": f"{dugum}: component_id tam sayı olmalıdır."}
    if kimlik not in katalog:
        return {"node": dugum, "rule": KURAL, "component_id": kimlik,
                "message": f"{dugum} düğümündeki {kimlik} kimlikli bileşen katalogda bulunamadı."}
    if katalog[kimlik] != dugum:
        return {"node": dugum, "rule": KURAL, "component_id": kimlik,
                "message": f"{dugum}: {kimlik} kimlikli bileşen bir {katalog[kimlik]} bileşeni."}
    return None


def _dugum_hatalari(nodes: Any, katalog: Mapping[int, str]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Her düğüm null ya da katalogda bulunan, doğru türde bir bileşen olmalıdır."""
    if not isinstance(nodes, dict):
        return {}, [_hata("schema.nodes", f"{GECERSIZ_DOSYA}: 'schema.nodes' bir nesne olmalıdır.")]
    hatalar = [_hata(f"schema.nodes.{a}", f"Bilinmeyen düğüm: {a}.") for a in nodes if a not in DUGUMLER]
    temiz: dict[str, Any] = {}
    for dugum in DUGUMLER:
        secim = nodes.get(dugum)
        hata = None if secim is None else _secim_hatasi(dugum, secim, katalog)
        if hata:
            hatalar.append(hata)
        else:
            temiz[dugum] = None if secim is None else {"component_id": secim["component_id"]}
    return temiz, hatalar


def parse_import(ham: bytes, katalog: Mapping[int, str]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """İçe aktarma dosyasını doğrular (BR-13). Hata yoksa ({kunye, nodes, params}, []); varsa ({}, hatalar).

    Bütün hatalar tek listede toplanır. Boyut sınırı (413) çağıran tarafta kontrol edilir.
    """
    belge, hata = _cozumle(ham)
    if hata:
        return {}, [hata]
    hatalar = _yapi_hatalari(belge)
    if any(h["field"] in ("file", "", "schema", "project") for h in hatalar):
        return {}, hatalar
    kunye, kunye_hatalari = validate_kunye(belge["project"])
    hatalar += [{**h, "field": f"project.{h['field']}"} for h in kunye_hatalari]
    nodes, dugum_hatalari = _dugum_hatalari(belge["schema"].get("nodes"), katalog)
    hatalar += dugum_hatalari
    params = belge["schema"].get("params")
    if isinstance(params, dict):
        hatalar += [{**h, "field": f"schema.params.{h['field']}"} for h in validate_params(params)]
    else:
        hatalar.append(_hata("schema.params", f"{GECERSIZ_DOSYA}: 'schema.params' bir nesne olmalıdır."))
    if hatalar:
        return {}, hatalar
    return {"kunye": kunye, "nodes": nodes, "params": {p: params[p] for p in PARAMETRELER}}, []

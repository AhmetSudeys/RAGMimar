"""Kod Üretici çekirdeği (FR-14): şemadan 8 dosyalık paket üretir.

Saf fonksiyondur: dosya yazmaz, ağa veya veritabanına dokunmaz. Aynı girdi her zaman aynı çıktıyı verir (NFR-05).
"""
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from app.services import openrouter

KLASOR = Path(__file__).resolve().parent
CEKIRDEK_DOSYASI = KLASOR / "core_packages.txt"

DOSYALAR = ("README.md", "requirements.txt", "config.yaml", ".env.example", "Dockerfile",
            "rag/components.py", "rag/ingest.py", "rag/query.py")
_SABLONLAR = ("README.md.j2", "requirements.txt.j2", "config.yaml.j2", "env.example.j2", "Dockerfile.j2",
              "components.py.j2", "ingest.py.j2", "query.py.j2")
_DUGUMLER = ("N1", "N2", "N3", "N4", "N5", "N6", "N7")
_ZORUNLU = ("N1", "N2", "N3", "N4", "N5", "N7")

# Yükleyici sınıfı -> (uzantılar, yapıcı argümanları). Karma Yükleyici dördünü de kullanır.
_YUKLEYICILER = {
    "PyPDFLoader": ((".pdf",), {}),
    "TextLoader": ((".md", ".txt"), {"encoding": "utf-8"}),
    "Docx2txtLoader": ((".docx",), {}),
    "BSHTMLLoader": ((".html",), {"open_encoding": "utf-8"}),
}

_ortam = Environment(loader=FileSystemLoader(str(KLASOR / "templates")), undefined=StrictUndefined,
                     keep_trailing_newline=True, autoescape=False,  # noqa: S701 (kod ve metin üretilir, HTML değil)
                     trim_blocks=True, lstrip_blocks=True)
# json.dumps çıktısı hem geçerli Python hem geçerli YAML metin değeridir.
_ortam.filters["py"] = lambda deger: json.dumps(deger, ensure_ascii=False)
# Mermaid etiketinde çift tırnak sorun çıkarır.
_ortam.filters["etiket"] = lambda deger: str(deger).replace('"', "'")
# BUG-06: Markdown başlığı tek satırdır; addaki satır sonu başlığı bitirip yeni bir blok açmasın.
_ortam.filters["baslik"] = lambda deger: " ".join(str(deger).split())


def _dugum(kayit: Mapping[str, Any] | None) -> dict[str, Any] | None:
    if kayit is None:
        return None
    ozellikler = kayit["attributes"]
    sinif = kayit["langchain_class"]
    return {"ad": kayit["name"], "yol": sinif, "sinif": sinif.rsplit(".", 1)[-1],
            "model": ozellikler.get("model"), "dagitim": kayit["deployment"],
            "ozellikler": ozellikler, "env_vars": list(kayit["env_vars"]),
            "openrouter": openrouter.model_adi(kayit["env_vars"], ozellikler.get("model")),
            "yalniz_openrouter": openrouter.yalniz_openrouter(kayit["env_vars"])}


def _yukleyiciler(n1: Mapping[str, Any]) -> list[dict[str, Any]]:
    secili = list(_YUKLEYICILER) if n1["sinif"] == "DirectoryLoader" else [n1["sinif"]]
    return [{"sinif": s, "uzantilar": _YUKLEYICILER[s][0], "kwargs": _YUKLEYICILER[s][1]} for s in sorted(secili)]


def _arama(n5: Mapping[str, Any]) -> str:
    """dense -> similarity ya da mmr; sparse -> bm25; hybrid -> hybrid."""
    tur = n5["ozellikler"]["retriever_type"]
    if tur == "dense":
        return "mmr" if "MMR" in n5["ad"] else "similarity"
    return "bm25" if tur == "sparse" else "hybrid"


def _requirements(dugumler: Mapping[str, Any], ek: list[str]) -> str:
    satirlar = [d["paket"] for d in dugumler.values() if d] + ek
    satirlar += CEKIRDEK_DOSYASI.read_text(encoding="utf-8").split()
    adlar: dict[str, str] = {}
    for satir in satirlar:
        adlar.setdefault(satir.split("==")[0].lower(), satir)
    return "\n".join(adlar[ad] for ad in sorted(adlar))


def _dugumleri_kur(bilesenler: Mapping[str, Mapping[str, Any] | None]) -> dict[str, Any]:
    """Zorunlu düğümleri denetler, her kaydı şablonların kullandığı sözlüğe çevirir ve pip paketini ekler."""
    eksik = next((ad for ad in _ZORUNLU if bilesenler.get(ad) is None), None)
    if eksik:
        raise ValueError(f"{eksik} düğümü boş, kod üretilemez")
    dugumler: dict[str, Any] = {}
    for ad in _DUGUMLER:
        kayit = bilesenler.get(ad)
        dugumler[ad] = _dugum(kayit)
        if kayit is not None:
            dugumler[ad]["paket"] = kayit.get("pip_package")
    return dugumler


# BUG-05: torch'u çeken paketler; varsayılan PyPI torch'u CUDA paketleriyle birkaç GB indirir, CPU kaynağı yeter.
_TORCH_PAKETLERI = ("sentence-transformers", "torch")
_TORCH_CPU_KAYNAGI = "--extra-index-url https://download.pytorch.org/whl/cpu "


def _pip_secenegi(requirements: str) -> str:
    adlar = {satir.split("==")[0].lower() for satir in requirements.splitlines()}
    return _TORCH_CPU_KAYNAGI if adlar & set(_TORCH_PAKETLERI) else ""


# İlk çalıştırmada HuggingFace'ten indirilen yerel modeller; README'de kurulum notu verilir.
_HF_SINIFLARI = ("HuggingFaceEmbeddings", "HuggingFaceCrossEncoder")


def _yerel_modeller(dugumler: Mapping[str, Any], dolu: list[str]) -> dict[str, Any]:
    """README'deki "Yerel modeller" bölümü için Ollama modeli ve HuggingFace'ten indirilecek modeller."""
    n7 = dugumler["N7"]
    return {
        "ollama_modeli": n7["model"] if n7["sinif"] == "ChatOllama" else None,
        "hf_modelleri": [(ad, dugumler[ad]["model"]) for ad in dolu if dugumler[ad]["sinif"] in _HF_SINIFLARI],
    }


def _baglam(proje_adi: str, surum: int, dugumler: Mapping[str, Any], params: Mapping[str, int]) -> dict[str, Any]:
    """Şablonlara verilen değişkenler."""
    dolu = [ad for ad in _DUGUMLER if dugumler[ad]]
    arama = _arama(dugumler["N5"])
    env_vars = sorted({v for ad in dolu for v in dugumler[ad]["env_vars"]})
    openrouter_baglami = _openrouter(dugumler, env_vars)
    requirements = _requirements(dugumler, [openrouter.PAKET] if openrouter_baglami["openrouter_var"] else [])
    return {
        "proje_adi": proje_adi, "surum": surum, "params": dict(params), "n": dugumler,
        "dolu": dolu, "env_vars": env_vars, "arama": arama, **openrouter_baglami,
        "parca_dosyasi": arama in ("bm25", "hybrid"),
        "yukleyiciler": _yukleyiciler(dugumler["N1"]),
        "indeksleme": [ad for ad in dolu if ad in ("N1", "N2", "N3", "N4")],
        "sorgu": ["Soru"] + [ad for ad in dolu if ad in ("N3", "N4", "N5", "N6", "N7")],
        "requirements": requirements, "pip_secenegi": _pip_secenegi(requirements),
        **_yerel_modeller(dugumler, dolu),
    }


def _openrouter(dugumler: Mapping[str, Any], env_vars: list[str]) -> dict[str, bool]:
    """OpenRouter seçeneği (Y-32): N3, N6 veya N7'nin OpenRouter karşılığı varsa kod OpenRouter'a da bağlanabilir."""
    var = any(dugumler[ad] and dugumler[ad]["openrouter"] for ad in ("N3", "N6", "N7"))
    return {"openrouter_var": var, "openrouter_secenegi": var and openrouter.ANAHTAR not in env_vars}


def generate(proje_adi: str, surum: int, bilesenler: Mapping[str, Mapping[str, Any] | None],
             params: Mapping[str, int]) -> dict[str, str]:
    """Şemadan 8 dosyalık paketi üretir. DOSYALAR sırasıyla yol -> içerik döner."""
    baglam = _baglam(proje_adi, surum, _dugumleri_kur(bilesenler), params)
    return {yol: _ortam.get_template(sablon).render(**baglam) for yol, sablon in zip(DOSYALAR, _SABLONLAR, strict=True)}

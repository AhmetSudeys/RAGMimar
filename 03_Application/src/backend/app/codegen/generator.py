"""Kod Üretici çekirdeği (FR-14): şemadan 8 dosyalık paket üretir.

Saf fonksiyondur: dosya yazmaz, ağa veya veritabanına dokunmaz. Aynı girdi her zaman aynı çıktıyı verir (NFR-05).
"""
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, StrictUndefined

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


def _dugum(kayit: Mapping[str, Any] | None) -> dict[str, Any] | None:
    if kayit is None:
        return None
    ozellikler = kayit["attributes"]
    sinif = kayit["langchain_class"]
    return {"ad": kayit["name"], "yol": sinif, "sinif": sinif.rsplit(".", 1)[-1],
            "model": ozellikler.get("model"), "dagitim": kayit["deployment"],
            "ozellikler": ozellikler, "env_vars": list(kayit["env_vars"])}


def _yukleyiciler(n1: Mapping[str, Any]) -> list[dict[str, Any]]:
    secili = list(_YUKLEYICILER) if n1["sinif"] == "DirectoryLoader" else [n1["sinif"]]
    return [{"sinif": s, "uzantilar": _YUKLEYICILER[s][0], "kwargs": _YUKLEYICILER[s][1]} for s in sorted(secili)]


def _arama(n5: Mapping[str, Any]) -> str:
    """dense -> similarity ya da mmr; sparse -> bm25; hybrid -> hybrid."""
    tur = n5["ozellikler"]["retriever_type"]
    if tur == "dense":
        return "mmr" if "MMR" in n5["ad"] else "similarity"
    return "bm25" if tur == "sparse" else "hybrid"


def _requirements(dugumler: Mapping[str, Any]) -> str:
    satirlar = [d["paket"] for d in dugumler.values() if d]
    satirlar += CEKIRDEK_DOSYASI.read_text(encoding="utf-8").split()
    adlar: dict[str, str] = {}
    for satir in satirlar:
        adlar.setdefault(satir.split("==")[0].lower(), satir)
    return "\n".join(adlar[ad] for ad in sorted(adlar))


def generate(proje_adi: str, surum: int, bilesenler: Mapping[str, Mapping[str, Any] | None],
             params: Mapping[str, int]) -> dict[str, str]:
    """Şemadan 8 dosyalık paketi üretir. DOSYALAR sırasıyla yol -> içerik döner."""
    for ad in _ZORUNLU:
        if bilesenler.get(ad) is None:
            raise ValueError(f"{ad} düğümü boş, kod üretilemez")
    dugumler: dict[str, Any] = {ad: _dugum(bilesenler.get(ad)) for ad in _DUGUMLER}
    paketler = {ad: (bilesenler[ad] or {}).get("pip_package") for ad in _DUGUMLER}
    for ad, d in dugumler.items():
        if d:
            d["paket"] = paketler[ad]
    dolu = [ad for ad in _DUGUMLER if dugumler[ad]]
    env_vars = sorted({v for d in dugumler.values() if d for v in d["env_vars"]})
    arama = _arama(dugumler["N5"])
    baglam = {
        "proje_adi": proje_adi, "surum": surum, "params": dict(params), "n": dugumler,
        "dolu": dolu, "env_vars": env_vars, "arama": arama,
        "parca_dosyasi": arama in ("bm25", "hybrid"),
        "yukleyiciler": _yukleyiciler(dugumler["N1"]),
        "indeksleme": [ad for ad in dolu if ad in ("N1", "N2", "N3", "N4")],
        "sorgu": ["Soru"] + [ad for ad in dolu if ad in ("N3", "N4", "N5", "N6", "N7")],
        "requirements": _requirements(dugumler),
    }
    return {yol: _ortam.get_template(sablon).render(**baglam) for yol, sablon in zip(DOSYALAR, _SABLONLAR, strict=True)}

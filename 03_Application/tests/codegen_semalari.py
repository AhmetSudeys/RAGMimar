"""NFR-03 şema seti: 02_Test_Planning/Test_Data/nfr03_sema_seti.md kurallarıyla 30 deterministik şema.

Rastgelelik yoktur. Katalog değişirse set yeniden hesaplanır; GEÇERLİ olmayan şema AssertionError verir.
Hem testler hem tools/uretilen_paketleri_yaz.py kullanır (src/backend import yolunda olmalıdır).
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from app.seed.yukle import KATALOG_DOSYASI, SABLON_DOSYASI
from app.services.rules import DUGUMLER, GECERLI, Bilesen, Kunye, Sema, evaluate

SEMA_SAYISI = 30
CHUNK_LISTESI = (100, 256, 512, 1024, 2048)
TOP_K_LISTESI = (1, 5, 10, 50)
DIL_SIRASI = ("en", "multi", "tr")
SABLON_KUNYELERI = {  # nfr03_sema_seti.md "Seçim yöntemi" madde 1
    "Türkçe – Tamamen Yerel": ("tr", {"pdf", "docx"}, "yüksek"),
    "İngilizce – Bulut API": ("en", {"pdf"}, "düşük"),
    "Minimum – Hızlı Başlangıç": ("en", {"txt", "md"}, "düşük"),
}


@dataclass(frozen=True)
class SemaKaydi:
    ad: str
    kunye: Kunye
    sema: Sema
    kayitlar: dict[str, dict[str, Any] | None]  # generate() için catalog.json kayıtları
    params: dict[str, int]

    @property
    def anahtar(self) -> str:
        secim = tuple(b.id if b else None for b in (self.sema.nodes[d] for d in DUGUMLER))
        return f"{secim}{sorted(self.params.items())}"


def _json(yol):
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def _katalog():
    kayitlar = _json(KATALOG_DOSYASI)["bilesenler"]
    bilesenler = [Bilesen(id=i, name=k["name"], node_type=k["node_type"], attributes=k["attributes"],
                          deployment=k["deployment"], status=k["status"]) for i, k in enumerate(kayitlar, 1)]
    return kayitlar, bilesenler


def _kayit_sema(kayitlar, bilesenler, secim: dict[str, int | None], params) -> tuple[Sema, dict]:
    nodes = {d: (bilesenler[secim[d] - 1] if secim[d] else None) for d in DUGUMLER}
    return Sema(nodes=nodes, params=params), {d: (kayitlar[secim[d] - 1] if secim[d] else None) for d in DUGUMLER}


def _kunye(secili: list[Bilesen], formatlar: set[str]) -> Kunye:
    dil_listeleri = [set(b.attributes["languages"]) for b in secili if b.node_type in ("N3", "N6", "N7")]
    ortak = set.intersection(*dil_listeleri)
    dil = next(d for d in DIL_SIRASI if d in ortak)
    gizlilik = "yüksek" if all(b.deployment == "yerel" for b in secili) else "düşük"
    return Kunye(language=dil, formats=frozenset(formatlar), doc_count=1000, avg_pages=10, privacy=gizlilik)


def _chunk_size(i: int, max_token: int) -> int:
    istenen = CHUNK_LISTESI[(i - 4) % len(CHUNK_LISTESI)]
    return istenen if istenen <= max_token else max(c for c in CHUNK_LISTESI if c <= max_token)


def _top_k(i: int, chunk_size: int, pencere: int) -> int:
    istenen = TOP_K_LISTESI[(i - 4) % len(TOP_K_LISTESI)]
    uygun = [k for k in TOP_K_LISTESI if 4 * k * chunk_size <= 3 * pencere]  # BR-06 uyarısı çıkmasın
    return istenen if istenen in uygun else max(uygun)


def _secim(i: int, aktif: dict[str, list[int | None]], bilesenler: list[Bilesen]) -> dict[str, int | None]:
    secim = {d: aktif[d][(i - 4) % len(aktif[d])] for d in DUGUMLER}
    # BR-05: boyut uyumsuzsa N4 listede bir sonraki bileşene geçer
    boyut = bilesenler[secim["N3"] - 1].attributes["dimension"]
    sira = aktif["N4"].index(secim["N4"])
    while bilesenler[aktif["N4"][sira] - 1].attributes["max_dimension"] < boyut:
        sira = (sira + 1) % len(aktif["N4"])
    secim["N4"] = aktif["N4"][sira]
    return secim


def _dugum_sema(i: int, aktif, kayitlar, bilesenler) -> tuple[Kunye, Sema, dict]:
    secim = _secim(i, aktif, bilesenler)
    secili = [bilesenler[v - 1] for v in secim.values() if v]
    n1 = bilesenler[secim["N1"] - 1]
    chunk = _chunk_size(i, bilesenler[secim["N3"] - 1].attributes["max_token"])
    overlap = chunk // 2 if i % 7 == 0 else chunk // 10
    top_k = _top_k(i, chunk, bilesenler[secim["N7"] - 1].attributes["context_window"])
    params = {"chunk_size": chunk, "chunk_overlap": overlap, "top_k": top_k}
    sema, kay = _kayit_sema(kayitlar, bilesenler, secim, params)
    return _kunye(secili, set(n1.attributes["formats"])), sema, kay


def sema_seti() -> list[SemaKaydi]:
    kayitlar, bilesenler = _katalog()
    kimlik = {k["name"]: i for i, k in enumerate(kayitlar, 1)}
    sonuc: list[SemaKaydi] = []
    for sablon in _json(SABLON_DOSYASI)["sablonlar"]:
        dil, formatlar, gizlilik = SABLON_KUNYELERI[sablon["name"]]
        secim = {d: (kimlik[ad] if ad else None) for d, ad in sablon["nodes"].items()}
        sema, kay = _kayit_sema(kayitlar, bilesenler, secim, dict(sablon["params"]))
        kunye = Kunye(language=dil, formats=frozenset(formatlar), doc_count=1000, avg_pages=10, privacy=gizlilik)
        sonuc.append(SemaKaydi(f"{len(sonuc) + 1:02d}_sablon", kunye, sema, kay, dict(sablon["params"])))
    aktif: dict[str, list[int | None]] = {}
    for d in DUGUMLER:
        sirali = sorted((i for i, b in enumerate(bilesenler, 1) if b.node_type == d and b.status == "aktif"),
                        key=lambda i: bilesenler[i - 1].name)
        aktif[d] = [*sirali, None] if d == "N6" else sirali
    for i in range(4, SEMA_SAYISI + 1):
        kunye, sema, kay = _dugum_sema(i, aktif, kayitlar, bilesenler)
        sonuc.append(SemaKaydi(f"{i:02d}_sema", kunye, sema, kay, dict(sema.params)))
    return sonuc


def kapsam(seti: list[SemaKaydi]) -> dict[str, int]:
    """Her aktif bileşen adı için kaç şemada geçtiği."""
    _, bilesenler = _katalog()
    sayac = {f"{b.node_type} {b.name}": 0 for b in bilesenler if b.status == "aktif"}
    for s in seti:
        for d, b in s.sema.nodes.items():
            if b:
                sayac[f"{d} {b.name}"] += 1
    return sayac


def sema_seti_denetle(seti: list[SemaKaydi]) -> None:
    """Zorunlu koşullar (nfr03_sema_seti.md): 30 farklı, tam kapsam, 3 şablon, hepsi GEÇERLİ."""
    assert len(seti) == SEMA_SAYISI
    assert len({s.anahtar for s in seti}) == SEMA_SAYISI, "Aynı seçim ve parametreli şemalar var"
    assert len({s.ad for s in seti}) == SEMA_SAYISI
    eksik = [ad for ad, n in kapsam(seti).items() if n == 0]
    assert not eksik, f"Hiçbir şemada yer almayan bileşenler: {eksik}"
    for s in seti:
        sonuc = evaluate(s.kunye, s.sema)
        assert sonuc.status == GECERLI, f"{s.ad}: {sonuc.status} {[(b.rule_id, b.node) for b in sonuc.findings]}"

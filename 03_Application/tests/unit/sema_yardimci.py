"""Kural motoru birim testleri için künye, bileşen ve şema kurucuları.

Varsayılan şema eksiksiz ve uyumludur: bütün düğümler dolu ve yerel, bütün diller destekli, künye
yalnızca pdf içerir, gizlilik düşüktür. Bu şemada evaluate yalnızca BR-12 Bilgi bulgusu üretir.
Her test yalnızca denediği alanı değiştirir.

V değerini doğrudan ayarlamak için `v_kunye` kullanılır: avg_pages ve chunk_size 500 iken
ceil(avg_pages * 500 / 500) = avg_pages olduğundan V = doc_count * avg_pages olur.
"""
from typing import Any

from app.services.rules import Bilesen, Kunye, Sema

VARSAYILAN_PARAMS = {"chunk_size": 512, "chunk_overlap": 50, "top_k": 5}
TUM_DILLER = ["en", "multi", "tr"]

_VARSAYILAN_OZELLIKLER: dict[str, dict[str, Any]] = {
    "N1": {"formats": ["pdf", "txt", "md", "html", "docx"]},
    "N2": {"splitter_kind": "recursive"},
    "N3": {"languages": TUM_DILLER, "dimension": 1024, "max_token": 8192, "model": "test-embed"},
    "N4": {"max_vectors": 10_000_000, "max_dimension": 4096},
    "N5": {"retriever_type": "dense"},
    "N6": {"languages": TUM_DILLER, "model": "test-rerank"},
    "N7": {"languages": TUM_DILLER, "context_window": 128_000, "model": "test-llm"},
}


def kunye(**degisiklik: Any) -> Kunye:
    alanlar: dict[str, Any] = {
        "language": "tr",
        "formats": frozenset({"pdf"}),
        "doc_count": 1000,
        "avg_pages": 10,
        "privacy": "düşük",
    }
    alanlar.update(degisiklik)
    alanlar["formats"] = frozenset(alanlar["formats"])
    return Kunye(**alanlar)


def v_kunye(doc_count: int, avg_pages: int = 1, **degisiklik: Any) -> Kunye:
    """chunk_size 500 olan şemayla birlikte V = doc_count * avg_pages verir."""
    return kunye(doc_count=doc_count, avg_pages=avg_pages, **degisiklik)


_sayac = iter(range(1000, 100_000))


def bilesen(dugum: str, name: str | None = None, *, id: int | None = None, deployment: str = "yerel",
            status: str = "aktif", **ozellik: Any) -> Bilesen:
    """dugum türünde bileşen; verilen özellikler varsayılanların üzerine yazılır."""
    ozellikler = {**_VARSAYILAN_OZELLIKLER[dugum], **ozellik}
    return Bilesen(
        id=id if id is not None else next(_sayac),
        name=name or f"Test {dugum}",
        node_type=dugum,
        attributes=ozellikler,
        deployment=deployment,
        status=status,
    )


def sema(params: dict[str, Any] | None = None, **dugumler: Bilesen | None) -> Sema:
    """Varsayılan bileşenlerle dolu şema. N6=None gibi bir anahtar o düğümü boşaltır."""
    nodes: dict[str, Bilesen | None] = {d: bilesen(d) for d in _VARSAYILAN_OZELLIKLER}
    nodes.update(dugumler)
    return Sema(nodes=nodes, params={**VARSAYILAN_PARAMS, **(params or {})})


def bos_sema() -> Sema:
    return Sema(nodes=dict.fromkeys(_VARSAYILAN_OZELLIKLER), params=dict(VARSAYILAN_PARAMS))


def v_sema(**dugumler: Bilesen | None) -> Sema:
    """chunk_size 500 olan şema; v_kunye ile birlikte kullanılır."""
    return sema(params={"chunk_size": 500}, **dugumler)


def kurala_gore(bulgular, rule_id: str, node: str | None = None, severity: str | None = None):
    return [
        b for b in bulgular
        if b.rule_id == rule_id and (node is None or b.node == node) and (severity is None or b.severity == severity)
    ]

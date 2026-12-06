"""Sistem testleri: çalışan sisteme dışarıdan, kullanıcı gibi HTTP ile bağlanır (BASE_URL).

Uygulama kodu import edilmez. Her test kendi verisini oluşturur. Yönetici bilgileri ortam değişkenlerinden okunur,
repoya yazılmaz: RAGMIMAR_YONETICI_EPOSTA, RAGMIMAR_YONETICI_PAROLA ve kilitleme testi için ayrı bir hesap
RAGMIMAR_KILIT_EPOSTA, RAGMIMAR_KILIT_PAROLA.
"""
import os
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import httpx
import pytest

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8080")
TEST_VERISI = Path(__file__).resolve().parents[3] / "02_Test_Planning" / "Test_Data"
ACIKLAMA = "Mahkeme kararları ve mevzuat metinleri üzerinde soru cevap yapan kurum içi bir RAG asistanı."
HUKUK = {"name": "Hukuk Asistanı", "description": ACIKLAMA, "language": "tr", "formats": ["pdf", "docx"],
         "doc_count": 5000, "avg_pages": 20, "privacy": "yüksek"}
YEREL_SEMA = {"N1": "Karma Yükleyici", "N2": "Recursive Splitter, token tabanlı",
              "N3": "multilingual-e5-large (HuggingFace)", "N4": "Chroma", "N5": "Hibrit, BM25 ve benzerlik",
              "N6": "BGE Reranker v2 M3", "N7": "Qwen2.5 7B Instruct (Ollama)"}
VARSAYILAN_PARAMS = {"chunk_size": 512, "chunk_overlap": 50, "top_k": 5}


@pytest.fixture(scope="session")
def istemci() -> Iterator[httpx.Client]:
    with httpx.Client(base_url=BASE_URL, timeout=30) as c:
        try:
            c.get("/api/health")
        except httpx.TransportError:
            pytest.skip(f"{BASE_URL} adresinde çalışan sistem yok")
        yield c


@pytest.fixture(scope="session")
def katalog(istemci) -> dict[str, int]:
    """Bileşen adı -> kimlik (yalnızca aktifler, kullanıcının gördüğü liste)."""
    return {b["name"]: b["id"] for b in istemci.get("/api/catalog").json()}


@pytest.fixture
def proje(istemci) -> Iterator[Callable[..., str]]:
    """Künyeyle proje oluşturur, belirteci döndürür; test bitince projeyi siler."""
    belirtecler: list[str] = []

    def olustur(**degisiklik: Any) -> str:
        yanit = istemci.post("/api/projects", json={**HUKUK, **degisiklik})
        assert yanit.status_code == 201, yanit.text
        belirtecler.append(yanit.json()["token"])
        return belirtecler[-1]

    yield olustur
    for b in belirtecler:
        istemci.delete(f"/api/p/{b}")


@pytest.fixture
def kaydet(istemci, katalog) -> Callable[..., httpx.Response]:
    """Adlarla verilen seçimleri kaydeder; verilmeyen düğümler YEREL_SEMA'dan gelir."""

    def kaydet_(belirtec: str, params: dict[str, int] | None = None, **secimler: str | None) -> httpx.Response:
        adlar = {**YEREL_SEMA, **secimler}
        nodes = {d: None if ad is None else {"component_id": katalog[ad]} for d, ad in adlar.items()}
        return istemci.put(f"/api/p/{belirtec}/schema",
                           json={"nodes": nodes, "params": {**VARSAYILAN_PARAMS, **(params or {})}})

    return kaydet_


def ortam(ad: str) -> str:
    deger = os.environ.get(ad)
    if not deger:
        pytest.skip(f"{ad} ortam değişkeni tanımlı değil")
    return deger

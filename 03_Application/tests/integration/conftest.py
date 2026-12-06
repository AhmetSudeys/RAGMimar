"""Proje ve şema API'si entegrasyon testleri için fikstürler.

`api` fikstürü temiz veritabanına seed kataloğunu yükler ve test istemcisini döndürür. Bileşenler
kimlik yerine adla seçilir; `kimlik` fikstürü adı katalog kimliğine çevirir.
"""
from collections.abc import Callable
from typing import Any

import pytest
from sqlalchemy import select

UZUN_ACIKLAMA = "Mahkeme kararları ve mevzuat metinleri üzerinde soru cevap yapan kurum içi bir RAG asistanı."

# Test_Data/kunye_ornekleri.json içindeki geçerli künyeler.
HUKUK = {"name": "Hukuk Asistanı", "description": UZUN_ACIKLAMA, "language": "tr", "formats": ["pdf", "docx"],
         "doc_count": 5000, "avg_pages": 20, "privacy": "yüksek"}
MEVZUAT = {"name": "Mevzuat Asistanı",
           "description": ("Türkçe ve İngilizce mevzuat metinlerini birlikte arayan, "
                           "kaynak gösteren çok dilli bir asistan."),
           "language": "multi", "formats": ["pdf", "txt", "md", "html", "docx"], "doc_count": 20000, "avg_pages": 10,
           "privacy": "orta"}

# "Türkçe – Tamamen Yerel" şablonunun seçimleri: tr ve yüksek gizlilikte uyumlu.
YEREL_SEMA = {
    "N1": "Karma Yükleyici",
    "N2": "Recursive Splitter, token tabanlı",
    "N3": "multilingual-e5-large (HuggingFace)",
    "N4": "Chroma",
    "N5": "Hibrit, BM25 ve benzerlik",
    "N6": "BGE Reranker v2 M3",
    "N7": "Qwen2.5 7B Instruct (Ollama)",
}
VARSAYILAN_PARAMS = {"chunk_size": 512, "chunk_overlap": 50, "top_k": 5}


@pytest.fixture
def api(db, uygulama):
    from fastapi.testclient import TestClient

    from app.seed.yukle import seed

    seed(db)
    with TestClient(uygulama, raise_server_exceptions=False) as istemci:
        yield istemci


@pytest.fixture
def kimlik(db) -> Callable[[str], int]:
    from app.models import CatalogItem

    def bul(ad: str) -> int:
        return db.scalar(select(CatalogItem.id).where(CatalogItem.name == ad))

    return bul


@pytest.fixture
def proje_olustur(api) -> Callable[..., str]:
    """Künyeyle proje oluşturur ve belirteci döndürür."""

    def olustur(**degisiklik: Any) -> str:
        yanit = api.post("/api/projects", json={**HUKUK, **degisiklik})
        assert yanit.status_code == 201, yanit.text
        return yanit.json()["token"]

    return olustur


@pytest.fixture
def sema_govdesi(kimlik) -> Callable[..., dict[str, Any]]:
    """Adlarla verilen seçimlerden PUT /schema gövdesi kurar. Verilmeyen düğümler YEREL_SEMA'dan gelir."""

    def kur(params: dict[str, Any] | None = None, **secimler: str | None) -> dict[str, Any]:
        adlar = {**YEREL_SEMA, **secimler}
        nodes = {d: None if ad is None else {"component_id": kimlik(ad)} for d, ad in adlar.items()}
        return {"nodes": nodes, "params": {**VARSAYILAN_PARAMS, **(params or {})}}

    return kur


@pytest.fixture
def sema_kaydet(api, sema_govdesi) -> Callable[..., Any]:
    """Şemayı kaydeder ve yanıtı döndürür."""

    def kaydet(belirtec: str, params: dict[str, Any] | None = None, **secimler: str | None):
        return api.put(f"/api/p/{belirtec}/schema", json=sema_govdesi(params, **secimler))

    return kaydet


def kurallar(yanit_json: dict[str, Any], severity: str | None = None) -> set[tuple[str, str]]:
    """Yanıttaki bulguları (rule_id, node) kümesine çevirir."""
    return {(b["rule_id"], b["node"]) for b in yanit_json["findings"] if severity in (None, b["severity"])}


YONETICI_EPOSTA = "yonetici@ragmimar.test"
YONETICI_PAROLA = "Deneme1234"


@pytest.fixture
def yonetici(db):
    """Test yöneticisi. Parola yalnızca bu test dosyasında, gerçek bir hesaba ait değil."""
    from app.models import Admin
    from app.services.auth import hash_password

    admin = Admin(email=YONETICI_EPOSTA, password_hash=hash_password(YONETICI_PAROLA))
    db.add(admin)
    db.commit()
    return admin


@pytest.fixture
def yetki(api, yonetici) -> dict[str, str]:
    """Geçerli yönetici JWT'si ile Authorization başlığı."""
    yanit = api.post("/api/admin/login", json={"email": YONETICI_EPOSTA, "password": YONETICI_PAROLA})
    return {"Authorization": f"Bearer {yanit.json()['access_token']}"}

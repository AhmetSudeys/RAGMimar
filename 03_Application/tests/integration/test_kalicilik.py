"""NFR-11 veri kalıcılığı: api ve db konteynerleri yeniden başlatıldıktan sonra kayıtların %100'ü erişilebilir.

Docker Compose ile çalışan sisteme karşı yürür, CI'da çalışmaz (slow). Çalıştırma: tools/kalicilik_testi.ps1.
Ortam değişkenleri:
- RAGMIMAR_URL: sistemin adresi, varsayılan http://127.0.0.1:8080
- RAGMIMAR_YONETICI_EPOSTA ve RAGMIMAR_YONETICI_PAROLA: create-admin ile açılmış yönetici; parola repoya yazılmaz.
"""
import os
import subprocess
import time
from pathlib import Path

import httpx
import pytest

pytestmark = [pytest.mark.integration, pytest.mark.slow]

ADRES = os.environ.get("RAGMIMAR_URL", "http://127.0.0.1:8080")
UYGULAMA_KLASORU = Path(__file__).resolve().parents[2]
PROJE_SAYISI = 10
KUNYE = {"description": "NFR-11 kalıcılık testi için oluşturulan, yeniden başlatma sonrası karşılaştırılan proje.",
         "language": "tr", "formats": ["pdf"], "doc_count": 1000, "avg_pages": 10, "privacy": "düşük"}
SECIMLER = {"N1": "PDF Yükleyici (PyPDFLoader)", "N2": "Recursive Splitter, token tabanlı",
            "N3": "BGE-M3 (HuggingFace)", "N4": "FAISS", "N5": "Benzerlik araması", "N6": None,
            "N7": "Qwen2.5 7B Instruct (Ollama)"}


def _hazir_bekle(istemci: httpx.Client, sure: int = 120) -> None:
    son = time.monotonic() + sure
    while time.monotonic() < son:
        try:
            if istemci.get("/api/health").status_code == 200:
                return
        except httpx.TransportError:
            pass
        time.sleep(2)
    raise AssertionError("Sistem yeniden başlatmadan sonra hazır olmadı")


def _durum(istemci: httpx.Client, belirtecler: list[str]) -> dict:
    """Karşılaştırılacak görüntü: her projenin künyesi, sürüm geçmişi ve güncel şeması, ayrıca katalog."""
    projeler = {}
    for belirtec in belirtecler:
        kunye = istemci.get(f"/api/p/{belirtec}").json()
        projeler[belirtec] = {"kunye": kunye, "surumler": istemci.get(f"/api/p/{belirtec}/schema/versions").json(),
                              "sema": istemci.get(f"/api/p/{belirtec}/schema").json()}
    return {"projeler": projeler, "katalog": istemci.get("/api/catalog").json(),
            "sablonlar": istemci.get("/api/presets").json()}


def _giris(istemci: httpx.Client) -> int:
    govde = {"email": os.environ["RAGMIMAR_YONETICI_EPOSTA"], "password": os.environ["RAGMIMAR_YONETICI_PAROLA"]}
    return istemci.post("/api/admin/login", json=govde).status_code


@pytest.mark.tc("TC-IT-30")
def test_yeniden_baslatma():
    if not os.environ.get("RAGMIMAR_YONETICI_EPOSTA") or not os.environ.get("RAGMIMAR_YONETICI_PAROLA"):
        pytest.skip("RAGMIMAR_YONETICI_EPOSTA ve RAGMIMAR_YONETICI_PAROLA tanımlı değil")
    with httpx.Client(base_url=ADRES, timeout=30) as istemci:
        try:
            _hazir_bekle(istemci, sure=5)
        except AssertionError:
            pytest.skip(f"{ADRES} adresinde çalışan sistem yok")
        kimlikler = {b["name"]: b["id"] for b in istemci.get("/api/catalog").json()}
        nodes = {d: None if ad is None else {"component_id": kimlikler[ad]} for d, ad in SECIMLER.items()}
        belirtecler: list[str] = []
        # Test yarıda kalsa da oluşturulan projeler gerçek sistemden silinir.
        try:
            for sira in range(PROJE_SAYISI):
                govde = {**KUNYE, "name": f"Kalıcılık {sira:02d}"}
                belirtec = istemci.post("/api/projects", json=govde).json()["token"]
                belirtecler.append(belirtec)
                for top_k in (5, 6):  # sürüm 1 boş, sürüm 2 ve 3 dolu: proje başına 3, toplam 30 sürüm
                    yanit = istemci.put(f"/api/p/{belirtec}/schema",
                                        json={"nodes": nodes, "params": {"chunk_size": 512, "chunk_overlap": 50,
                                                                         "top_k": top_k}})
                    assert yanit.status_code == 200, yanit.text
            assert _giris(istemci) == 200
            once = _durum(istemci, belirtecler)
            assert sum(len(p["surumler"]["versions"]) for p in once["projeler"].values()) == 30

            subprocess.run(["docker", "compose", "restart", "api", "db"],  # noqa: S603, S607
                           cwd=UYGULAMA_KLASORU, check=True, capture_output=True)
            _hazir_bekle(istemci)

            assert _durum(istemci, belirtecler) == once
            assert _giris(istemci) == 200
        finally:
            for belirtec in belirtecler:
                istemci.delete(f"/api/p/{belirtec}")

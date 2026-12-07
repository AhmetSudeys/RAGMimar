"""Uçtan uca API senaryoları (TC-ST-01-TC-ST-12, TC-ST-18). Çalışan sisteme karşı yürür."""
import io
import uuid
import zipfile

import pytest

from tests.system.conftest import HUKUK, TEST_VERISI, ortam

pytestmark = pytest.mark.system

DOSYALAR = {"README.md", "requirements.txt", "config.yaml", ".env.example", "Dockerfile",
            "rag/components.py", "rag/ingest.py", "rag/query.py"}
MEVZUAT = {"name": "Mevzuat Asistanı",
           "description": ("Türkçe ve İngilizce mevzuat metinlerini birlikte arayan, "
                           "kaynak gösteren çok dilli bir asistan."),
           "language": "multi", "formats": ["pdf", "txt", "md", "html", "docx"], "doc_count": 20000,
           "avg_pages": 10, "privacy": "orta"}


def _bulgular(istemci, belirtec, seviye=None):
    return {(b["rule_id"], b["node"]) for b in istemci.get(f"/api/p/{belirtec}/findings").json()["findings"]
            if seviye in (None, b["severity"])}


def _durum(istemci, belirtec):
    return istemci.get(f"/api/p/{belirtec}").json()["status"]


@pytest.mark.tc("TC-ST-01")
def test_sablonla_proje_ve_geri_donus(istemci, proje):
    belirtec = proje()
    assert _durum(istemci, belirtec) == "TASLAK"
    sablon = next(s["id"] for s in istemci.get("/api/presets").json() if s["name"] == "Türkçe – Tamamen Yerel")
    assert istemci.post(f"/api/p/{belirtec}/presets/{sablon}/apply").status_code == 200
    # Bağlantıyla geri dönüş: aynı belirteçle yeni istek.
    sema = istemci.get(f"/api/p/{belirtec}/schema").json()
    assert (sema["status"], sema["version"], sema["remaining_days"]) == ("GEÇERLİ", 2, 30)


@pytest.mark.tc("TC-ST-02")
def test_kritik_ve_alternatif(istemci, proje, kaydet, katalog):
    belirtec = proje()
    kaydet(belirtec, N3="Cohere embed-english-v3.0")
    assert ("BR-01", "N3") in _bulgular(istemci, belirtec, "Kritik")
    assert _durum(istemci, belirtec) == "GEÇERSİZ"
    adaylar = istemci.get(f"/api/p/{belirtec}/nodes/N3/alternatives").json()["alternatives"]
    kaydet(belirtec, N3=adaylar[0]["name"])
    assert not _bulgular(istemci, belirtec, "Kritik")
    assert _durum(istemci, belirtec) == "GEÇERLİ"


@pytest.mark.tc("TC-ST-03")
def test_parametre_siniri(istemci, proje, kaydet):
    belirtec = proje()
    kaydet(belirtec)
    once = istemci.get(f"/api/p/{belirtec}/schema/versions").json()["current"]
    yanit = kaydet(belirtec, {"chunk_size": 2049, "top_k": 0})
    assert yanit.status_code == 422
    alanlar = {d.get("field") for d in yanit.json()["details"]}
    assert {"chunk_size", "top_k"} <= alanlar
    assert "100-2048" in yanit.text or "100 ile 2048" in yanit.text
    assert istemci.get(f"/api/p/{belirtec}/schema/versions").json()["current"] == once


@pytest.mark.tc("TC-ST-04")
def test_depolama_tahmini(istemci, proje, kaydet):
    # V = 10000 * ceil(20 * 500 / 512) = 200.000
    belirtec = proje(doc_count=10000, avg_pages=20, privacy="düşük")
    kaydet(belirtec)
    assert istemci.get(f"/api/p/{belirtec}/findings").json()["estimate"]["size_gb"] == "0,76 GB"
    kaydet(belirtec, N3="OpenAI text-embedding-3-large")
    assert istemci.get(f"/api/p/{belirtec}/findings").json()["estimate"]["size_gb"] == "2,29 GB"
    # V = 2.000.000, 3072 boyut: S > 16 GB, yerel FAISS'te Uyarı ama üretim engellenmez.
    istemci.put(f"/api/p/{belirtec}", json={**HUKUK, "doc_count": 100000, "privacy": "düşük"})
    kaydet(belirtec, N3="OpenAI text-embedding-3-large", N4="FAISS")
    assert ("BR-12", "N4") in _bulgular(istemci, belirtec, "Uyarı")
    assert istemci.post(f"/api/p/{belirtec}/generate").status_code == 200


@pytest.mark.tc("TC-ST-05")
def test_kod_uret_ve_zip(istemci, proje, kaydet):
    belirtec = proje()  # sürüm 1
    for top_k in (5, 6, 7):  # sürüm 2, 3, 4
        kaydet(belirtec, {"top_k": top_k})
    uretim = istemci.post(f"/api/p/{belirtec}/generate").json()
    assert uretim["status"] == "KOD_ÜRETİLDİ" and set(uretim["files"]) == DOSYALAR
    readme = istemci.get(f"/api/p/{belirtec}/files/README.md").json()["content"]
    assert readme.count("```mermaid") == 1
    zip_yaniti = istemci.get(f"/api/p/{belirtec}/download")
    assert 'filename="hukuk-asistani_v4.zip"' in zip_yaniti.headers["content-disposition"]
    with zipfile.ZipFile(io.BytesIO(zip_yaniti.content)) as zf:
        assert set(zf.namelist()) == DOSYALAR


@pytest.mark.tc("TC-ST-06")
def test_kod_guncel_degil(istemci, proje, kaydet):
    belirtec = proje()
    kaydet(belirtec)
    istemci.post(f"/api/p/{belirtec}/generate")
    kaydet(belirtec, {"top_k": 7})
    assert istemci.get(f"/api/p/{belirtec}/files").json()["current"] is False
    assert _durum(istemci, belirtec) == "GEÇERLİ"


@pytest.mark.tc("TC-ST-07")
def test_surum_geri_yukleme(istemci, proje, kaydet):
    belirtec = proje()
    for top_k in (5, 6, 7, 8):  # sürüm 2-5
        kaydet(belirtec, {"top_k": top_k})
    assert istemci.post(f"/api/p/{belirtec}/schema/versions/3/restore").status_code == 200
    surumler = istemci.get(f"/api/p/{belirtec}/schema/versions").json()
    assert [s["version"] for s in surumler["versions"]] == [1, 2, 3, 4, 5, 6]
    assert istemci.get(f"/api/p/{belirtec}/schema").json()["params"]["top_k"] == 6


@pytest.mark.tc("TC-ST-08")
def test_json_gidis_donus(istemci, proje, kaydet):
    a = proje(**MEVZUAT)
    kaydet(a)
    kaydet(a, {"top_k": 6})  # sürüm 3
    disa = istemci.get(f"/api/p/{a}/export")
    assert 'filename="mevzuat-asistani_v3.json"' in disa.headers["content-disposition"]
    ice = istemci.post("/api/projects/import", files={"file": ("a.json", disa.content, "application/json")})
    assert ice.status_code == 201
    b = ice.json()["token"]
    try:
        assert b != a
        b_disa = istemci.get(f"/api/p/{b}/export").content
        # Sürüm numarası dosya içeriğinde değil adında; içerik bayt bazında aynı olmalı (Y-14).
        assert b_disa == disa.content
    finally:
        istemci.delete(f"/api/p/{b}")


@pytest.mark.tc("TC-ST-09")
def test_bozuk_json_reddi(istemci):
    klasor = TEST_VERISI / "json_ice_aktarma"
    bozuk = istemci.post("/api/projects/import",
                         files={"file": ("bozuk.json", (klasor / "bozuk.json").read_bytes(), "application/json")})
    assert bozuk.status_code == 422
    assert "Dosya geçerli bir RAGMimar şeması değil" in bozuk.json()["message"]
    bilinmeyen = istemci.post("/api/projects/import", files={
        "file": ("b.json", (klasor / "bilinmeyen_bilesen.json").read_bytes(), "application/json")})
    assert bilinmeyen.status_code == 422
    assert "N3" in {d.get("node") for d in bilinmeyen.json()["details"]}


@pytest.mark.tc("TC-ST-09")
def test_nginx_siniri_ustu_standart_govde(istemci):
    # BUG-07: 12 MiB üstünü nginx keser; yanıt yine NFR-08'deki standart JSON gövdesi olmalı.
    yanit = istemci.post("/api/projects/import",
                         files={"file": ("buyuk.json", b" " * 13_631_488, "application/json")})
    assert yanit.status_code == 413
    assert yanit.headers["content-type"].startswith("application/json")
    govde = yanit.json()
    assert govde["error_code"] == "FILE_TOO_LARGE" and govde["message"] and isinstance(govde["details"], list)


@pytest.mark.tc("TC-ST-10")
def test_yonetici_bilesen_ekleme(istemci):
    giris = istemci.post("/api/admin/login", json={"email": ortam("RAGMIMAR_YONETICI_EPOSTA"),
                                                   "password": ortam("RAGMIMAR_YONETICI_PAROLA")})
    assert giris.status_code == 200
    yetki = {"Authorization": f"Bearer {giris.json()['access_token']}"}
    ad = f"Sistem testi embedding {uuid.uuid4().hex[:8]}"
    yeni = istemci.post("/api/catalog", headers=yetki, json={
        "name": ad, "node_type": "N3", "deployment": "yerel",
        "attributes": {"languages": ["en", "multi", "tr"], "dimension": 768, "max_token": 512, "model": "test/model"},
        "langchain_class": "langchain_huggingface.HuggingFaceEmbeddings", "pip_package": "langchain-huggingface==1.0.0",
        "env_vars": []})
    assert yeni.status_code == 201 and yeni.json()["status"] == "aktif"
    try:
        assert ad in [b["name"] for b in istemci.get("/api/catalog", params={"node": "N3"}).json()]
    finally:
        istemci.delete(f"/api/catalog/{yeni.json()['id']}", headers=yetki)


@pytest.mark.tc("TC-ST-11")
def test_yonetici_kilitleme(istemci):
    eposta, parola = ortam("RAGMIMAR_KILIT_EPOSTA"), ortam("RAGMIMAR_KILIT_PAROLA")
    for _ in range(4):
        assert istemci.post("/api/admin/login", json={"email": eposta, "password": "Yanlis1234"}).status_code == 401
    besinci = istemci.post("/api/admin/login", json={"email": eposta, "password": "Yanlis1234"})
    assert besinci.status_code == 423 and besinci.json()["details"][0]["remaining_minutes"] == 15
    assert istemci.post("/api/admin/login", json={"email": eposta, "password": parola}).status_code == 423


@pytest.mark.tc("TC-ST-12")
def test_silme_ve_404(istemci, proje):
    belirtec = proje()
    degismis = belirtec[:-1] + ("A" if belirtec[-1] != "A" else "B")
    yanit = istemci.get(f"/api/p/{degismis}")
    assert yanit.status_code == 404 and "Hukuk" not in yanit.text
    assert istemci.delete(f"/api/p/{belirtec}").status_code in (200, 204)
    yanit = istemci.get(f"/api/p/{belirtec}")
    assert yanit.status_code == 404 and "Hukuk" not in yanit.text


@pytest.mark.tc("TC-ST-18")
def test_br02_uyari_uretimi_engellemez(istemci, proje, kaydet):
    # V = 90.000 * ceil(10 * 500 / 500) = 900.000; Chroma 1.000.000 sınırının %80'ini aşar.
    belirtec = proje(doc_count=90000, avg_pages=10)
    kaydet(belirtec, {"chunk_size": 500})
    assert ("BR-02", "N4") in _bulgular(istemci, belirtec, "Uyarı")
    uretim = istemci.post(f"/api/p/{belirtec}/generate")
    assert (uretim.status_code, uretim.json()["status"]) == (200, "KOD_ÜRETİLDİ")

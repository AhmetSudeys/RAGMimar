"""Katalog yönetimi ve erişim kontrolü (FR-04, FR-17, FR-18, Y-16, Y-19)."""
import pytest
from sqlalchemy import func, select

from app.models import CatalogItem
from tests.integration.conftest import kurallar

pytestmark = pytest.mark.integration

YENI_N3 = {
    "name": "nomic-embed-text (HuggingFace)",
    "node_type": "N3",
    "attributes": {"languages": ["en", "multi", "tr"], "dimension": 768, "max_token": 512,
                   "model": "nomic-ai/nomic-embed-text-v1.5"},
    "deployment": "yerel",
    "langchain_class": "langchain_community.embeddings.HuggingFaceEmbeddings",
    "pip_package": "sentence-transformers==6.3.0",
    "env_vars": [],
}


def _adlar(api, node="N3"):
    return [b["name"] for b in api.get("/api/catalog", params={"node": node}).json()]


@pytest.mark.tc("TC-IT-24")
def test_ekleme_ve_listeleme(api, yetki):
    # AC-11.1: geçerli embedding kaydı aktif eklenir ve kullanıcı listesinde görünür.
    yanit = api.post("/api/catalog", json=YENI_N3, headers=yetki)
    assert (yanit.status_code, yanit.json()["status"]) == (201, "aktif")
    kimlik = yanit.json()["id"]
    assert YENI_N3["name"] in _adlar(api)

    guncel = api.put(f"/api/catalog/{kimlik}", headers=yetki,
                     json={**YENI_N3, "attributes": {**YENI_N3["attributes"], "dimension": 1024}})
    assert guncel.status_code == 200
    kayit = next(b for b in api.get("/api/catalog", params={"node": "N3"}).json() if b["id"] == kimlik)
    assert kayit["attributes"]["dimension"] == 1024


@pytest.mark.tc("TC-IT-25")
def test_dogrulama_ve_silme(api, db, yetki, kimlik, proje_olustur, sema_kaydet):
    # AC-11.2: boş dil listesi reddedilir; sürümsüz pip paketi reddedilir.
    bos_dil = api.post("/api/catalog", headers=yetki,
                       json={**YENI_N3, "attributes": {**YENI_N3["attributes"], "languages": []}})
    assert bos_dil.status_code == 422
    assert "en az 1 eleman" in bos_dil.json()["details"][0]["message"]
    surumsuz = api.post("/api/catalog", headers=yetki, json={**YENI_N3, "pip_package": "sentence-transformers"})
    assert [d["field"] for d in surumsuz.json()["details"]] == ["pip_package"]

    # AC-11.3: şemada kullanılan bileşen pasif yapılır, yeni seçimlerde görünmez, projede FR-18 Bilgi.
    belirtec = proje_olustur()
    sema_kaydet(belirtec, N3="BGE-M3 (HuggingFace)")
    semadaki = kimlik("BGE-M3 (HuggingFace)")
    assert api.delete(f"/api/catalog/{semadaki}", headers=yetki).json()["result"] == "pasif"
    assert "BGE-M3 (HuggingFace)" not in _adlar(api)
    assert ("FR-18", "N3") in kurallar(api.get(f"/api/p/{belirtec}/findings").json(), "Bilgi")

    # Şablonda kullanılan bileşen pasif yapılır; hiçbir yerde kullanılmayan kalıcı silinir (Y-16).
    sablondaki = kimlik("Cohere embed-english-v3.0")
    assert api.delete(f"/api/catalog/{sablondaki}", headers=yetki).json()["result"] == "pasif"
    kullanilmayan = kimlik("all-MiniLM-L6-v2 (HuggingFace)")
    assert api.delete(f"/api/catalog/{kullanilmayan}", headers=yetki).json()["result"] == "silindi"
    assert db.get(CatalogItem, kullanilmayan) is None

    # Y-19: pasifler JWT'siz listede yok, yönetici include_inactive ile görür.
    hepsi = api.get("/api/catalog", params={"node": "N3", "include_inactive": "true"}, headers=yetki).json()
    assert {"BGE-M3 (HuggingFace)", "Cohere embed-english-v3.0"} <= {b["name"] for b in hepsi}
    jwtsiz = api.get("/api/catalog", params={"node": "N3", "include_inactive": "true"}).json()
    assert "BGE-M3 (HuggingFace)" not in {b["name"] for b in jwtsiz}


@pytest.mark.tc("TC-IT-26")
def test_jwt_olmadan_401(saat, api, db, yetki, kimlik):
    sayi = db.scalar(select(func.count()).select_from(CatalogItem))
    hedef = kimlik("Chroma")
    sahte = jwt_yanlis_anahtarla()
    saat.ilerlet(minutes=61)  # yetki fikstürüyle alınan belirtecin süresi doldu
    basliklar = [{}, yetki, {"Authorization": f"Bearer {sahte}"}]
    for baslik in basliklar:
        for yanit in (api.post("/api/catalog", json=YENI_N3, headers=baslik),
                      api.put(f"/api/catalog/{hedef}", json=YENI_N3, headers=baslik),
                      api.delete(f"/api/catalog/{hedef}", headers=baslik)):
            assert (yanit.status_code, yanit.json()["error_code"]) == (401, "UNAUTHORIZED")
    assert db.scalar(select(func.count()).select_from(CatalogItem)) == sayi
    db.expire_all()
    assert db.get(CatalogItem, hedef).name == "Chroma"


def jwt_yanlis_anahtarla() -> str:
    import jwt

    return jwt.encode({"sub": "1", "iat": 0, "exp": 9_999_999_999}, "yanlis-anahtar-" * 4, algorithm="HS256")

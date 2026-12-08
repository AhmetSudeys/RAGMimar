"""Şema kaydı, bulgular, depolama tahmini, uyumlu alternatifler ve katalog okuma (FR-08-FR-12, FR-20)."""
import pytest
from sqlalchemy import func, select

from app.models import CatalogItem, Finding, Project, SchemaVersion
from tests.integration.conftest import HUKUK, MEVZUAT, kurallar

pytestmark = pytest.mark.integration


def _surum_sayisi(db) -> int:
    return db.scalar(select(func.count()).select_from(SchemaVersion))


@pytest.mark.tc("TC-IT-05")
def test_bilesen_secimi(api, db, kimlik, proje_olustur, sema_govdesi):
    katalog = api.get("/api/catalog", params={"node": "N3"}).json()
    assert katalog and {b["node_type"] for b in katalog} == {"N3"}
    assert {b["status"] for b in katalog} == {"aktif"}

    belirtec = proje_olustur()
    govde = sema_govdesi()
    secim = {d: None for d in govde["nodes"]} | {"N3": govde["nodes"]["N3"]}
    yanit = api.put(f"/api/p/{belirtec}/schema", json={"nodes": secim, "params": govde["params"]})
    assert yanit.status_code == 200
    assert yanit.json()["version"] == 2
    sema = api.get(f"/api/p/{belirtec}/schema").json()
    assert sema["nodes"]["N3"]["name"] == "multilingual-e5-large (HuggingFace)"
    assert sema["status"] == "TASLAK"

    # Yanlış düğüm türü: N3'e vektör deposu.
    yanlis = api.put(f"/api/p/{belirtec}/schema",
                     json={"nodes": secim | {"N3": {"component_id": kimlik("Chroma")}}, "params": govde["params"]})
    assert yanlis.status_code == 422
    assert [(d["node"], d["rule"]) for d in yanlis.json()["details"]] == [("N3", "FR-09")]
    # Zorunlu düğümü boşaltmak.
    bosalt = api.put(f"/api/p/{belirtec}/schema", json={"nodes": secim | {"N3": None}, "params": govde["params"]})
    assert bosalt.status_code == 422
    assert "boşaltılamaz" in bosalt.json()["details"][0]["message"]
    assert _surum_sayisi(db) == 2

    # Opsiyonel N6 seçilip kaldırılabilir.
    assert api.put(f"/api/p/{belirtec}/schema", json=govde).json()["nodes"]["N6"] is not None
    kaldir = api.put(f"/api/p/{belirtec}/schema", json=sema_govdesi(N6=None))
    assert kaldir.status_code == 200
    assert (kaldir.json()["nodes"]["N6"], kaldir.json()["version"]) == (None, 4)


@pytest.mark.tc("TC-IT-06")
@pytest.mark.parametrize(("params", "alan", "kural", "izin"), [
    ({"chunk_size": 2049}, "chunk_size", "BR-04", "100-2048"),
    ({"chunk_overlap": 300}, "chunk_overlap", "BR-04", "0-256"),
    ({"top_k": 51}, "top_k", "BR-06", "1-50"),
])
def test_gecersiz_parametre_422(api, db, proje_olustur, sema_govdesi, params, alan, kural, izin):
    belirtec = proje_olustur()
    yanit = api.put(f"/api/p/{belirtec}/schema", json=sema_govdesi(params))
    assert yanit.status_code == 422
    assert yanit.json()["error_code"] == "VALIDATION_ERROR"
    [detay] = yanit.json()["details"]
    assert (detay["field"], detay["rule"], detay["allowed"]) == (alan, kural, izin)
    assert _surum_sayisi(db) == 1


@pytest.mark.tc("TC-IT-07")
def test_bulgular_ve_durum(api, proje_olustur, sema_kaydet):
    belirtec = proje_olustur()
    t1 = sema_kaydet(belirtec).json()
    assert (t1["status"], kurallar(t1, "Kritik")) == ("GEÇERLİ", set())

    # AC-05.1: dil tr iken yalnızca en destekleyen embedding.
    t3 = sema_kaydet(belirtec, N3="all-MiniLM-L6-v2 (HuggingFace)").json()
    assert t3["status"] == "GEÇERSİZ"
    [br01] = [b for b in t3["findings"] if b["rule_id"] == "BR-01"]
    assert (br01["severity"], br01["node"]) == ("Kritik", "N3")
    assert all(br01[alan] for alan in ("rule_id", "severity", "node", "message", "measured", "allowed"))

    # AC-05.2: tr destekleyen modelle bulgu kalkar.
    t4 = sema_kaydet(belirtec, N3="BGE-M3 (HuggingFace)").json()
    assert (t4["status"], kurallar(t4, "Kritik")) == ("GEÇERLİ", set())


@pytest.mark.tc("TC-IT-08")
def test_uyumlu_alternatifler(api, proje_olustur, sema_kaydet, kimlik, sema_govdesi):
    belirtec = proje_olustur(privacy="düşük")
    sema_kaydet(belirtec, N3="all-MiniLM-L6-v2 (HuggingFace)")

    yanit = api.get(f"/api/p/{belirtec}/nodes/N3/alternatives")
    assert yanit.status_code == 200
    govde = yanit.json()
    assert govde["has_critical"] is True
    assert [a["name"] for a in govde["alternatives"]] == [
        "BGE-M3 (HuggingFace)",
        "BGE-M3 (OpenRouter)",
        "multilingual-e5-large (HuggingFace)",
        "OpenAI text-embedding-3-large",
        "OpenAI text-embedding-3-small",
    ]
    assert all("tr" in a["attributes"]["languages"] and a["status"] == "aktif" for a in govde["alternatives"])

    secilen = govde["alternatives"][0]["name"]
    sonra = sema_kaydet(belirtec, N3=secilen).json()
    assert ("BR-01", "N3") not in kurallar(sonra, "Kritik")

    # Y-25: Kritik bulgusu olmayan düğümde liste hesaplanmaz.
    kritiksiz = api.get(f"/api/p/{belirtec}/nodes/N3/alternatives").json()
    assert (kritiksiz["has_critical"], kritiksiz["alternatives"], kritiksiz["message"]) == (False, [], None)
    assert api.get(f"/api/p/{belirtec}/nodes/N8/alternatives").status_code == 404


def test_alternatif_listesi_ve_bulunamadi_mesaji(api, proje_olustur, sema_kaydet):
    # BR-08: künyede pdf, html ve docx var; bunların hepsini okuyan tek yükleyici Karma Yükleyici.
    belirtec = proje_olustur(formats=["pdf", "html", "docx"])
    sema_kaydet(belirtec, N1="PDF Yükleyici (PyPDFLoader)")
    govde = api.get(f"/api/p/{belirtec}/nodes/N1/alternatives").json()
    assert [a["name"] for a in govde["alternatives"]] == ["Karma Yükleyici"]

    # BR-04 bulgusu N2'de doğar ama nedeni N3'ün max_token değeridir (256 < 512); parçalayıcıyı
    # değiştirmek bulguyu kaldırmaz, bu yüzden uyumlu bileşen yoktur.
    sema_kaydet(belirtec, N1="Karma Yükleyici", N3="all-MiniLM-L6-v2 (HuggingFace)")
    govde = api.get(f"/api/p/{belirtec}/nodes/N2/alternatives").json()
    assert (govde["has_critical"], govde["alternatives"]) == (True, [])
    assert govde["message"] == "Uyumlu bileşen bulunamadı"


@pytest.mark.tc("TC-IT-12")
def test_depolama_tahmini(api, proje_olustur, sema_kaydet, kimlik, sema_govdesi):
    # AC-06.1: V = 20.000 x ceil(10 x 500 / 500) = 200.000, boyut 1024.
    belirtec = proje_olustur(**MEVZUAT)
    sema_kaydet(belirtec, {"chunk_size": 500})
    tahmin = api.get(f"/api/p/{belirtec}/findings").json()["estimate"]
    assert tahmin == {"computed": True, "vector_count": 200_000, "dimension": 1024, "size_bytes": 819_200_000,
                      "size_gb": "0,76 GB", "text": "Tahmini indeks boyutu: 0,76 GB"}

    # AC-06.2: boyutu 3072 olan modelle tahmin güncellenir.
    sema_kaydet(belirtec, {"chunk_size": 500}, N3="OpenAI text-embedding-3-large")
    tahmin = api.get(f"/api/p/{belirtec}/findings").json()["estimate"]
    assert (tahmin["size_gb"], tahmin["dimension"], tahmin["vector_count"]) == ("2,29 GB", 3072, 200_000)

    # N3 boşken hesaplanamadı.
    bos = proje_olustur(**MEVZUAT)
    govde = sema_govdesi()
    yalniz_n4 = {d: None for d in govde["nodes"]} | {"N4": govde["nodes"]["N4"]}
    api.put(f"/api/p/{bos}/schema", json={"nodes": yalniz_n4, "params": govde["params"]})
    tahmin = api.get(f"/api/p/{bos}/findings").json()["estimate"]
    assert tahmin["computed"] is False
    assert tahmin["text"] == "Hesaplanamadı: embedding ve vektör deposu seçin"


def test_br02_uyari_uretimi_engellemez_ac_05_3(api, proje_olustur, sema_kaydet):
    # V = 90.000 x ceil(10 x 500 / 500) = 900.000; Chroma kapasitesi 1.000.000.
    belirtec = proje_olustur(doc_count=90_000, avg_pages=10)
    yanit = sema_kaydet(belirtec, {"chunk_size": 500}).json()
    assert ("BR-02", "N4") in kurallar(yanit, "Uyarı")
    assert (yanit["status"], kurallar(yanit, "Kritik")) == ("GEÇERLİ", set())


def test_br12_yerel_depoda_16_gb_uyarisi_ac_06_3(api, proje_olustur, sema_kaydet):
    # V = 838.861 x ceil(5 x 500 / 500) = 4.194.305 vektör x 1024 x 4 bayt > 16 GB; FAISS yerel.
    belirtec = proje_olustur(doc_count=838_861, avg_pages=5)
    yanit = sema_kaydet(belirtec, {"chunk_size": 500}, N4="FAISS").json()
    assert ("BR-12", "N4") in kurallar(yanit, "Uyarı")
    assert yanit["status"] == "GEÇERLİ"


def test_bulgular_surume_yazilir_ve_her_okumada_yeniden_hesaplanir(api, db, proje_olustur, sema_kaydet, kimlik):
    belirtec = proje_olustur()
    sema_kaydet(belirtec, N3="all-MiniLM-L6-v2 (HuggingFace)")
    surum = db.scalar(select(SchemaVersion).order_by(SchemaVersion.version_no.desc()))
    assert ("BR-01", "N3") in {(f.rule_id, f.node) for f in db.scalars(select(Finding).where(
        Finding.schema_version_id == surum.id))}

    # UC-06 3a: katalog sonradan değişirse bulgular bir sonraki okumada yeniden hesaplanır.
    bilesen = db.get(CatalogItem, kimlik("all-MiniLM-L6-v2 (HuggingFace)"))
    bilesen.attributes = {**bilesen.attributes, "languages": ["en", "tr"], "max_token": 8192}
    db.commit()
    yanit = api.get(f"/api/p/{belirtec}/findings").json()
    assert yanit["status"] == "GEÇERLİ"
    db.expire_all()
    assert db.scalar(select(Project.status)) == "GEÇERLİ"
    assert ("BR-01", "N3") not in {(f.rule_id, f.node) for f in db.scalars(select(Finding))}


def test_ayni_icerikli_kayit_yeni_surum_olusturmaz(api, db, proje_olustur, sema_kaydet):
    belirtec = proje_olustur()
    assert sema_kaydet(belirtec).json()["version"] == 2
    db.execute(Project.__table__.update().values(status="KOD_ÜRETİLDİ"))
    db.commit()
    tekrar = sema_kaydet(belirtec).json()
    assert (tekrar["version"], tekrar["status"]) == (2, "KOD_ÜRETİLDİ")
    assert _surum_sayisi(db) == 2
    # Aynı künyenin tekrar gönderilmesi de KOD_ÜRETİLDİ durumunu bozmaz.
    assert api.put(f"/api/p/{belirtec}", json=HUKUK).json()["status"] == "KOD_ÜRETİLDİ"


def test_pasif_bilesen_yeni_secimde_reddedilir_mevcutta_korunur(api, db, proje_olustur, sema_kaydet, kimlik):
    belirtec = proje_olustur()
    sema_kaydet(belirtec)
    db.get(CatalogItem, kimlik("Hibrit, BM25 ve benzerlik")).status = "pasif"
    db.get(CatalogItem, kimlik("MMR araması")).status = "pasif"
    db.commit()

    # Mevcut seçim korunur; başka bir düğüm değişince kayıt kabul edilir ve FR-18 Bilgi bulgusu görünür.
    yanit = sema_kaydet(belirtec, {"top_k": 6})
    assert yanit.status_code == 200
    assert ("FR-18", "N5") in kurallar(yanit.json(), "Bilgi")
    # Pasif bileşen yeni seçim olarak kullanılamaz ve katalog listesinde görünmez.
    yeni = sema_kaydet(belirtec, N5="MMR araması")
    assert yeni.status_code == 422
    assert "pasif" in yeni.json()["details"][0]["message"]
    assert "MMR araması" not in [b["name"] for b in api.get("/api/catalog", params={"node": "N5"}).json()]


@pytest.mark.parametrize("govde", [
    {},
    {"nodes": [], "params": {}},
    {"nodes": {"N1": 5}, "params": {"chunk_size": 512, "chunk_overlap": 50, "top_k": 5}},
    {"nodes": {"N9": None}, "params": None},
])
def test_bicimsiz_sema_govdesi_422(api, db, proje_olustur, govde):
    belirtec = proje_olustur()
    yanit = api.put(f"/api/p/{belirtec}/schema", json=govde)
    assert yanit.status_code == 422
    assert yanit.json()["details"]
    assert _surum_sayisi(db) == 1


def test_katalog_okuma(api):
    hepsi = api.get("/api/catalog").json()
    assert len(hepsi) == 34
    assert [b["id"] for b in hepsi] == sorted(b["id"] for b in hepsi)
    gecersiz = api.get("/api/catalog", params={"node": "N8"})
    assert gecersiz.status_code == 422
    assert gecersiz.json()["details"][0]["field"] == "node"

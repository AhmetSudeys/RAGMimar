"""JSON dışa ve içe aktarma uç noktaları (FR-21, FR-22, BR-13, Y-12)."""
import json
from pathlib import Path

import pytest
from sqlalchemy import func, select

from app.models import Project
from tests.integration.conftest import MEVZUAT

pytestmark = pytest.mark.integration

TEST_VERISI = Path(__file__).resolve().parents[3] / "02_Test_Planning" / "Test_Data" / "json_ice_aktarma"


def _ice_aktar(api, icerik: bytes):
    return api.post("/api/projects/import", files={"file": ("sema.json", icerik, "application/json")})


def _proje_sayisi(db) -> int:
    return db.scalar(select(func.count()).select_from(Project))


@pytest.mark.tc("TC-IT-13")
def test_disa_aktarma(api, db, proje_olustur, sema_kaydet):
    belirtec = proje_olustur(**MEVZUAT)
    sema_kaydet(belirtec)
    sema_kaydet(belirtec, {"top_k": 6})  # sürüm 3
    once = db.scalar(select(Project.last_modified_at))

    yanit = api.get(f"/api/p/{belirtec}/export")
    assert yanit.status_code == 200
    assert yanit.headers["content-disposition"] == 'attachment; filename="mevzuat-asistani_v3.json"'
    belge = json.loads(yanit.content.decode("utf-8"))
    assert belge["format_version"] == 1
    assert belge["project"]["name"] == "Mevzuat Asistanı"
    assert belge["schema"]["nodes"]["N4"] == {"component_id": belge["schema"]["nodes"]["N4"]["component_id"],
                                              "component_name": "Chroma"}
    assert belge["schema"]["params"]["top_k"] == 6
    assert belirtec not in yanit.text and "created_at" not in yanit.text
    db.expire_all()
    assert db.scalar(select(Project.last_modified_at)) == once  # Y-08


@pytest.mark.tc("TC-IT-14")
def test_ice_aktarma_ve_bayt_esitligi(api, db):
    yanit = _ice_aktar(api, (TEST_VERISI / "gecerli.json").read_bytes())
    assert yanit.status_code == 201
    belirtec = yanit.json()["token"]
    sema = api.get(f"/api/p/{belirtec}/schema").json()
    assert (sema["version"], sema["status"]) == (1, "GEÇERLİ")
    assert sema["nodes"]["N3"]["name"] == "multilingual-e5-large (HuggingFace)"
    assert any(b["rule_id"] == "BR-12" for b in sema["findings"])
    assert api.get(f"/api/p/{belirtec}/schema/versions").json()["versions"][0]["source"] == "içe aktarma"

    a = api.get(f"/api/p/{belirtec}/export").content
    ikinci = _ice_aktar(api, a).json()["token"]
    assert ikinci != belirtec
    b = api.get(f"/api/p/{ikinci}/export").content
    assert a == b


@pytest.mark.tc("TC-IT-15")
def test_hatali_ice_aktarma_422(api, db):
    gecerli = json.loads((TEST_VERISI / "gecerli.json").read_text(encoding="utf-8"))
    cok_hatali = json.loads(json.dumps(gecerli))
    cok_hatali["project"]["description"] = "kısa"
    cok_hatali["schema"]["params"]["chunk_size"] = 2049
    dosyalar = {
        "bozuk": (TEST_VERISI / "bozuk.json").read_bytes(),
        "format_v2": (TEST_VERISI / "format_v2.json").read_bytes(),
        "bilinmeyen": (TEST_VERISI / "bilinmeyen_bilesen.json").read_bytes(),
        "utf8_degil": json.dumps(gecerli, ensure_ascii=False).encode("cp1254"),
        "cok_hatali": json.dumps(cok_hatali).encode(),
        "bos": b"",
    }
    yanitlar = {ad: _ice_aktar(api, icerik) for ad, icerik in dosyalar.items()}
    for ad, yanit in yanitlar.items():
        assert (yanit.status_code, yanit.json()["error_code"]) == (422, "VALIDATION_ERROR"), ad

    bozuk = yanitlar["bozuk"].json()
    assert bozuk["message"] == "Dosya geçerli bir RAGMimar şeması değil"
    assert "satır" in bozuk["details"][0]["message"]
    [bilinmeyen] = yanitlar["bilinmeyen"].json()["details"]
    assert (bilinmeyen["node"], bilinmeyen["component_id"]) == ("N3", 999)
    alanlar = {d.get("field") for d in yanitlar["cok_hatali"].json()["details"]}
    assert {"project.description", "schema.params.chunk_size"} <= alanlar
    assert _proje_sayisi(db) == 0


@pytest.mark.tc("TC-IT-16")
def test_boyut_siniri(api, db):
    ham = (TEST_VERISI / "gecerli.json").read_bytes().rstrip(b"\n")
    tam = ham + b" " * (1_048_576 - len(ham))
    assert len(tam) == 1_048_576
    assert _ice_aktar(api, tam).status_code == 201

    fazla = _ice_aktar(api, tam + b" ")
    assert (fazla.status_code, fazla.json()["error_code"]) == (413, "FILE_TOO_LARGE")
    assert _proje_sayisi(db) == 1

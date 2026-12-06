"""JSON dışa ve içe aktarma biçimi ve doğrulaması (FR-21, FR-22, BR-13, Y-14). Veritabanı kullanılmaz."""
import json
from pathlib import Path

import pytest

from app.seed.yukle import KATALOG_DOSYASI, json_oku
from app.services.json_io import GECERSIZ_DOSYA, export_document, export_filename, parse_import

pytestmark = pytest.mark.unit

TEST_VERISI = Path(__file__).resolve().parents[3] / "02_Test_Planning" / "Test_Data" / "json_ice_aktarma"
KATALOG = {sira: b["node_type"] for sira, b in enumerate(json_oku(KATALOG_DOSYASI)["bilesenler"], start=1)}
KUNYE = {"name": "Mevzuat Asistanı", "description": "Türkçe mevzuat metinleri üzerinde soru cevap yapan bir asistan.",
         "language": "tr", "formats": ["pdf", "docx"], "doc_count": 5000, "avg_pages": 20, "privacy": "yüksek"}
NODES = {"N1": {"component_id": 5}, "N2": {"component_id": 6}, "N3": {"component_id": 11},
         "N4": {"component_id": 14}, "N5": {"component_id": 21}, "N6": None, "N7": {"component_id": 27}}
ADLAR = {5: "Karma Yükleyici", 6: "Recursive Splitter, token tabanlı", 11: "multilingual-e5-large (HuggingFace)",
         14: "Chroma", 21: "Hibrit, BM25 ve benzerlik", 27: "Qwen2.5 7B Instruct (Ollama)"}
PARAMS = {"chunk_size": 512, "chunk_overlap": 50, "top_k": 5}


@pytest.mark.tc("TC-UT-63")
def test_disa_aktarma_bicimi():
    ham = export_document(KUNYE, NODES, ADLAR, PARAMS)
    metin = ham.decode("utf-8")
    belge = json.loads(metin)

    assert list(belge) == ["format_version", "project", "schema"]
    assert belge["format_version"] == 1
    assert list(belge["project"]) == ["name", "description", "language", "formats", "doc_count", "avg_pages",
                                      "privacy"]
    assert list(belge["schema"]["nodes"]) == ["N1", "N2", "N3", "N4", "N5", "N6", "N7"]
    assert belge["schema"]["nodes"]["N6"] is None
    assert belge["schema"]["nodes"]["N3"] == {"component_id": 11,
                                              "component_name": "multilingual-e5-large (HuggingFace)"}
    assert metin == json.dumps(belge, ensure_ascii=False, indent=2) + "\n"
    assert "Mevzuat Asistanı" in metin and "\\u" not in metin
    assert metin.endswith("}\n") and not metin.endswith("\n\n")
    for yasak in ("token", "created_at", "last_modified_at", "versions"):
        assert f"\"{yasak}\"" not in metin
    assert export_filename("Mevzuat Asistanı", 3) == "mevzuat-asistani_v3.json"


@pytest.mark.tc("TC-UT-64")
def test_ice_aktarma_hatalari():
    bozuk = parse_import((TEST_VERISI / "bozuk.json").read_bytes(), KATALOG)[1]
    assert len(bozuk) == 1 and bozuk[0]["message"].startswith(GECERSIZ_DOSYA)
    assert bozuk[0]["line"] > 1 and "satır" in bozuk[0]["message"]

    v2 = parse_import((TEST_VERISI / "format_v2.json").read_bytes(), KATALOG)[1]
    assert [h["field"] for h in v2] == ["format_version"]

    bilinmeyen = parse_import((TEST_VERISI / "bilinmeyen_bilesen.json").read_bytes(), KATALOG)[1]
    assert [(h["node"], h["component_id"]) for h in bilinmeyen] == [("N3", 999)]
    assert "N3" in bilinmeyen[0]["message"] and "999" in bilinmeyen[0]["message"]

    cok_hatali = json.loads((TEST_VERISI / "gecerli.json").read_text(encoding="utf-8"))
    cok_hatali["project"]["doc_count"] = 0
    cok_hatali["schema"]["params"]["top_k"] = 51
    cok_hatali["schema"]["nodes"]["N3"]["component_id"] = 999
    hatalar = parse_import(json.dumps(cok_hatali).encode(), KATALOG)[1]
    assert {h.get("field") or h.get("node") for h in hatalar} == {"project.doc_count", "schema.params.top_k", "N3"}

    veri, hatalar = parse_import((TEST_VERISI / "gecerli.json").read_bytes(), KATALOG)
    assert hatalar == [] and veri["nodes"]["N3"] == {"component_id": 11}

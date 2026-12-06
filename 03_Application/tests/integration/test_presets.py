"""Hazır şablon listesi ve uygulanması (FR-19, AC-03.1, AC-03.2, AC-03.3)."""
import pytest
from sqlalchemy import func, select

from app.models import CatalogItem, SchemaVersion
from tests.integration.conftest import kurallar

pytestmark = pytest.mark.integration


def _sablon_id(api, ad: str) -> int:
    return next(s["id"] for s in api.get("/api/presets").json() if s["name"] == ad)


@pytest.mark.tc("TC-IT-10")
def test_sablon_uygulama(api, db, proje_olustur):
    liste = api.get("/api/presets").json()
    assert len(liste) >= 3 and all(s["available"] for s in liste)

    # AC-03.1: tr ve yüksek gizlilikli boş şemalı projede Türkçe – Tamamen Yerel.
    yerel = proje_olustur()
    yanit = api.post(f"/api/p/{yerel}/presets/{_sablon_id(api, 'Türkçe – Tamamen Yerel')}/apply")
    assert yanit.status_code == 200
    govde = yanit.json()
    assert all(govde["nodes"][d] for d in ("N1", "N2", "N3", "N4", "N5", "N6", "N7"))
    assert govde["params"] == {"chunk_size": 512, "chunk_overlap": 50, "top_k": 5}
    assert (govde["version"], govde["status"]) == (2, "GEÇERLİ")
    assert api.get(f"/api/p/{yerel}/schema/versions").json()["versions"][-1]["source"] == "şablon"

    # AC-03.2: onay penceresinde vazgeçilirse istek gönderilmez (Y-21); şablon listesine bakmak şemayı değiştirmez.
    api.get("/api/presets")
    assert api.get(f"/api/p/{yerel}/schema").json()["version"] == 2

    # AC-03.3: aynı künyede İngilizce – Bulut API uygulanır ama BR-01 ve BR-03 Kritik üretir.
    bulut = proje_olustur()
    govde = api.post(f"/api/p/{bulut}/presets/{_sablon_id(api, 'İngilizce – Bulut API')}/apply").json()
    kritikler = kurallar(govde, "Kritik")
    assert ("BR-01", "N3") in kritikler and ("BR-03", "N3") in kritikler and ("BR-03", "N7") in kritikler
    assert govde["status"] == "GEÇERSİZ"


@pytest.mark.tc("TC-IT-11")
def test_pasif_bilesenli_sablon(api, db, kimlik, proje_olustur):
    db.get(CatalogItem, kimlik("Metin ve Markdown Yükleyici (TextLoader)")).status = "pasif"
    db.commit()
    sablonlar = {s["name"]: s for s in api.get("/api/presets").json()}
    minimum = sablonlar["Minimum – Hızlı Başlangıç"]
    assert (minimum["available"], minimum["status_text"], minimum["unavailable_nodes"]) == (False, "Kullanılamaz",
                                                                                            ["N1"])
    assert sablonlar["Türkçe – Tamamen Yerel"]["available"] is True

    belirtec = proje_olustur()
    yanit = api.post(f"/api/p/{belirtec}/presets/{minimum['id']}/apply")
    assert yanit.status_code == 422
    assert yanit.json()["details"][0]["node"] == "N1"
    assert db.scalar(select(func.count()).select_from(SchemaVersion)) == 1
    assert api.post(f"/api/p/{belirtec}/presets/999/apply").status_code == 404

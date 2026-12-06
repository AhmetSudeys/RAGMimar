"""Katalog bileşeni doğrulaması (FR-17, FR-18). Veritabanı kullanılmaz."""
import pytest

from app.services.katalog import validate_component

pytestmark = pytest.mark.unit

GECERLI = {
    "name": "nomic-embed-text (HuggingFace)",
    "node_type": "N3",
    "attributes": {"languages": ["en", "multi", "tr"], "dimension": 768, "max_token": 512, "model": "nomic"},
    "deployment": "yerel",
    "langchain_class": "langchain_community.embeddings.HuggingFaceEmbeddings",
    "pip_package": "langchain-openai==0.3.1",
    "env_vars": [],
}


def _alanlar(**degisiklik):
    kayit = {**GECERLI, **degisiklik}
    return [h["field"] for h in validate_component({k: v for k, v in kayit.items() if v is not ...})[1]]


@pytest.mark.tc("TC-UT-62")
def test_katalog_dogrulama_ep():
    assert _alanlar() == []
    assert _alanlar(name=...) == ["name"]
    for boyut in (0, -1, 1.5):
        assert _alanlar(attributes={**GECERLI["attributes"], "dimension": boyut}) == ["attributes.dimension"]
    bos_dil = validate_component({**GECERLI, "attributes": {**GECERLI["attributes"], "languages": []}})[1]
    assert [h["field"] for h in bos_dil] == ["attributes.languages"]
    assert "en az 1 eleman" in bos_dil[0]["message"]
    for paket in ("langchain-openai", "langchain-openai>=0.3"):
        assert _alanlar(pip_package=paket) == ["pip_package"]
    assert _alanlar(node_type="N8") == ["node_type"]

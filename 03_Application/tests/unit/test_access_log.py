"""İstek logunda proje belirtecinin maskelenmesi (NFR-12)."""
import logging
import secrets

import pytest

pytestmark = pytest.mark.unit


def test_istek_logunda_belirtec_maskelenir(istemci, caplog):
    belirtec = secrets.token_urlsafe(32)
    with caplog.at_level(logging.INFO, logger="ragmimar.access"):
        istemci.get(f"/api/p/{belirtec}/schema?gizli=deger")
    satirlar = [kayit.getMessage() for kayit in caplog.records if kayit.name == "ragmimar.access"]
    assert len(satirlar) == 1
    assert f"/api/p/{belirtec[:6]}***/schema" in satirlar[0]
    assert "GET" in satirlar[0] and "404" in satirlar[0]
    butun_log = "\n".join(kayit.getMessage() for kayit in caplog.records)
    assert belirtec[:7] not in butun_log
    # Sorgu dizesi loga yazılmaz.
    assert "gizli" not in butun_log


def test_uvicorn_erisim_logu_kapali(uygulama):
    assert logging.getLogger("uvicorn.access").disabled

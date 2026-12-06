"""Günlük temizlik zamanlayıcısı (FR-23, Y-20). Veritabanı kullanılmaz."""
import logging

import pytest

from app import main

pytestmark = pytest.mark.unit


def test_temizlik_her_gun_cleanup_hour_saatinde():
    zamanlayici = main.zamanlayici_olustur(4)
    [gorev] = zamanlayici.get_jobs()
    alanlar = {alan.name: str(alan) for alan in gorev.trigger.fields}
    assert (alanlar["hour"], alanlar["minute"], alanlar["day"]) == ("4", "0", "*")
    assert gorev.func is main.temizlik_gorevi


def test_temizlik_hatasi_loglanir_uygulama_durmaz(monkeypatch, caplog):
    def bozuk_oturum():
        raise RuntimeError("veritabanı yok")

    monkeypatch.setattr("app.db.get_sessionmaker", lambda: bozuk_oturum)
    with caplog.at_level(logging.ERROR, logger="ragmimar.retention"):
        main.temizlik_gorevi()
    assert "Temizlik görevi başarısız oldu" in caplog.text


def test_uygulama_zamanlayiciyi_yasam_dongusunde_baslatir_ve_durdurur(monkeypatch):
    from fastapi.testclient import TestClient

    olaylar = []

    class SahteZamanlayici:
        def start(self):
            olaylar.append("start")

        def shutdown(self, wait):
            olaylar.append("shutdown")

    monkeypatch.setattr(main, "zamanlayici_olustur", lambda saat: SahteZamanlayici())
    with TestClient(main.create_app()):
        assert olaylar == ["start"]
    assert olaylar == ["start", "shutdown"]

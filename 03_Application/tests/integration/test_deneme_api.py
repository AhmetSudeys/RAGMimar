"""CR-01 Deneme Alanı uç noktaları (FR-24-FR-28, BR-14, BR-15). Sahte sağlayıcıyla çalışır."""
import pytest

from app.services.deneme.saglayicilar import YETKISIZ_MESAJI
from tests.integration.conftest import deneme_ac, durum_bekle

pytestmark = pytest.mark.integration


@pytest.mark.tc("TC-IT-31")
def test_uctan_uca_oturum(api, deneme_projesi):
    belirtec = deneme_projesi()
    uygunluk = api.get(f"/api/p/{belirtec}/deneme/uygunluk").json()
    assert uygunluk == {"uygun": True, "nedenler": [], "bilgiler": ["Deneme sırasında bellek içi FAISS kullanılacak."],
                        "gerekli_anahtarlar": ["OPENAI_API_KEY"], "openrouter_anahtarlari": ["OPENROUTER_API_KEY"]}

    acilis = deneme_ac(api, belirtec)
    assert acilis.status_code == 202
    oturum = acilis.json()["oturum"]
    assert len(oturum) == 43 and acilis.json()["durum"] == "HAZIRLANIYOR"
    durum = durum_bekle(api, belirtec, oturum)
    assert (durum["durum"], durum["adim"]) == ("HAZIR", "hazır")
    assert durum["parca_sayisi"] >= 1

    yanit = api.post(f"/api/p/{belirtec}/deneme/{oturum}/soru", json={"soru": "Kedi mama saatleri ne zaman?"})
    assert yanit.status_code == 200
    assert yanit.json()["cevap"]
    kaynaklar = yanit.json()["kaynaklar"]
    assert kaynaklar and {k["dosya"] for k in kaynaklar} == {"notlar.txt"}
    assert all(0 < len(k["alinti"]) <= 300 for k in kaynaklar)

    assert api.post(f"/api/p/{belirtec}/deneme/{oturum}/soru", json={"soru": "x" * 1001}).status_code == 422
    assert api.post(f"/api/p/{belirtec}/deneme/{oturum}/soru", json={"soru": "   "}).status_code == 422

    assert api.delete(f"/api/p/{belirtec}/deneme/{oturum}").status_code == 204
    kapali = api.get(f"/api/p/{belirtec}/deneme/{oturum}")
    assert (kapali.status_code, kapali.json()["message"]) == (404, "Oturum sona erdi, yeniden kurun")
    assert api.delete(f"/api/p/{belirtec}/deneme/{oturum}").status_code == 404


@pytest.mark.tc("TC-IT-32")
def test_gecerli_olmayan_projede_409(api, proje_olustur, sema_kaydet):
    taslak = proje_olustur(formats=["txt"], privacy="düşük")
    yanit = deneme_ac(api, taslak)
    assert (yanit.status_code, yanit.json()["error_code"]) == (409, "TRIAL_NOT_ALLOWED")
    uygunluk = api.get(f"/api/p/{taslak}/deneme/uygunluk").json()
    assert uygunluk["uygun"] is False and "TASLAK" in uygunluk["nedenler"][0]


@pytest.mark.tc("TC-IT-33")
def test_uygunsuz_semada_422(api, proje_olustur, sema_kaydet):
    # Türkçe – Tamamen Yerel seçimleri: N3, N6 ve N7 yerel model (BR-14).
    belirtec = proje_olustur()
    assert sema_kaydet(belirtec).json()["status"] == "GEÇERLİ"
    uygunluk = api.get(f"/api/p/{belirtec}/deneme/uygunluk").json()
    assert uygunluk["uygun"] is False
    assert uygunluk["nedenler"][0].startswith("Bu şema yerel model içerdiği için deneme alanında çalıştırılamaz.")
    yanit = deneme_ac(api, belirtec)
    assert yanit.status_code == 422
    assert {d["rule"] for d in yanit.json()["details"]} == {"BR-14"}


@pytest.mark.tc("TC-IT-34")
def test_eksik_anahtar_ve_dosya_hatalari_422(api, deneme_projesi):
    belirtec = deneme_projesi()
    eksik = deneme_ac(api, belirtec, anahtar="  ")
    assert eksik.status_code == 422
    assert [d["field"] for d in eksik.json()["details"]] == ["anahtarlar.OPENAI_API_KEY"]

    alti = [("dosyalar", (f"d{i}.txt", b"metin", "text/plain")) for i in range(6)]
    alti.append(("dosyalar", ("tablo.pdf", b"%PDF", "application/pdf")))
    yanit = deneme_ac(api, belirtec, dosyalar=alti)
    mesajlar = [d["message"] for d in yanit.json()["details"]]
    assert yanit.status_code == 422
    assert any("En fazla 5 dosya" in m for m in mesajlar) and any("tablo.pdf" in m for m in mesajlar)

    buyuk = [("dosyalar", ("buyuk.txt", b"a" * 10_485_761, "text/plain"))]
    assert "10.485.760" in deneme_ac(api, belirtec, dosyalar=buyuk).json()["details"][0]["message"]
    assert api.post(f"/api/p/{belirtec}/deneme", files=[("dosyalar", ("a.txt", b"a", "text/plain"))],
                    data={"anahtarlar": "liste"}).status_code == 422


@pytest.mark.tc("TC-IT-34")
def test_openrouter_anahtari_tek_basina_yeter(api, deneme_projesi):
    belirtec = deneme_projesi()
    dosya = [("dosyalar", ("a.txt", b"Kedi mama saatleri sabah yedi.", "text/plain"))]
    bos = api.post(f"/api/p/{belirtec}/deneme", files=dosya, data={"anahtarlar": '{"OPENROUTER_API_KEY": " "}'})
    assert [d["field"] for d in bos.json()["details"]] == ["anahtarlar.OPENAI_API_KEY"]
    yanit = api.post(f"/api/p/{belirtec}/deneme", files=dosya, data={"anahtarlar": '{"OPENROUTER_API_KEY": "or-1"}'})
    assert yanit.status_code == 202
    oturum = yanit.json()["oturum"]
    assert durum_bekle(api, belirtec, oturum)["durum"] == "HAZIR"
    assert api.delete(f"/api/p/{belirtec}/deneme/{oturum}").status_code == 204


@pytest.mark.tc("TC-IT-35")
def test_saglayici_401_hata_durumu(api, deneme_projesi):
    belirtec = deneme_projesi()
    acilis = deneme_ac(api, belirtec, anahtar="gecersiz-sk-ozel-deger")
    durum = durum_bekle(api, belirtec, acilis.json()["oturum"])
    assert (durum["durum"], durum["hata"]) == ("HATA", YETKISIZ_MESAJI)
    soru = api.post(f"/api/p/{belirtec}/deneme/{acilis.json()['oturum']}/soru", json={"soru": "merhaba"})
    assert (soru.status_code, soru.json()["error_code"]) == (409, "TRIAL_NOT_READY")
    for metin in (acilis.text, str(durum), soru.text):
        assert "gecersiz-sk-ozel-deger" not in metin


@pytest.mark.tc("TC-IT-36")
def test_dorduncu_oturum_503(api, deneme_projesi):
    belirtecler = [deneme_projesi(name=f"Deneme {i}") for i in range(4)]
    for belirtec in belirtecler[:3]:
        assert deneme_ac(api, belirtec).status_code == 202
    yanit = deneme_ac(api, belirtecler[3])
    assert (yanit.status_code, yanit.json()["error_code"]) == (503, "TRIAL_FULL")
    assert yanit.json()["message"] == "Deneme alanı şu anda dolu, birkaç dakika sonra tekrar deneyin"
    # Aynı projede yeni oturum eskisini kapatır, sınırı aşmaz.
    tekrar = deneme_ac(api, belirtecler[0])
    assert tekrar.status_code == 202


def test_baska_projenin_oturumuna_erisilemez(api, deneme_projesi):
    birinci, ikinci = deneme_projesi(name="Birinci"), deneme_projesi(name="İkinci")
    oturum = deneme_ac(api, birinci).json()["oturum"]
    assert api.get(f"/api/p/{ikinci}/deneme/{oturum}").status_code == 404

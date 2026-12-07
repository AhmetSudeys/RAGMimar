"""Arayüz akışları, Playwright ile (NFR-07, NFR-09 G1-G3, TC-ST-13-TC-ST-17, TC-ST-19, TC-ST-21).

Ön hazırlık (proje ve şema) API ile yapılır; test edilen akışın kendisi tarayıcıda yürür.
Her adımın ekran görüntüsü 05_Dynamic_Testing/kanit/ui/ altına yazılır.
Kurulum: pip install playwright && playwright install chromium
"""
import json
import os
import re
import uuid
from collections.abc import Iterator
from pathlib import Path

import pytest

from tests.system.conftest import BASE_URL, TEST_VERISI, ortam

playwright = pytest.importorskip("playwright.sync_api")
expect = playwright.expect

pytestmark = pytest.mark.system

KANIT = Path(__file__).resolve().parents[4] / "05_Dynamic_Testing" / "kanit" / "ui"


@pytest.fixture(scope="module")
def tarayici(istemci) -> Iterator:
    with playwright.sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def sayfa(tarayici):
    baglam = tarayici.new_context(base_url=BASE_URL, viewport={"width": 1366, "height": 768},
                                  permissions=["clipboard-read", "clipboard-write"], accept_downloads=True)
    s = baglam.new_page()
    yield s
    baglam.close()


def ekran(sayfa, ad: str) -> None:
    KANIT.mkdir(parents=True, exist_ok=True)
    sayfa.screenshot(path=str(KANIT / f"{ad}.png"), full_page=True)


def _dugum(sayfa, ad: str):
    """Şema editöründe başlığı ad olan düğüm düğmesi."""
    return sayfa.locator("button.editor-dugum", has=sayfa.locator(".asama-ad", has_text=ad))


@pytest.mark.tc("TC-ST-13")
def test_tanitim_ekrani(sayfa):
    sayfa.goto("/")
    asamalar = sayfa.locator("button.asama[aria-pressed]")
    expect(asamalar).to_have_count(7)
    for i in range(7):
        asamalar.nth(i).click()
        expect(asamalar.nth(i)).to_have_attribute("aria-pressed", "true")
        ekran(sayfa, f"st13_asama_{i + 1}")
    for metin in ("Yeni Proje", "JSON İçe Aktar", "Proje Bağlantısıyla Devam Et"):
        expect(sayfa.get_by_text(metin, exact=True).first).to_be_visible()


@pytest.mark.tc("TC-ST-21")
def test_proje_baglantisi_penceresi(sayfa, istemci):
    """G1: künye formuyla proje oluşturma, bağlantıyı kopyalama, hazır şablon uygulama."""
    sayfa.goto("/yeni")
    sayfa.fill("#name", "Arayüz G1")
    sayfa.fill("#description", "Arayüz testi için oluşturulan, hazır şablonla doldurulan bir proje açıklaması.")
    sayfa.select_option("#language", "tr")
    sayfa.get_by_label("pdf").check()
    sayfa.fill("#doc_count", "5000")
    sayfa.fill("#avg_pages", "20")
    sayfa.select_option("#privacy", "yüksek")
    ekran(sayfa, "g1_1_kunye")
    sayfa.locator("form button[type=submit]").click()

    # Diyalog da aynı adla etiketli; alan rolüyle seçilir.
    baglanti = sayfa.get_by_role("textbox", name="Proje bağlantısı")
    expect(baglanti).to_have_value(re.compile(r"/p/[A-Za-z0-9_-]{43}$"))
    expect(sayfa.get_by_text("Son değişiklikten 30 gün sonra silinir")).to_be_visible()
    sayfa.get_by_role("button", name="Kopyala").click()
    ekran(sayfa, "g1_2_baglanti")
    assert sayfa.evaluate("navigator.clipboard.readText()") == baglanti.input_value()
    belirtec = baglanti.input_value().rsplit("/", 1)[-1]
    try:
        sayfa.locator("dialog button.dugme-ana").click()
        sayfa.locator(".sablon", has_text="Türkçe – Tamamen Yerel").get_by_role("button", name="Uygula").click()
        expect(sayfa.locator("button.editor-dugum .rozet-kirmizi")).to_have_count(0)
        expect(sayfa.get_by_role("button", name="Kod Üret")).to_be_enabled()
        ekran(sayfa, "g1_3_sablon")
    finally:
        istemci.delete(f"/api/p/{belirtec}")


@pytest.mark.tc("TC-ST-14")
def test_sema_editoru_rozetler(sayfa, proje, kaydet):
    belirtec = proje()
    kaydet(belirtec, N3="Cohere embed-english-v3.0", N6=None)
    sayfa.goto(f"/p/{belirtec}")
    expect(sayfa.locator("button.editor-dugum")).to_have_count(7)
    expect(sayfa.locator("button.editor-dugum", has_text="Seçilmedi")).to_have_count(1)
    expect(sayfa.locator("button.editor-dugum .etiket", has_text="opsiyonel")).to_have_count(1)
    expect(sayfa.locator("button.editor-dugum .etiket", has_text="zorunlu")).to_have_count(6)
    expect(sayfa.locator("button.editor-dugum", has_text="Cohere embed-english-v3.0").locator(".rozet-kirmizi")) \
        .to_be_visible()
    expect(sayfa.locator("button.editor-dugum .rozet-yesil").first).to_be_visible()
    ekran(sayfa, "st14_rozetler")


@pytest.mark.tc("TC-ST-16")
def test_kod_uret_devre_disi(sayfa, proje, kaydet):
    """G2: Kritik uyumsuzluğu uyumlu alternatifle giderme."""
    belirtec = proje()
    kaydet(belirtec, N3="Cohere embed-english-v3.0")
    sayfa.goto(f"/p/{belirtec}")
    expect(sayfa.get_by_role("button", name="Kod Üret")).to_be_disabled()
    expect(sayfa.locator(".engeller")).to_contain_text("N3")
    ekran(sayfa, "g2_1_kritik")
    sayfa.locator("button.editor-dugum", has_text="Cohere embed-english-v3.0").click()
    sayfa.get_by_role("button", name="Uyumlu alternatifler").click()
    sayfa.locator(".alternatifler li button").first.click()
    expect(sayfa.locator("button.editor-dugum .rozet-kirmizi")).to_have_count(0)
    expect(sayfa.get_by_role("button", name="Kod Üret")).to_be_enabled()
    ekran(sayfa, "g2_2_duzeltildi")


@pytest.mark.tc("TC-ST-17")
def test_sablon_vazgec(sayfa, proje, kaydet):
    belirtec = proje()
    kaydet(belirtec)
    istekler: list[str] = []
    sayfa.on("request", lambda r: "/apply" in r.url and istekler.append(r.url))
    sayfa.goto(f"/p/{belirtec}")
    sayfa.locator(".sablon", has_text="Minimum").get_by_role("button", name="Uygula").click()
    expect(sayfa.locator("dialog[open]")).to_be_visible()
    ekran(sayfa, "st17_onay")
    sayfa.locator("dialog[open]").get_by_role("button", name="Vazgeç").click()
    expect(sayfa.locator("dialog[open]")).to_have_count(0)
    sayfa.wait_for_timeout(500)
    assert istekler == []


@pytest.mark.tc("TC-ST-15")
def test_kod_onizleme(sayfa, proje, kaydet):
    """G3: kod üretip ZIP indirme."""
    belirtec = proje()
    kaydet(belirtec)  # sürüm 2, GEÇERLİ
    sayfa.goto(f"/p/{belirtec}")
    sayfa.get_by_role("button", name="Kod Üret").click()
    expect(sayfa).to_have_url(re.compile(r"/kod$"))
    expect(sayfa.locator(".dosya-agaci button")).to_have_count(8)
    expect(sayfa.locator(".mermaid-diyagram svg")).to_be_visible()
    ekran(sayfa, "g3_1_readme")
    sayfa.locator(".dosya-agaci button", has_text="query.py").click()
    expect(sayfa.locator(".dosya-icerigi .token").first).to_be_visible()
    ekran(sayfa, "g3_2_query")
    with sayfa.expect_download() as indirme:
        sayfa.get_by_role("button", name="ZIP İndir").click()
    assert indirme.value.suggested_filename == "hukuk-asistani_v2.zip"


@pytest.mark.tc("TC-ST-19")
def test_yonetici_ekranlari(sayfa, istemci, proje, katalog):
    sayfa.goto("/admin")
    sayfa.fill("#email", ortam("RAGMIMAR_YONETICI_EPOSTA"))
    sayfa.fill("#parola", ortam("RAGMIMAR_YONETICI_PAROLA"))
    sayfa.get_by_role("button", name="Giriş Yap").click()
    expect(sayfa).to_have_url(re.compile(r"/admin/katalog$"))

    # Boş dil listesi: hata alanın altında.
    sayfa.get_by_role("button", name="Yeni Bileşen").click()
    ad = f"Arayüz testi bileşeni {uuid.uuid4().hex[:8]}"
    sayfa.fill("#b-ad", ad)
    sayfa.select_option("#b-dugum", "N3")
    sayfa.fill("#b-dimension", "768")
    sayfa.fill("#b-max_token", "512")
    sayfa.fill("#b-model", "test/model")
    sayfa.fill("#b-sinif", "langchain_huggingface.HuggingFaceEmbeddings")
    sayfa.fill("#b-pip", "langchain-huggingface==1.0.0")
    sayfa.get_by_role("button", name="Kaydet").click()
    expect(sayfa.locator("fieldset + .hata-metni, fieldset ~ .hata-metni").first).to_be_visible()
    ekran(sayfa, "st19_1_bos_dil")

    # Kaydedip bir projede kullan, sonra sil: pasif yapılır ve kullanıcı listesinde görünmez.
    sayfa.get_by_label("tr").check()
    sayfa.get_by_role("button", name="Kaydet").click()
    satir = sayfa.locator("tr", has_text=ad)
    expect(satir).to_be_visible()
    kimlik = next(b["id"] for b in istemci.get("/api/catalog", params={"node": "N3"}).json() if b["name"] == ad)
    belirtec = proje()
    istemci.put(f"/api/p/{belirtec}/schema", json={
        "nodes": {"N1": None, "N2": None, "N3": {"component_id": kimlik}, "N4": None, "N5": None, "N6": None,
                  "N7": None},
        "params": {"chunk_size": 512, "chunk_overlap": 50, "top_k": 5}})
    satir.get_by_role("button", name="Sil").click()
    expect(sayfa.get_by_text("kullanımda olduğu için pasif yapıldı")).to_be_visible()
    expect(satir.locator(".rozet-gri")).to_have_text("Pasif")
    ekran(sayfa, "st19_2_pasif")
    assert ad not in [b["name"] for b in istemci.get("/api/catalog").json()]

    # Parola kuralı ihlali.
    sayfa.goto("/admin/parola")
    sayfa.fill("#mevcut", ortam("RAGMIMAR_YONETICI_PAROLA"))
    sayfa.fill("#yeni", "admin123")
    sayfa.get_by_role("button", name="Parolayı Değiştir").click()
    expect(sayfa.get_by_text("büyük harf")).to_be_visible()
    ekran(sayfa, "st19_3_parola")


XSS_YUKLERI = [y["yuk"] for y in json.loads((TEST_VERISI / "guvenlik_yukleri.json").read_text("utf-8"))["yukler"]
               if y["tur"] == "XSS"]


@pytest.mark.tc("TC-SEC-05")
def test_xss_calismaz(sayfa, istemci, proje, kaydet):
    """NFR-07: 9 XSS yükü proje adı olarak editörde, kod önizlemede ve yönetici kataloğunda düz metin görünür."""
    assert len(XSS_YUKLERI) == 9
    diyaloglar: list[str] = []
    sayfa.on("dialog", lambda d: (diyaloglar.append(d.message), d.dismiss()))
    for i, yuk in enumerate(XSS_YUKLERI, 1):
        belirtec = proje(name=yuk)
        kaydet(belirtec)
        assert istemci.post(f"/api/p/{belirtec}/generate").status_code == 200
        sayfa.goto(f"/p/{belirtec}")
        expect(sayfa.locator("h1").first).to_have_text(yuk.replace("\n", " "))
        sayfa.goto(f"/p/{belirtec}/kod")
        expect(sayfa.locator(".dosya-agaci button")).to_have_count(8)
        # BUG-06 retest: 9. yükteki satır sonları README'de ikinci mermaid bloğu açmamalı, diyagram çizilmeli.
        expect(sayfa.locator(".mermaid-diyagram svg")).to_have_count(1)
        sayfa.wait_for_timeout(500)
        if i == 1:
            ekran(sayfa, "nfr07_betik")

    eposta, parola = os.environ.get("RAGMIMAR_YONETICI_EPOSTA"), os.environ.get("RAGMIMAR_YONETICI_PAROLA")
    if eposta and parola:  # yönetici bilgisi varsa katalog ekranı da denenir
        jeton = istemci.post("/api/admin/login", json={"email": eposta, "password": parola}).json()["access_token"]
        yetki = {"Authorization": f"Bearer {jeton}"}
        kimlikler = []
        for i, yuk in enumerate(XSS_YUKLERI):
            yanit = istemci.post("/api/catalog", headers=yetki, json={
                "name": f"{yuk} {i}", "node_type": "N4", "deployment": "yerel",
                "attributes": {"max_vectors": 1000, "max_dimension": 1024},
                "langchain_class": "langchain_community.vectorstores.FAISS", "pip_package": "faiss-cpu==1.12.0",
                "env_vars": []})
            assert yanit.status_code == 201, yanit.text
            kimlikler.append(yanit.json()["id"])
        try:
            sayfa.goto("/admin")
            sayfa.fill("#email", eposta)
            sayfa.fill("#parola", parola)
            sayfa.get_by_role("button", name="Giriş Yap").click()
            expect(sayfa.locator("tr", has_text=f"{XSS_YUKLERI[0]} 0")).to_be_visible()
            sayfa.wait_for_timeout(500)
            ekran(sayfa, "sec05_katalog")
        finally:
            for kimlik in kimlikler:
                istemci.delete(f"/api/catalog/{kimlik}", headers=yetki)
    assert diyaloglar == []

"""CR-01 Deneme Alanı arayüzü, Playwright ile (FR-24-FR-28).

Çalışan sistemin sahte sağlayıcıyla başlatılmış olması gerekir: `DENEME_SAGLAYICI=sahte docker compose up -d --build`.
Gerçek sağlayıcıya istek gitmez. Ekran görüntüleri 05_Dynamic_Testing/kanit/ui/deneme/ altına yazılır.
Test case'ler: TC-ST-23 ve TC-ST-24.
"""
from collections.abc import Iterator
from pathlib import Path

import pytest

from tests.system.conftest import BASE_URL

playwright = pytest.importorskip("playwright.sync_api")
expect = playwright.expect

pytestmark = pytest.mark.system

KANIT = Path(__file__).resolve().parents[4] / "05_Dynamic_Testing" / "kanit" / "ui" / "deneme"
UYGUN_SEMA = {"N1": "Metin ve Markdown Yükleyici (TextLoader)", "N3": "OpenAI text-embedding-3-small",
              "N4": "FAISS", "N5": "Benzerlik araması", "N6": None, "N7": "OpenAI GPT-4o mini"}
METIN = ("Kedi mama saatleri sabah yedi ve akşam altıdır. Köpek yürüyüşü öğleden sonra yapılır. "
         "Akvaryum suyu haftada bir değişir.\n") * 5


@pytest.fixture(scope="module")
def tarayici(istemci) -> Iterator:
    with playwright.sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def sayfa(tarayici):
    baglam = tarayici.new_context(base_url=BASE_URL, viewport={"width": 1366, "height": 768})
    s = baglam.new_page()
    yield s
    baglam.close()


def ekran(sayfa, ad: str) -> None:
    KANIT.mkdir(parents=True, exist_ok=True)
    sayfa.screenshot(path=str(KANIT / f"{ad}.png"), full_page=True)


@pytest.mark.tc("TC-ST-23")
def test_deneme_alani_uctan_uca(sayfa, istemci, proje, kaydet):
    belirtec = proje(name="Deneme Arayüzü", formats=["txt", "md"], privacy="düşük")
    assert kaydet(belirtec, **UYGUN_SEMA).json()["status"] == "GEÇERLİ"

    sayfa.goto(f"/p/{belirtec}")
    dugme = sayfa.get_by_role("button", name="Deneme Alanı", exact=True)
    expect(dugme).to_be_enabled()
    expect(sayfa.get_by_text("Deneme sırasında bellek içi FAISS kullanılacak.")).to_be_visible()
    ekran(sayfa, "1_editor_dugme")
    dugme.click()

    expect(sayfa).to_have_url(f"{BASE_URL}/p/{belirtec}/deneme")
    expect(sayfa.get_by_role("heading", name="Dokümanları Yükle")).to_be_visible()
    sayfa.get_by_label("Dosya seç").set_input_files(
        {"name": "notlar.txt", "mimeType": "text/plain", "buffer": METIN.encode()})
    expect(sayfa.get_by_text("notlar.txt")).to_be_visible()
    anahtar = sayfa.get_by_label("OPENAI_API_KEY", exact=True)
    expect(anahtar).to_have_attribute("type", "password")
    anahtar.fill("sk-sahte-arayuz-testi")
    ekran(sayfa, "2_yukleme_ve_anahtar")
    sayfa.get_by_role("button", name="Sistemi Kur").click()

    expect(sayfa.get_by_role("heading", name="Sohbet")).to_be_visible(timeout=30_000)
    ekran(sayfa, "3_hazir")
    assert sayfa.evaluate("Object.keys(localStorage).length + Object.keys(sessionStorage).length") == 0

    sayfa.get_by_label("Soru").fill("Kedi mama saatleri ne zaman?")
    sayfa.get_by_role("button", name="Sor").click()
    expect(sayfa.get_by_text("Sahte cevap")).to_be_visible(timeout=15_000)
    sayfa.get_by_text("Kaynaklar (").click()
    expect(sayfa.locator(".mesaj-cevap details li").first).to_contain_text("notlar.txt")
    ekran(sayfa, "4_cevap_ve_kaynaklar")

    sayfa.get_by_role("button", name="Kapat").click()
    expect(sayfa).to_have_url(f"{BASE_URL}/p/{belirtec}")


@pytest.mark.tc("TC-ST-24")
def test_uygun_olmayan_semada_dugme_devre_disi(sayfa, proje, kaydet):
    belirtec = proje(name="Yerel Şema")
    assert kaydet(belirtec).json()["status"] == "GEÇERLİ"  # Türkçe – Tamamen Yerel seçimleri
    sayfa.goto(f"/p/{belirtec}")
    expect(sayfa.get_by_role("button", name="Deneme Alanı", exact=True)).to_be_disabled()
    expect(sayfa.get_by_text("Bu şema yerel model içerdiği için deneme alanında çalıştırılamaz.",
                             exact=False)).to_be_visible()
    ekran(sayfa, "5_uygun_olmayan_sema")

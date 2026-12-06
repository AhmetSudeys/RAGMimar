"""Katalogdaki paketleri birlikte kurar ve her sınıf yolunu import eder.

python:3.11-slim konteyneri içinde çalışır, repo /repo altına bağlanır.
Doğrudan çalıştırmayın; calistir.ps1 veya calistir.sh kullanın.
"""

import datetime
import importlib
import json
import platform
import subprocess
import sys
import traceback
from pathlib import Path

REPO = Path("/repo")
KATALOG = REPO / "03_Application/src/backend/app/seed/catalog.json"
CEKIRDEK = REPO / "03_Application/src/backend/app/codegen/core_packages.txt"
CIKTI = REPO / "02_Test_Planning/Test_Data/paket_dogrulama_sonucu.txt"
TORCH_CPU = "https://download.pytorch.org/whl/cpu"

# Üretilen kodun çekirdek paketlerden kullandığı sınıflar (Y-01 ve N6 için)
CEKIRDEK_SINIFLAR = [
    "langchain_classic.retrievers.EnsembleRetriever",
    "langchain_classic.retrievers.ContextualCompressionRetriever",
    "langchain_classic.retrievers.document_compressors.CrossEncoderReranker",
    "langchain_core.documents.Document",
    "yaml.safe_load",
    "dotenv.load_dotenv",
    "tiktoken.get_encoding",
    # BSHTMLLoader bs_kwargs verilmezse lxml ayrıştırıcısını ister (HTML ve Karma Yükleyici)
    "lxml.etree.XMLParser",
]

# pip freeze çıktısında paket adlarının yanında gösterilecek önemli dolaylı bağımlılıklar
DOLAYLI = ["anthropic", "chromadb", "cohere", "huggingface-hub", "numpy", "ollama", "openai",
           "psycopg", "psycopg-binary", "qdrant-client", "torch", "transformers"]


def ad(paket):
    return paket.split("==")[0].lower().replace("_", "-")


def main():
    bilesenler = json.loads(KATALOG.read_text(encoding="utf-8"))["bilesenler"]
    cekirdek = [s.strip() for s in CEKIRDEK.read_text(encoding="utf-8").splitlines() if s.strip()]
    paketler = sorted(set(cekirdek) | {b["pip_package"] for b in bilesenler}, key=str.lower)

    kurulum = subprocess.run(
        [sys.executable, "-m", "pip", "install", "--no-input", "--extra-index-url", TORCH_CPU, *paketler],
        capture_output=True, text=True)
    print(kurulum.stdout[-3000:], kurulum.stderr[-3000:], sep="\n")

    satirlar = [
        "RAGMimar paket doğrulama sonucu",
        "Tarih: " + datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "Platform: " + platform.platform(),
        "Python: " + sys.version.split()[0],
        "Kurulum komutu: pip install --extra-index-url " + TORCH_CPU + " <aşağıdaki paketler>",
        "Kurulum çıkış kodu: " + str(kurulum.returncode),
        "",
        "Kurulması istenen paketler:",
        *("  " + p for p in paketler),
        "",
    ]
    if kurulum.returncode != 0:
        satirlar += ["KURULUM HATASI:", *("  " + s for s in kurulum.stderr.strip().splitlines()[-30:])]
        CIKTI.write_text("\n".join(satirlar) + "\n", encoding="utf-8")
        return 1

    istenen = {ad(p) for p in paketler} | set(DOLAYLI)
    freeze = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout
    satirlar += ["Kurulan sürümler (pip freeze, ilgili paketler):"]
    satirlar += ["  " + s for s in freeze.splitlines() if ad(s) in istenen]
    satirlar += [""]

    yollar = [(b["name"], b["langchain_class"]) for b in bilesenler]
    yollar += [("çekirdek", y) for y in CEKIRDEK_SINIFLAR]
    tamam = 0
    satirlar += ["Sınıf yolu kontrolü:"]
    for isim, yol in yollar:
        modul, sinif = yol.rsplit(".", 1)
        try:
            getattr(importlib.import_module(modul), sinif)
            satirlar.append(f"  TAMAM  {yol}  ({isim})")
            tamam += 1
        except Exception as hata:  # noqa: BLE001 - her hatayı rapora yazmak istiyoruz
            satirlar.append(f"  HATA   {yol}  ({isim})")
            satirlar.append("         " + traceback.format_exception_only(hata)[-1].strip())
    satirlar += ["", f"Özet: {tamam}/{len(yollar)} sınıf yolu TAMAM"]

    # Import yetmez: BSHTMLLoader eksik ayrıştırıcıyı ancak nesne kurulurken fark eder.
    calisma_tamam = html_yukleyici_dene(satirlar)

    CIKTI.write_text("\n".join(satirlar) + "\n", encoding="utf-8")
    print("\n".join(satirlar))
    return 0 if tamam == len(yollar) and calisma_tamam else 1


def html_yukleyici_dene(satirlar):
    """BSHTMLLoader'ı üretilen koddaki gibi varsayılan ayarlarla kurup küçük bir HTML dosyası okur."""
    import tempfile

    satirlar += ["", "Çalışma kontrolü:"]
    try:
        from langchain_community.document_loaders import BSHTMLLoader

        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as dosya:
            dosya.write("<html><head><title>Deneme</title></head><body>RAGMimar</body></html>")
        icerik = BSHTMLLoader(dosya.name).load()[0].page_content
        basarili = "RAGMimar" in icerik
    except Exception as hata:  # noqa: BLE001 - hatayı rapora yazmak istiyoruz
        satirlar.append("  HATA   BSHTMLLoader varsayılan ayarlarla HTML okuyamadı")
        satirlar.append("         " + traceback.format_exception_only(hata)[-1].strip())
        return False
    satirlar.append(("  TAMAM  " if basarili else "  HATA   ") + "BSHTMLLoader varsayılan ayarlarla HTML okudu")
    return basarili


if __name__ == "__main__":
    sys.exit(main())

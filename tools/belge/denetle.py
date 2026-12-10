"""Teslim belgelerinin Markdown kaynaklarını GELISTIRME.md bölüm 13'teki yazım kurallarına göre denetler.

Kullanım: py -3.11 tools/belge/denetle.py [dosya.md ...]   dosya verilmezse kaynak/ klasörlerindeki teslim belgeleri
(adı büyük harfle başlayanlar) taranır; küçük harfle başlayanlar ham kayıttır.

Denetlenenler:
- uzun tire (— ve –); hazır şablon adlarındaki "–" SRS'teki ad olduğu için serbesttir
- şapkalı harfler (â, î, û)
- kod bloğu ve tablo dışında, kısaltma veya kimlik içermeyen parantezli açıklamalar
- belge başı: başlık ve altındaki bilgi bloğu (Ders, Proje, Hazırlayanlar, Sürüm, Tarih)
- yapay görünen kalıplar: İngilizce tarih kutusu, "Page x of y", süs sözcükleri
Bir sorun bulunursa satır numarasıyla yazar ve 1 ile çıkar.
"""
import re
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
KLASORLER = ["02_Test_Planning", "04_Static_Verification", "05_Dynamic_Testing", "06_Validation",
             "07_Defect_Management", "08_Final_Assessment"]
SERBEST_ADLAR = ("Türkçe – Tamamen Yerel", "İngilizce – Bulut API", "Minimum – Hızlı Başlangıç")
BILGI_ALANLARI = ("Ders", "Proje", "Hazırlayanlar", "Sürüm", "Tarih")
SUS_SOZCUKLERI = ("kapsamlı", "sorunsuz", "güçlü bir", "son derece", "mükemmel", "devrim", "eşsiz",
                  "harika", "kusursuz", "en iyi şekilde")
INGILIZCE_KALIPLAR = (r"\bPage \d+ of \d+\b", r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{1,2}, \d{4}\b")
# Parantez içinde izin verilenler: kimlik, kısaltma, sayı, birim, dosya veya kod adı.
PARANTEZ_SERBEST = re.compile(r"^[A-ZÇĞİÖŞÜ0-9][A-ZÇĞİÖŞÜ0-9\-_.,/ %+]*$|^[^\s]+\.(md|pdf|xlsx|py|yaml|json|txt)$|"
                              r"^`[^`]+`$|^\d")


def _parantez_sorunlu(icerik: str) -> bool:
    icerik = icerik.strip()
    if not icerik or PARANTEZ_SERBEST.match(icerik):
        return False
    # Birden çok kelimeli açıklama ise sorunlu sayılır.
    return len(icerik.split()) >= 3


def _satir_sorunlari(satir: str) -> list[str]:
    """Kod bloğu dışındaki tek bir satırdaki yazım sorunları."""
    temiz = satir
    for ad in SERBEST_ADLAR:
        temiz = temiz.replace(ad, "")
    temiz = re.sub(r"`[^`]*`", "", temiz)
    sorunlar = []
    if "—" in temiz or "–" in temiz:
        sorunlar.append("uzun tire")
    if re.search(r"[âîûÂÎÛ]", temiz):
        sorunlar.append("şapkalı harf")
    if any(re.search(k, temiz) for k in INGILIZCE_KALIPLAR):
        sorunlar.append("İngilizce tarih veya sayfa kalıbı")
    sorunlar += [f"süs sözcüğü '{s}'" for s in SUS_SOZCUKLERI if s in temiz.lower()]
    if not temiz.lstrip().startswith("|"):
        sorunlar += [f"parantezli açıklama '({p[:40]})'" for p in re.findall(r"\(([^()]*)\)", temiz)
                     if _parantez_sorunlu(p)]
    return sorunlar


def denetle(yol: Path) -> list[str]:
    satirlar = yol.read_text(encoding="utf-8").splitlines()
    sorunlar = []
    kod_blogu = False
    alinti = False  # UAT tabloları değerlendiricilerin kendi ifadesidir, olduğu gibi alınır.
    for no, satir in enumerate(satirlar, 1):
        if satir.startswith("<!-- uret:uat_"):
            alinti = True
        elif alinti and satir.startswith("<!-- /uret -->"):
            alinti = False
        elif satir.strip().startswith("```"):
            kod_blogu = not kod_blogu
        elif not kod_blogu and not alinti:
            sorunlar += [f"{no}: {s}" for s in _satir_sorunlari(satir)]
    if not satirlar or not satirlar[0].startswith("# "):
        sorunlar.append("1: belge başlıkla başlamıyor")
    if yol.name == "README.md":
        return sorunlar  # README bir rapor değil, bilgi bloğu taşımaz.
    bas = " ".join(satirlar[:20])
    sorunlar +=[f"belge başı: '{a}' satırı yok" for a in BILGI_ALANLARI if f"<td>{a}</td>" not in bas]
    return sorunlar


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    dosyalar = [Path(a) for a in argv] or [p for k in KLASORLER for p in sorted((KOK / k).glob("**/kaynak/*.md"))
                                           if p.stem[:1].isupper()]
    hata = 0
    for yol in dosyalar:
        sorunlar = denetle(yol)
        if sorunlar:
            hata = 1
            print(f"{yol.relative_to(KOK) if yol.is_relative_to(KOK) else yol}:")
            for s in sorunlar:
                print(f"  {s}")
    print("Denetim tamam." if not hata else "Sorun bulundu.")
    return hata


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

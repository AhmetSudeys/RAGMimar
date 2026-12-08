"""Kalite metrikleri: v1.0 ve v1.1 için yönergedeki tanımlarla, aynı kapsamda hesaplanır.

Kullanım: py -3.11 tools/metrikler.py
Yazılan: 08_Final_Assessment/ham/metrikler.json; ekrana özet tablo.

Kaynaklar:
- 02_Test_Planning/kaynak/yurutme_kaydi.yaml: test case sonuçları
- 02_Test_Planning/kaynak/gereksinimler.yaml ve test_cases.yaml: gereksinimler ve testlerle eşleme
- 07_Defect_Management/kaynak/hatalar.json: GitHub Issues'tan alınan hata kayıtları
- 05_Dynamic_Testing/Coverage_Report/coverage_v1.0.xml ve coverage_v1.1.xml
- 04_Static_Verification/ham/<sürüm>/radon_raw.json: SLOC, yalnızca backend `app` klasörü

Tanımlar:
- Test Pass Rate = Pass / (Pass + Fail) x 100
- Requirements Coverage = en az bir tamamlanmış testle değerlendirilen gereksinim / toplam gereksinim x 100.
  Tamamlanmış test Pass veya Fail sonucu olan testtir; Not Run ve Blocked sayılmaz. v1.0'da CR-01 ile eklenen
  gereksinimler toplamın dışındadır.
- Defect Density = doğrulanmış benzersiz hata / KLOC. Hata, o sürümün testleri bitene kadar bulunanlardır;
  KLOC = SLOC / 1000.
- Defect Closure Rate = kapatılan hata / raporlanan doğrulanmış hata x 100, sürümün yayımlandığı anda.
Payda sıfırsa N/A.
"""
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import yaml

KOK = Path(__file__).resolve().parents[1]
SURUMLER = ("v1.0", "v1.1")
DURUMLAR = ("Pass", "Fail", "Blocked", "Not Run")
# Hatanın bulunduğu sürüm: Issue gövdesindeki "Tespit edilen sürüm" bölümünden.
TESPIT = re.compile(r"### Tespit[^\n]*\n+([^\n]+)")
# v1.0 yayımlandığında kapalı olan hatalar: Issue'nun kapanış tarihi v1.0 etiketinden önce.
V10_TARIHI = "2026-12-06T21:23"


def _oran(pay: float, payda: float, basamak: int = 2):
    return "N/A" if payda == 0 else round(100 * pay / payda, basamak)


def _yaml(yol: str):
    return yaml.safe_load((KOK / yol).read_text("utf-8"))


def test_sayilari(kayit: list[dict], surum: str) -> dict:
    sayac = Counter(k["durum"] for k in kayit if k["surum"] == surum)
    sayilar = {d: sayac.get(d, 0) for d in DURUMLAR}
    sayilar["Toplam"] = sum(sayilar.values())
    sayilar["Test Pass Rate"] = _oran(sayilar["Pass"], sayilar["Pass"] + sayilar["Fail"])
    return sayilar


def gereksinim_kapsami(kayit: list[dict], surum: str) -> dict:
    gereksinimler = _yaml("02_Test_Planning/kaynak/gereksinimler.yaml")["gereksinimler"]
    if surum == "v1.0":
        gereksinimler = [g for g in gereksinimler if "CR-01" not in g["baslik"]]
    testler = _yaml("02_Test_Planning/kaynak/test_cases.yaml")["test_cases"]
    tamamlanan = {k["id"] for k in kayit if k["surum"] == surum and k["durum"] in ("Pass", "Fail")}
    sonuc = {}
    for tur in ("FR", "NFR", "BR"):
        grup = [g for g in gereksinimler if g["tur"] == tur]
        kapsanan = [g["id"] for g in grup
                    if any(g["id"] in t["gereksinimler"] and t["id"] in tamamlanan for t in testler)]
        eksik = [g["id"] for g in grup if g["id"] not in kapsanan]
        sonuc[tur] = {"kapsanan": len(kapsanan), "toplam": len(grup), "oran": _oran(len(kapsanan), len(grup)),
                      "kapsanmayan": eksik}
    fr_nfr_kapsanan = sonuc["FR"]["kapsanan"] + sonuc["NFR"]["kapsanan"]
    fr_nfr_toplam = sonuc["FR"]["toplam"] + sonuc["NFR"]["toplam"]
    sonuc["FR ve NFR"] = {"kapsanan": fr_nfr_kapsanan, "toplam": fr_nfr_toplam,
                          "oran": _oran(fr_nfr_kapsanan, fr_nfr_toplam)}
    return sonuc


def _sloc(surum: str) -> int:
    raw = json.loads((KOK / "04_Static_Verification/ham" / surum / "radon_raw.json").read_text("utf-8"))
    return sum(v["sloc"] for v in raw.values() if isinstance(v, dict) and "sloc" in v)


def hata_metrikleri(surum: str) -> dict:
    hatalar = json.loads((KOK / "07_Defect_Management/kaynak/hatalar.json").read_text("utf-8"))

    def tespit(h: dict) -> str:
        m = TESPIT.search(h["body"] or "")
        return m.group(1) if m else ""

    if surum == "v1.0":
        bulunan = [h for h in hatalar if tespit(h).startswith("v1.0")]
        kapali = [h for h in bulunan if h["closedAt"] and h["closedAt"][:16] < V10_TARIHI]
    else:
        bulunan = hatalar
        kapali = [h for h in bulunan if h["state"] == "CLOSED"]
    sloc = _sloc(surum)
    return {"bulunan_hata": len(bulunan), "hatalar": [h["title"].split(":")[0] for h in bulunan],
            "sloc": sloc, "kloc": round(sloc / 1000, 3),
            "Defect Density": "N/A" if sloc == 0 else round(len(bulunan) / (sloc / 1000), 2),
            "kapatilan": len(kapali), "Defect Closure Rate": _oran(len(kapali), len(bulunan))}


def kapsam(surum: str) -> dict:
    kok = ET.parse(KOK / f"05_Dynamic_Testing/Coverage_Report/coverage_{surum}.xml").getroot()  # noqa: S314
    satir, kapsanan = int(kok.get("lines-valid")), int(kok.get("lines-covered"))
    dal, kapsanan_dal = int(kok.get("branches-valid")), int(kok.get("branches-covered"))
    return {"satir": satir, "kapsanan_satir": kapsanan, "Statement Coverage": _oran(kapsanan, satir),
            "dal": dal, "kapsanan_dal": kapsanan_dal, "Branch Coverage": _oran(kapsanan_dal, dal)}


def main() -> None:
    kayit = _yaml("02_Test_Planning/kaynak/yurutme_kaydi.yaml")["kayitlar"]
    sonuc = {s: {"testler": test_sayilari(kayit, s), "gereksinim_kapsami": gereksinim_kapsami(kayit, s),
                 "hatalar": hata_metrikleri(s), "kapsam": kapsam(s)} for s in SURUMLER}
    cikti = KOK / "08_Final_Assessment/ham/metrikler.json"
    cikti.parent.mkdir(parents=True, exist_ok=True)
    cikti.write_text(json.dumps(sonuc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    for s in SURUMLER:
        t, g, h, k = (sonuc[s][a] for a in ("testler", "gereksinim_kapsami", "hatalar", "kapsam"))
        print(f"{s}: Pass {t['Pass']}, Fail {t['Fail']}, Blocked {t['Blocked']}, Not Run {t['Not Run']}, "
              f"Pass Rate {t['Test Pass Rate']}; FR {g['FR']['oran']}, NFR {g['NFR']['oran']}, "
              f"FR+NFR {g['FR ve NFR']['oran']}, BR {g['BR']['oran']}; hata {h['bulunan_hata']}, "
              f"KLOC {h['kloc']}, yoğunluk {h['Defect Density']}, kapatma {h['Defect Closure Rate']}; "
              f"statement {k['Statement Coverage']}, branch {k['Branch Coverage']}")
    print(f"{cikti.relative_to(KOK)} yazıldı.")


if __name__ == "__main__":
    main()

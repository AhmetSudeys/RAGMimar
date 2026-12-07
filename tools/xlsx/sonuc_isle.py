"""Bir sürümün test sonuçlarını yürütme kaydına işler ve Excel dosyalarını yeniden üretir.

Kullanım: py -3.11 tools/xlsx/sonuc_isle.py v1.0

Okunanlar:
- 05_Dynamic_Testing/sonuclar/<sürüm>/*.xml: pytest JUnit XML'leri (tc özelliğinden test ID'si)
- 02_Test_Planning/kaynak/elle_sonuclar_<sürüm>.yaml: elle, CI'da veya betikle yürütülen testlerin sonuçları
Yazılan: 02_Test_Planning/kaynak/yurutme_kaydi.yaml. Aynı sürümün eski satırları değiştirilir, diğer sürümlerin
satırları korunur. Ardından Test_Cases.xlsx ve Traceability_Matrix.xlsx bu kayıttan üretilir.

Bir test case'e bağlı birden çok pytest testi varsa: biri başarısızsa Fail, hepsi geçtiyse Pass, aksi halde Not Run.
"""
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import date
from pathlib import Path

import yaml

import rtm
import test_cases
from test_cases import oku as testleri_oku

KOK = Path(__file__).resolve().parents[2]
KAYIT = KOK / "02_Test_Planning" / "kaynak" / "yurutme_kaydi.yaml"
DURUMLAR = ("Pass", "Fail", "Blocked", "Not Run")


def junit_oku(klasor: Path) -> dict[str, list[tuple[str, str, str]]]:
    """Test ID -> [(durum, pytest test adı, ayrıntı)]."""
    sonuclar = defaultdict(list)
    for dosya in sorted(klasor.glob("*.xml")):
        # Kendi pytest çalıştırmalarımızın JUnit çıktısı; dışarıdan gelen veri değil.
        for tc in ET.parse(dosya).iter("testcase"):  # noqa: S314
            ad = f"{tc.get('classname')}::{tc.get('name')}"
            hata = tc.find("failure") if tc.find("failure") is not None else tc.find("error")
            if hata is not None:
                mesaj = hata.get("message") or ""
                durum, ayrinti = "Fail", mesaj.splitlines()[0][:200] if mesaj else ""
            elif tc.find("skipped") is not None:
                durum, ayrinti = "Not Run", (tc.find("skipped").get("message") or "atlandı")[:200]
            else:
                durum, ayrinti = "Pass", ""
            for p in tc.iter("property"):
                if p.get("name") == "tc":
                    sonuclar[p.get("value")].append((durum, ad, ayrinti, dosya.name))
    return sonuclar


def birlestir(kayitlar: list[tuple[str, str, str, str]]) -> tuple[str, str, str]:
    durumlar = [k[0] for k in kayitlar]
    if "Fail" in durumlar:
        durum = "Fail"
    elif all(d == "Pass" for d in durumlar):
        durum = "Pass"
    else:
        durum = "Not Run"
    gecen = durumlar.count("Pass")
    ozet = f"pytest: {len(durumlar)} testten {gecen} geçti"
    sorunlar = [f"{k[1].rsplit('::', 1)[-1]}: {k[0]} {k[2]}".strip() for k in kayitlar if k[0] != "Pass"]
    gercek = ozet + ("; " + "; ".join(sorunlar) if sorunlar else "")
    kanit = ", ".join(sorted({f"05_Dynamic_Testing/sonuclar/{{surum}}/{k[3]}" for k in kayitlar}))
    return durum, gercek, kanit


def main() -> None:
    surum = sys.argv[1]
    commit = subprocess.check_output(["git", "rev-parse", "--short", f"{surum}^{{commit}}"], cwd=KOK, text=True).strip()
    testler, _ = testleri_oku()
    junit = junit_oku(KOK / "05_Dynamic_Testing" / "sonuclar" / surum)
    elle_dosya = KOK / "02_Test_Planning" / "kaynak" / f"elle_sonuclar_{surum}.yaml"
    elle = {}
    if elle_dosya.exists():
        elle = {e["id"]: e for e in yaml.safe_load(elle_dosya.read_text("utf-8"))["sonuclar"]}
    bugun = date.today().isoformat()

    yeni = []
    for tc in testler:
        tid = tc["id"]
        if tid in elle:
            e = elle[tid]
            if e["durum"] not in DURUMLAR:
                raise ValueError(f"{tid}: bilinmeyen durum {e['durum']!r}")
            satir = {"durum": e["durum"], "gercek_sonuc": e["gercek_sonuc"], "kanit": e.get("kanit", ""),
                     "tarih": str(e["tarih"]), "bug_id": e.get("bug_id", "")}
        elif tid in junit:
            durum, gercek, kanit = birlestir(junit[tid])
            satir = {"durum": durum, "gercek_sonuc": gercek, "kanit": kanit.replace("{surum}", surum),
                     "tarih": bugun, "bug_id": ""}
        else:
            satir = {"durum": "Not Run", "gercek_sonuc": "Bu sürümde yürütülmedi.", "kanit": "", "tarih": bugun,
                     "bug_id": ""}
        yeni.append({"id": tid, "surum": surum, "commit": commit, **satir})

    eski = yaml.safe_load(KAYIT.read_text("utf-8"))["kayitlar"] if KAYIT.exists() else []
    kayitlar = [k for k in eski if k["surum"] != surum] + yeni
    KAYIT.write_text("# tools/xlsx/sonuc_isle.py ile üretilir, elle değiştirilmez.\n"
                     + yaml.safe_dump({"kayitlar": kayitlar}, allow_unicode=True, sort_keys=False, width=1000),
                     encoding="utf-8", newline="\n")

    sayilar = {d: sum(k["durum"] == d for k in yeni) for d in DURUMLAR}
    print(f"{KAYIT.relative_to(KOK)}: {surum} ({commit}) için {len(yeni)} kayıt. " +
          ", ".join(f"{d} {n}" for d, n in sayilar.items()))
    for k in yeni:
        if k["durum"] == "Fail":
            print(f"  Fail: {k['id']} {k['bug_id']} {k['gercek_sonuc'][:120]}")
    test_cases.main()
    rtm.main()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError) as hata:
        sys.exit(f"Hata: {hata}")

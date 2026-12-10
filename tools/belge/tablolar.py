"""Rapor kaynaklarındaki işaretli bölümleri ham verilerden doldurur.

Kullanım: py -3.11 tools/belge/tablolar.py dosya.md [dosya.md ...]

Markdown dosyasında şu işaretler aranır, aradaki metin her çalıştırmada yeniden yazılır:
    <!-- uret:AD -->
    ...
    <!-- /uret -->
Veri kaynakları: 02_Test_Planning/kaynak/test_cases.yaml, yurutme_kaydi.yaml, 05_Dynamic_Testing/sonuclar/<sürüm>/*.xml,
05_Dynamic_Testing/Coverage_Report/coverage_v1.0.xml ve coverage_v1.1.xml. Hiçbir sayı elle yazılmaz.
"""
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

import yaml

KOK = Path(__file__).resolve().parents[2]
SURUMLER = ("v1.0", "v1.1")
DURUMLAR = ("Pass", "Fail", "Blocked", "Not Run")
SEVIYE_ONEKI = {"Birim": "unit", "Entegrasyon": "integration", "Güvenlik": "security", "Sistem": "system",
                "Performans": "performance"}

# Entegrasyon testlerinin doğruladığı modüller arası akış, test dosyasına göre.
AKISLAR = {
    "test_admin.py": "routers/admin, services/auth ve admins tablosu: giriş, JWT, kilitleme, parola",
    "test_catalog.py": "routers/catalog, yönetici JWT bağımlılığı ve catalog_items tablosu",
    "test_codegen_api.py": "routers/codegen, codegen/generator ve generated_artifacts tablosu",
    "test_deneme_api.py": "routers/deneme, services/deneme oturum yöneticisi ve deneme hattı, sahte sağlayıcı",
    "test_errors.py": "uygulama geneli hata yakalayıcıları ve standart hata gövdesi",
    "test_health.py": "routers/health ve veritabanı bağlantısı",
    "test_json_io.py": "routers/projects içe ve dışa aktarma, services/json_io, projects ve schema_versions",
    "test_kalicilik.py": "Docker Compose: api ve db yeniden başlatma, PostgreSQL birimi, nginx",
    "test_models.py": "models.py, Alembic göçleri ve PostgreSQL kısıtları",
    "test_presets.py": "routers/presets, kural motoru, presets ve schema_versions tabloları",
    "test_projects.py": "routers/projects, services/kunye, belirteç bağımlılığı ve projects tablosu",
    "test_retention.py": "services/retention, cli cleanup ve son değişiklik zamanı",
    "test_schema.py": "routers/schema, services/rules, alternatives, findings tablosu",
    "test_seed.py": "cli seed, seed/catalog.json ve presets.json, catalog_items tablosu",
    "test_versions.py": "services/versions, schema_versions tablosu ve geri yükleme",
}


def _test_listesi() -> list[dict]:
    return yaml.safe_load((KOK / "02_Test_Planning/kaynak/test_cases.yaml").read_text("utf-8"))["test_cases"]


def _kayitlar() -> dict[tuple[str, str], dict]:
    kayit = yaml.safe_load((KOK / "02_Test_Planning/kaynak/yurutme_kaydi.yaml").read_text("utf-8"))["kayitlar"]
    return {(k["id"], k["surum"]): k for k in kayit}


def _hucre(metin) -> str:
    if isinstance(metin, list):
        metin = ", ".join(str(m) for m in metin)
    return str(metin or "").replace("|", "/").replace("\n", " ").strip()


def _junit_sayilari(surum: str, onek: str) -> Counter:
    sayac = Counter()
    for dosya in sorted((KOK / "05_Dynamic_Testing/sonuclar" / surum).glob("*.xml")):
        for tc in ET.parse(dosya).iter("testcase"):  # noqa: S314  # kendi pytest çıktımız
            if not tc.get("classname", "").startswith(f"tests.{onek}"):
                continue
            if tc.find("failure") is not None or tc.find("error") is not None:
                sayac["Fail"] += 1
            elif tc.find("skipped") is not None:
                sayac["Not Run"] += 1
            else:
                sayac["Pass"] += 1
    return sayac


def ozet(seviye: str) -> str:
    """Test case ve pytest fonksiyonu bazında v1.0 ve v1.1 sayıları."""
    testler = [t for t in _test_listesi() if t["seviye"] == seviye]
    kayit = _kayitlar()
    satirlar = ["| Ölçüt | v1.0 | v1.1 |", "|---|---|---|"]
    for durum in DURUMLAR:
        degerler = [sum(1 for t in testler if kayit.get((t["id"], s), {}).get("durum") == durum) for s in SURUMLER]
        satirlar.append(f"| Test case: {durum} | {degerler[0]} | {degerler[1]} |")
    toplam = [sum(1 for t in testler if (t["id"], s) in kayit) for s in SURUMLER]
    satirlar.append(f"| Test case: toplam | {toplam[0]} | {toplam[1]} |")
    onek = SEVIYE_ONEKI[seviye]
    for durum in ("Pass", "Fail", "Not Run"):
        degerler = [_junit_sayilari(s, onek)[durum] for s in SURUMLER]
        satirlar.append(f"| pytest çalıştırması: {durum} | {degerler[0]} | {degerler[1]} |")
    return "\n".join(satirlar)


def teknikler(seviye: str) -> str:
    testler = [t for t in _test_listesi() if t["seviye"] == seviye]
    sayac = Counter(t["teknik"] for t in testler)
    tur = Counter(t["tur"] for t in testler)
    satirlar = ["| Teknik | Test case sayısı |", "|---|---|"]
    satirlar += [f"| {t} | {n} |" for t, n in sayac.most_common()]
    satirlar.append(f"| Toplam | {len(testler)} |")
    satirlar += ["", f"Pozitif test {tur['Pozitif']}, negatif test {tur['Negatif']}."]
    return "\n".join(satirlar)


def liste(seviye: str) -> str:
    """Test listesi: tanım test_cases.yaml'dan, sonuçlar yurutme_kaydi.yaml'dan."""
    kayit = _kayitlar()
    akis = seviye == "Entegrasyon"
    bas = "| Test ID | Gereksinim | Amaç | Teknik | Tür | Test verisi | Beklenen sonuç |"
    bas += " Doğrulanan akış |" if akis else ""
    bas += " Gerçek sonuç v1.1 | v1.0 | v1.1 |"
    satirlar = [bas, "|" + "---|" * (bas.count("|") - 1)]
    for t in (t for t in _test_listesi() if t["seviye"] == seviye):
        v10 = kayit.get((t["id"], "v1.0"), {})
        v11 = kayit.get((t["id"], "v1.1"), {})
        hucreler = [t["id"], _hucre(t["gereksinimler"]), _hucre(t["amac"]), t["teknik"], t["tur"],
                    _hucre(t["test_verisi"]), _hucre(t["beklenen_sonuc"])]
        if akis:
            dosya = str(t.get("otomasyon", "")).split("::")[0].rsplit("/", 1)[-1]
            hucreler.append(AKISLAR.get(dosya, ""))
        hucreler += [_hucre(v11.get("gercek_sonuc")), v10.get("durum", "yok"), v11.get("durum", "yok")]
        satirlar.append("| " + " | ".join(hucreler) + " |")
    return "\n".join(satirlar)


def _kapsam(dosya: Path) -> dict[str, list[int]]:
    """Klasör -> [satır, kapsanan satır, dal, kapsanan dal]."""
    gruplar = defaultdict(lambda: [0, 0, 0, 0])
    for sinif in ET.parse(dosya).iter("class"):  # noqa: S314  # kendi coverage.py çıktımız
        ad = sinif.get("filename").replace("\\", "/")
        grup = ad.rsplit("/", 1)[0] if "/" in ad else "app"
        satirlar = sinif.findall("lines/line")
        g = gruplar[grup]
        g[0] += len(satirlar)
        g[1] += sum(1 for s in satirlar if s.get("hits") != "0")
        for s in satirlar:
            if s.get("branch") == "true":
                m = re.match(r"(\d+)% \((\d+)/(\d+)\)", s.get("condition-coverage", ""))
                if m:
                    g[2] += int(m.group(3))
                    g[3] += int(m.group(2))
    return gruplar


def _yuzde(a: int, b: int) -> str:
    return "N/A" if b == 0 else f"%{100 * a / b:.1f}".replace(".", ",")


def kapsam() -> str:
    klasor = KOK / "05_Dynamic_Testing/Coverage_Report"
    eski, yeni = _kapsam(klasor / "coverage_v1.0.xml"), _kapsam(klasor / "coverage_v1.1.xml")
    satirlar = ["| Klasör | Satır v1.0 | Statement v1.0 | Branch v1.0 | Satır v1.1 | Statement v1.1 | Branch v1.1 |",
                "|---|---|---|---|---|---|---|"]
    toplam = {"e": [0, 0, 0, 0], "y": [0, 0, 0, 0]}
    for grup in sorted(set(eski) | set(yeni)):
        e, y = eski.get(grup, [0, 0, 0, 0]), yeni.get(grup, [0, 0, 0, 0])
        for i in range(4):
            toplam["e"][i] += e[i]
            toplam["y"][i] += y[i]
        eski_hucre = f"{e[0]} | {_yuzde(e[1], e[0])} | {_yuzde(e[3], e[2])}" if e[0] else "- | - | -"
        satirlar.append(f"| {grup} | {eski_hucre} | {y[0]} | {_yuzde(y[1], y[0])} | {_yuzde(y[3], y[2])} |")
    e, y = toplam["e"], toplam["y"]
    eski_top = f"{e[0]} | {_yuzde(e[1], e[0])} ({e[1]}/{e[0]}) | {_yuzde(e[3], e[2])} ({e[3]}/{e[2]})"
    yeni_top = f"{y[0]} | {_yuzde(y[1], y[0])} ({y[1]}/{y[0]}) | {_yuzde(y[3], y[2])} ({y[3]}/{y[2]})"
    satirlar.append(f"| Toplam | {eski_top} | {yeni_top} |")
    return "\n".join(satirlar)


def seviye_listesi(seviye: str) -> str:
    """Sistem ve güvenlik testleri: gereksinim, kabul kriteri, amaç, beklenen ve gerçek sonuç, iki sürüm."""
    kayit = _kayitlar()
    satirlar = ["| Test ID | Gereksinim | AC | Amaç | Beklenen sonuç | Gerçek sonuç v1.1 | v1.0 | v1.1 |",
                "|---|---|---|---|---|---|---|---|"]
    for t in (t for t in _test_listesi() if t["seviye"] == seviye):
        v10, v11 = kayit.get((t["id"], "v1.0"), {}), kayit.get((t["id"], "v1.1"), {})
        satirlar.append("| " + " | ".join([
            t["id"], _hucre(t["gereksinimler"]), _hucre(t.get("kabul_kriterleri")) or "-", _hucre(t["amac"]),
            _hucre(t["beklenen_sonuc"]), _hucre(v11.get("gercek_sonuc")), v10.get("durum", "yok"),
            v11.get("durum", "yok")]) + " |")
    return "\n".join(satirlar)


def nfr_esleme() -> str:
    """Her NFR'yi ölçen testler ve v1.1 sonucu."""
    gereksinim = yaml.safe_load((KOK / "02_Test_Planning/kaynak/gereksinimler.yaml").read_text("utf-8"))
    nfrler = [g for g in gereksinim["gereksinimler"] if g["tur"] == "NFR"]
    kayit = _kayitlar()
    testler = _test_listesi()
    satirlar = ["| NFR | Başlık | Testler | v1.1 sonucu |", "|---|---|---|---|"]
    for n in nfrler:
        ilgili = [t["id"] for t in testler if n["id"] in t["gereksinimler"]]
        durumlar = Counter(kayit.get((i, "v1.1"), {}).get("durum", "yok") for i in ilgili)
        sonuc = ", ".join(f"{d} {c}" for d, c in sorted(durumlar.items())) or "test yok"
        satirlar.append(f"| {n['id']} | {_hucre(n['baslik'])} | {', '.join(ilgili)} | {sonuc} |")
    return "\n".join(satirlar)


# UAT: işveren grubunun doldurduğu sonuç formu.
UAT_FORMU = KOK / "06_Validation/uat_sonuclari/UAT_Sonuc_Formu_Doldurulmus.xlsx"


def _uat_satirlari() -> list[dict]:
    from openpyxl import load_workbook
    sayfa = load_workbook(UAT_FORMU, read_only=True)["Senaryolar"]
    satirlar = list(sayfa.iter_rows(values_only=True))
    basliklar = satirlar[0]
    return [dict(zip(basliklar, s, strict=False)) for s in satirlar[1:] if s and s[0]]


def _uat_sayfa(ad: str) -> list[tuple]:
    from openpyxl import load_workbook
    return [s for s in load_workbook(UAT_FORMU, read_only=True)[ad].iter_rows(values_only=True) if s and s[0]]


def uat_ozet() -> str:
    """Senaryo bazında kriter sayıları ve senaryo sonucu: bütün kriterleri Pass olan senaryo Pass sayılır."""
    gruplar: dict[str, list[dict]] = defaultdict(list)
    for s in _uat_satirlari():
        gruplar[s["Senaryo ID"]].append(s)
    satirlar = ["| Senaryo | Ad | Kriter | Pass | Fail | Not Run | Senaryo sonucu |", "|---|---|---|---|---|---|---|"]
    toplam = Counter()
    for sid, grup in gruplar.items():
        c = Counter(str(s["Pass / Fail"] or "Not Run").strip() for s in grup)
        toplam.update(c)
        sonuc = "Pass" if c["Pass"] == len(grup) else ("Fail" if c["Fail"] else "Tamamlanmadı")
        satirlar.append(f"| {sid} | {_hucre(grup[0]['Senaryo'])} | {len(grup)} | {c['Pass']} | {c['Fail']} | "
                        f"{c['Not Run']} | {sonuc} |")
    satirlar.append(f"| Toplam | | {sum(toplam.values())} | {toplam['Pass']} | {toplam['Fail']} | "
                    f"{toplam['Not Run']} | |")
    return "\n".join(satirlar)


def uat_sonuclar() -> str:
    """Her kabul kriteri: Given-When-Then, gerçek sonuç, Pass/Fail, geri bildirim ve kanıt, formdaki haliyle."""
    satirlar = ["| Senaryo | AC | Given | When | Then | Gerçek sonuç | Sonuç | Kullanıcı geri bildirimi | Kanıt |",
                "|---|---|---|---|---|---|---|---|---|"]
    for s in _uat_satirlari():
        satirlar.append("| " + " | ".join(_hucre(s[a]) for a in (
            "Senaryo ID", "AC ID", "Given", "When", "Then", "Gerçek sonuç", "Pass / Fail",
            "Kullanıcı geri bildirimi", "Kanıt")) + " |")
    return "\n".join(satirlar)


def uat_karar() -> str:
    """Formun Değerlendirici ve Karar sayfaları, olduğu gibi."""
    satirlar = ["| Alan | Değerlendiricinin yazdığı |", "|---|---|"]
    for ad in ("Değerlendirici", "Karar"):
        for s in _uat_sayfa(ad):
            if s[0] == "Geliştirici ekibin yanıtı ve kararları":
                continue
            satirlar.append(f"| {_hucre(s[0])} | {_hucre(s[1]) if len(s) > 1 and s[1] else 'boş'} |")
    return "\n".join(satirlar)


URETICILER = {
    "sistem_ozet": lambda: ozet("Sistem"), "sistem_liste": lambda: seviye_listesi("Sistem"),
    "guvenlik_ozet": lambda: ozet("Güvenlik"), "guvenlik_liste": lambda: seviye_listesi("Güvenlik"),
    "performans_liste": lambda: seviye_listesi("Performans"), "nfr_esleme": nfr_esleme,
    "birim_ozet": lambda: ozet("Birim"), "birim_teknik": lambda: teknikler("Birim"),
    "birim_liste": lambda: liste("Birim"),
    "entegrasyon_ozet": lambda: ozet("Entegrasyon"), "entegrasyon_teknik": lambda: teknikler("Entegrasyon"),
    "entegrasyon_liste": lambda: liste("Entegrasyon"),
    "kapsam": kapsam,
    "uat_ozet": uat_ozet, "uat_sonuclar": uat_sonuclar, "uat_karar": uat_karar,
}


def doldur(yol: Path) -> None:
    metin = yol.read_text(encoding="utf-8")

    def degistir(m: re.Match) -> str:
        return f"<!-- uret:{m.group(1)} -->\n{URETICILER[m.group(1)]()}\n<!-- /uret -->"

    yeni = re.sub(r"<!-- uret:(\w+) -->.*?<!-- /uret -->", degistir, metin, flags=re.S)
    yol.write_text(yeni, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        doldur(Path(arg))

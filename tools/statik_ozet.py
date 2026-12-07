"""04_Static_Verification/ham/<etiket>/ altındaki ham araç çıktılarından tek bir özet tablosu üretir.

Çıktı: 04_Static_Verification/kaynak/statik_ozet_<etiket>.md. tools/statik_analiz.sh sonunda çağrılır.
Kullanım: python tools/statik_ozet.py v1.0
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
ESIK = 10  # NFR-10


def oku(yol: Path):
    return json.loads(yol.read_text("utf-8")) if yol.exists() and yol.stat().st_size else None


def fonksiyonlar(cc: dict) -> list[dict]:
    """radon cc -j çıktısından fonksiyon ve metotlar (sınıf satırları ayrıca sayılmaz)."""
    sonuc = []
    for dosya, bloklar in cc.items():
        for b in bloklar if isinstance(bloklar, list) else []:
            if b["type"] in ("function", "method"):
                sonuc.append({**b, "dosya": dosya.replace("\\", "/").split("/app/", 1)[-1]})
    return sonuc


def jscpd(klasor: Path) -> str:
    rapor = oku(klasor / "jscpd-report.json")
    if not rapor:
        return "ölçülemedi"
    toplam = rapor["statistics"]["total"]
    satirlar = f"{toplam['duplicatedLines']}/{toplam['lines']}"
    return f"%{toplam['percentage']:.2f} ({toplam['clones']} tekrar, {satirlar} satır)"


def ozet(etiket: str) -> str:
    ham = KOK / "04_Static_Verification" / "ham" / etiket
    bilgi = (ham / "bilgi.txt").read_text("utf-8").strip()
    raw = oku(ham / "radon_raw.json")
    loc = {k: sum(v[k] for v in raw.values() if isinstance(v, dict) and k in v) for k in ("loc", "lloc", "sloc",
                                                                                         "comments")}
    fn = fonksiyonlar(oku(ham / "radon_cc.json"))
    karmasik = sorted((f for f in fn if f["complexity"] > ESIK), key=lambda f: -f["complexity"])
    ortalama = sum(f["complexity"] for f in fn) / len(fn)
    en_yuksek = max(fn, key=lambda f: f["complexity"])
    mi = Counter(v["rank"] for v in oku(ham / "radon_mi.json").values() if isinstance(v, dict))
    ruff = oku(ham / "ruff.json") or []
    ruff_kural = Counter(b["code"] for b in ruff)
    ek = (ham / "ruff_guvenlik_karmasiklik.txt").read_text("utf-8")
    ek_kural = {k: int(n) for n, k in re.findall(r"^\s*(\d+)\s+(\S+)", ek, flags=re.MULTILINE)}
    eslint = oku(ham / "eslint.json") or []
    eslint_kural = Counter(m.get("ruleId") or "ayrıştırma" for d in eslint for m in d["messages"])
    pip = oku(ham / "pip_audit.json")
    pip_acik = sum(len(d.get("vulns", [])) for d in pip["dependencies"]) if pip else "ölçülemedi"
    npm = oku(ham / "npm_audit.json")
    npm_acik = (npm or {}).get("metadata", {}).get("vulnerabilities", {})  # ağ hatasında boş kalır

    s = [f"# Statik analiz özeti: {etiket}", "", "RAGMimar", "", bilgi, "",
         "Kapsam: Ruff `03_Application/src/backend` ve `tests`; Radon ve jscpd backend `app`; ESLint ve jscpd "
         "frontend `src`. Ham çıktılar `04_Static_Verification/ham/" + etiket + "/` altındadır.", "",
         "| Ölçüt | Değer |", "|---|---|",
         "| LOC, LLOC, SLOC, yorum satırı (backend app) | "
         f"{loc['loc']}, {loc['lloc']}, {loc['sloc']}, {loc['comments']} |",
         f"| Fonksiyon ve metot sayısı | {len(fn)} |",
         f"| Ortalama karmaşıklık (radon cc) | {ortalama:.2f} |",
         f"| En yüksek karmaşıklık | {en_yuksek['complexity']} ({en_yuksek['dosya']}::{en_yuksek['name']}) |",
         f"| Karmaşıklığı {ESIK}'u aşan fonksiyon | {len(karmasik)} "
         f"(%{100 * (len(fn) - len(karmasik)) / len(fn):.1f}'i "
         f"{ESIK} veya altında) |",
         f"| Bakım yapılabilirlik endeksi dağılımı (radon mi, dosya) | A {mi['A']}, B {mi['B']}, C {mi['C']} |",
         f"| Ruff bulgu sayısı (repo ayarları) | {len(ruff)} |",
         f"| Ruff güvenlik (S) ve karmaşıklık (C90) ek taraması | {sum(ek_kural.values())} "
         f"({', '.join(f'{k} {n}' for k, n in sorted(ek_kural.items())) or 'yok'}) |",
         f"| ESLint bulgu sayısı | {sum(eslint_kural.values())} |",
         f"| Kod tekrarı, backend (jscpd) | {jscpd(ham / 'jscpd_backend')} |",
         f"| Kod tekrarı, frontend (jscpd) | {jscpd(ham / 'jscpd_frontend')} |",
         f"| Bağımlılık açığı, Python (pip-audit) | {pip_acik} |",
         f"| Bağımlılık açığı, npm (npm audit) | toplam {npm_acik.get('total', 'ölçülemedi')} "
         f"(kritik {npm_acik.get('critical', '-')}, yüksek {npm_acik.get('high', '-')}, "
         f"orta {npm_acik.get('moderate', '-')}, "
         f"düşük {npm_acik.get('low', '-')}) |", ""]
    if karmasik:
        s += [f"## Karmaşıklığı {ESIK}'u aşan fonksiyonlar", "", "| Dosya | Fonksiyon | Satır | Karmaşıklık |",
              "|---|---|---|---|"]
        s += [f"| {f['dosya']} | {f['name']} | {f['lineno']} | {f['complexity']} |" for f in karmasik]
        s.append("")
    s += ["## En karmaşık 5 fonksiyon", "", "| Dosya | Fonksiyon | Karmaşıklık |", "|---|---|---|"]
    s += [f"| {f['dosya']} | {f['name']} | {f['complexity']} |"
          for f in sorted(fn, key=lambda f: -f["complexity"])[:5]]
    s += ["", "## En sık kurallar", "",
          "Ruff: " + (", ".join(f"{k} {n}" for k, n in ruff_kural.most_common(5)) or "bulgu yok"), "",
          "ESLint: " + (", ".join(f"{k} {n}" for k, n in eslint_kural.most_common(5)) or "bulgu yok"), ""]
    return "\n".join(s)


def main() -> None:
    etiket = sys.argv[1]
    cikti = KOK / "04_Static_Verification" / "kaynak" / f"statik_ozet_{etiket}.md"
    cikti.parent.mkdir(parents=True, exist_ok=True)
    cikti.write_text(ozet(etiket), encoding="utf-8")
    print(f"{cikti.relative_to(KOK)} yazıldı")


if __name__ == "__main__":
    main()

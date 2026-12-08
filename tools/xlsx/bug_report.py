"""07_Defect_Management/Bug_Report.xlsx dosyasını GitHub Issues'taki hata kayıtlarından üretir.

Hata kayıtlarının asıl yeri GitHub Issues'tur ("Hata kaydı" şablonu, bug etiketi).
  py -3.11 tools/xlsx/bug_report.py --guncelle   Issues'ı gh ile çekip kaynak/hatalar.json'a yazar, sonra Excel'i üretir
  py -3.11 tools/xlsx/bug_report.py              yalnızca kaynak/hatalar.json'dan Excel'i üretir (ağ gerekmez)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from openpyxl import Workbook

from ortak import tablo_yaz

KOK = Path(__file__).resolve().parents[2]
KAYNAK = KOK / "07_Defect_Management" / "kaynak" / "hatalar.json"
CIKTI = KOK / "07_Defect_Management" / "Bug_Report.xlsx"
REPO = "AhmetSudeys/RAGMimar"
DURUM_ADI = {"new": "New", "assigned": "Assigned", "in-progress": "In Progress", "resolved": "Resolved",
             "retest": "Retest", "closed": "Closed", "reopened": "Reopened", "deferred": "Deferred"}


def guncelle() -> None:
    cikti = subprocess.check_output(
        ["gh", "issue", "list", "-R", REPO, "--label", "bug", "--state", "all", "-L", "500", "--json",
         "number,title,state,labels,assignees,body,createdAt,closedAt,comments,url"], text=True, encoding="utf-8")
    hatalar = sorted(json.loads(cikti), key=lambda h: h["number"])
    for h in hatalar:
        h["labels"] = sorted(etiket["name"] for etiket in h["labels"])
        h["assignees"] = [a["login"] for a in h["assignees"]]
        h["comments"] = [y["body"] for y in h["comments"]]
    KAYNAK.parent.mkdir(parents=True, exist_ok=True)
    KAYNAK.write_text(json.dumps(hatalar, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
                      newline="\n")


def bolumler(govde: str) -> dict[str, str]:
    """'### Başlık' bölümlerini sözlüğe çevirir."""
    parcalar = re.split(r"^### +(.+?)\s*$", govde or "", flags=re.MULTILINE)
    return {parcalar[i].strip(): parcalar[i + 1].strip() for i in range(1, len(parcalar) - 1, 2)}


def bul(b: dict[str, str], *anahtarlar: str) -> str:
    for ad, metin in b.items():
        if any(a.lower() in ad.lower() for a in anahtarlar):
            return metin
    return ""


def etiket(h: dict, onek: str) -> str:
    return next((e.split(": ", 1)[1] for e in h["labels"] if e.startswith(onek + ": ")), "")


def _surum(yorumlar: str) -> str:
    m = re.search(r"Düzeltilen sürüm:\**\s*\**(v\d+\.\d+(?: öncesi)?)", yorumlar)
    if not m:
        return ""
    return "v1.0" if m.group(1).endswith("öncesi") else m.group(1)


def _retest(yorumlar: str) -> str:
    m = re.search(r"retest \*\*(Pass|Fail)\*\*:?\s*(TC-[A-Z]+-\d+)?", yorumlar, flags=re.IGNORECASE)
    if m:
        return f"{m.group(1)}, {m.group(2)}" if m.group(2) else m.group(1)
    m = re.search(r"Yeniden test:?\s*(TC-[A-Z]+-\d+)\s+(Pass|Fail)", yorumlar)
    if m:
        return f"{m.group(2)}, {m.group(1)}"
    return "Pass" if "Yeniden test geçti" in yorumlar else ""


def _commitler(yorumlar: str) -> str:
    bulunan = re.findall(r"commit[^0-9a-f]{0,14}?\b([0-9a-f]{7,40})\b", yorumlar, flags=re.IGNORECASE)
    bulunan += re.findall(r"\b([0-9a-f]{7})\b \((?:düzeltme|yeniden)", yorumlar)
    # Yeniden testin yapıldığı commit düzeltme commit'i değildir: "(etiket ..., commit d767802) retest".
    retest = set(re.findall(r"commit ([0-9a-f]{7})\) retest", yorumlar))
    return ", ".join(c for c in dict.fromkeys(bulunan) if c not in retest)


def satir(h: dict) -> list[str]:
    b = bolumler(h["body"])
    bug_id = (re.match(r"(BUG-\d+)", h["title"]) or [None, f"#{h['number']}"])[1]
    yorumlar = "\n\n".join(h["comments"])
    durum = DURUM_ADI.get(etiket(h, "durum"), "Closed" if h["state"] == "CLOSED" else "New")
    return [bug_id, h["title"].split(":", 1)[-1].strip(), bul(b, "gereksinim"), bul(b, "Tespit"), bul(b, "Ortam"),
            bul(b, "Yeniden üretim"), bul(b, "Beklenen"), bul(b, "Gerçek"), etiket(h, "severity"),
            etiket(h, "priority"), ", ".join(h["assignees"]) or bul(b, "Sorumlu"), durum, bul(b, "Kanıt"),
            bul(b, "Kök neden"), _commitler(yorumlar), _surum(yorumlar), _retest(yorumlar), yorumlar,
            h["createdAt"][:10], (h["closedAt"] or "")[:10], h["url"]]


SEVIYELER = ("critical", "high", "medium", "low")


def _durum(h: dict) -> str:
    return DURUM_ADI.get(etiket(h, "durum"), "Closed" if h["state"] == "CLOSED" else "New")


def ozet_sayfasi(kitap: Workbook, hatalar: list[dict]) -> None:
    """İkinci sayfa: severity ve duruma göre sayılar; açık ve ertelenmiş hatalar."""
    sayfa = kitap.create_sheet("Özet")
    durumlar = sorted({_durum(h) for h in hatalar})
    satirlar = []
    for sev in SEVIYELER:
        grup = [h for h in hatalar if etiket(h, "severity") == sev]
        satirlar.append([sev, len(grup)] + [sum(_durum(h) == d for h in grup) for d in durumlar])
    satirlar.append(["Toplam", len(hatalar)] + [sum(_durum(h) == d for h in hatalar) for d in durumlar])
    tablo_yaz(sayfa, ["Severity", "Hata sayısı", *durumlar], satirlar, [14, 12] + [12] * len(durumlar))
    acik = [h for h in hatalar if h["state"] == "OPEN" or etiket(h, "durum") == "deferred"]
    bas = len(satirlar) + 3
    sayfa.cell(row=bas, column=1, value="Açık ve ertelenmiş hatalar")
    if acik:
        tablo_yaz(sayfa, ["Bug ID", "Başlık", "Durum"], [satir(h)[:2] + [_durum(h)] for h in acik],
                  baslangic_satiri=bas + 1)
    else:
        sayfa.cell(row=bas + 1, column=1, value="Yok: bütün hatalar kapatıldı.")


def main() -> None:
    if "--guncelle" in sys.argv:
        guncelle()
    hatalar = json.loads(KAYNAK.read_text("utf-8"))
    basliklar = ["Bug ID", "Başlık", "İlgili gereksinim ve test", "Tespit sürümü", "Ortam", "Yeniden üretim adımları",
                 "Beklenen sonuç", "Gerçek sonuç", "Severity", "Priority", "Sorumlu", "Durum", "Kanıt", "Kök neden",
                 "Düzeltme commit'i", "Düzeltilen sürüm", "Yeniden test sonucu", "Düzeltme ve yeniden test ayrıntısı",
                 "Açılış", "Kapanış", "Issue"]
    kitap = Workbook()
    kitap.active.title = "Hata Kayıtları"
    tablo_yaz(kitap.active, basliklar, [satir(h) for h in hatalar],
              [9, 40, 30, 18, 25, 40, 35, 45, 10, 9, 14, 11, 35, 35, 16, 12, 14, 60, 11, 11, 30])
    ozet_sayfasi(kitap, hatalar)
    kitap.save(CIKTI)
    acik = sum(h["state"] == "OPEN" for h in hatalar)
    print(f"{CIKTI.relative_to(KOK)} yazıldı: {len(hatalar)} hata, {acik} açık, {len(hatalar) - acik} kapalı")


if __name__ == "__main__":
    main()

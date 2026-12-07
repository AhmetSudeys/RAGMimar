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


def satir(h: dict) -> list[str]:
    b = bolumler(h["body"])
    bug_id = (re.match(r"(BUG-\d+)", h["title"]) or [None, f"#{h['number']}"])[1]
    yorumlar = "\n\n".join(h["comments"])
    duzeltme = bul(b, "Düzeltme commit")
    if h["comments"]:
        duzeltme = yorumlar
    commit = ", ".join(dict.fromkeys(re.findall(r"commit[^0-9a-f]{0,12}([0-9a-f]{7,40})", yorumlar)))
    durum = DURUM_ADI.get(etiket(h, "durum"), "Closed" if h["state"] == "CLOSED" else "New")
    return [bug_id, h["title"].split(":", 1)[-1].strip(), bul(b, "gereksinim"), bul(b, "Tespit"), bul(b, "Ortam"),
            bul(b, "Yeniden üretim"), bul(b, "Beklenen"), bul(b, "Gerçek"), etiket(h, "severity"),
            etiket(h, "priority"), ", ".join(h["assignees"]) or bul(b, "Sorumlu"), durum, bul(b, "Kanıt"),
            bul(b, "Kök neden"), commit, duzeltme, h["createdAt"][:10], (h["closedAt"] or "")[:10], h["url"]]


def main() -> None:
    if "--guncelle" in sys.argv:
        guncelle()
    hatalar = json.loads(KAYNAK.read_text("utf-8"))
    basliklar = ["Bug ID", "Başlık", "İlgili gereksinim ve test", "Tespit sürümü", "Ortam", "Yeniden üretim adımları",
                 "Beklenen sonuç", "Gerçek sonuç", "Severity", "Priority", "Sorumlu", "Durum", "Kanıt", "Kök neden",
                 "Düzeltme commit'i", "Düzeltme, düzeltilen sürüm ve yeniden test", "Açılış", "Kapanış", "Issue"]
    kitap = Workbook()
    kitap.active.title = "Hata Kayıtları"
    tablo_yaz(kitap.active, basliklar, [satir(h) for h in hatalar],
              [9, 40, 30, 18, 25, 40, 35, 45, 10, 9, 14, 11, 35, 35, 14, 60, 11, 11, 30])
    kitap.save(CIKTI)
    acik = sum(h["state"] == "OPEN" for h in hatalar)
    print(f"{CIKTI.relative_to(KOK)} yazıldı: {len(hatalar)} hata, {acik} açık, {len(hatalar) - acik} kapalı")


if __name__ == "__main__":
    main()

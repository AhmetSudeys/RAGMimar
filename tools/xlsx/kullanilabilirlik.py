"""Kullanılabilirlik testi özeti (NFR-09, TC-US-01).

06_Validation/kullanilabilirlik/sonuclar.yaml dosyasını okur; görev tamamlama oranını ve görev başına medyan süreyi
hesaplar, 06_Validation/kullanilabilirlik/Kullanilabilirlik_Sonuclari.xlsx dosyasını yazar.
Ölçüt: tamamlama oranı en az %80, her görevde medyan süre en fazla 300 sn; ekip dışından en az 3 katılımcı.
Kullanım: py -3.11 tools/xlsx/kullanilabilirlik.py
"""
from pathlib import Path
from statistics import median

import yaml
from openpyxl import Workbook

from ortak import tablo_yaz

KOK = Path(__file__).resolve().parents[2]
KLASOR = KOK / "06_Validation" / "kullanilabilirlik"
GOREVLER = ("G1", "G2", "G3")
ORAN_ESIK, MEDYAN_ESIK_SN, EN_AZ_KATILIMCI = 0.8, 300, 3


def ozet(katilimcilar: list[dict]) -> tuple[list[list], list[str]]:
    denemeler = [(k["katilimci"], g) for k in katilimcilar for g in k["gorevler"]]
    satirlar, sonuc = [], []
    for gorev in GOREVLER:
        g = [d for _, d in denemeler if d["gorev"] == gorev]
        tamam = sum(d["tamamladi"] for d in g)
        med = median(d["sure_sn"] for d in g) if g else None
        satirlar.append([gorev, len(g), tamam, f"%{100 * tamam / len(g):.0f}" if g else "N/A",
                         med if med is not None else "N/A",
                         "Uygun" if med is not None and med <= MEDYAN_ESIK_SN else "Uygun değil" if g else "N/A"])
    toplam = len(denemeler)
    tamam = sum(d["tamamladi"] for _, d in denemeler)
    oran = tamam / toplam if toplam else None
    satirlar.append(["Toplam", toplam, tamam, f"%{100 * oran:.0f}" if oran is not None else "N/A", "", ""])
    medyanlar_uygun = all(s[5] == "Uygun" for s in satirlar[:3])
    if len(katilimcilar) < EN_AZ_KATILIMCI:
        sonuc.append(f"Katılımcı sayısı {len(katilimcilar)}, en az {EN_AZ_KATILIMCI} gerekiyor: "
                     "ölçüt değerlendirilemez.")
    elif oran is not None:
        gecti = oran >= ORAN_ESIK and medyanlar_uygun
        sonuc.append(f"Tamamlama oranı %{100 * oran:.0f} (eşik %{ORAN_ESIK * 100:.0f}), medyan süreler "
                     f"{'eşik içinde' if medyanlar_uygun else 'eşiği aşıyor'}: NFR-09 {'Pass' if gecti else 'Fail'}.")
    return satirlar, sonuc


def main() -> None:
    katilimcilar = yaml.safe_load((KLASOR / "sonuclar.yaml").read_text("utf-8"))["katilimcilar"] or []
    satirlar, sonuc = ozet(katilimcilar)
    kitap = Workbook()
    kitap.active.title = "Özet"
    tablo_yaz(kitap.active, ["Görev", "Deneme", "Tamamlanan", "Tamamlama oranı", "Medyan süre (sn)",
                             "Medyan ölçütü (300 sn)"], satirlar, [10, 10, 12, 16, 16, 20])
    for satir in sonuc:
        kitap.active.append([satir])
    tablo_yaz(kitap.create_sheet("Denemeler"),
              ["Katılımcı", "Tarih", "Deneyim", "Görev", "Süre (sn)", "Tamamladı", "Hata", "Tekrar", "Yardım",
               "Yorum"],
              [[k["katilimci"], k.get("tarih", ""), k.get("deneyim", ""), g["gorev"], g["sure_sn"],
                "evet" if g["tamamladi"] else "hayır", g.get("hata", 0), g.get("tekrar", 0),
                "evet" if g.get("yardim") else "hayır", g.get("yorum", "")]
               for k in katilimcilar for g in k["gorevler"]], [10, 11, 10, 7, 9, 10, 6, 7, 7, 50])
    kitap.save(KLASOR / "Kullanilabilirlik_Sonuclari.xlsx")
    print(f"{len(katilimcilar)} katılımcı. " + " ".join(sonuc))


if __name__ == "__main__":
    main()

"""Teslim belgelerinin başındaki bilgi bloğunu yazar ya da günceller.

Kullanım: py -3.11 tools/belge/kunye.py dosya.md "Sürüm" "Tarih" [Başlık]
Başlıktan sonraki ilk ## başlığına kadar olan kısım, Ders, Proje, Hazırlayanlar, Sürüm ve Tarih satırlarından
oluşan tabloyla değiştirilir. Başlık verilirse ilk satırdaki # başlığı da değişir.
"""
import sys
from pathlib import Path

DERS = "Yazılım Doğrulama ve Geçerleme"
PROJE = "RAGMimar"
HAZIRLAYANLAR = "Ahmet Sudeys Soylu, Hakan İslam Özdoğan"


def blok(surum: str, tarih: str) -> str:
    satirlar = [("Ders", DERS), ("Proje", PROJE), ("Hazırlayanlar", HAZIRLAYANLAR),
                ("Sürüm", surum), ("Tarih", tarih)]
    tablo = [f"<tr><td>{a}</td><td>{d}</td></tr>" for a, d in satirlar]
    return "\n".join(['<table class="kunye">', *tablo, "</table>"])


def main(argv: list[str]) -> int:
    yol, surum, tarih = Path(argv[0]), argv[1], argv[2]
    satirlar = yol.read_text(encoding="utf-8").splitlines()
    ilk_bolum = next(i for i, s in enumerate(satirlar) if s.startswith("## "))
    baslik = f"# {argv[3]}" if len(argv) > 3 else satirlar[0]
    yeni = [baslik, "", blok(surum, tarih), "", *satirlar[ilk_bolum:]]
    yol.write_text("\n".join(yeni) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

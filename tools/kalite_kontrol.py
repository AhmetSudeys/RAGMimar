"""Kalite eşikleri: NFR-10 ve kapsam hedefleri (GELISTIRME.md bölüm 10, 12).

Kullanım (03_Application klasöründe):
  python ../tools/kalite_kontrol.py karmasiklik   fonksiyonların en az %95'i radon cc <= 10, ruff 0 bulgu
  python ../tools/kalite_kontrol.py kapsam        coverage.xml: statement >= %80, branch >= %70
Eşik tutmazsa çıkış kodu 1 olur; CI bu durumda kırmızıya döner.
"""
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KAYNAK = "src/backend/app"
KARMASIKLIK_SINIRI = 10
KARMASIKLIK_ORANI = 95.0
STATEMENT_HEDEFI = 80.0
BRANCH_HEDEFI = 70.0


def _calistir(komut: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(komut, check=False, capture_output=True, text=True)


def karmasiklik() -> bool:
    cikti = json.loads(_calistir([sys.executable, "-m", "radon", "cc", "-j", KAYNAK]).stdout)
    bloklar = [b for dosya in cikti.values() for b in dosya if isinstance(b, dict)]
    asanlar = [f"{b['name']} ({b['complexity']})" for b in bloklar if b["complexity"] > KARMASIKLIK_SINIRI]
    oran = 100 * (len(bloklar) - len(asanlar)) / len(bloklar)
    print(f"Radon: {len(bloklar)} blok, {len(asanlar)} tanesi {KARMASIKLIK_SINIRI} üstü, uygun oran %{oran:.1f}")
    for ad in asanlar:
        print(f"  {ad}")
    ruff = _calistir([sys.executable, "-m", "ruff", "check", "src/backend", "tests"])
    print(f"Ruff: {'0 bulgu' if ruff.returncode == 0 else 'bulgu var'}")
    if ruff.returncode:
        print(ruff.stdout)
    return oran >= KARMASIKLIK_ORANI and ruff.returncode == 0


def kapsam(dosya: str = "coverage.xml") -> bool:
    kok = ET.parse(Path(dosya)).getroot()  # noqa: S314  # kendi coverage.py çıktımız
    satir, dal = 100 * float(kok.get("line-rate")), 100 * float(kok.get("branch-rate"))
    print(f"Kapsam: statement %{satir:.1f} (hedef {STATEMENT_HEDEFI}), branch %{dal:.1f} (hedef {BRANCH_HEDEFI})")
    return satir >= STATEMENT_HEDEFI and dal >= BRANCH_HEDEFI


if __name__ == "__main__":
    komutlar = {"karmasiklik": karmasiklik, "kapsam": kapsam}
    if len(sys.argv) < 2 or sys.argv[1] not in komutlar:
        sys.exit(__doc__)
    sys.exit(0 if komutlar[sys.argv[1]](*sys.argv[2:]) else 1)

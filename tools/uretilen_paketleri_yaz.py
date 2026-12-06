"""30 NFR-03 şemasından kod üretir ve 05_Dynamic_Testing/uretilen_paketler/<sıra>_<ad>/ altına yazar (gitleaks için)."""
import shutil
import sys
from importlib import import_module
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(KOK / "03_Application" / "src" / "backend"), str(KOK / "03_Application")]

HEDEF = KOK / "05_Dynamic_Testing" / "uretilen_paketler"


def main() -> None:
    generate = import_module("app.codegen.generator").generate
    semalar = import_module("tests.codegen_semalari")
    sema_seti = semalar.sema_seti
    sema_seti_denetle = semalar.sema_seti_denetle

    seti = sema_seti()
    sema_seti_denetle(seti)
    if HEDEF.exists():
        shutil.rmtree(HEDEF)
    for s in seti:
        for ad, icerik in generate(f"proje_{s.ad}", 1, s.kayitlar, s.params).items():
            yol = HEDEF / s.ad / ad
            yol.parent.mkdir(parents=True, exist_ok=True)
            yol.write_text(icerik, encoding="utf-8", newline="\n")
    print(f"{len(seti)} paket yazıldı: {HEDEF}")


if __name__ == "__main__":
    main()

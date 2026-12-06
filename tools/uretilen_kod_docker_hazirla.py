"""3 hazır şablondan kod üretir: <hedef>/<kısa_ad>/ (TC-ST-20). Kullanım: python hazirla.py <hedef> [kısa_ad]."""
import sys
from importlib import import_module
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(KOK / "03_Application" / "src" / "backend"), str(KOK / "03_Application")]

KISA_ADLAR = {"01_sablon": "yerel", "02_sablon": "bulut", "03_sablon": "minimum"}


def main() -> None:
    generate = import_module("app.codegen.generator").generate
    semalar = import_module("tests.codegen_semalari")
    sema_seti = semalar.sema_seti

    hedef = Path(sys.argv[1])
    secilen = sys.argv[2] if len(sys.argv) > 2 else None
    for s in sema_seti()[:3]:
        kisa = KISA_ADLAR[s.ad]
        if secilen and secilen != kisa:
            continue
        for ad, icerik in generate(f"proje_{kisa}", 1, s.kayitlar, s.params).items():
            yol = hedef / kisa / ad
            yol.parent.mkdir(parents=True, exist_ok=True)
            yol.write_text(icerik, encoding="utf-8", newline="\n")
        print(kisa)


if __name__ == "__main__":
    main()

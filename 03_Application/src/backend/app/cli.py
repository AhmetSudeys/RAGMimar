"""Komut satırı: `python -m app.cli <komut>`.

Komutlar:
  migrate       Veritabanı göçlerini en son sürüme uygular (Alembic upgrade head).
  create-admin  Yönetici hesabı oluşturur; parola BR-11'e uymalı (FR-01). P11'de eklenecek.
  seed          Başlangıç kataloğunu ve hazır şablonları yükler; --perf yük testi verisi ekler.
  cleanup       Saklama süresi dolan projeleri kalıcı olarak siler (BR-10, Y-20).
"""
import argparse
import sys
from collections.abc import Callable
from pathlib import Path

BACKEND_KOKU = Path(__file__).resolve().parents[1]


def migrate(_: argparse.Namespace) -> int:
    from alembic import command
    from alembic.config import Config

    command.upgrade(Config(str(BACKEND_KOKU / "alembic.ini")), "head")
    print("Göçler uygulandı.")
    return 0


def seed_komutu(args: argparse.Namespace) -> int:
    from app.db import get_sessionmaker
    from app.seed.yukle import bos_ise_yukle, seed

    with get_sessionmaker()() as oturum:
        sonuclar = bos_ise_yukle(oturum, args.perf) if args.bos_ise else seed(oturum, args.perf)
    if sonuclar is None:
        print("Katalog dolu, seed atlandı.")
        return 0
    for ad, sonuc in sonuclar.items():
        print(f"{ad}: {sonuc.eklenen} eklendi, {sonuc.guncellenen} güncellendi")
    return 0


def cleanup_komutu(_: argparse.Namespace) -> int:
    from app.db import get_sessionmaker
    from app.services.retention import cleanup

    with get_sessionmaker()() as oturum:
        silinen = cleanup(oturum)
    print(f"Temizlik tamamlandı: {silinen} proje silindi.")
    return 0


def _henuz_yok(adim: str) -> Callable[[argparse.Namespace], int]:
    def komut(args: argparse.Namespace) -> int:
        print(f"'{args.komut}' komutu henüz uygulanmadı ({adim}).", file=sys.stderr)
        return 2

    return komut


def parser_olustur() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m app.cli", description="RAGMimar yönetim komutları")
    alt = parser.add_subparsers(dest="komut", required=True, metavar="komut")

    alt.add_parser("migrate", help="Veritabanı göçlerini en son sürüme uygular").set_defaults(calistir=migrate)

    admin = alt.add_parser("create-admin", help="Yönetici hesabı oluşturur (FR-01, BR-11)")
    admin.add_argument("--email", help="Yönetici e-postası; verilmezse sorulur")
    admin.set_defaults(calistir=_henuz_yok("P11"))

    seed = alt.add_parser("seed", help="Başlangıç kataloğunu ve hazır şablonları yükler")
    seed.add_argument("--perf", action="store_true",
                      help="NFR-01 için kataloğu 100 bileşene tamamlayan sentetik kayıtlar; yalnızca test ortamı için")
    seed.add_argument("--bos-ise", action="store_true", help="Yalnızca katalog boşsa yükler, doluysa bir şey yapmaz")
    seed.set_defaults(calistir=seed_komutu)

    alt.add_parser("cleanup", help="Saklama süresi dolan projeleri siler (BR-10, Y-20)").set_defaults(
        calistir=cleanup_komutu)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = parser_olustur().parse_args(argv)
    return args.calistir(args)


if __name__ == "__main__":
    sys.exit(main())

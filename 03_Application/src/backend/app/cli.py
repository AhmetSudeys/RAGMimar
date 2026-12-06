"""Komut satırı: `python -m app.cli <komut>`.

Komutlar:
  migrate       Veritabanı göçlerini en son sürüme uygular (Alembic upgrade head).
  create-admin  Yönetici hesabı oluşturur; parola BR-11'e uymalı (FR-01). Parola ekrana yazılmadan sorulur.
  seed          Başlangıç kataloğunu ve hazır şablonları yükler; --perf yük testi verisi ekler.
  cleanup       Saklama süresi dolan projeleri kalıcı olarak siler (BR-10, Y-20).
"""
import argparse
import sys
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


def create_admin_komutu(args: argparse.Namespace) -> int:
    """Yönetici hesabı açar. Arayüzden kayıt yoktur (FR-01). Parola ekrana yazılmaz ve hiçbir yere loglanmaz."""
    from getpass import getpass

    from sqlalchemy import func, select

    from app.db import get_sessionmaker
    from app.models import Admin
    from app.services.auth import hash_password, password_violations

    email = (args.email or input("E-posta: ")).strip().lower()
    if "@" not in email:
        print("Geçerli bir e-posta girin.", file=sys.stderr)
        return 2
    parola = getpass("Parola: ")
    ihlaller = password_violations(parola)
    if ihlaller:
        for ihlal in ihlaller:
            print(ihlal["message"], file=sys.stderr)
        return 2
    if getpass("Parola tekrar: ") != parola:
        print("Parolalar aynı değil.", file=sys.stderr)
        return 2
    with get_sessionmaker()() as oturum:
        if oturum.scalar(select(Admin.id).where(func.lower(Admin.email) == email)):
            print("Bu e-postayla bir yönetici zaten var.", file=sys.stderr)
            return 2
        oturum.add(Admin(email=email, password_hash=hash_password(parola)))
        oturum.commit()
    print(f"Yönetici oluşturuldu: {email}")
    return 0


def parser_olustur() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m app.cli", description="RAGMimar yönetim komutları")
    alt = parser.add_subparsers(dest="komut", required=True, metavar="komut")

    alt.add_parser("migrate", help="Veritabanı göçlerini en son sürüme uygular").set_defaults(calistir=migrate)

    admin = alt.add_parser("create-admin", help="Yönetici hesabı oluşturur (FR-01, BR-11)")
    admin.add_argument("--email", help="Yönetici e-postası; verilmezse sorulur")
    admin.set_defaults(calistir=create_admin_komutu)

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

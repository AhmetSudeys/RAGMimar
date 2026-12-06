"""Başlangıç kataloğunu (catalog.json) ve hazır şablonları (presets.json) veritabanına yükler.

- Tekrar çalıştırmak kopya oluşturmaz: bileşen (name, node_type), şablon name ile eşleştirilip güncellenir.
- Kayıtlar dosya sırasıyla eklenir; boş veritabanında kimlikler her kurulumda aynı çıkar.
- Şablon düğümleri GELISTIRME.md 6.2 biçiminde yazılır: {"N1": {"component_id": 3}, ..., "N6": null}.
"""
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import DUGUMLER, CatalogItem, Preset

SEED_KLASORU = Path(__file__).resolve().parent
KATALOG_DOSYASI = SEED_KLASORU / "catalog.json"
SABLON_DOSYASI = SEED_KLASORU / "presets.json"

# NFR-01 yük testi için katalogdaki toplam bileşen sayısı.
PERF_TOPLAM = 100
# status güncellenmez: yöneticinin pasif yaptığı bileşen tekrar seed ile aktif olmasın (FR-18, Y-16).
BILESEN_ALANLARI = ("attributes", "deployment", "langchain_class", "pip_package", "env_vars")


@dataclass
class Sonuc:
    eklenen: int = 0
    guncellenen: int = 0


def json_oku(yol: Path) -> dict[str, Any]:
    return json.loads(yol.read_text(encoding="utf-8"))


def katalog_yukle(oturum: Session, bilesenler: list[dict[str, Any]]) -> Sonuc:
    """Bileşenleri verilen sırayla ekler veya günceller. Commit etmez."""
    mevcut = {(b.name, b.node_type): b for b in oturum.scalars(select(CatalogItem))}
    sonuc = Sonuc()
    for kayit in bilesenler:
        bilesen = mevcut.get((kayit["name"], kayit["node_type"]))
        if bilesen is None:
            oturum.add(CatalogItem(name=kayit["name"], node_type=kayit["node_type"],
                                   status=kayit.get("status", "aktif"),
                                   **{alan: kayit[alan] for alan in BILESEN_ALANLARI}))
            sonuc.eklenen += 1
            continue
        degisen = [alan for alan in BILESEN_ALANLARI if getattr(bilesen, alan) != kayit[alan]]
        for alan in degisen:
            setattr(bilesen, alan, kayit[alan])
        sonuc.guncellenen += bool(degisen)
    # Kimlikler ekleme sırasıyla verilsin diye tek seferde ve sırayla yazılır.
    oturum.flush()
    return sonuc


def sablon_dugumleri(sablon: dict[str, Any], kimlikler: dict[tuple[str, str], int]) -> dict[str, Any]:
    """Şablondaki bileşen adlarını katalog kimliğine çevirir. Bulunamayan ad hata verir."""
    dugumler: dict[str, Any] = {}
    for dugum in DUGUMLER:
        ad = sablon["nodes"].get(dugum)
        if ad is None:
            dugumler[dugum] = None
            continue
        if (ad, dugum) not in kimlikler:
            raise ValueError(f"'{sablon['name']}' şablonunun {dugum} bileşeni katalogda yok: '{ad}'")
        dugumler[dugum] = {"component_id": kimlikler[(ad, dugum)]}
    return dugumler


def sablonlari_yukle(oturum: Session, sablonlar: list[dict[str, Any]]) -> Sonuc:
    """Şablonları ada göre ekler veya günceller. Bileşenler önceden yüklenmiş olmalı. Commit etmez."""
    kimlikler = {(b.name, b.node_type): b.id for b in oturum.scalars(select(CatalogItem))}
    mevcut = {s.name: s for s in oturum.scalars(select(Preset))}
    sonuc = Sonuc()
    for kayit in sablonlar:
        alanlar = {"description": kayit["description"], "nodes": sablon_dugumleri(kayit, kimlikler),
                   "params": kayit["params"]}
        sablon = mevcut.get(kayit["name"])
        if sablon is None:
            oturum.add(Preset(name=kayit["name"], **alanlar))
            sonuc.eklenen += 1
            continue
        degisen = [alan for alan, deger in alanlar.items() if getattr(sablon, alan) != deger]
        for alan in degisen:
            setattr(sablon, alan, alanlar[alan])
        sonuc.guncellenen += bool(degisen)
    oturum.flush()
    return sonuc


def sentetik_bilesenler(katalog: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Kataloğu PERF_TOPLAM bileşene tamamlayan sentetik kayıtlar. Yalnızca test ortamı içindir (NFR-01).

    Düğüm türlerine sırayla dağıtılır. Her kayıt aynı türdeki ilk katalog bileşeninin kopyasıdır,
    böylece attributes, sınıf yolu ve paket her zaman geçerlidir. Çıktı her çalıştırmada aynıdır.
    """
    ornekler = {}
    for kayit in katalog:
        ornekler.setdefault(kayit["node_type"], kayit)
    sentetik = []
    for sira in range(PERF_TOPLAM - len(katalog)):
        dugum = DUGUMLER[sira % len(DUGUMLER)]
        no = sira // len(DUGUMLER) + 1
        sentetik.append({**ornekler[dugum], "name": f"Sentetik {dugum} bileşeni {no:02d}", "status": "aktif"})
    return sentetik


def seed(oturum: Session, perf: bool = False, katalog_yolu: Path = KATALOG_DOSYASI,
         sablon_yolu: Path = SABLON_DOSYASI) -> dict[str, Sonuc]:
    """Kataloğu ve şablonları yükler, perf ise sentetik kayıtları ekler ve commit eder."""
    katalog = json_oku(katalog_yolu)["bilesenler"]
    sonuclar = {"bilesen": katalog_yukle(oturum, katalog)}
    sonuclar["sablon"] = sablonlari_yukle(oturum, json_oku(sablon_yolu)["sablonlar"])
    if perf:
        sonuclar["sentetik"] = katalog_yukle(oturum, sentetik_bilesenler(katalog))
    oturum.commit()
    return sonuclar


def bos_ise_yukle(oturum: Session, perf: bool = False, katalog_yolu: Path = KATALOG_DOSYASI,
                  sablon_yolu: Path = SABLON_DOSYASI) -> dict[str, Sonuc] | None:
    """Katalog boşsa seed çalıştırır; doluysa hiçbir şey yapmaz ve None döner."""
    if oturum.scalar(select(func.count()).select_from(CatalogItem)):
        return None
    return seed(oturum, perf, katalog_yolu, sablon_yolu)

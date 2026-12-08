"""seed komutu: katalog ve şablonların veritabanına yüklenmesi, tekrar çalıştırma ve --perf."""
import pytest
from sqlalchemy import func, select

from app.models import DUGUMLER, CatalogItem, Preset
from app.seed import yukle

pytestmark = pytest.mark.integration


@pytest.fixture
def dosyalar():
    if not (yukle.KATALOG_DOSYASI.exists() and yukle.SABLON_DOSYASI.exists()):
        pytest.skip("catalog.json veya presets.json henüz yok (seed verisi ayrı adımda yazılıyor)")
    return yukle.json_oku(yukle.KATALOG_DOSYASI)["bilesenler"], yukle.json_oku(yukle.SABLON_DOSYASI)["sablonlar"]


def _bilesen_sayisi(db) -> int:
    return db.scalar(select(func.count()).select_from(CatalogItem))


def test_bos_veritabanina_dosya_sirasiyla_yukler(db, dosyalar):
    katalog, sablonlar = dosyalar
    sonuc = yukle.seed(db)

    assert (sonuc["bilesen"].eklenen, sonuc["sablon"].eklenen) == (34, 3)
    kayitlar = db.scalars(select(CatalogItem).order_by(CatalogItem.id)).all()
    assert [k.id for k in kayitlar] == list(range(1, 35))
    assert [(k.name, k.node_type) for k in kayitlar] == [(b["name"], b["node_type"]) for b in katalog]
    assert db.scalar(select(func.count()).select_from(Preset)) == len(sablonlar) == 3


def test_sablon_dugumleri_component_id_bicimiyle_yazilir(db, dosyalar):
    _, sablonlar = dosyalar
    yukle.seed(db)
    kimlikler = {(k.name, k.node_type): k.id for k in db.scalars(select(CatalogItem))}

    for kaynak in sablonlar:
        sablon = db.scalar(select(Preset).where(Preset.name == kaynak["name"]))
        assert list(sablon.nodes) == list(DUGUMLER)
        for dugum, ad in kaynak["nodes"].items():
            beklenen = None if ad is None else {"component_id": kimlikler[(ad, dugum)]}
            assert sablon.nodes[dugum] == beklenen
        assert sablon.params == kaynak["params"]


def test_ikinci_calistirma_kopya_olusturmaz_ve_degisen_alani_gunceller(db, dosyalar):
    yukle.seed(db)
    bilesen = db.get(CatalogItem, 1)
    eski_paket = bilesen.pip_package
    bilesen.pip_package = "eski-paket==0.0.1"
    db.get(Preset, 1).description = "eski açıklama"
    db.commit()

    sonuc = yukle.seed(db)

    assert (sonuc["bilesen"].eklenen, sonuc["bilesen"].guncellenen) == (0, 1)
    assert (sonuc["sablon"].eklenen, sonuc["sablon"].guncellenen) == (0, 1)
    assert _bilesen_sayisi(db) == 34
    assert db.scalar(select(func.count()).select_from(Preset)) == 3
    db.expire_all()
    assert db.get(CatalogItem, 1).pip_package == eski_paket
    assert db.get(Preset, 1).description != "eski açıklama"


def test_bulunamayan_sablon_bileseni_hata_verir(db, dosyalar):
    yukle.katalog_yukle(db, dosyalar[0])
    sablon = {"name": "Bozuk", "description": "x", "params": {}, "nodes": {"N3": "Olmayan Model"}}
    with pytest.raises(ValueError, match="Olmayan Model"):
        yukle.sablonlari_yukle(db, [sablon])


def test_perf_toplami_100_yapar_ve_tekrar_artmaz(db, dosyalar):
    sonuc = yukle.seed(db, perf=True)
    assert sonuc["sentetik"].eklenen == 66
    assert _bilesen_sayisi(db) == 100
    # Sentetik kayıtlar düğümlere sırayla dağıtılır; gerçek katalog dengesiz olabilir.
    sayilar = dict(db.execute(select(CatalogItem.node_type, func.count()).where(CatalogItem.name.like("Sentetik %"))
                              .group_by(CatalogItem.node_type)).all())
    assert max(sayilar.values()) - min(sayilar.values()) <= 1
    assert db.scalar(select(CatalogItem.name).where(CatalogItem.id == 35)) == "Sentetik N1 bileşeni 01"

    tekrar = yukle.seed(db, perf=True)
    assert (tekrar["sentetik"].eklenen, tekrar["sentetik"].guncellenen) == (0, 0)
    assert _bilesen_sayisi(db) == 100


def test_bos_ise_yukle_dolu_veritabaninda_bir_sey_eklemez(db, dosyalar):
    assert yukle.bos_ise_yukle(db) is not None
    db.get(CatalogItem, 1).pip_package = "eski-paket==0.0.1"
    db.commit()

    assert yukle.bos_ise_yukle(db, perf=True) is None
    assert _bilesen_sayisi(db) == 34
    assert db.get(CatalogItem, 1).pip_package == "eski-paket==0.0.1"


def test_cli_seed_bos_ise(db, dosyalar, capsys):
    from app.cli import main

    assert main(["seed", "--bos-ise"]) == 0
    assert "34 eklendi" in capsys.readouterr().out
    assert main(["seed", "--bos-ise"]) == 0
    assert "atlandı" in capsys.readouterr().out

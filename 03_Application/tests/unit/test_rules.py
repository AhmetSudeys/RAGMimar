"""Uyumluluk kuralları (SRS 3.3, FR-11, FR-18). Veritabanı kullanılmaz."""
import pytest

from app import models
from app.services import rules
from app.services.rules import BILGI, GECERLI, GECERSIZ, KRITIK, TASLAK, UYARI, evaluate
from tests.unit.sema_yardimci import (
    bilesen,
    bos_sema,
    kunye,
    kurala_gore,
    sema,
    v_kunye,
    v_sema,
)

pytestmark = pytest.mark.unit

MILYON_DEPO = bilesen("N4", "Milyonluk Depo", max_vectors=1_000_000)


# --- Varsayılan şema ve sabitler ---

@pytest.mark.tc("TC-UT-77")
def test_varsayilan_sema_yalnizca_br12_bilgi_uretir():
    sonuc = evaluate(kunye(), sema())
    assert [(b.rule_id, b.severity, b.node) for b in sonuc.findings] == [("BR-12", BILGI, "N4")]
    assert sonuc.status == GECERLI
    assert sonuc.missing == []


@pytest.mark.tc("TC-UT-78")
def test_sabitler_veri_modeliyle_ayni():
    assert {rules.TASLAK, rules.GECERSIZ, rules.GECERLI, rules.KOD_URETILDI} == set(models.PROJE_DURUMLARI)
    assert {rules.KRITIK, rules.UYARI, rules.BILGI} == set(models.BULGU_SEVIYELERI)
    assert rules.DUGUMLER == models.DUGUMLER
    assert rules.FORMATLAR == models.FORMATLAR


# --- BR-02 ölçek eşikleri (BVA) ---

@pytest.mark.tc("TC-UT-01")
def test_br02_sinir_800000_bulgu_yok():
    sonuc = evaluate(v_kunye(800_000), v_sema(N4=MILYON_DEPO))
    assert kurala_gore(sonuc.findings, "BR-02") == []


@pytest.mark.tc("TC-UT-02")
def test_br02_sinir_800001_uyari():
    bulgular = kurala_gore(evaluate(v_kunye(800_001), v_sema(N4=MILYON_DEPO)).findings, "BR-02")
    assert len(bulgular) == 1
    assert (bulgular[0].severity, bulgular[0].node) == (UYARI, "N4")
    assert (bulgular[0].measured, bulgular[0].allowed) == ("800.001", "800.000")


@pytest.mark.tc("TC-UT-03")
@pytest.mark.parametrize("v", [1_000_000, 900_000])
def test_br02_sinir_1000000_uyari(v):
    sonuc = evaluate(v_kunye(v), v_sema(N4=MILYON_DEPO))
    bulgular = kurala_gore(sonuc.findings, "BR-02")
    assert [b.severity for b in bulgular] == [UYARI]
    assert sonuc.kritik_sayisi == 0
    assert sonuc.status == GECERLI


@pytest.mark.tc("TC-UT-04")
def test_br02_sinir_1000001_kritik():
    # 9.901 doküman x ceil(101 x 500 / 500) = 1.000.001
    sonuc = evaluate(v_kunye(9901, avg_pages=101), v_sema(N4=MILYON_DEPO))
    bulgular = kurala_gore(sonuc.findings, "BR-02")
    assert len(bulgular) == 1
    assert (bulgular[0].severity, bulgular[0].node) == (KRITIK, "N4")
    assert (bulgular[0].measured, bulgular[0].allowed) == ("1.000.001", "1.000.000")
    assert sonuc.status == GECERSIZ


# --- BR-04 ve BR-05 ---

@pytest.mark.tc("TC-UT-10")
@pytest.mark.parametrize(("chunk_size", "bulgu_sayisi"), [(512, 0), (513, 1)])
def test_br04_max_token_siniri(chunk_size, bulgu_sayisi):
    s = sema(params={"chunk_size": chunk_size}, N3=bilesen("N3", max_token=512))
    bulgular = kurala_gore(evaluate(kunye(), s).findings, "BR-04")
    assert len(bulgular) == bulgu_sayisi
    if bulgular:
        assert (bulgular[0].severity, bulgular[0].node) == (KRITIK, "N2")
        assert (bulgular[0].measured, bulgular[0].allowed) == ("513", "512")


@pytest.mark.tc("TC-UT-11")
@pytest.mark.parametrize(("boyut", "bulgu_sayisi"), [(1999, 0), (2000, 0), (2001, 1)])
def test_br05_boyut_siniri(boyut, bulgu_sayisi):
    s = sema(N3=bilesen("N3", dimension=boyut), N4=bilesen("N4", "PGVector", max_dimension=2000))
    bulgular = kurala_gore(evaluate(kunye(), s).findings, "BR-05")
    assert len(bulgular) == bulgu_sayisi
    if bulgular:
        assert (bulgular[0].severity, bulgular[0].node) == (KRITIK, "N4")
        assert (bulgular[0].measured, bulgular[0].allowed) == ("2.001", "2.000")


# --- BR-06 bağlam penceresi ---

@pytest.mark.tc("TC-UT-14")
def test_br06_baglam_penceresi_siniri():
    llm = bilesen("N7", context_window=10_000)
    on = kurala_gore(evaluate(kunye(), sema(params={"chunk_size": 750, "top_k": 10}, N7=llm)).findings, "BR-06")
    assert on == []
    on_bir = kurala_gore(evaluate(kunye(), sema(params={"chunk_size": 750, "top_k": 11}, N7=llm)).findings, "BR-06")
    assert len(on_bir) == 1
    assert (on_bir[0].severity, on_bir[0].node) == (UYARI, "N5")
    assert (on_bir[0].measured, on_bir[0].allowed) == ("8.250", "7.500")


# --- BR-03 karar tablosu ---

def _br03(privacy, **dugumler):
    return kurala_gore(evaluate(kunye(privacy=privacy), sema(**dugumler)).findings, "BR-03")


@pytest.mark.tc("TC-UT-15")
def test_br03_yuksek_api_kritik():
    bulgular = _br03("yüksek", N7=bilesen("N7", deployment="api"))
    assert [(b.severity, b.node) for b in bulgular] == [(KRITIK, "N7")]


@pytest.mark.tc("TC-UT-16")
def test_br03_yuksek_yerel_bulgu_yok():
    assert _br03("yüksek", N7=bilesen("N7", deployment="yerel")) == []


@pytest.mark.tc("TC-UT-17")
def test_br03_orta_api_uyari():
    bulgular = _br03("orta", N3=bilesen("N3", deployment="api"))
    assert [(b.severity, b.node) for b in bulgular] == [(UYARI, "N3")]


@pytest.mark.tc("TC-UT-18")
def test_br03_orta_yerel_bulgu_yok():
    assert _br03("orta") == []


@pytest.mark.tc("TC-UT-19")
def test_br03_dusuk_api_bulgu_yok():
    api = {d: bilesen(d, deployment="api") for d in ("N3", "N6", "N7")}
    assert _br03("düşük", **api) == []


@pytest.mark.tc("TC-UT-20")
def test_br03_dusuk_yerel_bulgu_yok():
    assert _br03("düşük") == []


@pytest.mark.tc("TC-UT-76")
def test_br03_her_api_bilesen_ayri_bulgu():
    api = {d: bilesen(d, deployment="api") for d in ("N3", "N6", "N7")}
    api["N4"] = bilesen("N4", "Qdrant Cloud", deployment="api", max_dimension=65536)
    bulgular = _br03("yüksek", **api)
    assert [(b.severity, b.node) for b in bulgular] == [(KRITIK, d) for d in ("N3", "N4", "N6", "N7")]
    assert {b.measured for b in bulgular} == {"api"}


# --- BR-01 karar tablosu ---

def _br01(language, **dugumler):
    return kurala_gore(evaluate(kunye(language=language), sema(**dugumler)).findings, "BR-01")


@pytest.mark.tc("TC-UT-21")
def test_br01_tr_var():
    assert _br01("tr", N3=bilesen("N3", languages=["en", "multi", "tr"])) == []


@pytest.mark.tc("TC-UT-22")
def test_br01_tr_yok_kritik():
    sonuc = evaluate(kunye(language="tr"), sema(N3=bilesen("N3", languages=["en"])))
    bulgular = kurala_gore(sonuc.findings, "BR-01")
    assert [(b.severity, b.node, b.measured, b.allowed) for b in bulgular] == [(KRITIK, "N3", "en", "tr")]
    assert sonuc.status == GECERSIZ


@pytest.mark.tc("TC-UT-23")
def test_br01_en_var():
    assert _br01("en", N3=bilesen("N3", languages=["en"])) == []


@pytest.mark.tc("TC-UT-24")
def test_br01_en_yok_kritik():
    bulgular = _br01("en", N7=bilesen("N7", languages=["tr"]))
    assert [(b.severity, b.node) for b in bulgular] == [(KRITIK, "N7")]


@pytest.mark.tc("TC-UT-25")
def test_br01_multi_var():
    diller = ["en", "multi", "tr"]
    assert _br01("multi", **{d: bilesen(d, languages=diller) for d in ("N3", "N6", "N7")}) == []


@pytest.mark.tc("TC-UT-26")
def test_br01_multi_yok_kritik():
    # tr ve en'in birlikte bulunması multi yerine geçmez.
    bulgular = _br01("multi", N6=bilesen("N6", languages=["en", "tr"]))
    assert [(b.severity, b.node, b.allowed) for b in bulgular] == [(KRITIK, "N6", "multi")]


@pytest.mark.tc("TC-UT-27")
def test_br01_dugum_bazinda():
    sadece_en = {d: bilesen(d, languages=["en"]) for d in ("N3", "N7")}
    bulgular = _br01("tr", N6=None, **sadece_en)
    assert [(b.severity, b.node) for b in bulgular] == [(KRITIK, "N3"), (KRITIK, "N7")]
    # N1, N2, N4 ve N5 dil özelliği taşımaz; bu düğümler için kural çalışmaz.
    assert not {b.node for b in bulgular} & {"N1", "N2", "N4", "N5", "N6"}


# --- BR-08 format uyumu ---

@pytest.mark.tc("TC-UT-28")
@pytest.mark.parametrize(("formatlar", "eksik"), [({"pdf", "docx"}, "docx"), ({"pdf", "docx", "html"}, "html, docx")])
def test_br08_eksik_format_tek_kritik(formatlar, eksik):
    s = sema(N1=bilesen("N1", "PDF Yükleyici", formats=["pdf"]))
    bulgular = kurala_gore(evaluate(kunye(formats=formatlar), s).findings, "BR-08")
    assert len(bulgular) == 1
    assert (bulgular[0].severity, bulgular[0].node) == (KRITIK, "N1")
    assert (bulgular[0].measured, bulgular[0].allowed) == (eksik, "pdf")
    for format_adi in eksik.split(", "):
        assert format_adi in bulgular[0].message
    assert "pdf" not in bulgular[0].measured


@pytest.mark.tc("TC-UT-29")
@pytest.mark.parametrize(("formatlar", "yukleyici"), [
    ({"pdf", "docx"}, ["pdf", "docx"]),
    ({"md"}, ["pdf", "txt", "md", "html", "docx"]),
])
def test_br08_formatlar_tam(formatlar, yukleyici):
    s = sema(N1=bilesen("N1", formats=yukleyici))
    assert kurala_gore(evaluate(kunye(formats=formatlar), s).findings, "BR-08") == []


# --- BR-12 yerel depoda 16 GB sınırı ---

@pytest.mark.tc("TC-UT-32")
def test_br12_yerel_16_gb_siniri():
    # 524.288 x 8 = 4.194.304 vektör x 1024 x 4 = 17.179.869.184 bayt (tam 16 GB)
    tam = evaluate(v_kunye(524_288, avg_pages=8), v_sema())
    assert [b.severity for b in kurala_gore(tam.findings, "BR-12")] == [BILGI]
    # 838.861 x 5 = 4.194.305 vektör
    fazla = evaluate(v_kunye(838_861, avg_pages=5), v_sema())
    bulgular = kurala_gore(fazla.findings, "BR-12", node="N4")
    assert sorted(b.severity for b in bulgular) == sorted([UYARI, BILGI])
    uyari = kurala_gore(bulgular, "BR-12", severity=UYARI)[0]
    assert (uyari.measured, uyari.allowed) == ("17.179.873.280 bayt", "17.179.869.184 bayt")
    assert fazla.status == GECERLI


@pytest.mark.tc("TC-UT-33")
def test_br12_api_depoda_uyari_yok():
    depo = bilesen("N4", "Qdrant Cloud", deployment="api")
    bulgular = kurala_gore(evaluate(v_kunye(838_861, avg_pages=5), v_sema(N4=depo)).findings, "BR-12")
    assert [(b.severity, b.node) for b in bulgular] == [(BILGI, "N4")]


@pytest.mark.tc("TC-UT-79")
def test_br12_bilgi_bulgusu_gb_metnini_tasir():
    bulgu = kurala_gore(evaluate(v_kunye(200_000), v_sema()).findings, "BR-12")[0]
    assert bulgu.measured == "0,76 GB"
    assert "Tahmini indeks boyutu: 0,76 GB" in bulgu.message


# --- Boş düğümler, pasif bileşen, bulgu alanları ---

@pytest.mark.tc("TC-UT-35")
def test_bos_dugumde_kural_calismaz():
    bos = evaluate(kunye(privacy="yüksek"), bos_sema())
    assert bos.findings == []
    assert bos.status == TASLAK
    s = bos_sema().with_node("N7", bilesen("N7"))
    yalniz_n7 = evaluate(kunye(), s)
    assert not {b.rule_id for b in yalniz_n7.findings} & {"BR-02", "BR-04", "BR-05", "BR-06", "BR-08", "BR-12"}


@pytest.mark.tc("TC-UT-36")
def test_pasif_bilesen_bilgi():
    sonuc = evaluate(kunye(), sema(N5=bilesen("N5", "Eski Retriever", status="pasif")))
    bulgular = kurala_gore(sonuc.findings, "FR-18")
    assert [(b.severity, b.node) for b in bulgular] == [(BILGI, "N5")]
    assert sonuc.status == GECERLI


def _cok_bulgulu_semalar():
    yield kunye(language="tr", privacy="orta", formats={"pdf", "docx"}), v_sema(
        N1=bilesen("N1", formats=["pdf"]),
        N3=bilesen("N3", languages=["en"], deployment="api", max_token=256, dimension=5000),
        N4=bilesen("N4", max_vectors=1_000_000),
        N5=bilesen("N5", status="pasif"),
        N7=bilesen("N7", context_window=2000),
    )
    yield v_kunye(838_861, avg_pages=5, privacy="yüksek"), v_sema(N7=bilesen("N7", deployment="api"))
    yield v_kunye(9901, avg_pages=101), v_sema(N4=MILYON_DEPO)


@pytest.mark.tc("TC-UT-37")
def test_bulgu_alanlari():
    tum_kurallar = set()
    for k, s in _cok_bulgulu_semalar():
        for b in evaluate(k, s).findings:
            tum_kurallar.add(b.rule_id)
            assert all([b.rule_id, b.severity, b.node, b.message, b.measured, b.allowed])
            assert b.severity in (KRITIK, UYARI, BILGI)
            assert b.measured in b.message
            assert b.allowed in b.message
    assert {"BR-01", "BR-02", "BR-03", "BR-04", "BR-05", "BR-06", "BR-08", "BR-12", "FR-18"} <= tum_kurallar


@pytest.mark.tc("TC-UT-80")
def test_bulgular_dugum_ve_seviye_sirasiyla():
    k, s = next(_cok_bulgulu_semalar())
    bulgular = evaluate(k, s).findings
    anahtarlar = [(rules.DUGUMLER.index(b.node), {KRITIK: 0, UYARI: 1, BILGI: 2}[b.severity]) for b in bulgular]
    assert anahtarlar == sorted(anahtarlar)


@pytest.mark.tc("TC-UT-81")
def test_gecersiz_parametreyle_evaluate_hata_verir():
    with pytest.raises(ValueError, match="chunk_size"):
        evaluate(kunye(), sema(params={"chunk_size": 99}))

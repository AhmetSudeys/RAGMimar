"""CR-01 Deneme Alanı: uygunluk (BR-14), dosya sınırları (FR-25), oturumlar (BR-15) ve RAG hattı (FR-27, FR-28).

Hepsi sahte sağlayıcıyla çalışır; ağa istek gitmez. Veritabanı kullanılmaz.
"""
import io
import zipfile
from datetime import timedelta

import pytest

from app.services.deneme import hat, oturumlar, saglayicilar, uygunluk
from app.services.deneme.saglayicilar import DenemeBileseni, YetkisizAnahtar

pytestmark = pytest.mark.unit

OPENAI_EMB = DenemeBileseni("N3", "OpenAI text-embedding-3-small", "langchain_openai.OpenAIEmbeddings", "api",
                            {"model": "text-embedding-3-small"}, ("OPENAI_API_KEY",))
YEREL_EMB = DenemeBileseni("N3", "BGE-M3 (HuggingFace)", "langchain_community.embeddings.HuggingFaceEmbeddings",
                           "yerel", {"model": "BAAI/bge-m3"})
GPT = DenemeBileseni("N7", "OpenAI GPT-4o mini", "langchain_openai.ChatOpenAI", "api", {"model": "gpt-4o-mini"},
                     ("OPENAI_API_KEY",))
CLAUDE = DenemeBileseni("N7", "Claude Sonnet", "langchain_anthropic.ChatAnthropic", "api", {"model": "c"},
                        ("ANTHROPIC_API_KEY",))
QWEN = DenemeBileseni("N7", "Qwen2.5 7B Instruct (Ollama)", "langchain_ollama.ChatOllama", "yerel", {"model": "q"},
                      ("OLLAMA_BASE_URL",))
COHERE_RR = DenemeBileseni("N6", "Cohere Rerank Multilingual v3", "langchain_cohere.CohereRerank", "api",
                           {"model": "rerank-multilingual-v3.0"}, ("COHERE_API_KEY",))
BGE_RR = DenemeBileseni("N6", "BGE Reranker v2 M3", "langchain_community.cross_encoders.HuggingFaceCrossEncoder",
                        "yerel", {"model": "bge"})
FAISS_DEPO = DenemeBileseni("N4", "FAISS", "langchain_community.vectorstores.FAISS", "yerel", {})
QDRANT = DenemeBileseni("N4", "Qdrant Cloud", "langchain_qdrant.QdrantVectorStore", "api", {},
                        ("QDRANT_API_KEY", "QDRANT_URL"))
YUKLEYICI = DenemeBileseni("N1", "Metin ve Markdown Yükleyici (TextLoader)", "x.TextLoader", "yerel",
                           {"formats": ["txt", "md", "html", "docx"]})
SPLITTER = DenemeBileseni("N2", "Recursive Splitter, token tabanlı", "x.R", "yerel",
                          {"splitter_kind": "recursive_token"})


def _retriever(ad: str, tur: str) -> DenemeBileseni:
    return DenemeBileseni("N5", ad, "x.R", "yerel", {"retriever_type": tur})


def _sema(**degisen):
    sema = {"N1": YUKLEYICI, "N2": SPLITTER, "N3": OPENAI_EMB, "N4": FAISS_DEPO,
            "N5": _retriever("Benzerlik araması", "dense"), "N6": None, "N7": GPT}
    sema.update(degisen)
    return sema


@pytest.mark.tc("TC-UT-94")
@pytest.mark.parametrize(("degisen", "durum", "uygun", "beklenen"), [
    ({}, "GEÇERLİ", True, None),
    ({"N6": COHERE_RR, "N7": CLAUDE}, "KOD_ÜRETİLDİ", True, None),
    ({"N3": YEREL_EMB}, "GEÇERLİ", False, uygunluk.YEREL_MODEL_MESAJI),
    ({"N7": QWEN}, "GEÇERLİ", False, uygunluk.YEREL_MODEL_MESAJI),
    ({"N6": BGE_RR}, "GEÇERLİ", False, uygunluk.YEREL_MODEL_MESAJI),
    ({"N4": QDRANT}, "GEÇERLİ", False, "api dağıtımlı; deneme alanında desteklenmez"),
    ({"N7": DenemeBileseni("N7", "Başka LLM", "langchain_x.Baska", "api", {}, ("X_KEY",))}, "GEÇERLİ", False,
     "deneme alanında desteklenmiyor"),
    ({}, "TASLAK", False, "GEÇERLİ veya KOD_ÜRETİLDİ"),
    ({}, "GEÇERSİZ", False, "GEÇERLİ veya KOD_ÜRETİLDİ"),
])
def test_br14_uygunluk_karar_tablosu(degisen, durum, uygun, beklenen):
    sonuc = uygunluk.evaluate(_sema(**degisen), durum)
    assert sonuc.uygun is uygun
    if beklenen:
        assert any(beklenen in n for n in sonuc.nedenler), sonuc.nedenler
    else:
        assert sonuc.nedenler == []
        assert sonuc.bilgiler == [uygunluk.FAISS_BILGISI]  # yerel N4 bellek içi FAISS'e döner


def test_gerekli_anahtarlar_n3_n6_n7_birlesimi():
    sonuc = uygunluk.evaluate(_sema(N6=COHERE_RR, N7=CLAUDE), "GEÇERLİ")
    assert sonuc.gerekli_anahtarlar == ["ANTHROPIC_API_KEY", "COHERE_API_KEY", "OPENAI_API_KEY"]
    assert sorted(uygunluk.evaluate(_sema(), "GEÇERLİ").gerekli_anahtarlar) == ["OPENAI_API_KEY"]


def _dosya(ad: str, boyut: int = 10) -> hat.YuklenenDosya:
    return hat.YuklenenDosya(ad, b"a" * boyut)


@pytest.mark.tc("TC-UT-95")
def test_fr25_dosya_sinirlari():
    bicimler = ["txt", "md"]
    bes = [_dosya(f"d{i}.txt") for i in range(5)]
    assert hat.dosya_hatalari(bes, 50, bicimler) == []
    alti = bes + [_dosya("d5.txt")]
    assert ["5 dosya" in h["message"] for h in hat.dosya_hatalari(alti, 60, bicimler)] == [True]
    assert hat.dosya_hatalari(bes, 10_485_760, bicimler) == []
    assert [h["allowed"] for h in hat.dosya_hatalari(bes, 10_485_761, bicimler)] == ["10.485.760 bayt"]
    for ad in ("tablo.xlsx", "rapor.pdf", "uzantisiz"):  # desteklenmeyen biçim veya yükleyicinin okumadığı biçim
        [hata] = hat.dosya_hatalari([_dosya(ad)], 10, bicimler)
        assert ad in hata["message"] and hata["rule"] == "FR-25"
    assert hat.dosya_hatalari([], 0, bicimler)[0]["message"].startswith("En az bir")


@pytest.mark.tc("TC-UT-96")
def test_br15_oturum_omru_ve_sinirlari(saat):
    yonetici = oturumlar.OturumYoneticisi()
    ilk = yonetici.ac(1, 2, {"OPENAI_API_KEY": "sk-x"}, [])
    saat.ilerlet(minutes=29, seconds=59)
    assert yonetici.temizle() == 0
    saat.ilerlet(seconds=1)  # son işlemden 30 dk 00 sn sonra
    assert yonetici.temizle() == 1
    assert ilk.durum == oturumlar.KAPANDI and ilk.anahtarlar == {} and ilk.hat is None
    assert yonetici.getir(ilk.kimlik, 1) is None

    for proje in (1, 2, 3):
        yonetici.ac(proje, 1, {"OPENAI_API_KEY": "sk-x"}, [])
    with pytest.raises(oturumlar.DenemeDolu, match="Deneme alanı şu anda dolu"):
        yonetici.ac(4, 1, {}, [])
    eski = next(o for o in yonetici._oturumlar.values() if o.proje_id == 1)
    yeni = yonetici.ac(1, 1, {}, [])  # projede en fazla 1 oturum: eskisi kapanır, sınır aşılmaz
    assert eski.durum == oturumlar.KAPANDI and yonetici.getir(yeni.kimlik, 1) is yeni
    assert yonetici.getir(yeni.kimlik, 2) is None  # başka projenin belirteciyle erişilemez


def test_erisim_son_islem_zamanini_yeniler(saat):
    yonetici = oturumlar.OturumYoneticisi()
    oturum = yonetici.ac(1, 1, {}, [])
    saat.ilerlet(minutes=20)
    assert yonetici.getir(oturum.kimlik, 1) is oturum
    saat.ilerlet(minutes=20)
    assert yonetici.temizle() == 0
    saat.ilerlet(minutes=10)
    assert yonetici.getir(oturum.kimlik, 1) is None


METIN = ("Kedi mama saatleri sabah yedi ve akşam altıdır. Köpek yürüyüşü öğleden sonra yapılır. "
         "Akvaryum suyu haftada bir değişir. ") * 40


@pytest.mark.tc("TC-UT-97")
@pytest.mark.parametrize(("ad", "tur", "beklenen"), [
    ("Benzerlik araması", "dense", "similarity"),
    ("MMR araması", "dense", "mmr"),
    ("BM25", "sparse", "bm25"),
    ("Hibrit, BM25 ve benzerlik", "hybrid", "hybrid"),
])
def test_parcalama_ve_retriever_turleri(ad, tur, beklenen):
    import tiktoken

    n5 = _retriever(ad, tur)
    assert hat.arama_turu(n5) == beklenen
    adimlar = []
    deneme = hat.DenemeHatti(_sema(N5=n5, N6=COHERE_RR), {"chunk_size": 100, "chunk_overlap": 10, "top_k": 3},
                             {"OPENAI_API_KEY": "sk-x", "COHERE_API_KEY": "co-x"}, adimlar.append)
    parca_sayisi = deneme.kur([hat.YuklenenDosya("notlar.txt", METIN.encode())])
    assert parca_sayisi > 1
    assert adimlar == [hat.ADIM_OKUMA, hat.ADIM_PARCALAMA, hat.ADIM_VEKTOR, hat.ADIM_HAZIR]
    cevap, kaynaklar = deneme.sor("kedi mama saatleri")
    assert 1 <= len(kaynaklar) <= 3 and {k.dosya for k in kaynaklar} == {"notlar.txt"}
    assert "Sahte cevap" in cevap and "KAYNAKLAR" not in cevap
    # Dokümanla ilgisiz soruda cevap dokümana dayanmaz, kaynak gösterilmez.
    _, kaynaklar = deneme.sor("pizza tarifi")
    assert kaynaklar == []
    kodlama = tiktoken.get_encoding("cl100k_base")
    tokenlar = [len(kodlama.encode(p)) for p in hat.parcalayici("token", 100, 10).split_text(METIN)]
    assert max(tokenlar) == 100
    # RecursiveCharacterTextSplitter parçaları birleştirirken sınırı en fazla 1 token aşabiliyor (LangChain davranışı).
    tokenlar = [len(kodlama.encode(p)) for p in hat.parcalayici("recursive_token", 100, 10).split_text(METIN)]
    assert max(tokenlar) <= 101


@pytest.mark.tc("TC-UT-98")
def test_kaynak_alintisi_300_karakter_ve_dosya_bicimleri():
    uzun = ("x" * 600 + " ") * 4
    deneme = hat.DenemeHatti(_sema(), {"chunk_size": 512, "chunk_overlap": 0, "top_k": 2}, {"OPENAI_API_KEY": "k"})
    deneme.kur([hat.YuklenenDosya("uzun.md", uzun.encode())])
    _, kaynaklar = deneme.sor("x" * 600)
    assert kaynaklar and all(len(k.alinti) <= hat.ALINTI_UZUNLUGU for k in kaynaklar)
    assert max(len(k.alinti) for k in kaynaklar) == hat.ALINTI_UZUNLUGU

    html = hat.YuklenenDosya("sayfa.html", "<html><body><h1>Başlık</h1><p>İçerik metni</p></body></html>".encode())
    assert "Başlık" in hat.metin_oku(html) and "<p>" not in hat.metin_oku(html)
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w") as z:
        z.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/'
                   '2006/main"><w:body><w:p><w:r><w:t>Word metni</w:t></w:r></w:p></w:body></w:document>')
    assert "Word metni" in hat.metin_oku(hat.YuklenenDosya("belge.docx", tampon.getvalue()))
    assert hat.metin_oku(hat.YuklenenDosya("a.txt", "düz metin".encode())) == "düz metin"

    # FR-28: model cevabın son satırında kullandığı parçaları bildirir; satır cevaptan ayrılır.
    ayir = saglayicilar.kaynaklari_ayir
    assert ayir("Cevap [2] burada.\nKAYNAKLAR: 2, 5, 2, 9", 5) == ("Cevap burada.", [1, 4])
    assert ayir("Bu konuda bilgi yok.\n\n**Sources:** none", 5) == ("Bu konuda bilgi yok.", [])
    assert ayir("İşaretsiz cevap.", 5) == ("İşaretsiz cevap.", None)
    # Model ikinci parçayı bildirmese de cevaptaki ona özgü sayılar (88.5, 523) onu kaynaklara ekler.
    metinler = ["Togg 88.5 kWh 523 km, bakım 100 TL", "15.000 km bakım: yağ filtresi, 100 TL", "Lastik 3.000 TL"]
    tamamla = saglayicilar.kaynaklari_tamamla
    assert tamamla("Togg ve 15.000 km bakımı?", "88.5 kWh, 523 km; yağ filtresi, 100 TL", metinler, [1]) == [0, 1]
    assert tamamla("Lastik?", "3.000 TL ve 100 TL", metinler, [2]) == [2]
    assert tamamla("Pizza?", "88.5 523", metinler, []) == []


def test_sahte_saglayici_gecersiz_anahtari_reddeder():
    deneme = hat.DenemeHatti(_sema(), {"chunk_size": 512, "chunk_overlap": 0, "top_k": 2},
                             {"OPENAI_API_KEY": "gecersiz-anahtar"})
    with pytest.raises(YetkisizAnahtar) as hata:
        deneme.kur([hat.YuklenenDosya("a.txt", METIN.encode())])
    assert "gecersiz-anahtar" not in str(hata.value)


def test_bekleme_suresi_ve_sinir_sabitleri():
    assert oturumlar.BOSTA_KALMA == timedelta(minutes=30)
    assert (oturumlar.EN_FAZLA_OTURUM, hat.EN_FAZLA_DOSYA, hat.EN_FAZLA_BAYT) == (3, 5, 10_485_760)


def test_gercek_saglayici_kurulumu_ve_hata_cevirisi(monkeypatch):
    """Ağa çıkmadan: gerçek sınıflar katalogdan kurulur, sağlayıcı hataları anahtarsız çevrilir (NFR-13)."""
    from langchain_cohere import CohereEmbeddings
    from langchain_openai import OpenAIEmbeddings

    from app.services.deneme import saglayicilar

    monkeypatch.setattr(saglayicilar, "sahte_mi", lambda: False)
    cohere = DenemeBileseni("N3", "Cohere", "langchain_cohere.CohereEmbeddings", "api", {"model": "embed-english-v3.0"},
                            ("COHERE_API_KEY",))
    assert isinstance(saglayicilar.embedding_kur(OPENAI_EMB, {"OPENAI_API_KEY": "sk-gizli-1"}), OpenAIEmbeddings)
    assert isinstance(saglayicilar.embedding_kur(cohere, {"COHERE_API_KEY": "co-gizli-2"}), CohereEmbeddings)

    class AuthenticationError(Exception):
        pass

    class SunucuHatasi(Exception):
        status_code = 500

    yanit_401 = type("Yanit", (), {"status_code": 401})()
    for hata in (AuthenticationError("Incorrect API key provided: sk-gizli-1"),
                 type("ApiHatasi", (Exception,), {"response": yanit_401})("sk-gizli-1")):
        with pytest.raises(YetkisizAnahtar) as yakalanan:
            saglayicilar.cagir(lambda h=hata: (_ for _ in ()).throw(h))
        assert "sk-gizli" not in str(yakalanan.value) and yakalanan.value.__cause__ is None
    with pytest.raises(saglayicilar.SaglayiciHatasi) as yakalanan:
        saglayicilar.cagir(lambda: (_ for _ in ()).throw(SunucuHatasi("anahtar sk-gizli-1 ile istek başarısız")))
    assert str(yakalanan.value) == "SunucuHatasi"
    assert saglayicilar.cagir(lambda: 42) == 42


OR_BGE = DenemeBileseni("N3", "BGE-M3 (OpenRouter)", "langchain_openai.OpenAIEmbeddings", "api",
                        {"model": "baai/bge-m3"}, ("OPENROUTER_API_KEY",))
OR_LLAMA = DenemeBileseni("N7", "Llama 3.1 8B (OpenRouter)", "langchain_openai.ChatOpenAI", "api",
                          {"model": "meta-llama/llama-3.1-8b-instruct"}, ("OPENROUTER_API_KEY",))


@pytest.mark.tc("TC-UT-94")
def test_openrouter_secenegi_anahtar_listesi():
    # Embedding, reranker ve LLM'in hepsinin OpenRouter karşılığı var: tek anahtar yeter.
    sonuc = uygunluk.evaluate(_sema(N6=COHERE_RR), "GEÇERLİ")
    assert sonuc.gerekli_anahtarlar == ["COHERE_API_KEY", "OPENAI_API_KEY"]
    assert sonuc.openrouter_anahtarlari == ["OPENROUTER_API_KEY"]
    # Karşılığı olmayan bir model seçilirse onun anahtarı yine istenir.
    baska = DenemeBileseni("N7", "Başka", "langchain_openai.ChatOpenAI", "api", {"model": "x"}, ("X_API_KEY",))
    assert uygunluk.evaluate(_sema(N7=baska), "GEÇERLİ").openrouter_anahtarlari == ["OPENROUTER_API_KEY", "X_API_KEY"]
    # Yalnızca OpenRouter bileşenleri: iki liste aynı olacağı için seçenek sunulmaz.
    sonuc = uygunluk.evaluate(_sema(N3=OR_BGE, N7=OR_LLAMA), "GEÇERLİ")
    assert sonuc.uygun and sonuc.gerekli_anahtarlar == ["OPENROUTER_API_KEY"] and sonuc.openrouter_anahtarlari == []


@pytest.mark.tc("TC-UT-97")
def test_openrouter_baglantisi(monkeypatch):
    from langchain_openai import OpenAIEmbeddings

    from app.services import openrouter
    from app.services.deneme import saglayicilar

    monkeypatch.setattr(saglayicilar, "sahte_mi", lambda: False)
    claude = DenemeBileseni("N7", "Claude Sonnet", "langchain_anthropic.ChatAnthropic", "api",
                            {"model": "claude-sonnet-4-5"}, ("ANTHROPIC_API_KEY",))
    yalniz_or = {"OPENROUTER_API_KEY": "or-1"}
    assert saglayicilar._baglanti(claude, yalniz_or) == ("anthropic/claude-sonnet-4.5", "or-1", openrouter.URL)
    # Kendi anahtarı verilmişse doğrudan sağlayıcıya gidilir.
    ikisi = {"ANTHROPIC_API_KEY": "a-1", **yalniz_or}
    assert saglayicilar._baglanti(claude, ikisi) == ("claude-sonnet-4-5", "a-1", None)
    assert saglayicilar._baglanti(OR_LLAMA, yalniz_or)[2] == openrouter.URL
    emb = saglayicilar.embedding_kur(OPENAI_EMB, yalniz_or)
    assert isinstance(emb, OpenAIEmbeddings)
    assert (emb.model, emb.openai_api_base) == ("openai/text-embedding-3-small", openrouter.URL)


@pytest.mark.tc("TC-UT-97")
def test_openrouter_yeniden_siralama(monkeypatch):
    from langchain_core.documents import Document

    from app.services import openrouter
    from app.services.deneme import saglayicilar

    giden = {}

    class Yanit:
        def raise_for_status(self):
            pass

        def json(self):
            return {"results": [{"index": 2, "relevance_score": 0.9}, {"index": 0, "relevance_score": 0.5}]}

    def post(adres, **kwargs):
        giden.update(adres=adres, **kwargs)
        return Yanit()

    monkeypatch.setattr(saglayicilar, "sahte_mi", lambda: False)
    monkeypatch.setattr(openrouter.httpx, "post", post)
    parcalar = [Document(page_content=m) for m in ("a", "b", "c")]
    sonuc = saglayicilar.yeniden_sirala(COHERE_RR, {"OPENROUTER_API_KEY": "or-1"}, "soru", parcalar, 2)
    assert [p.page_content for p in sonuc] == ["c", "a"]
    assert giden["adres"] == f"{openrouter.URL}/rerank" and giden["headers"] == {"Authorization": "Bearer or-1"}
    assert giden["json"] == {"model": "cohere/rerank-v3.5", "query": "soru", "documents": ["a", "b", "c"], "top_n": 2}

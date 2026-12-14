"""Deneme Alanı sağlayıcıları (CR-01, GELISTIRME.md 15.3).

Gerçek sağlayıcılar yalnızca API tabanlıdır: OpenAI ve Cohere embedding, OpenAI ve Anthropic LLM, Cohere reranker.
OpenRouter seçeneğinde N3 ve N7 OpenAI uyumlu OpenRouter uç noktasına OpenAI sınıflarıyla, N6 /rerank uç noktasına
bağlanır.
Sınıflar katalogdaki langchain_class değerinden, izinli listeden seçilir; başka bir sınıf yolu içe aktarılmaz.

DENEME_SAGLAYICI=sahte iken hiçbir ağ isteği yapılmaz: embedding kelimelerin özetinden türetilen sabit bir vektör,
cevap getirilen parçalardan kurulan sabit biçimli bir metindir. Testler her zaman sahte sağlayıcıyı kullanır.

NFR-13: Anahtarlar yalnızca nesnelerin içinde bellekte durur. Sağlayıcı hatalarının metni anahtarın bir kısmını
içerebileceği için hiçbir hata metni loglanmaz veya kullanıcıya iletilmez.
"""
import hashlib
import math
import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from app.config import get_settings
from app.services import openrouter

YETKISIZ_MESAJI = "API anahtarı geçersiz veya yetkisiz"
# Sahte sağlayıcıda bu önekle başlayan anahtar, sağlayıcının 401 döndürmesini taklit eder.
SAHTE_GECERSIZ_ONEKI = "gecersiz"
SAHTE_BOYUT = 256

EMBEDDING = "embedding"
LLM = "llm"
RERANKER = "reranker"
IZINLI_SINIFLAR = {
    "langchain_openai.OpenAIEmbeddings": EMBEDDING,
    "langchain_cohere.CohereEmbeddings": EMBEDDING,
    "langchain_openai.ChatOpenAI": LLM,
    "langchain_anthropic.ChatAnthropic": LLM,
    "langchain_cohere.CohereRerank": RERANKER,
}


class YetkisizAnahtar(Exception):
    """Sağlayıcı anahtarı reddetti (401 veya 403). Mesajı sabittir, anahtar içermez."""

    def __init__(self) -> None:
        super().__init__(YETKISIZ_MESAJI)


class SaglayiciHatasi(Exception):
    """Sağlayıcıdan beklenmeyen hata. Asıl hatanın metni taşınmaz (NFR-13)."""


@dataclass(frozen=True)
class DenemeBileseni:
    """Deneme hattının ihtiyaç duyduğu katalog bilgisi."""

    dugum: str
    ad: str
    sinif: str
    deployment: str
    attributes: dict[str, Any] = field(default_factory=dict)
    env_vars: tuple[str, ...] = ()

    @property
    def model(self) -> str | None:
        return self.attributes.get("model")


def sahte_mi() -> bool:
    return get_settings().deneme_saglayici == "sahte"


def desteklenen_sinif(sinif: str, tur: str) -> bool:
    return IZINLI_SINIFLAR.get(sinif) == tur


def yetkisiz_mi(hata: BaseException) -> bool:
    """Sağlayıcı kütüphanelerinin 401 ve 403 hatalarını tanır."""
    durum = getattr(hata, "status_code", None) or getattr(getattr(hata, "response", None), "status_code", None)
    if durum in (401, 403):
        return True
    ad = type(hata).__name__
    return any(k in ad for k in ("Authentication", "PermissionDenied", "Unauthorized", "Forbidden"))


def _anahtar(bilesen: DenemeBileseni, anahtarlar: dict[str, str]) -> str:
    return anahtarlar.get(bilesen.env_vars[0], "") if bilesen.env_vars else ""


def _baglanti(bilesen: DenemeBileseni, anahtarlar: dict[str, str]) -> tuple[str | None, str, str | None]:
    """(model, anahtar, base_url). Bileşenin kendi anahtarı verilmemiş, OpenRouter anahtarı verilmişse ve
    bileşenin OpenRouter karşılığı varsa OpenRouter kullanılır; base_url yalnızca o durumda doludur."""
    or_model = openrouter.model_adi(bilesen.env_vars, bilesen.model)
    if or_model and anahtarlar.get(openrouter.ANAHTAR) and not _kendi_anahtari_var(bilesen, anahtarlar):
        return or_model, anahtarlar[openrouter.ANAHTAR], openrouter.URL
    return bilesen.model, _anahtar(bilesen, anahtarlar), None


def _kendi_anahtari_var(bilesen: DenemeBileseni, anahtarlar: dict[str, str]) -> bool:
    return not openrouter.yalniz_openrouter(bilesen.env_vars) and bool(_anahtar(bilesen, anahtarlar))


def _sahte_kontrol(anahtar: str) -> None:
    if anahtar.startswith(SAHTE_GECERSIZ_ONEKI):
        raise YetkisizAnahtar()


class SahteEmbedding(Embeddings):
    """Kelime özetlerinden türetilen, normalize edilmiş sabit vektör. Aynı kelimeler yakın vektör verir."""

    def __init__(self, anahtar: str) -> None:
        self._anahtar = anahtar

    def _vektor(self, metin: str) -> list[float]:
        _sahte_kontrol(self._anahtar)
        vektor = [0.0] * SAHTE_BOYUT
        for kelime in re.findall(r"\w+", metin.lower()):
            vektor[int(hashlib.sha256(kelime.encode()).hexdigest(), 16) % SAHTE_BOYUT] += 1.0
        uzunluk = math.sqrt(sum(x * x for x in vektor)) or 1.0
        return [x / uzunluk for x in vektor] if any(vektor) else [1.0] + [0.0] * (SAHTE_BOYUT - 1)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vektor(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vektor(text)


def embedding_kur(bilesen: DenemeBileseni, anahtarlar: dict[str, str]) -> Embeddings:
    model, anahtar, adres = _baglanti(bilesen, anahtarlar)
    if sahte_mi():
        return SahteEmbedding(anahtar)
    if adres or bilesen.sinif == "langchain_openai.OpenAIEmbeddings":
        from langchain_openai import OpenAIEmbeddings

        # OpenAI dışı modeller tiktoken jetonlarını değil düz metni bekler.
        return OpenAIEmbeddings(model=model, api_key=anahtar, base_url=adres, check_embedding_ctx_length=adres is None)
    from langchain_cohere import CohereEmbeddings

    return CohereEmbeddings(model=bilesen.model, cohere_api_key=anahtar)


# Cevabın son satırında kullanılan bağlam bölümlerinin numaraları istenir (FR-28: "kullanılan parçalar").
# Model işareti soru diline çevirebileceği için birkaç dildeki karşılığı da kabul edilir.
KAYNAK_ISARETI = "KAYNAKLAR"
_KAYNAK_SATIRI = re.compile(r"^[\W_]*(?:kaynaklar|kaynak|sources?|quellen|fuentes)[\W_]*[:：]\s*(.*)$", re.IGNORECASE)
_SATIR_ICI_ATIF = re.compile(r"\s*\[(?:\d+\s*,\s*)*\d+\]")
_KELIME = re.compile(r"\w{3,}")

SISTEM_ISTEMI = f"""Sen kullanıcının yüklediği dokümanlara dayanarak soru cevaplayan bir asistansın.
Kurallar:
1. Yalnızca kullanıcının mesajında numaralı olarak verilen doküman bölümlerindeki bilgileri kullan. Genel bilgini \
ekleme, tahmin yürütme.
2. Bölümlerde sorunun cevabı yoksa bunu tek ve doğal bir cümleyle söyle, örneğin yüklenen dokümanlarda bu konuda \
bilgi bulunmadığını belirt. Başka bir şey ekleme.
3. Her zaman kullanıcının sorusunu yazdığı dilde cevap ver.
4. Cevapta "parça", "bölüm", "bağlam", "metin" veya bölüm numarası gibi teknik ifadeler kullanma. Doğrudan ve \
doğal bir dille cevap ver.
5. Cevabın en sonuna ayrı bir satır ekle ve bu satırı çevirmeden aynen şu biçimde yaz: {KAYNAK_ISARETI}: 1, 3
Bu satırda cevabında yararlandığın bütün bölümlerin numaraları olsun: soru birden çok konuyu soruyorsa her \
konunun bilgisini aldığın bölümü ayrı ayrı ekle, hiçbirini atlama. Yararlanmadığın bölümü yazma. Hiçbirinden \
yararlanmadıysan {KAYNAK_ISARETI}: yok yaz."""
_SAYI = re.compile(r"\d+(?:[.,]\d+)*")


def kaynaklari_tamamla(soru: str, cevap: str, metinler: Sequence[str], indeksler: list[int]) -> list[int]:
    """Model bazen birden çok bölümden yararlanıp yalnızca birini bildirir. Cevapta geçen, soruda geçmeyen ve
    getirilen parçalardan yalnızca birinde bulunan en az üç karakterlik sayılar (ör. 88.5, 523) o parçanın
    kullanıldığını gösterir; böyle en az iki sayı taşıyan parça kaynaklara eklenir. 100 veya 3.000 gibi birden
    çok parçada geçen sayılar kanıt sayılmaz.

    Model hiçbir bölüm bildirmediyse (liste boş) cevap dokümana dayanmıyordur, ekleme yapılmaz.
    Sonuç getirilme sırasıyla döner.
    """
    if not indeksler:
        return indeksler
    sayilar = {s for s in _SAYI.findall(cevap) if len(s) >= 3} - set(_SAYI.findall(soru))
    parca_sayilari = [set(_SAYI.findall(metin)) & sayilar for metin in metinler]
    ek = set()
    for i, kendi in enumerate(parca_sayilari):
        diger = set().union(*(x for j, x in enumerate(parca_sayilari) if j != i))
        if len(kendi - diger) >= 2:
            ek.add(i)
    return sorted(set(indeksler) | ek)


def kaynaklari_ayir(metin: str, parca_sayisi: int) -> tuple[str, list[int] | None]:
    """Model cevabından son KAYNAKLAR satırını ayırır. (temiz cevap, kullanılan 0 tabanlı indeksler) döndürür.

    Satır bulunamazsa indeksler None olur; çağıran bütün parçaları gösterir. Satır var ama numara yoksa
    ("yok") liste boştur: cevap dokümanlara dayanmıyordur ve kaynak gösterilmez.
    """
    satirlar = metin.rstrip().splitlines()
    for i in range(len(satirlar) - 1, -1, -1):
        eslesme = _KAYNAK_SATIRI.match(satirlar[i].strip())
        if eslesme:
            indeksler: list[int] = []
            for sayi in re.findall(r"\d+", eslesme.group(1)):
                n = int(sayi) - 1
                if 0 <= n < parca_sayisi and n not in indeksler:
                    indeksler.append(n)
            cevap = "\n".join(satirlar[:i] + satirlar[i + 1:])
            return _SATIR_ICI_ATIF.sub("", cevap).strip(), indeksler
        if satirlar[i].strip():
            break
    return metin.strip(), None


def sahte_cevap(soru: str, parcalar: Sequence[Document]) -> str:
    """Gerçek modelin çıktı biçimini taklit eder: soruyla ortak kelimesi olan parçalar kullanılmış sayılır."""
    kelimeler = set(_KELIME.findall(soru.lower()))
    kullanilan = [i + 1 for i, p in enumerate(parcalar) if kelimeler & set(_KELIME.findall(p.page_content.lower()))]
    if not kullanilan:
        return f"Sahte cevap: '{soru}' sorusuyla ilgili bilgi dokümanlarda yok.\n{KAYNAK_ISARETI}: yok"
    ilk = parcalar[kullanilan[0] - 1].page_content[:200]
    return (f"Sahte cevap: '{soru}' sorusu için {len(kullanilan)} parça kullanıldı. İlk parça: {ilk}\n"
            f"{KAYNAK_ISARETI}: {', '.join(map(str, kullanilan))}")


def cevap_uret(bilesen: DenemeBileseni, anahtarlar: dict[str, str], soru: str,
               parcalar: Sequence[Document]) -> tuple[str, list[int] | None]:
    """N7 ile cevap üretir; (cevap, cevapta kullanılan parçaların indeksleri) döndürür.

    Sağlayıcı hatası YetkisizAnahtar veya SaglayiciHatasi olarak yükselir.
    """
    model, anahtar, adres = _baglanti(bilesen, anahtarlar)
    if sahte_mi():
        _sahte_kontrol(anahtar)
        return kaynaklari_ayir(sahte_cevap(soru, parcalar), len(parcalar))
    baglam = "\n\n".join(f"[{i}] (dosya: {p.metadata.get('source', '')})\n{p.page_content}"
                         for i, p in enumerate(parcalar, start=1))
    mesajlar = [("system", SISTEM_ISTEMI), ("human", f"Doküman bölümleri:\n{baglam}\n\nSoru: {soru}")]
    if adres or bilesen.sinif == "langchain_openai.ChatOpenAI":
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(model=model, api_key=anahtar, base_url=adres, temperature=0)
    else:
        from langchain_anthropic import ChatAnthropic

        llm = ChatAnthropic(model=bilesen.model, api_key=anahtar, temperature=0)
    return kaynaklari_ayir(str(cagir(lambda: llm.invoke(mesajlar)).content), len(parcalar))


def yeniden_sirala(bilesen: DenemeBileseni, anahtarlar: dict[str, str], soru: str,
                   parcalar: list[Document], top_k: int) -> list[Document]:
    """N6 seçiliyse parçaları yeniden sıralar."""
    model, anahtar, adres = _baglanti(bilesen, anahtarlar)
    if sahte_mi():
        _sahte_kontrol(anahtar)
        return parcalar[:top_k]
    if adres:
        metinler = [p.page_content for p in parcalar]
        sira = cagir(lambda: openrouter.yeniden_sirala(anahtar, model, soru, metinler, top_k))
        return [parcalar[i] for i in sira]
    from langchain_cohere import CohereRerank

    sirala = CohereRerank(model=bilesen.model, cohere_api_key=anahtar, top_n=top_k)
    return list(cagir(lambda: sirala.compress_documents(parcalar, soru)))


def cagir(islem):
    """Sağlayıcı çağrısı: 401 ve 403 YetkisizAnahtar, diğer hatalar metinsiz SaglayiciHatasi olur."""
    try:
        return islem()
    except (YetkisizAnahtar, SaglayiciHatasi):
        raise
    except Exception as hata:  # noqa: BLE001 - sağlayıcı kütüphanelerinin hata türleri çok çeşitli
        if yetkisiz_mi(hata):
            raise YetkisizAnahtar() from None
        raise SaglayiciHatasi(type(hata).__name__) from None

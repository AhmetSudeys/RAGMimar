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


def sahte_cevap(soru: str, parcalar: Sequence[Document]) -> str:
    if not parcalar:
        return f"Sahte cevap: '{soru}' sorusu için ilgili parça bulunamadı."
    return (f"Sahte cevap: '{soru}' sorusu için {len(parcalar)} parça kullanıldı. "
            f"İlk parça: {parcalar[0].page_content[:200]}")


def cevap_uret(bilesen: DenemeBileseni, anahtarlar: dict[str, str], soru: str, parcalar: Sequence[Document]) -> str:
    """N7 ile cevap üretir. Sağlayıcı hatası YetkisizAnahtar veya SaglayiciHatasi olarak yükselir."""
    model, anahtar, adres = _baglanti(bilesen, anahtarlar)
    if sahte_mi():
        _sahte_kontrol(anahtar)
        return sahte_cevap(soru, parcalar)
    baglam = "\n\n".join(f"[{p.metadata.get('source', '')}]\n{p.page_content}" for p in parcalar)
    istem = ("Yalnızca aşağıdaki doküman parçalarına dayanarak soruyu cevapla. Cevap parçalarda yoksa bunu söyle.\n\n"
             f"Parçalar:\n{baglam}\n\nSoru: {soru}")
    if adres or bilesen.sinif == "langchain_openai.ChatOpenAI":
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(model=model, api_key=anahtar, base_url=adres)
    else:
        from langchain_anthropic import ChatAnthropic

        llm = ChatAnthropic(model=bilesen.model, api_key=anahtar)
    return str(cagir(lambda: llm.invoke(istem)).content)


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

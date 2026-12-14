"""Deneme RAG hattı (FR-25, FR-27, FR-28, Y-01, Y-05).

Dosyalar diske yazılmaz, bellekten okunur. Parçalama şemadaki parçalayıcı türü, chunk_size ve chunk_overlap ile
tiktoken cl100k_base üzerinden yapılır. Vektörler bellek içi FAISS'e yazılır (yerel N4 yerine, BR-14).
Retriever şemadaki türe göre kurulur: benzerlik, MMR, BM25 veya hybrid (0,5 ve 0,5, Y-01); top_k hepsine uygulanır.
"""
import io
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from langchain_core.documents import Document

from app.services.deneme import saglayicilar
from app.services.deneme.saglayicilar import DenemeBileseni

EN_FAZLA_DOSYA = 5
EN_FAZLA_BAYT = 10_485_760  # FR-25: toplam 10 MiB
ALINTI_UZUNLUGU = 300
SORU_MIN, SORU_MAX = 1, 1000
UZANTILAR = {".pdf": "pdf", ".txt": "txt", ".md": "md", ".html": "html", ".docx": "docx"}
ADIM_OKUMA = "dosyalar okunuyor"
ADIM_PARCALAMA = "parçalanıyor"
ADIM_VEKTOR = "vektöre çevriliyor"
ADIM_HAZIR = "hazır"


@dataclass(frozen=True)
class YuklenenDosya:
    ad: str
    icerik: bytes

    @property
    def bicim(self) -> str | None:
        nokta = self.ad.rfind(".")
        return UZANTILAR.get(self.ad[nokta:].lower()) if nokta >= 0 else None


def _hata(mesaj: str, izin: str | None = None) -> dict[str, Any]:
    hata = {"field": "dosyalar", "rule": "FR-25", "message": mesaj}
    if izin:
        hata["allowed"] = izin
    return hata


def dosya_hatalari(dosyalar: Sequence[YuklenenDosya], toplam_bayt: int,
                   yukleyici_bicimleri: Sequence[str]) -> list[dict[str, Any]]:
    """FR-25: en fazla 5 dosya, toplam en fazla 10.485.760 bayt, yükleyicinin desteklediği biçim."""
    hatalar = []
    if not dosyalar:
        hatalar.append(_hata("En az bir doküman yüklenmelidir.", f"1-{EN_FAZLA_DOSYA} dosya"))
    if len(dosyalar) > EN_FAZLA_DOSYA:
        hatalar.append(_hata(f"En fazla {EN_FAZLA_DOSYA} dosya yüklenebilir; {len(dosyalar)} dosya gönderildi.",
                             f"1-{EN_FAZLA_DOSYA} dosya"))
    if toplam_bayt > EN_FAZLA_BAYT:
        hatalar.append(_hata("Dosyaların toplam boyutu en fazla 10.485.760 bayt (10 MB) olabilir.",
                             "10.485.760 bayt"))
    izinli = ", ".join(yukleyici_bicimleri)
    for dosya in dosyalar:
        if dosya.bicim not in yukleyici_bicimleri:
            hatalar.append(_hata(f"'{dosya.ad}' seçili yükleyicinin desteklediği bir biçimde değil.", izinli))
    return hatalar


def metin_oku(dosya: YuklenenDosya) -> str:
    """Dosyayı biçimine göre bellekten okur."""
    if dosya.bicim == "pdf":
        from pypdf import PdfReader

        return "\n".join(sayfa.extract_text() or "" for sayfa in PdfReader(io.BytesIO(dosya.icerik)).pages)
    if dosya.bicim == "docx":
        import docx2txt

        return docx2txt.process(io.BytesIO(dosya.icerik))
    metin = dosya.icerik.decode("utf-8", errors="replace")
    if dosya.bicim == "html":
        from bs4 import BeautifulSoup

        return BeautifulSoup(metin, "html.parser").get_text(" ")
    return metin


def parcalayici(splitter_kind: str, chunk_size: int, chunk_overlap: int):
    """Y-05: chunk_size token cinsindendir, tiktoken cl100k_base ile sayılır."""
    from langchain_text_splitters import RecursiveCharacterTextSplitter, TokenTextSplitter

    if splitter_kind == "token":
        return TokenTextSplitter(encoding_name="cl100k_base", chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        encoding_name="cl100k_base", chunk_size=chunk_size, chunk_overlap=chunk_overlap)


def arama_turu(n5: DenemeBileseni) -> str:
    """dense: similarity ya da mmr; sparse: bm25; hybrid: hybrid."""
    tur = n5.attributes.get("retriever_type")
    if tur == "dense":
        return "mmr" if "MMR" in n5.ad else "similarity"
    return "bm25" if tur == "sparse" else "hybrid"


@dataclass
class Kaynak:
    dosya: str
    alinti: str


class DenemeHatti:
    """Bir oturumun RAG hattı. kur() dosyaları indeksler, sor() cevap ve kaynak döndürür."""

    def __init__(self, bilesenler: Mapping[str, DenemeBileseni | None], params: Mapping[str, int],
                 anahtarlar: dict[str, str], adim_bildir: Callable[[str], None] = lambda _a: None) -> None:
        self._b = bilesenler
        self._params = params
        self._anahtarlar = anahtarlar
        self._adim = adim_bildir
        self._retriever: Any = None

    def kur(self, dosyalar: Sequence[YuklenenDosya]) -> int:
        """Dosyaları okur, parçalar, vektöre çevirir ve retriever'ı kurar. Parça sayısını döndürür."""
        from langchain_community.vectorstores import FAISS

        self._adim(ADIM_OKUMA)
        belgeler = [Document(page_content=metin_oku(d), metadata={"source": d.ad}) for d in dosyalar]
        self._adim(ADIM_PARCALAMA)
        n2 = self._b["N2"]
        bolucu = parcalayici(n2.attributes.get("splitter_kind", "") if n2 else "",
                             self._params["chunk_size"], self._params["chunk_overlap"])
        parcalar = [p for p in bolucu.split_documents(belgeler) if p.page_content.strip()]
        if not parcalar:
            raise saglayicilar.SaglayiciHatasi("Dokümanlardan metin okunamadı.")
        self._adim(ADIM_VEKTOR)
        embedding = saglayicilar.embedding_kur(self._b["N3"], self._anahtarlar)
        depo = saglayicilar.cagir(lambda: FAISS.from_documents(parcalar, embedding))
        self._retriever = self._retriever_kur(depo, parcalar)
        self._adim(ADIM_HAZIR)
        return len(parcalar)

    def _retriever_kur(self, depo, parcalar: list[Document]):
        k = self._params["top_k"]
        tur = arama_turu(self._b["N5"])
        if tur in ("similarity", "mmr"):
            return depo.as_retriever(search_type=tur, search_kwargs={"k": k})
        from langchain_community.retrievers import BM25Retriever

        bm25 = BM25Retriever.from_documents(parcalar, k=k)
        if tur == "bm25":
            return bm25
        from langchain_classic.retrievers import EnsembleRetriever

        yogun = depo.as_retriever(search_type="similarity", search_kwargs={"k": k})
        return EnsembleRetriever(retrievers=[bm25, yogun], weights=[0.5, 0.5])

    def sor(self, soru: str) -> tuple[str, list[Kaynak]]:
        """FR-28: top_k parça getirir, N6 varsa yeniden sıralar, N7 ile cevap üretir, kullanılan parçaları döndürür."""
        k = self._params["top_k"]
        parcalar = list(saglayicilar.cagir(lambda: self._retriever.invoke(soru)))[:k]
        if self._b.get("N6") is not None:
            parcalar = saglayicilar.yeniden_sirala(self._b["N6"], self._anahtarlar, soru, parcalar, k)
        cevap, kullanilan = saglayicilar.cevap_uret(self._b["N7"], self._anahtarlar, soru, parcalar)
        # Yalnızca cevapta kullanılan parçalar gösterilir; cevap dokümanlara dayanmıyorsa liste boştur.
        # Model kullandıklarını bildirmezse getirilen bütün parçalar gösterilir.
        if kullanilan is not None:
            kullanilan = saglayicilar.kaynaklari_tamamla(soru, cevap, [p.page_content for p in parcalar], kullanilan)
            parcalar = [parcalar[i] for i in kullanilan]
        kaynaklar = [Kaynak(p.metadata.get("source", ""), p.page_content[:ALINTI_UZUNLUGU]) for p in parcalar]
        return cevap, kaynaklar

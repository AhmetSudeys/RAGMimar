"""Seçili bileşenleri config.yaml'a göre kuran fabrika fonksiyonları. Anahtarlar yalnızca ortam değişkenlerinden okunur."""
import json
import os
from pathlib import Path

import yaml
from dotenv import load_dotenv
from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_classic.retrievers.document_compressors import CrossEncoderReranker
from langchain_classic.retrievers import EnsembleRetriever
from langchain_chroma import Chroma
from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document
from langchain_community.cross_encoders import HuggingFaceCrossEncoder
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_ollama import ChatOllama
from langchain_community.document_loaders import BSHTMLLoader
from langchain_community.document_loaders import Docx2txtLoader
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

CONFIG_YOLU = Path(__file__).resolve().parent.parent / "config.yaml"
CHROMA_KLASORU = "data/chroma"
PARCA_DOSYASI = Path("data/chunks.jsonl")
# Uzantı -> (yükleyici sınıfı, yapıcı argümanları)
YUKLEYICILER = {
    ".html": (BSHTMLLoader, {"open_encoding": "utf-8"}),
    ".docx": (Docx2txtLoader, {}),
    ".pdf": (PyPDFLoader, {}),
    ".md": (TextLoader, {"encoding": "utf-8"}),
    ".txt": (TextLoader, {"encoding": "utf-8"}),
}


def config_oku():
    """config.yaml dosyasını okur."""
    return yaml.safe_load(CONFIG_YOLU.read_text(encoding="utf-8"))


def yukleyici(klasor):
    """Klasördeki desteklenen dosyaları uzantılarına göre yükler (sabit sırayla)."""
    belgeler = []
    for yol in sorted(Path(klasor).rglob("*")):
        secim = YUKLEYICILER.get(yol.suffix.lower())
        if yol.is_file() and secim:
            belgeler.extend(secim[0](str(yol), **secim[1]).load())
    return belgeler


def splitter(cfg):
    """Token tabanlı (tiktoken cl100k_base) parçalayıcı."""
    return RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        encoding_name="cl100k_base", chunk_size=cfg["chunk_size"], chunk_overlap=cfg["chunk_overlap"])


def embedding(cfg):
    """Embedding modelini kurar."""
    model = cfg["nodes"]["N3"]["model"]
    return HuggingFaceEmbeddings(model_name=model)


def vektor_deposu(cfg, emb, parcalar=None):
    """Parçalar verilirse depoyu oluşturup kaydeder, verilmezse mevcut depoyu açar."""
    if parcalar is None:
        return Chroma(persist_directory=CHROMA_KLASORU, embedding_function=emb)
    return Chroma.from_documents(parcalar, emb, persist_directory=CHROMA_KLASORU)


def parcalari_yaz(parcalar):
    """Parçaları BM25 için data/chunks.jsonl dosyasına sabit sırayla yazar."""
    PARCA_DOSYASI.parent.mkdir(parents=True, exist_ok=True)
    with PARCA_DOSYASI.open("w", encoding="utf-8") as dosya:
        for parca in parcalar:
            satir = {"page_content": parca.page_content, "metadata": parca.metadata}
            dosya.write(json.dumps(satir, ensure_ascii=False, sort_keys=True, default=str) + "\n")


def _bm25(cfg):
    with PARCA_DOSYASI.open(encoding="utf-8") as dosya:
        belgeler = [Document(**json.loads(satir)) for satir in dosya if satir.strip()]
    return BM25Retriever.from_documents(belgeler, k=cfg["top_k"])


def retriever(cfg, depo):
    """Seçili arama yöntemine göre retriever kurar; top_k hepsine uygulanır."""
    yogun = depo.as_retriever(search_type="similarity", search_kwargs={"k": cfg["top_k"]})
    return EnsembleRetriever(retrievers=[_bm25(cfg), yogun], weights=[0.5, 0.5])


def reranker(cfg, getirici):
    """Seçili yeniden sıralayıcıyla getiriciyi sarar."""
    model = HuggingFaceCrossEncoder(model_name=cfg["nodes"]["N6"]["model"])
    sirala = CrossEncoderReranker(model=model, top_n=cfg["top_k"])
    return ContextualCompressionRetriever(base_compressor=sirala, base_retriever=getirici)


def llm(cfg):
    """Yanıt üreten dil modelini kurar."""
    model = cfg["nodes"]["N7"]["model"]
    return ChatOllama(model=model, base_url=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434"),
                      num_ctx=32768)

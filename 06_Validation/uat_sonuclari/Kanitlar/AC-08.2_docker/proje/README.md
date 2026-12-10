# Mevzuat Asistanı

RAGMimar ile üretilen RAG projesi. Şema sürümü: 5

## Mimari

```mermaid
flowchart LR
    N1["N1: Karma Yükleyici"]
    N2["N2: Recursive Splitter, token tabanlı"]
    N3["N3: multilingual-e5-large (HuggingFace)"]
    N4["N4: Chroma"]
    N5["N5: Hibrit, BM25 ve benzerlik"]
    N6["N6: BGE Reranker v2 M3"]
    N7["N7: Qwen2.5 7B Instruct (Ollama)"]
    Soru["Soru"]
    N1 --> N2 --> N3 --> N4
    Soru --> N3 --> N4 --> N5 --> N6 --> N7
```

## Bileşenler

| Düğüm | Bileşen | Sınıf | Dağıtım |
|---|---|---|---|
| N1 | Karma Yükleyici | uzantıya göre: BSHTMLLoader, Docx2txtLoader, PyPDFLoader, TextLoader | yerel |
| N2 | Recursive Splitter, token tabanlı | langchain_text_splitters.RecursiveCharacterTextSplitter | yerel |
| N3 | multilingual-e5-large (HuggingFace) | langchain_community.embeddings.HuggingFaceEmbeddings | yerel |
| N4 | Chroma | langchain_chroma.Chroma | yerel |
| N5 | Hibrit, BM25 ve benzerlik | langchain_classic.retrievers.EnsembleRetriever | yerel |
| N6 | BGE Reranker v2 M3 | langchain_community.cross_encoders.HuggingFaceCrossEncoder | yerel |
| N7 | Qwen2.5 7B Instruct (Ollama) | langchain_ollama.ChatOllama | yerel |

Parametreler: chunk_size 512 token, chunk_overlap 50 token, top_k 5.

## Kurulum ve çalıştırma

En kolay yol Docker'dır: bilgisayarınızda Python kurmanız gerekmez, yalnızca Docker Desktop yeter. Adımları sırayla yapın.

**1. Docker Desktop'ı kurun ve açın.** İndirme adresi: https://www.docker.com/products/docker-desktop

**2. ZIP'i bir klasöre açın** ve o klasörde bir terminal açın. Windows'ta klasörde boş bir yere sağ tıklayıp "Terminalde aç" seçeneğini kullanabilirsiniz.

**3. Ayar dosyasını hazırlayın.** `.env.example` dosyasının bir kopyasını oluşturup adını `.env` yapın.
Sonra `.env` dosyasını bir metin düzenleyiciyle açıp şu değerleri doldurun:

- `OLLAMA_BASE_URL`

Üretici model Ollama ile çalıştığı için önce aşağıdaki "Yerel modeller" bölümündeki adımları yapın ve `.env` dosyasında `OLLAMA_BASE_URL=http://host.docker.internal:11434` yazın.

**4. Dokümanlarınızı koyun.** Klasörün içinde `belgeler` adında bir klasör oluşturup dokümanlarınızı içine kopyalayın.

**5. Sistemi hazırlayın.** Yalnızca ilk sefer yapılır, birkaç dakika sürebilir:

```bash
docker build -t rag-projesi .
```

**6. Dokümanları indeksleyin.** İlk sefer ve `belgeler` klasörüne yeni doküman eklediğinizde yapılır.

Windows (PowerShell):

```powershell
docker run --rm --env-file .env -v "${PWD}/data:/app/data" -v "${PWD}/belgeler:/app/belgeler" rag-projesi python -m rag.ingest belgeler
```

macOS ve Linux:

```bash
docker run --rm --env-file .env -v "$(pwd)/data:/app/data" -v "$(pwd)/belgeler:/app/belgeler" rag-projesi python -m rag.ingest belgeler
```

**7. Soru sorun.** Her soru için bu komutu çalıştırın; tırnak içine kendi sorunuzu yazın.

Windows (PowerShell):

```powershell
docker run --rm --env-file .env -v "${PWD}/data:/app/data" rag-projesi python -m rag.query "Sorunuz burada"
```

macOS ve Linux:

```bash
docker run --rm --env-file .env -v "$(pwd)/data:/app/data" rag-projesi python -m rag.query "Sorunuz burada"
```

İndeks `data` klasöründe saklanır. Bilgisayarı kapatıp açtıktan sonra yalnızca 7. adımı çalıştırmanız yeterlidir.

### Docker olmadan (Python 3.11 ile)

```bash
python -m venv .venv
source .venv/bin/activate
pip install --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt
cp .env.example .env
python -m rag.ingest ./belgeler
python -m rag.query "Sorunuz burada"
```

Windows'ta etkinleştirme komutu `.venv\Scripts\activate`, kopyalama komutu `copy .env.example .env` olur.

## Yerel modeller

Üretici model Ollama ile bilgisayarınızda çalışır. Ollama'yı kurun (https://ollama.com) ve modeli indirin:

```bash
ollama pull qwen2.5:7b-instruct
```

`.env` dosyasındaki `OLLAMA_BASE_URL` Ollama'nın adresidir, varsayılanı `http://localhost:11434`. Docker ile çalıştırırken kapsayıcının içinden bilgisayarınızdaki Ollama'ya `http://host.docker.internal:11434` adresiyle ulaşılır; Linux'ta `docker run` komutlarına `--add-host=host.docker.internal:host-gateway` ekleyin.

Şu modeller ilk çalıştırmada HuggingFace'ten indirilip önbelleğe alınır; bu adım için internet bağlantısı gerekir:

- N3: `intfloat/multilingual-e5-large`
- N6: `BAAI/bge-reranker-v2-m3`

## Ortam değişkenleri

- `OLLAMA_BASE_URL`

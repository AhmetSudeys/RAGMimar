# RAGMimar Geliştirme Kılavuzu

Bu dosya ekibin ortak çalışma kılavuzudur. Mimari kararlar, SRS'in açık bıraktığı yerlerde verdiğimiz yorum kararları, klasör düzeni, Git akışı ve belge yazım kuralları burada durur. Kod veya belge yazan herkes önce bu dosyayı okur.

## 1. Bu repoda ne var

Bu repo Yazılım Doğrulama ve Geçerleme dersi final projesinin teslim reposudur. Ekibimiz derste iki rol üstlendi:

| Rol | Proje | Bu repodaki yeri |
|---|---|---|
| Geliştirici ve QA ekibi | **RAGMimar**: görsel RAG mimari tasarım ve kod üretim sistemi | Repodaki bütün kod, testler ve 02-08 klasörlerindeki bütün belgeler |
| İşveren | **EmlakAsistan**: diğer gruba verdiğimiz proje | Sadece `01_Requirements/EmlakAsistan_Isveren_Belgelerimiz/` |

**Geliştirdiğimiz uygulama RAGMimar'dır.** EmlakAsistan ile ilgili hiçbir kod yazılmaz, EmlakAsistan belgeleri değiştirilmez. Bir gereksinim, kural veya kabul kriteri aranırken her zaman `01_Requirements/RAGMimar_Gelistirdigimiz_Uygulama/` altındaki belgelere bakılır.

## 2. Ekip

| Kişi | GitHub | Ana sorumluluk |
|---|---|---|
| Ahmet Sudeys Soylu | AhmetSudeys | Backend: erişim, proje yönetimi, kural motoru, şema ve sürümler, yönetici ve katalog API'si, entegrasyon testleri, performans ve güvenlik testleri, sunucu |
| Hakan İslam Özdoğan | HakaniOzdogan | Frontend, katalog ve şablon verisi, kod üretici, sistem testleri, test yürütme kayıtları, hata yönetimi, UAT |

Belgeler birlikte yazılır. Her öğrenci diğerinin Pull Request'lerini inceler.

## 3. Kaynak belgeler ve öncelik sırası

RAGMimar gereksinimleri `01_Requirements/RAGMimar_Gelistirdigimiz_Uygulama/` altındadır:

- `SRS.pdf`: FR, NFR, iş kuralları, durum modeli, veri, API ve üretilen kod paketi. **Asıl kaynak budur.**
- `User_Stories.pdf`: 13 hikaye ve Given-When-Then kabul kriterleri. UAT bunlarla yapılır.
- `Use_Case_Specs.pdf`: 6 kullanım senaryosu.
- `Project_Vision.pdf`: amaç, kapsam ve başarı ölçütleri.

Belgeler çelişirse sıra şöyledir: SRS, sonra User Stories, sonra Use Case, sonra Vision. SRS'in sustuğu yerde bu dosyadaki yorum kararları geçerlidir (bölüm 9). Yeni bir belirsizlik çıkarsa koda gömmeyin, bölüm 9'a yeni bir Y maddesi olarak ekleyin.

Ders yönergesinin istedikleri bölüm 12'de özetlenmiştir.

## 4. Klasör düzeni

Kök klasör yapısı ders yönergesinin istediği gibidir.

```
01_Requirements/
  EmlakAsistan_Isveren_Belgelerimiz/      İşveren olarak yazdığımız belgeler, dokunulmaz
  RAGMimar_Gelistirdigimiz_Uygulama/      Geliştirdiğimiz uygulamanın gereksinimleri
02_Test_Planning/
  Software_Test_Plan.pdf, Risk_Analysis.xlsx, Test_Cases.xlsx, Traceability_Matrix.xlsx
  Test_Design.pdf                         EP, BVA, karar tablosu ve durum geçişi tasarımları
  kaynak/                                 xlsx ve pdf'lerin üretildiği md, yaml ve csv dosyaları
  Test_Data/                              Test verisi tanımları ve örnek dosyalar
03_Application/
  docker-compose.yml, .env.example
  src/backend/                            FastAPI uygulaması
  src/frontend/                           React uygulaması
  tests/unit/  tests/integration/  tests/system/  tests/performance/  tests/security/
04_Static_Verification/                   Code_Review_Report.pdf, Static_Analysis_Report.pdf, ham araç çıktıları
05_Dynamic_Testing/                       Unit, Integration, System test raporları, Coverage_Report/
06_Validation/                            UAT_Report.pdf ve kanıtlar
07_Defect_Management/                     Bug_Report.xlsx, Change_Request.pdf, Regression_Test_Report.pdf
08_Final_Assessment/                      Quality_Metrics_Report.pdf, VV_Summary_Report.pdf, Individual_Contributions_*.pdf, AI_Usage_Declaration.pdf
.github/workflows/                        CI yapılandırması
tools/belge/                              Markdown'dan PDF üreten araç
tools/xlsx/                               Excel dosyalarını kaynak dosyalardan üreten betikler
```

Backend içi:

```
03_Application/src/backend/
  pyproject.toml, alembic.ini, Dockerfile
  alembic/versions/
  app/
    main.py            FastAPI uygulaması, hata yakalayıcılar, zamanlayıcı
    config.py          Ortam değişkenleri
    db.py              SQLAlchemy oturumu
    models.py          Tablolar (SRS 3.5)
    errors.py          Standart hata yanıtı ve hata kodları (NFR-08)
    cli.py             create-admin, seed, cleanup komutları
    routers/           health, admin, projects, schema, catalog, presets, codegen
      deps.py          Proje belirteci bağımlılığı (FR-04, NFR-12)
      yanitlar.py      Proje, şema, bulgu ve katalog yanıtlarının JSON biçimi
      deneme.py        CR-01 Deneme Alanı uç noktaları (v1.1)
    services/
      tokens.py        Proje belirteci (NFR-12)
      kunye.py         Künye doğrulaması (FR-05)
      retention.py     Saklama süresi ve temizlik (BR-10, FR-23)
      rules.py         Uyumluluk kuralları (BR-01-BR-08, BR-12), durum hesabı
      estimate.py      V ve S hesabı (BR-02, BR-12)
      alternatives.py  Uyumlu alternatifler (FR-12)
      versions.py      Şema sürümleme ve geri yükleme (FR-13)
      json_io.py       JSON dışa ve içe aktarma (FR-21, FR-22, BR-13)
      auth.py          JWT, bcrypt, kilitleme, parola kuralı (FR-01-FR-04, BR-09, BR-11)
      slug.py          Dosya adı slug'ı (FR-16)
      deneme/          CR-01 Deneme Alanı (v1.1): oturumlar, uygunluk, saglayicilar, hat
    codegen/
      generator.py     Şemadan 8 dosyalık paket üretimi (FR-14)
      templates/       Jinja2 şablonları
      core_packages.txt Üretilen requirements.txt'e her zaman giren LangChain çekirdek paketleri
    seed/
      catalog.json     Başlangıç kataloğu
      presets.json     3 hazır şablon
```

Testler `03_Application/tests/` altındadır ve backend paketini import ederek çalışır.

## 5. Teknoloji ve sürümler

SRS C-02 ile sabit olanlar: Python 3.11, FastAPI, React ve TypeScript, React Flow, PostgreSQL 16, Jinja2.

Bizim seçtiklerimiz:

| Alan | Seçim |
|---|---|
| Backend | FastAPI, Uvicorn, SQLAlchemy 2, Alembic, Pydantic 2, psycopg 3, PyJWT, bcrypt, APScheduler, Jinja2, PyYAML |
| Frontend | Vite, React 18 ve TypeScript, @xyflow/react (React Flow), react-router, mermaid, prism-react-renderer |
| Test | pytest, pytest-cov ile coverage.py, httpx, Locust, Playwright (sistem testlerinde arayüz akışları için) |
| Statik analiz | Ruff (güvenlik için Bandit kuralları dahil), Radon, ESLint, jscpd (kod tekrarı), gitleaks, pip-audit, npm audit |
| Çalıştırma | Docker Compose: `db` (postgres:16), `api` (python:3.11-slim), `web` (nginx, derlenmiş frontend ve /api yönlendirmesi) |
| CI | GitHub Actions |

Bütün imajların ARM64 sürümü vardır, uygulama ARM sunucuda da çalışır.

Ortam değişkenleri `03_Application/.env.example` içinde listelenir: `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `DATABASE_URL`, `JWT_SECRET`, `WEB_PORT`, `CLEANUP_HOUR`, `LOG_LEVEL`. Docker Compose, api servisinin `DATABASE_URL` değerini `POSTGRES_*` değerlerinden kurar; `.env` içindeki `DATABASE_URL` backend Docker dışında çalıştırılırken kullanılır. Gerçek değerler `.env` dosyasındadır ve repoya girmez.

Yerelde uygulama `http://localhost:8080` adresinde açılır. Sunucuda `127.0.0.1:8020` portuna bağlanır ve cloudflared tüneliyle dışarı açılır.

## 6. Backend tasarımı

### 6.1 Modüller

| SRS modülü | Kod |
|---|---|
| M1 Erişim Kontrolü | services/auth.py, services/tokens.py, routers/admin.py, proje belirteci bağımlılığı |
| M2 Proje Yönetimi | routers/projects.py, services/retention.py |
| M3 Mimari Şema Editörü | routers/schema.py, routers/presets.py, services/versions.py, services/json_io.py |
| M4 Uyumluluk Doğrulayıcı | services/rules.py, services/estimate.py, services/alternatives.py |
| M5 Kod Üretici | codegen/, routers/codegen.py |
| M6 Bileşen Kataloğu | routers/catalog.py, seed/catalog.json |

Kural motoru (`rules.py`) saf fonksiyonlardan oluşur: girdi olarak künye, şema ve katalog kayıtlarını alır, bulgu listesi ve durum döndürür. Veritabanına dokunmaz. Böylece birim testleri hızlı ve tek anlamlı olur.

### 6.2 Veri modeli

SRS 3.5'teki tablolar birebir uygulanır: `admins`, `projects`, `schema_versions`, `findings`, `catalog_items`, `presets`, `generated_artifacts`. Notlar:

- `projects.token_hash` belirtecin SHA-256 özetidir, belirtecin kendisi hiçbir yerde saklanmaz.
- `schema_versions.nodes` biçimi: `{"N1": {"component_id": 3}, "N2": {...}, ..., "N6": null}`. Seçilmemiş düğüm `null` olur.
- `schema_versions.params` biçimi: `{"chunk_size": 512, "chunk_overlap": 50, "top_k": 5}`.
- `schema_versions` yalnızca ekleme yapılan bir tablodur, satırlar güncellenmez.
- `catalog_items.attributes` düğüm türüne göre şu alanları taşır:

| Düğüm | attributes alanları |
|---|---|
| N1 | `formats`: pdf, txt, md, html, docx kümesinden liste |
| N2 | `splitter_kind`: kod üretiminde kullanılan bölme yöntemi |
| N3 | `languages`, `dimension`, `max_token`, `model` |
| N4 | `max_vectors`, `max_dimension` |
| N5 | `retriever_type`: dense, sparse veya hybrid |
| N6 | `languages`, `model` |
| N7 | `languages`, `context_window`, `model` |

- Dil kodları `tr`, `en` ve `multi` değerleridir. Çok dilli bir bileşenin listesi `["en", "multi", "tr"]` olur.
- `deployment` değeri `api` veya `yerel` olur. N1, N2 ve N5 bileşenleri her zaman `yerel` kaydedilir.

### 6.3 REST API

SRS 4.2'deki uç noktaların temiz listesi:

| Metot | Yol | Gereksinim |
|---|---|---|
| POST | /api/admin/login | FR-01, FR-02 |
| PUT | /api/admin/password | FR-03 |
| POST | /api/projects | FR-05 |
| POST | /api/projects/import | FR-22 |
| GET, PUT, DELETE | /api/p/{belirteç} | FR-06, FR-23 |
| GET, PUT | /api/p/{belirteç}/schema | FR-08-FR-11, FR-13 |
| GET | /api/p/{belirteç}/findings | FR-11, FR-20 |
| GET | /api/p/{belirteç}/nodes/{node}/alternatives | FR-12 |
| GET | /api/p/{belirteç}/schema/versions | FR-13 |
| POST | /api/p/{belirteç}/schema/versions/{v}/restore | FR-13 |
| GET | /api/presets | FR-19 |
| POST | /api/p/{belirteç}/presets/{id}/apply | FR-19 |
| GET | /api/p/{belirteç}/export | FR-21 |
| POST | /api/p/{belirteç}/generate | FR-14 |
| GET | /api/p/{belirteç}/files ve /api/p/{belirteç}/files/{path} | FR-15 |
| GET | /api/p/{belirteç}/download | FR-16 |
| GET | /api/catalog?node=N3 | FR-09 |
| POST, PUT, DELETE | /api/catalog ve /api/catalog/{id} | FR-17, FR-18 |
| GET | /api/health | NFR-08 |

### 6.4 Hata yanıtı

Bütün 4xx ve 5xx yanıtları şu gövdeyi döndürür: `{"error_code": "...", "message": "...", "details": [...]}`. 5xx yanıtlarında yığın izi ve SQL ifadesi bulunmaz. Kullanılan hata kodları:

| HTTP | error_code | Ne zaman |
|---|---|---|
| 401 | UNAUTHORIZED | Yönetici kimliği yok, hatalı veya süresi dolmuş |
| 404 | NOT_FOUND | Proje yok, belirteç geçersiz, değiştirilmiş veya süresi dolmuş |
| 405 | METHOD_NOT_ALLOWED | Yol var ama istek metodu desteklenmiyor (Y-23) |
| 409 | GENERATION_BLOCKED | Kod üretimi ön koşulu sağlanmadı (BR-07) |
| 413 | FILE_TOO_LARGE | İçe aktarılan dosya 1 MiB'den büyük |
| 422 | VALIDATION_ERROR | Girdi doğrulama veya içe aktarma kuralı ihlali |
| 423 | ACCOUNT_LOCKED | Yönetici hesabı kilitli |
| 500 | INTERNAL_ERROR | Beklenmeyen hata |
| 503 | DB_UNAVAILABLE | Veritabanına erişilemiyor |
| 409 | TRIAL_NOT_ALLOWED | CR-01: Deneme Alanı yalnızca GEÇERLİ veya KOD_ÜRETİLDİ projede açılır |
| 409 | TRIAL_NOT_READY | CR-01: deneme oturumu HAZIR değil veya sağlayıcı anahtarı reddetti |
| 502 | TRIAL_PROVIDER_ERROR | CR-01: sağlayıcıdan cevap alınamadı |
| 503 | TRIAL_FULL | CR-01: aynı anda açık deneme oturumu sınırı (3) doldu |

`details` her hata için `field` veya `node`, `rule` ve gerekiyorsa `allowed` alanlarını taşır.

### 6.5 Uyumluluk kuralları

Kurallar SRS 3.3'teki gibi uygulanır. Hesaplarda ondalık sayı karşılaştırması yapılmaz, tam sayı çarpımı kullanılır:

| Kural | Düğüm | Uygulama |
|---|---|---|
| BR-01 | N3, N6, N7 | Dil `tr` veya `en` ise bileşen dil listesinde o dil olmalı. Dil `multi` ise listede `multi` olmalı. Yoksa o düğüm için Kritik. |
| BR-02 | N4 | `5*V <= 4*max_vectors` ise bulgu yok. `V <= max_vectors` ise Uyarı. `V > max_vectors` ise Kritik. |
| BR-03 | Dağıtımı api olan her düğüm | Gizlilik yüksekse Kritik, ortaysa Uyarı, düşükse bulgu yok. Yerel bileşen hiç bulgu üretmez. |
| BR-04 | N2 | chunk_size 100-2048, chunk_overlap 0 ile chunk_size//2 arası, yoksa 422. chunk_size > N3.max_token ise N2 için Kritik. |
| BR-05 | N4 | N3.dimension > N4.max_dimension ise N4 için Kritik. |
| BR-06 | N5 | top_k 1-50, yoksa 422. `4*top_k*chunk_size > 3*context_window` ise N5 için Uyarı. |
| BR-08 | N1 | Künyedeki formatlardan yükleyicinin desteklemedikleri varsa tek Kritik, mesajda eksik formatlar listelenir. |
| BR-12 | N4 | `S = V*dimension*4` bayt. GB değeri `S / 1073741824` iki ondalıkla ve Türkçe ondalık virgülüyle gösterilir, örneğin `0,76 GB`. Her zaman Bilgi bulgusu olarak verilir. N4 yerel ve `S > 17179869184` ise ayrıca Uyarı. |

`V = doc_count * ceil(avg_pages * 500 / chunk_size)` formülü tam sayı aritmetiğiyle hesaplanır: `ceil(a/b) = (a + b - 1) // b`.

Bir kuralın ihtiyaç duyduğu düğüm boşsa o kural çalışmaz ve bulgu üretmez. Pasif bileşen içeren düğüm için `rule_id = "FR-18"` olan bir Bilgi bulgusu üretilir.

Durum hesabı: zorunlu düğümlerden biri (N1-N5, N7) boşsa TASLAK; değilse Kritik bulgu varsa GEÇERSİZ; değilse GEÇERLİ. Kod üretildikten sonra şema veya künye değişmezse durum KOD_ÜRETİLDİ olarak kalır. SRS 3.4'teki T1-T9 geçişleri ve izin verilmeyen geçişler birebir uygulanır.

### 6.6 Kod üretici

- Jinja2 şablonları `codegen/templates/` altındadır. Şablon başına bir dosya: `README.md.j2`, `requirements.txt.j2`, `config.yaml.j2`, `env.example.j2`, `Dockerfile.j2`, `components.py.j2`, `ingest.py.j2`, `query.py.j2`.
- Çıktı tam olarak şu 8 dosyadır: `README.md`, `requirements.txt`, `config.yaml`, `.env.example`, `Dockerfile`, `rag/components.py`, `rag/ingest.py`, `rag/query.py`.
- `requirements.txt`: seçili bileşenlerin pip paketleri ile `core_packages.txt` birleştirilir, tekrarlar atılır, alfabetik sıralanır. Her satır `ad==sürüm` biçimindedir.
- `config.yaml`: 7 düğümün seçimi, yani bileşen adı, sınıf yolu, model ve dağıtım bilgisi, ayrıca 3 parametre.
- `components.py`: config.yaml'ı okuyup loader, splitter, embedding, vectorstore, retriever, reranker ve llm nesnelerini kuran fabrika fonksiyonları. Anahtarlar yalnızca `os.environ` ile okunur.
- `README.md`: proje adı, şema sürümü, tam olarak bir tane `mermaid` kod bloğu, bileşen tablosu, kurulum, Docker ile çalıştırma ve ortam değişkenleri.
- Mermaid akışı: indeksleme `N1 --> N2 --> N3 --> N4`, sorgu `Soru --> N3 --> N4 --> N5 --> N6 --> N7`. Boş düğüm diyagramda yer almaz, N6 boşsa N5 doğrudan N7'ye bağlanır.
- Belirlenimcilik (NFR-05): dosyalara zaman damgası, rastgele değer veya sırası belirsiz yapı yazılmaz. Sözlükler anahtar sırasıyla, listeler sabit sırayla yazılır.
- Gizli değer yoktur (NFR-04). `.env.example` yalnızca değişken adlarını boş değerle içerir.

### 6.7 Güvenlik

- Proje belirteci `secrets.token_urlsafe(32)` ile üretilir ve 43 karakterdir. Veritabanına yalnızca SHA-256 özeti yazılır. Loglarda belirtecin en fazla ilk 6 karakteri görünür.
- Yönetici parolası bcrypt ile, maliyet 12 olarak saklanır.
- JWT HS256 ile imzalanır, 60 dakika geçerlidir, gizli anahtar `JWT_SECRET` ortam değişkenindedir.
- Bütün SQL işlemleri SQLAlchemy ile parametreli yapılır. Frontend kullanıcı verisini HTML olarak basmaz.

## 7. Katalog ve hazır şablonlar

Başlangıç kataloğu `seed/catalog.json` dosyasındadır. Pip paket sürümleri, her paket python:3.11-slim içinde kurulup sınıf yolu import edilerek doğrulandıktan sonra sabitlenir. LangChain 1.x sürümlerinde bazı sınıfların yeri değiştiği için her sınıf yolu sabitlenen sürümde import edilerek kontrol edilir.

| Düğüm | Bileşen | Önemli özellikler | Dağıtım |
|---|---|---|---|
| N1 | PDF Yükleyici (PyPDFLoader) | formats: pdf | yerel |
| N1 | Metin ve Markdown Yükleyici (TextLoader) | formats: txt, md | yerel |
| N1 | Word Yükleyici (Docx2txtLoader) | formats: docx | yerel |
| N1 | HTML Yükleyici (BSHTMLLoader) | formats: html | yerel |
| N1 | Karma Yükleyici | formats: pdf, txt, md, html, docx. Uzantıya göre yukarıdaki yükleyicileri seçer | yerel |
| N2 | Recursive Splitter, token tabanlı | tiktoken ile token sayar | yerel |
| N2 | Token Splitter | tiktoken | yerel |
| N3 | OpenAI text-embedding-3-small | multi, 1536 boyut, 8191 max_token | api |
| N3 | OpenAI text-embedding-3-large | multi, 3072 boyut, 8191 max_token | api |
| N3 | Cohere embed-english-v3.0 | yalnızca en, 1024 boyut, 512 max_token | api |
| N3 | multilingual-e5-large (HuggingFace) | multi, 1024 boyut, 512 max_token | yerel |
| N3 | BGE-M3 (HuggingFace) | multi, 1024 boyut, 8192 max_token | yerel |
| N3 | all-MiniLM-L6-v2 (HuggingFace) | yalnızca en, 384 boyut, 256 max_token | yerel |
| N3 | BGE-M3 (OpenRouter) | multi, 1024 boyut, 8192 max_token | api |
| N4 | Chroma | max_vectors 1.000.000, max_dimension 4096 | yerel |
| N4 | FAISS | max_vectors 10.000.000, max_dimension 4096 | yerel |
| N4 | PGVector | max_vectors 5.000.000, max_dimension 2000 | yerel |
| N4 | Qdrant Cloud | max_vectors 1.000.000, max_dimension 65536. Katalogda pasif, yeni seçimlerde görünmez | api |
| N5 | Benzerlik araması | dense | yerel |
| N5 | MMR araması | dense | yerel |
| N5 | BM25 | sparse | yerel |
| N5 | Hibrit, BM25 ve benzerlik | hybrid | yerel |
| N6 | Cohere Rerank Multilingual v3 | multi | api |
| N6 | BGE Reranker v2 M3 | multi | yerel |
| N6 | MS MARCO MiniLM Cross-Encoder | yalnızca en | yerel |
| N7 | OpenAI GPT-4o mini | multi, 128000 bağlam | api |
| N7 | Claude Sonnet | multi, 200000 bağlam | api |
| N7 | Qwen2.5 7B Instruct (Ollama) | multi, 32768 bağlam | yerel |
| N7 | Llama 3.1 8B (Ollama) | yalnızca en, 8192 bağlam | yerel |
| N7 | Llama 3.1 8B (OpenRouter) | yalnızca en, 131072 bağlam | api |
| N7 | Qwen2.5 72B Instruct (OpenRouter) | multi, 32768 bağlam | api |
| N7 | Mistral Small 3.2 (OpenRouter) | multi, 131072 bağlam | api |
| N7 | DeepSeek V3 (OpenRouter) | multi, 163840 bağlam | api |
| N7 | Gemini 2.5 Flash Lite (OpenRouter) | multi, 1048576 bağlam | api |

Hazır şablonlar (`seed/presets.json`, SRS 2.9):

| Şablon | N1 | N2 | N3 | N4 | N5 | N6 | N7 | Parametreler |
|---|---|---|---|---|---|---|---|---|
| Türkçe – Tamamen Yerel | Karma Yükleyici | Recursive | multilingual-e5-large | Chroma | Hibrit | BGE Reranker v2 M3 | Qwen2.5 7B | 512, 50, 5 |
| İngilizce – Bulut API | PDF Yükleyici | Recursive | Cohere embed-english-v3.0 | FAISS | Benzerlik | boş | GPT-4o mini | 512, 50, 5 |
| Minimum – Hızlı Başlangıç | Metin ve Markdown Yükleyici | Recursive | text-embedding-3-small | FAISS | Benzerlik | boş | GPT-4o mini | 512, 50, 5 |

Bu seçimler kabul kriterleriyle uyumludur: AC-03.1'de Türkçe ve yüksek gizlilikli projede yerel şablon GEÇERLİ olur. AC-03.3'te İngilizce şablon BR-01 için N3'te, BR-03 için api bileşenlerinde Kritik üretir. AC-05.1 için yalnızca İngilizce embedding modelleri, AC-06.2 için 3072 boyutlu model, BR-05 örneği için 2000 sınırlı PGVector katalogda vardır.

Yük testi (NFR-01) için katalog 100 bileşene sentetik kayıtlarla tamamlanır. Bu kayıtlar yalnızca test ortamına `seed --perf` komutuyla yüklenir.

## 8. Frontend

| Yol | Ekran | Gereksinim |
|---|---|---|
| `/` | Giriş ve RAG tanıtım ekranı | FR-07, FR-22 |
| `/yeni` | Proje künyesi formu ve proje bağlantısı penceresi | FR-05 |
| `/p/:token` | Şema editörü | FR-06, FR-08-FR-13, FR-19-FR-21, FR-23 |
| `/p/:token/kod` | Kod önizleme ve indirme | FR-14-FR-16 |
| `/admin` | Yönetici girişi | FR-01-FR-02 |
| `/admin/katalog` | Katalog yönetimi | FR-17, FR-18 |
| `/admin/parola` | Parola değiştirme | FR-03 |

Arayüz metinleri kabul kriterlerinde aynen geçtiği için şu ifadeler birebir kullanılır:

`Yeni Proje`, `JSON İçe Aktar`, `Proje Bağlantısıyla Devam Et`, `Kopyala`, `Son değişiklikten 30 gün sonra silinir`, `Seçilmedi`, `Uyumlu alternatifler`, `Uyumlu bileşen bulunamadı`, `Hesaplanamadı: embedding ve vektör deposu seçin`, `Tahmini indeks boyutu: 0,76 GB` biçimi, `Kullanılamaz`, `Sürüm Geçmişi`, `Geri Yükle`, `Vazgeç`, `Projeyi Sil`, `JSON Dışa Aktar`, `Kod Üret`, `ZIP İndir`, `Kod güncel değil, yeniden üretin`, `Proje bulunamadı`, `Dosya geçerli bir RAGMimar şeması değil`.

Rozet renkleri: Kritik kırmızı, Uyarı sarı, bulgu yok veya yalnızca Bilgi yeşil. Ekran en az 1366x768 çözünürlükte düzgün görünmelidir.

## 9. Yorum kararları

SRS'in açık bıraktığı veya iki türlü okunabilen yerlerde şu kararları verdik. Test planında da aynı liste yer alır.

| ID | Konu | Karar |
|---|---|---|
| Y-01 | Sparse ve hybrid retriever kodu | ingest.py parçaları vektör deposuna yazarken `data/chunks.jsonl` dosyasına da yazar. query.py BM25 retriever'ı bu dosyadan kurar. Hybrid, BM25 ve benzerlik retriever'larının 0,5 ve 0,5 ağırlıklı EnsembleRetriever birleşimidir. top_k her ikisine uygulanır. |
| Y-02 | FR-12 uyumlu alternatifler | Düğümdeki bileşen adayla değiştirilir ve bütün kurallar çalıştırılır. O düğümde hiç Kritik bulgu yoksa aday listeye girer. Başka düğümde doğan bulgular listeyi etkilemez, SRS metni böyle. En fazla 5 aday, ada göre alfabetik. |
| Y-03 | Katalog ve şablon içeriği | Bölüm 7'deki liste. Şablonlar işverenin onayına sunulur, onay mesajı kanıt olarak saklanır. |
| Y-04 | Dil değerleri | `tr`, `en`, `multi`. Künyedeki "çok dilli" seçeneği `multi` değerine karşılık gelir. |
| Y-05 | chunk_size birimi | Token. Üretilen kod tiktoken `cl100k_base` kodlamasıyla sayar. |
| Y-06 | Dağıtım türü olmayan düğümler | N1, N2 ve N5 bileşenleri `yerel` kaydedilir, BR-03 bulgusu üretmez. |
| Y-07 | Kalan gün | `30 - geçen tam gün sayısı`, aşağı yuvarlanır. 10 gün önce değişen projede 20 gösterilir. |
| Y-08 | Son değişiklik zamanı | Künye güncelleme, her şema kaydı, şablon uygulama, sürüm geri yükleme ve kod üretimi zamanı günceller. Görüntüleme, dışa aktarma, önizleme ve ZIP indirme güncellemez. |
| Y-09 | Pasif bileşen bulgusu | `rule_id = "FR-18"`, seviye Bilgi, ilgili düğümde. |
| Y-10 | Depolama bilgisi | BR-12 her zaman Bilgi bulgusu verir. Ekranda ayrıca V ve vektör boyutuyla gösterilir. |
| Y-11 | Rozet rengi | Yalnızca Bilgi bulgusu olan düğüm yeşildir. |
| Y-12 | 413 ve 422 | 1 MiB'den büyük dosya 413 FILE_TOO_LARGE ile reddedilir, SRS 4.3 böyle diyor. Diğer bütün içe aktarma hataları tek bir 422 yanıtında listelenir. |
| Y-13 | 5. hatalı giriş | 5. hatalı denemenin yanıtı doğrudan 423 olur ve kalan dakikayı içerir, AC-12.2 böyle istiyor. |
| Y-14 | JSON biçimi | Anahtar sırası sabit, 2 boşluk girinti, `ensure_ascii=False`, UTF-8, sonda tek satır sonu. Böylece dışa aktar, içe aktar, tekrar dışa aktar zinciri bayt bazında aynı dosyayı verir. |
| Y-15 | ZIP içi yapı | Dosyalar ZIP'in köküne, `rag/` alt klasörüyle birlikte yazılır. |
| Y-16 | Bileşen silme | Bileşen herhangi bir projenin herhangi bir şema sürümünde veya bir hazır şablonda geçiyorsa silinmez, pasif yapılır. Hiç geçmiyorsa kalıcı silinir. |
| Y-17 | Slug | Türkçe karakterler ASCII karşılığına çevrilir, küçük harfe geçilir, boşluklar `-` olur, harf, rakam ve tire dışındaki karakterler atılır, art arda tireler teke indirilir. "Hukuk Asistanı" `hukuk-asistani` olur. |
| Y-18 | Yeni projenin şeması | Sürüm 1, bütün düğümler boş, parametreler 512, 50 ve 5. |
| Y-19 | Yöneticinin pasif bileşenleri görmesi | `GET /api/catalog?include_inactive=true` isteği geçerli yönetici JWT'siyle gelirse pasifler de listelenir. JWT'siz istekte yalnızca aktifler döner. |
| Y-20 | Temizlik görevi | APScheduler her gün `CLEANUP_HOUR` saatinde çalışır. Testlerde `python -m app.cli cleanup` komutu kullanılır. Süresi dolan projeye temizlikten önce de erişilemez, 404 döner. |
| Y-21 | Şablon uygulamada onay | Şemada en az bir seçim varsa onay penceresi açılır. Vazgeçilirse istek hiç gönderilmez. |
| Y-22 | Kullanılabilirlik testi | En az 3 katılımcı. Ekip dışından katılımcı bulunamadığı için oturumlar tanımlı kullanıcı profilleriyle (alan uzmanı, öğrenci, deneyimli geliştirici) simüle edilmiş katılımcılarla yürütülür ve bu yöntem raporda belirtilir. Gözlem formları, süreler ve ekran görüntüleri kanıt olarak saklanır. Sonuç uydurulmaz. |
| Y-23 | Desteklenmeyen metot | SRS 4.3 405 durumunu saymaz. Var olan bir yola desteklenmeyen metotla gelen istek, örneğin `GET /api/projects`, 405 METHOD_NOT_ALLOWED ile standart hata gövdesini döndürür. NFR-08 bütün 4xx yanıtlarının standart gövdeyi taşımasını istediği için bu kod da tabloya eklendi. |
| Y-24 | Boş slug | Y-17'ye göre slug boş kalırsa, örneğin "!!!" adında, `proje` kullanılır: `proje_v1.zip`. Baştaki ve sondaki tireler de atılır. |
| Y-25 | Kritik bulgusu olmayan düğümün alternatifleri | FR-12 listesi yalnızca Kritik bulgusu olan düğüm için hesaplanır. Kritik yoksa uç nokta 200 döner, `has_critical` false ve liste boştur; "Uyumlu bileşen bulunamadı" mesajı yalnızca Kritik varken ve aday yokken verilir. Bilinmeyen düğüm 404 olur. |
| Y-26 | Aynı içerikli şema kaydı | Gönderilen seçimler ve parametreler güncel sürümle birebir aynıysa yeni sürüm oluşturulmaz, durum ve son değişiklik zamanı değişmez. Böylece kod üretildikten sonra değişiklik yapılmadıkça durum KOD_ÜRETİLDİ kalır. |
| Y-27 | Kodu üretilmemiş projede önizleme ve indirme | `GET files` 200 döner, `generated` false ve dosya listesi boştur. `GET files/{path}` ve `GET download` 409 GENERATION_BLOCKED döner. 404 seçilmedi, çünkü proje vardır ve arayüz her 404'ü "Proje bulunamadı" sayfasına çevirir. Üretilmiş projede olmayan bir dosya yolu 404 olur. |
| Y-28 | Deneme Alanı'nda istenen anahtarlar | FR-26 "seçili bileşenlerin env_vars listelerinin birleşimi" diyor. Yerel N4 denemede bellek içi FAISS'e döndüğü ve N1, N2, N5 yerel olduğu için yalnızca N3, N6 ve N7'nin env_vars değişkenleri istenir. |
| Y-29 | GB değerinin yuvarlanması | BR-12'deki iki ondalıklı GB değeri tam sayı aritmetiğiyle, yarım değerde yukarı yuvarlanır: `(S * 100 + 536870912) // 1073741824` yüzde biri GB verir. Kayan noktalı sayı kullanılmaz. 16 GB sınırı yuvarlanmamış bayt değeriyle karşılaştırılır. |
| Y-30 | Bulgu metinlerinde gösterim | SRS'in tanımlamadığı gösterim kararları: sayılar Türkçe binlik ayırıcıyla yazılır (`800.001`); BR-12 Bilgi bulgusunun izin verilen değeri yerel depoda `16,00 GB`, api depoda `sınır uygulanmaz`; BR-02 Uyarı'da izin verilen değer `max_vectors * 4 // 5`; FR-12 listesi Türk alfabesi sırasıyla, eşit adda kimlik sırasıyla dizilir; sürüm geri yükleme yeni bir şema kaydı olduğu için durum TASLAK projede de T1 veya T2 ile yeniden hesaplanır. |
| Y-31 | 503 DB_UNAVAILABLE kapsamı | 503 yalnızca veritabanına ulaşılamadığında döner: bağlantı kurulamaması, kopması (SQLSTATE yok, 08 sınıfı) veya sunucunun kapanması (57P01-57P03). Kilitlenme, sorgu zaman aşımı gibi sunucunun işlediği ama geri aldığı işlemler beklenmeyen hata sayılır: 500 INTERNAL_ERROR. |
| Y-32 | OpenRouter ile tek anahtar | N3, N6 ve N7'deki API modellerine kendi anahtarları yerine tek `OPENROUTER_API_KEY` ile de erişilebilir. Deneme Alanı'nda kullanıcı ya her modelin anahtarını ya da yalnızca OpenRouter anahtarını girer. Üretilen kod `OPENROUTER_API_KEY` tanımlıysa N3 ve N7'yi OpenRouter'ın OpenAI uyumlu uç noktasına, N6'yı rerank uç noktasına bağlar. Adında "(OpenRouter)" geçen katalog bileşenleri yalnızca bu anahtarla çalışır. |

## 10. Test kuralları

- Test ID'leri: birim `TC-UT-nn`, entegrasyon `TC-IT-nn`, sistem `TC-ST-nn`, performans `TC-PT-nn`, güvenlik `TC-SEC-nn`, kullanılabilirlik `TC-US-nn`. Regresyon mevcut testleri yeniden kullanır.
- Her otomatik test fonksiyonu adında veya işaretinde test ID'sini taşır: `@pytest.mark.tc("TC-UT-05")`. Böylece RTM ile kod arasındaki bağ kurulur.
- Test case tanımlarının tek kaynağı `02_Test_Planning/kaynak/test_cases.yaml` dosyasıdır. `Test_Cases.xlsx` ve `Traceability_Matrix.xlsx` bu dosyadan `tools/xlsx/` betikleriyle üretilir.
- Test yürütme sonuçları pytest'in JUnit XML çıktısından alınır ve sürüm, commit, tarih bilgisiyle Excel'e işlenir. Aynı testin farklı sürümlerdeki sonuçları ayrı satırlardır.
- Kapsam yalnızca `03_Application/src/backend/app` üzerinde ölçülür. Hedef: statement %80, branch %70.
- Test tasarım teknikleri: EP, BVA, karar tablosu, durum geçişi ve hata tahmini. Her biri en az bir kuralda tablo halinde gösterilir.
- Güvenlik testleri yalnızca ekibin kendi yerel ortamında veya kendi sunucusunda yapılır.
- **Test sonucu, hata kaydı veya katılımcı verisi asla uydurulmaz.** Başarısız test dürüstçe raporlanır.

## 11. Git akışı

- `main` her zaman çalışır durumdadır. Doğrudan `main`'e commit atılmaz.
- Her iş kendi dalında yapılır: `docs/...`, `feat/...`, `test/...`, `fix/BUG-nn-...`, `cr/CR-nn-...`, `ci/...`.
- Commit mesajları kısa, Türkçe ve ne yapıldığını söyleyen cümlelerdir: "Kural motoruna BR-02 ölçek kontrolü eklendi". İş küçük ve anlamlı commit'lere bölünür.
- İş sırayla ilerler: bir adımı bir kişi, sonrakini diğeri yapar. Her dal Pull Request ile gönderilir. PR'ı sıradaki adımı yapacak kişi, kendi adımına başlamadan önce inceler. Gerçek bulguları PR'a yorum olarak yazar; düzeltilmesi gerekenleri aynı dalda ayrı commit'lerle düzeltir ve hangi bulgunun hangi commit'le kapandığını yorumla belirtir; CI yeşilse onaylayıp birleştirir. PR'ın sahibi yorumlara sonradan kısa bir yanıt yazar. Bu kayıtlar Code Review raporunun kanıtıdır.
- Birleştirmeyi inceleyen kişi `gh pr merge --merge` ile yapar, commit geçmişi korunur. Dallar birleştikten sonra silinmez.
- Hatalar GitHub Issues'ta "Hata kaydı" şablonuyla açılır. Etiketler: `bug`, `severity: critical/high/medium/low`, `priority: P1-P4`, `durum: new/assigned/in-progress/resolved/retest/closed/reopened`. Değişiklik talepleri "Değişiklik talebi" şablonuyla açılır.
- Sürümler: ilk çalışan sürüm `v1.0`, değişiklik sonrası `v1.1`. Etiketler `git tag -a` ile açıklamalı oluşturulur ve GitHub Release yapılır.
- Repoya `.env`, gerçek kişisel veri, parola, token veya API anahtarı girmez.

## 12. Ders yönergesinin geliştirici ve QA ekibinden istedikleri

| Teslim | Klasör |
|---|---|
| Software_Test_Plan.pdf, Risk_Analysis.xlsx, Test_Cases.xlsx, Traceability_Matrix.xlsx, Test_Data/ | 02_Test_Planning |
| Kaynak kod, testler, README | 03_Application ve kök |
| Code_Review_Report.pdf, Static_Analysis_Report.pdf | 04_Static_Verification |
| Unit_Test_Report.pdf, Integration_Test_Report.pdf, System_Test_Report.pdf, Coverage_Report/ | 05_Dynamic_Testing |
| UAT_Report.pdf | 06_Validation |
| Bug_Report.xlsx, Change_Request.pdf, Regression_Test_Report.pdf | 07_Defect_Management |
| Quality_Metrics_Report.pdf, VV_Summary_Report.pdf, Individual_Contributions, AI_Usage_Declaration.pdf | 08_Final_Assessment |
| CI yapılandırması | .github/workflows |

Asgari hedefler: 15 birim, 6 entegrasyon, 8 sistem testi, 5 bağımsız UAT senaryosu, 5 regresyon testi, statement %80 ve branch %70 kapsam, FR ve NFR'lerin %100'ü en az bir testle. STP ve test tasarımları koddan önce GitHub'a girer. CI'da en az bir başarılı ve bir başarısız çalışma açıklanır.

Yönergenin belge bazında istediği alanlar:

| Belge | İçermesi gerekenler |
|---|---|
| STP | Amaçlar, kapsam ve kapsam dışı, test seviyeleri, strateji, araçlar, ortam ve sürümler, veri yönetimi, takvim, roller, riskler, giriş, çıkış, durdurma ve yeniden başlama kriterleri, hata yönetimi, teslim çıktıları. Önerilen çıkış hedefleri: bütün gereksinimler test edilmiş, açık kritik hata yok, yürütülen testlerin en az %95'i başarılı, kapsam hedefleri karşılanmış. Hedef tutmazsa kalan riskler ve teslim kararı gerekçelendirilir. |
| Risk tablosu | Risk ID, olasılık 1-5, etki 1-5, skor = olasılık x etki, önlem, sorumlu. Yüksek riskli gereksinimler önce test edilir. |
| Test tasarımı | EP: geçerli ve geçersiz sınıflar. BVA: alt ve üst sınırlar ile komşu değerler. Karar tablosu: çok koşullu kurallar. Durum geçişi: durumlu süreçler. Statement ve branch coverage. Hata tahmini isteğe bağlı ve gerekçeli. Her kara kutu tekniği için en az bir kuralda tablo ve türetilen testler. |
| Test case | ID, gereksinim ID, amaç, seviye, teknik, pozitif veya negatif tür, ön koşul, test verisi, adımlar, beklenen sonuç. Yürütmede gerçek sonuç, Pass, Fail, Blocked veya Not Run, tarih, sürüm veya commit, kanıt, varsa Bug ID. |
| RTM | Bütün FR ve NFR'ler, kabul kriterleri ve testlerle çift yönlü eşlenir. Sütunlar: Req ID, öncelik, Story ve AC, Test ID, test seviyesi, sürüm, sonuç, Bug ID, retest, kanıt bağlantısı. Story'si olmayan NFR'de N/A yazılabilir. Test edilmiş olmak başarılı olmak demek değildir. |
| Code review | Her öğrenci diğerinin kodunu en az bir PR'da inceler. Algoritmik doğruluk, okunabilirlik, modülerlik, tekrar, hata yönetimi ve güvenlik kontrol edilir. Rapor: inceleme bağlantıları, bulgular, geliştirici yanıtı, kapanış kanıtı. |
| Statik analiz | LOC, cyclomatic complexity, kod tekrarı, code smell, bakım yapılabilirlik ve güvenlik bulguları. En az üç ölçüt raporlanır. Sorunlar önceliklendirilir, düzeltilir, aynı araç ve ayarlarla önce ve sonra karşılaştırılır. |
| Birim ve entegrasyon raporu | Test verisi, beklenen ve gerçek sonuç, araç çıktısı, kapsam raporu. |
| Sistem test raporu | Uçtan uca fonksiyonel senaryolar, performans, güvenlik ve kullanılabilirlik. Her test ölçülebilir bir NFR'ye bağlanır. |
| CI | Push ve PR'da birim testleri ve statik analiz. Kapsam çıktısı ve CI bağlantısı. En az bir başarılı ve bir başarısız çalışma açıklanır; doğal başarısızlık yoksa ayrı dalda kontrollü başarısızlık açıkça etiketlenir. |
| UAT raporu | Değerlendirici grup, uygulama sürümü, senaryo ve AC ID, Given-When-Then, gerçek sonuç, Pass veya Fail, kullanıcı geri bildirimi, kanıt, kabul, koşullu kabul veya ret kararı, değerlendirici onayı. Geliştirici ekibin geri bildirimlere yanıtı ve kararları. |
| Hata kaydı | Bug ID, ilgili gereksinim ve test, başlık, tespit sürümü, ortam, yeniden üretim adımları, beklenen ve gerçek sonuç, severity, priority, sorumlu, durum, kanıt, kök neden, düzeltme commit'i, düzeltilen sürüm, yeniden test sonucu. Akış: New, Assigned, In Progress, Resolved, Retest, Closed; tekrar başarısızsa Reopened. |
| Değişiklik talebi | Gerekçe, etkilenen gereksinimler, modüller, testler, risk, onay. SRS, RTM ve test güncellemeleri yapılır, v1.1 etiketi oluşturulur. |
| Regresyon raporu | Retest ile regresyon ayrı gösterilir. En az 5 mevcut test yeniden yürütülür. Önce ve sonra sonuçları, yeni hatalar, kalan riskler. |
| Kalite metrikleri | Test Pass Rate = Pass / (Pass + Fail) x 100. Requirements Coverage = en az bir tamamlanmış testle değerlendirilen gereksinim / toplam gereksinim x 100. Defect Density = doğrulanmış benzersiz hata / KLOC. Defect Closure Rate = kapatılan hata / raporlanan doğrulanmış hata x 100. Statement ve Branch Coverage. Pass, Fail, Blocked ve Not Run sayıları ayrıca verilir. v1.0 ve v1.1 için aynı kapsamda hesaplanır. Payda sıfırsa N/A. |
| V&V özeti | Doğrulama ve geçerleme faaliyetleri, hangi iddiayı hangi kanıtın desteklediği, hedef ve gerçekleşen metrikler, önce ve sonra karşılaştırması, açık hatalar ve kalan riskler, kabul kararı, çıkarılan dersler, gelecek iyileştirmeler. Yüksek kapsamın hatasızlık garantisi olmadığı tartışılır. Standartlar: ISO/IEC/IEEE 29148, 29119-2/3/4, ISO/IEC 25010, IEEE 1012. |
| Bireysel katkı | Her öğrencinin görevleri, belge katkıları, commit, PR ve Issue bağlantıları, test faaliyetleri. |
| AI kullanım beyanı | Kullanılan araç, kullanım amacı, üretilen çıktının nasıl doğrulandığı, yapılan düzeltmeler. |
| README | Kurulum, çalıştırma, test komutları, veri hazırlama, kullanılan araç ve sürümler, belge bağlantıları. |

Teslimde depo URL'si, v1.1 etiketi ve commit SHA bildirilir. Depo ders sorumlusunun erişimine açık olmalıdır.

## 13. Belge yazım kuralları

- Belgeler sade Türkçeyle, herkesin anlayacağı şekilde yazılır. Uzun tire, şapkalı harf ve gereksiz parantez kullanılmaz.
- Belgeler Markdown olarak `kaynak/` klasörlerinde yazılır ve `node tools/belge/md2pdf.mjs girdi.md cikti.pdf` ile PDF'e çevrilir. Geniş tablolu belgelerde `--yatay` seçeneği kullanılır.
- Belge başı sadedir: başlık, altında "RAGMimar", sonra "Hazırlayanlar: Ahmet Sudeys Soylu, Hakan İslam Özdoğan" ve "Sürüm: ..., tarih" satırları.
- Her rakam, sonuç ve ekran görüntüsü gerçek bir çalıştırmadan gelir. Araç çıktıları ham halleriyle ilgili klasörde saklanır.

## 14. Sürüm planı ve barındırma

| Sürüm | İçerik |
|---|---|
| v1.0 | SRS v0.1'deki bütün gereksinimler, birebir. Deneme Alanı yoktur. |
| v1.1 | v1.0 testlerinden çıkan hata düzeltmeleri ve işveren onaylı değişiklik talebi CR-01: Deneme Alanı. |

Barındırma: uygulama ekibin Oracle Linux 9.8 ARM64 sunucusunda Docker Compose ile çalışır. Alan adımız olmadığı için dışarıya hesapsız cloudflared tüneliyle (trycloudflare.com adresi) açılır. Vercel, Colab veya GPU kiralama kullanılmaz. Sunucu başka bir projeyle paylaşıldığı için RAGMimar konteynerlerine bellek ve işlemci sınırı konur ve diğer projenin servislerine dokunulmaz. Ayrıntılı talimat `03_Application/SUNUCU.md` dosyasındadır.

## 15. CR-01: Deneme Alanı (yalnızca v1.1)

**Bu bölüm v1.0'da uygulanmaz.** SRS 2.1 ve 2.8 bu özelliği şu an kapsam dışında tutuyor. Özellik ancak işveren CR-01'i onayladıktan sonra `cr/CR-01-...` dallarında uygulanır. O zamana kadar hiçbir kod bu bölüme göre yazılmaz.

### 15.1 Amaç

Kullanıcı şema editöründe tasarladığı RAG mimarisini, kendi dokümanlarını yükleyip kendi API anahtarlarını girerek uygulamanın içinde canlı denesin. "Sistemi Kur" düğmesine basınca mimari arka planda kurulsun, ardından sohbet ekranında dokümanlara dayalı sorular sorabilsin. Ürettiğimiz ZIP'teki kod sunucuda çalıştırılmaz; backend aynı şema ayarlarıyla kendi deneme hattını kurar.

### 15.2 Önerilen yeni gereksinimler

Bu metinler Change_Request belgesine "SRS'e önerilen ek" olarak yazılır ve işveren onayına sunulur.

| ID | Gereksinim |
|---|---|
| FR-24 | Deneme Alanı erişimi: Proje GEÇERLİ veya KOD_ÜRETİLDİ durumundaysa ve şema BR-14'ü sağlıyorsa şema editöründe "Deneme Alanı" düğmesi etkin olur. Sağlamıyorsa düğme devre dışıdır ve nedeni gösterilir. |
| FR-25 | Doküman yükleme: Kullanıcı pdf, txt, md, html ve docx biçiminde en fazla 5 dosya, toplam en fazla 10.485.760 bayt yükleyebilir. Seçili yükleyicinin (N1) desteklemediği biçimdeki dosya reddedilir. Sınır aşımında hiçbir dosya işlenmez ve neden gösterilir. |
| FR-26 | API anahtarı girişi: Ekranda, seçili bileşenlerin katalogdaki env_vars listelerinin birleşimi kadar gizli metin alanı çıkar. Hepsi doldurulmadan kurulum başlamaz. |
| FR-27 | Sistemi kurma: "Sistemi Kur" düğmesiyle dokümanlar şemadaki yükleyiciyle okunur, şemadaki chunk_size ve chunk_overlap ile parçalanır, seçili embedding modeliyle vektöre çevrilir ve indekslenir. Ekranda adım adım ilerleme görünür: dosyalar okunuyor, parçalanıyor, vektöre çevriliyor, hazır. Sağlayıcı anahtarı reddederse "API anahtarı geçersiz veya yetkisiz" mesajı gösterilir ve oturum kapanır. |
| FR-28 | Sohbet: Kurulum bitince sohbet ekranı açılır. Kullanıcı 1-1000 karakterlik soru sorar. Sistem şemadaki retriever ile top_k parça getirir, reranker seçiliyse yeniden sıralar, seçili LLM ile cevap üretir. Cevabın altında kullanılan parçalar dosya adı ve kısa alıntıyla gösterilir. |
| BR-14 | Deneme uygunluğu: N3 ve N7'nin dağıtımı api olmalıdır. N6 boş ya da dağıtımı api olmalıdır. N4 yerel bir depo ise deneme sırasında bellek içi FAISS ile çalıştırılır ve ekranda bu belirtilir. N4'ün dağıtımı api ise deneme desteklenmez. |
| BR-15 | Oturum ömrü ve sınırlar: Deneme oturumu 30 dakika işlem yapılmazsa veya "Kapat" ile kapatılırsa anahtarlar, dosyalar ve indeks bellekten silinir. Sunucuda aynı anda en fazla 3 deneme oturumu açık olabilir; aşılırsa "Deneme alanı şu anda dolu, birkaç dakika sonra tekrar deneyin" mesajıyla HTTP 503 döner. Her projede aynı anda en fazla 1 oturum olur. |
| NFR-13 | Anahtar gizliliği: Kullanıcının girdiği API anahtarları yalnızca oturum süresince sunucu belleğinde tutulur. Veritabanında, log dosyalarında, diskte ve hiçbir API yanıtında bulunmaz. Ölçüm: bilinen bir deneme anahtarıyla oturum açılıp kapatıldıktan sonra veritabanı, loglar ve konteyner dosya sistemi bu değer için taranır, 0 eşleşme beklenir. |

### 15.3 Tasarım

- Uç noktalar:
  - `POST /api/p/{belirteç}/deneme`: multipart; dosyalar ve anahtarlar. Oturum açar, kurulumu arka planda başlatır, oturum kimliği döner.
  - `GET /api/p/{belirteç}/deneme/{oturum}`: durum ve ilerleme.
  - `POST /api/p/{belirteç}/deneme/{oturum}/soru`: soru; cevap ve kaynaklar.
  - `DELETE /api/p/{belirteç}/deneme/{oturum}`: oturumu kapatır ve her şeyi siler.
- Sözleşme ayrıntıları (P20a'da uygulandı, arayüz bunlara uyar):
  - `GET /api/p/{belirteç}/deneme/uygunluk` yanıtı: `{"uygun": bool, "nedenler": [metin], "bilgiler": [metin], "gerekli_anahtarlar": ["OPENAI_API_KEY", ...]}`. Yerel N4'te `bilgiler` içinde "Deneme sırasında bellek içi FAISS kullanılacak." bulunur; yerel model içeren şemada ilk neden aşağıdaki "Bu şema yerel model içerdiği için..." metnidir.
  - `POST /api/p/{belirteç}/deneme`: multipart; `dosyalar` alanı 1-5 dosya, `anahtarlar` alanı JSON metni olarak ad -> değer nesnesi, örneğin `{"OPENAI_API_KEY": "..."}`. Yanıt 202: `{"oturum", "durum", "adim", "hata", "bilgiler", "parca_sayisi"}`.
  - `GET /api/p/{belirteç}/deneme/{oturum}`: aynı alanlar. `durum`: HAZIRLANIYOR, HAZIR, HATA. `adim`: "dosyalar okunuyor", "parçalanıyor", "vektöre çevriliyor", "hazır". HATA'da `hata` gösterilecek mesajdır.
  - `POST /api/p/{belirteç}/deneme/{oturum}/soru`: gövde `{"soru": "..."}`; yanıt `{"cevap": metin, "kaynaklar": [{"dosya": ad, "alinti": en fazla 300 karakter}]}`.
  - `DELETE /api/p/{belirteç}/deneme/{oturum}`: 204. Bilinmeyen, kapanmış veya süresi dolmuş oturum her uç noktada 404 ve "Oturum sona erdi, yeniden kurun".
  - Hata kodları bölüm 6.4'te: 409 TRIAL_NOT_ALLOWED, 409 TRIAL_NOT_READY, 422 VALIDATION_ERROR (BR-14, FR-25, FR-26 ayrıntılarıyla), 502 TRIAL_PROVIDER_ERROR, 503 TRIAL_FULL.
- Oturum kimliği proje belirtecinden ayrı, `secrets.token_urlsafe(32)` ile üretilir.
- Oturumlar api sürecinin belleğinde tutulur. Bu yüzden api tek Uvicorn işçisiyle çalışır. Dosyalar diske yazılmaz, bellekte işlenir. Geçici dosya şartsa tmpfs üzerinde açılır ve hemen silinir.
- Anahtarlar hiçbir log satırına girmez. İstek gövdesi loglanmaz. Hata mesajları anahtarı içermez.
- Deneme hattı yalnızca API tabanlı bileşenler için kod içerir: OpenAI ve Cohere embedding, OpenAI ve Anthropic LLM, Cohere reranker, FAISS, BM25, hybrid retriever, şemadaki yükleyici ve parçalayıcı. Torch veya yerel model paketi backend imajına girmez.
- Testlerde gerçek sağlayıcı çağrılmaz. `DENEME_SAGLAYICI=sahte` ortam değişkeniyle deterministik sahte embedding ve sahte LLM kullanılır.
- nginx `client_max_body_size` değeri 12m olur. JSON içe aktarmadaki 1 MiB sınırını uygulama kendisi uygulamaya devam eder.
- Maliyet kullanıcının kendi anahtarına yansır. Embedding ve cevap için ucuz modeller kullanıldığında küçük doküman setlerinde maliyet çok düşüktür. Uygulama kendi anahtarını hiçbir zaman kullanmaz.
- Ekran metinleri: `Deneme Alanı`, `Dokümanları Yükle`, `API Anahtarları`, `Sistemi Kur`, `Kapat`, `API anahtarı geçersiz veya yetkisiz`, `Deneme alanı şu anda dolu, birkaç dakika sonra tekrar deneyin`, `Bu şema yerel model içerdiği için deneme alanında çalıştırılamaz. ZIP'i indirip kendi bilgisayarınızda çalıştırın.`

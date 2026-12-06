# RAGMimar

Görsel RAG mimari tasarım ve kod üretim sistemi. Kullanıcı bir RAG mimarisini 7 düğümlü bir şema üzerinde katalogdaki bileşenlerden seçerek kurar, sistem seçimlerin uyumunu iş kurallarıyla kontrol eder ve geçerli şemadan çalıştırılabilir bir Python ve LangChain projesi üretip ZIP olarak verir.

Yazılım Doğrulama ve Geçerleme dersi, 2026-2027 Güz dönemi final projesi.
Ders sorumlusu: Doç. Dr. Serap ERGÜN

## Ekip

Geliştirici ve QA ekibi: Ahmet Sudeys Soylu, Hakan İslam Özdoğan
İşveren ekibi: Malik Enes Alpaslan, Yiğit Kaplan

Ekibimiz bu projede geliştirici ve QA rolündedir. Dersin işveren aşamasında diğer gruba verdiğimiz EmlakAsistan projesinin belgeleri `01_Requirements/EmlakAsistan_Isveren_Belgelerimiz/` klasöründedir. Bu repodaki kod ve diğer bütün belgeler RAGMimar'a aittir.

## Klasörler

| Klasör | İçerik |
|---|---|
| 01_Requirements/RAGMimar_Gelistirdigimiz_Uygulama | Geliştirdiğimiz uygulamanın gereksinim belgeleri |
| 01_Requirements/EmlakAsistan_Isveren_Belgelerimiz | İşveren olarak hazırladığımız belgeler |
| 02_Test_Planning | Test planı, risk analizi, test case'ler, izlenebilirlik matrisi, test verisi |
| 03_Application | Uygulama kaynak kodu ve testler |
| 04_Static_Verification | Code review ve statik analiz raporları |
| 05_Dynamic_Testing | Birim, entegrasyon ve sistem test raporları, kapsam raporu |
| 06_Validation | UAT raporu |
| 07_Defect_Management | Hata kayıtları, değişiklik talebi, regresyon test raporu |
| 08_Final_Assessment | Kalite metrikleri, V&V özeti, bireysel katkılar, yapay zeka kullanım beyanı |
| .github/workflows | CI yapılandırması |

Geliştirme kuralları ve mimari kararlar [GELISTIRME.md](GELISTIRME.md) dosyasındadır.

## Kurulum ve çalıştırma

Gerekenler: Docker Desktop (Docker Compose dahil), Python 3.11 ve Git. Komutlar Windows PowerShell içindir.

### Ortam değişkenleri

`03_Application/.env.example` dosyasını `03_Application/.env` adıyla kopyalayın ve `degistirin` yazan değerleri doldurun. `.env` dosyası repoya girmez.

| Değişken | Açıklama |
|---|---|
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | PostgreSQL kullanıcısı, parolası ve veritabanı adı. Compose, API'nin bağlantı adresini bu değerlerden kurar |
| `DATABASE_URL` | Backend Docker dışında çalıştırılırsa kullanılan bağlantı adresi |
| `JWT_SECRET` | Yönetici oturumu imza anahtarı, en az 32 karakter. `py -3.11 -c "import secrets; print(secrets.token_urlsafe(48))"` ile üretilir |
| `WEB_PORT` | Arayüzün portu, varsayılan 8080 |
| `CLEANUP_HOUR` | Süresi dolan projelerin silindiği günlük saat, 0-23 |
| `LOG_LEVEL` | DEBUG, INFO, WARNING veya ERROR |

### Docker Compose ile çalıştırma

```powershell
cd 03_Application
docker compose up -d --build
```

Uygulama http://localhost:8080 adresinde açılır. Servisler:

- **db:** PostgreSQL 16. Veri `db_verisi` biriminde kalıcıdır. Yalnızca bu bilgisayardan, `127.0.0.1:5433` üzerinden erişilir.
- **api:** FastAPI backend. Başlarken veritabanı göçlerini kendiliğinden uygular. Durumu `GET /api/health` gösterir.
- **web:** Derlenmiş React arayüzü. nginx ile sunulur, `/api` isteklerini api servisine yönlendirir.

Durdurmak için `docker compose down` kullanılır. Veritabanını da silmek için `docker compose down -v` kullanılır.

### Yerelde test çalıştırma

Testler ayrı bir test veritabanı kullanır. Varsayılan adres `postgresql+psycopg://ragmimar:ragmimar@localhost:5433/ragmimar_test`. Veritabanı yoksa ilk test çalışmasında oluşturulur. `.env` dosyasında `POSTGRES_PASSWORD` değerini `ragmimar` dışında bir şey yaptıysanız `TEST_DATABASE_URL` ortam değişkenini kendi parolanızla ayarlayın.

```powershell
cd 03_Application
docker compose up -d db
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r src/backend/requirements-dev.txt
pytest
```

Faydalı komutlar:

| Ne | Komut |
|---|---|
| Yalnızca birim testleri, veritabanı gerekmez | `pytest -m unit` |
| Birim ve entegrasyon testleri, kapsamla | `pytest -m "unit or integration" --cov --cov-report=html` |
| Lint | `ruff check src/backend tests` |
| Cyclomatic complexity | `radon cc -s -a src/backend/app` |
| Göçleri elle uygulama, `DATABASE_URL` tanımlıyken | `cd src/backend` sonra `python -m app.cli migrate` |

Test sonuçları `test-results/junit.xml` dosyasına, kapsam raporu `htmlcov/` klasörüne yazılır. Aynı kontroller her push ve PR'da GitHub Actions'ta da çalışır: `.github/workflows/backend.yml` ve `.github/workflows/guvenlik.yml`.

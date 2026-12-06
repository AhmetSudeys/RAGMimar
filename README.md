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

### İlk yönetici ve başlangıç verisi

API konteyneri her başlangıçta göçleri uygular ve katalog boşsa başlangıç kataloğu ile 3 hazır şablonu yükler. Yönetici hesabı arayüzden açılmaz, komutla açılır. Parola ekrana yazılmadan sorulur ve BR-11'e uymalıdır (8-64 karakter, büyük harf, küçük harf, rakam):

```powershell
cd 03_Application
docker compose exec api python -m app.cli create-admin --email yonetici@ornek.com
```

| Ne | Komut |
|---|---|
| Kataloğu ve şablonları elle yeniden yüklemek | `docker compose exec api python -m app.cli seed` |
| Yük testi için kataloğu 100 bileşene tamamlamak, yalnızca test ortamı | `docker compose exec api python -m app.cli seed --perf` |
| Süresi dolan projeleri hemen silmek (normalde her gün `CLEANUP_HOUR` saatinde çalışır) | `docker compose exec api python -m app.cli cleanup` |

### Testleri seviye seviye çalıştırma

| Seviye | Komut | Not |
|---|---|---|
| Birim | `pytest -m unit` | Veritabanı gerekmez |
| Entegrasyon | `pytest -m "integration and not slow"` | `docker compose up -d db` gerekir |
| Kalıcılık (TC-IT-30, NFR-11) | `..\tools\kalicilik_testi.ps1` | Çalışan Docker Compose sistemi ve bir yönetici hesabı gerekir; konteynerleri yeniden başlatır |
| Birim ve entegrasyon, kapsamla | `pytest -m "(unit or integration) and not slow" --cov --cov-report=html --cov-report=xml` | Rapor `htmlcov/index.html` |
| Kapsam eşikleri | `python ..\tools\kalite_kontrol.py kapsam coverage.xml` | Statement %80, branch %70 |
| NFR-10 eşikleri | `python ..\tools\kalite_kontrol.py karmasiklik` | Fonksiyonların en az %95'i karmaşıklık 10 veya altı, Ruff 0 bulgu |

Her otomatik test, `02_Test_Planning/kaynak/test_cases.yaml` içindeki ID'sini `@pytest.mark.tc("TC-UT-05")` işaretiyle taşır; ID JUnit çıktısına da yazılır.

Faydalı komutlar:

| Ne | Komut |
|---|---|
| Yalnızca birim testleri, veritabanı gerekmez | `pytest -m unit` |
| Birim ve entegrasyon testleri, kapsamla | `pytest -m "unit or integration" --cov --cov-report=html` |
| Lint | `ruff check src/backend tests` |
| Cyclomatic complexity | `radon cc -s -a src/backend/app` |
| Göçleri elle uygulama, `DATABASE_URL` tanımlıyken | `cd src/backend` sonra `python -m app.cli migrate` |

Test sonuçları `test-results/junit.xml` dosyasına, kapsam raporu `htmlcov/` klasörüne yazılır. Aynı kontroller her push ve PR'da GitHub Actions'ta da çalışır: `.github/workflows/backend.yml` ve `.github/workflows/guvenlik.yml`.

## Belge ve Excel üretme

| Ne | Komut |
|---|---|
| Markdown belgeyi PDF'e çevirmek | `node tools/belge/md2pdf.mjs girdi.md cikti.pdf` (geniş tablolar için `--yatay`) |
| Test_Cases.xlsx | `py -3.11 tools/xlsx/test_cases.py` |
| Traceability_Matrix.xlsx | `py -3.11 tools/xlsx/rtm.py` |
| Risk_Analysis.xlsx | `py -3.11 tools/xlsx/risk_analysis.py` |

Excel dosyaları elle düzenlenmez; kaynakları `02_Test_Planning/kaynak/` altındaki yaml dosyalarıdır.

## Kullanılan araçlar ve sürümler

| Alan | Araç ve sürüm |
|---|---|
| Backend | Python 3.11, FastAPI 0.165, SQLAlchemy 2.1, Alembic 1.20, Pydantic 2.14, psycopg 3.3, PyJWT 2.15, bcrypt 5.1, APScheduler 3.11, Jinja2 3.1 |
| Veritabanı | PostgreSQL 16 |
| Frontend | React 18.3, TypeScript 6.0, Vite 8.4, @xyflow/react 13.0 |
| Test | pytest 9.2, pytest-cov 7.1, httpx 0.29 |
| Statik analiz | Ruff 0.17 (Bandit kuralları dahil), Radon 6.0, ESLint, gitleaks |
| Çalıştırma ve CI | Docker Compose, GitHub Actions |

Tam sürümler `03_Application/src/backend/requirements*.txt` ve `03_Application/src/frontend/package.json` dosyalarındadır.

## Belgeler

| Belge | Yer |
|---|---|
| Gereksinimler (SRS, User Stories, Use Case, Vision) | [01_Requirements/RAGMimar_Gelistirdigimiz_Uygulama](01_Requirements/RAGMimar_Gelistirdigimiz_Uygulama) |
| Test planı, risk analizi, test tasarımı, test case'ler, izlenebilirlik matrisi | [02_Test_Planning](02_Test_Planning) |
| Statik doğrulama raporları | [04_Static_Verification](04_Static_Verification) |
| Dinamik test raporları ve kanıtlar | [05_Dynamic_Testing](05_Dynamic_Testing) |
| UAT | [06_Validation](06_Validation) |
| Hata yönetimi | [07_Defect_Management](07_Defect_Management) |
| Genel değerlendirme | [08_Final_Assessment](08_Final_Assessment) |
| Geliştirme kılavuzu ve yorum kararları | [GELISTIRME.md](GELISTIRME.md) |

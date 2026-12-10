# RAGMimar

**RAGMimar, kendi dokümanları üzerinde soru cevaplayan bir yapay zeka asistanını kod yazmadan tasarlamanızı, tasarımın doğru olup olmadığını anında görmenizi ve sonunda çalıştırılabilir kodunu tek tıkla almanızı sağlayan bir web uygulamasıdır.**

Yazılım Doğrulama ve Geçerleme dersi, 2026-2027 Güz dönemi final projesi.
Ders sorumlusu: Doç. Dr. Serap ERGÜN

## Proje ne işe yarar

### Önce kısaca RAG

Bir şirketin yönetmelikleri, bir hukuk bürosunun dava dosyaları ya da bir öğrencinin ders notları gibi dokümanlara soru sormak istediğinizi düşünün: "Yıllık izin kaç gün?", "Bu sözleşmede fesih şartı ne?". ChatGPT gibi bir dil modeli bu dokümanları bilmez. RAG, yani Retrieval-Augmented Generation, bu sorunu çözen yöntemdir: sistem önce sorunuzla ilgili parçaları dokümanlarınızın içinden bulur, sonra dil modeline bu parçaları vererek cevabı onlara dayanarak ürettirir. Böylece cevaplar sizin dokümanlarınızdan gelir ve hangi parçaya dayandığı gösterilebilir.

### Sorun

Bir RAG sistemi kurmak, birbirine uyması gereken yedi parçayı doğru seçmeyi gerektirir:

| Adım | Görevi | Örnek seçenekler |
|---|---|---|
| N1 Doküman yükleyici | PDF, Word, HTML gibi dosyaları okur | PDF Yükleyici, Karma Yükleyici |
| N2 Parçalayıcı | Uzun metni küçük parçalara böler | Recursive Splitter |
| N3 Embedding modeli | Her parçayı anlamını temsil eden sayılara çevirir | OpenAI, multilingual-e5, BGE-M3 |
| N4 Vektör deposu | Bu sayıları saklar ve hızlı arar | Chroma, FAISS, PGVector |
| N5 Arayıcı | Soruya en yakın parçaları getirir | Benzerlik, BM25, hibrit |
| N6 Yeniden sıralayıcı, isteğe bağlı | Getirilen parçaları önem sırasına koyar | Cohere Rerank, BGE Reranker |
| N7 Dil modeli | Parçalara dayanarak cevabı yazar | GPT-4o mini, Claude, Qwen, Llama |

Bu parçalar birbirine kolayca uymaz. Türkçe dokümanlar için yalnızca İngilizce bilen bir model seçerseniz sistem kötü çalışır. Gizli verilerinizi dışarıdaki bir servise gönderen bir bileşen seçerseniz gizliliği bozarsınız. Embedding modelinin ürettiği vektör, vektör deposunun kabul ettiği boyuttan büyükse sistem hiç çalışmaz. Bu hatalar genelde ancak kod yazılıp çalıştırıldıktan sonra fark edilir ve saatler kaybettirir.

### RAGMimar'ın çözümü

RAGMimar bu yedi adımı ekranda birbirine bağlı kutular olarak gösterir. Siz her kutu için listeden bir bileşen seçersiniz; uygulama seçimlerinizi projenizin bilgileriyle ve birbirleriyle anında karşılaştırır. Sorun varsa ilgili kutu kırmızıya döner, sorunun nedeni ve neyin uygun olacağı yazılır. Her şey uyumlu olduğunda tek düğmeyle çalıştırılabilir Python projesini indirirsiniz.

## Neler yapılabilir

- **Proje bilgilerini girmek.** Projenin adı, dokümanların dili, dosya türleri, yaklaşık doküman ve sayfa sayısı ve gizlilik seviyesi girilir. Uygulama bütün kontrolleri bu bilgilere göre yapar.
- **Hazır şablonla hızlı başlamak.** "Türkçe – Tamamen Yerel", "İngilizce – Bulut API" ve "Minimum – Hızlı Başlangıç" şablonlarından biri tek tıkla bütün kutuları doldurur.
- **Mimariyi görsel olarak kurmak.** Yedi kutunun her biri için katalogdaki bileşenlerden seçim yapılır; parça boyutu, parça örtüşmesi ve getirilecek parça sayısı ayarlanır.
- **Uyumsuzlukları anında görmek.** Uygulama uyumluluk kurallarını her değişiklikte çalıştırır: dil desteği, gizlilik, vektör boyutu, depo kapasitesi, parça boyutu, bağlam penceresi, dosya türü desteği gibi. Sonuç her kutuda renkli bir rozetle görünür: kırmızı kritik sorun, sarı uyarı, yeşil uygun.
- **Uygun alternatifi tek tıkla seçmek.** Kritik sorunu olan kutuda "Uyumlu alternatifler" listesi, sorunu gideren bileşenleri gösterir.
- **Depolama ihtiyacını tahmin etmek.** Doküman sayısına göre kaç vektör oluşacağı ve indeksin kaç GB yer kaplayacağı hesaplanır, örneğin "Tahmini indeks boyutu: 0,76 GB".
- **Değişiklik geçmişini tutmak.** Her kayıt yeni bir sürüm olur; istenen eski sürüme geri dönülebilir.
- **Kod üretmek ve indirmek.** Uyumlu bir tasarımdan 8 dosyalık bir Python ve LangChain projesi üretilir: README, bağımlılık listesi, ayar dosyası, Dockerfile ve dokümanları indeksleyip soru cevaplayan kod. Dosyalar ekranda incelenip ZIP olarak indirilir; proje Docker ile tek komutla çalışır.
- **Tasarımı paylaşmak.** Şema JSON dosyası olarak dışa aktarılır ve başka biri onu içe aktararak aynı tasarımla devam edebilir.
- **Tasarımı canlı denemek.** Deneme Alanı'nda kendi dokümanlarınızı yükleyip kendi API anahtarınızı girerek tasarladığınız sistemi uygulamanın içinde kurar ve ona soru sorarsınız. Anahtarlar hiçbir yere kaydedilmez.
- **Kataloğu yönetmek.** Yönetici yeni bileşen ekler, düzenler; kullanımdaki bir bileşen silinmek istendiğinde silinmez, pasif yapılır.

## Kimler için ve nasıl kolaylık sağlar

| Kim | Ne kazanır |
|---|---|
| RAG'e yeni başlayan öğrenci | Parçaların ne işe yaradığını ve neden uyması gerektiğini ekranda görerek öğrenir |
| Kendi alanında asistan isteyen uzman, örneğin hukukçu veya İK çalışanı | Kod bilmeden doğru bir mimari seçer ve çalışan projeyi bir geliştiriciye hazır verir |
| Deneyimli geliştirici | Uyumsuz seçimleri kod yazmadan önce yakalar, hazır ve tutarlı bir başlangıç projesi alır |

- **Hesap gerekmez.** Her proje kendine özel gizli bir bağlantıyla açılır; bağlantıya sahip olan projeye devam eder.
- **Hata, kod yazmadan önce yakalanır.** Saatler sonra ortaya çıkacak uyumsuzluk, seçim anında görülür.
- **Gizlilik korunur.** Gizliliği yüksek projede verileri dışarı gönderen bileşenler kritik olarak işaretlenir.
- **Kurulum kolaydır.** Üretilen proje kendi README'si ve Dockerfile'ıyla gelir, tek komutla çalışır.
- **Veriler temizlenir.** Projeler son değişiklikten 30 gün sonra kendiliğinden silinir.

## Kısa bir örnek

1. "Yeni Proje" ile proje oluşturulur: Türkçe hukuk metinleri, PDF ve Word, 10.000 doküman, gizlilik yüksek.
2. "Türkçe – Tamamen Yerel" şablonu uygulanır; yedi kutu dolar ve proje GEÇERLİ olur.
3. Embedding kutusunda yalnızca İngilizce bilen bir model seçilirse kutu kırmızıya döner: "Bileşenin dilleri: en. Gerekli dil: tr."
4. "Uyumlu alternatifler" listesinden Türkçe destekleyen bir model seçilir; rozet yeşile döner.
5. "Kod Üret" ile proje üretilir, "ZIP İndir" ile indirilir ve kendi bilgisayarında Docker ile çalıştırılır.

## Kalite güvencesi

Bu repo yalnızca uygulamayı değil, dersin istediği bütün doğrulama ve geçerleme kanıtlarını da içerir: test planı ve risk analizi, 172 test case, %97 satır ve %91 dal kapsamı, kod incelemesi ve statik analiz raporları, hata kayıtları, değişiklik talebi, regresyon testleri, işveren grubunun bağımsız kabul testi ve kalite metrikleri. Belgelerin listesi aşağıdaki "Belgeler" bölümündedir.

## Teslim bilgileri

| Bilgi | Değer |
|---|---|
| Depo | https://github.com/AhmetSudeys/RAGMimar |
| Teslim sürümü | `v1.1` etiketi: https://github.com/AhmetSudeys/RAGMimar/releases/tag/v1.1 |
| İlk çalışan sürüm | `v1.0` etiketi, commit `4cd4133` |
| CI, başarılı çalışma | https://github.com/AhmetSudeys/RAGMimar/actions/runs/48075962082 |
| CI, kontrollü başarısız çalışma | https://github.com/AhmetSudeys/RAGMimar/actions/runs/48066579419, `ci/kontrollu-basarisizlik` dalında |
| Kapsam raporu | [05_Dynamic_Testing/Coverage_Report](05_Dynamic_Testing/Coverage_Report) |
| Hata kayıtları | GitHub Issues, `bug` etiketi; özet [Bug_Report.xlsx](07_Defect_Management/Bug_Report.xlsx) |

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

## Sürümler ve canlı ortam

| Sürüm | İçerik | Commit |
|---|---|---|
| v1.0 | SRS v0.1'deki bütün gereksinimler | `4cd4133` |
| v1.1 | v1.0 hatalarının düzeltmeleri ve CR-01 Deneme Alanı | `v1.1` etiketinin gösterdiği commit: `git rev-list -n 1 v1.1` |

Sürüm notları GitHub Releases sayfasındadır. v1.1, ekibin Oracle Linux 9.8 ARM64 sunucusunda Docker Compose ile çalışır ve cloudflared tüneliyle dışarı açılır. Tünel adresi hesapsız olduğu için yeniden başlatmada değişebilir; güncel adres ve kurulu commit [06_Validation/UAT_Erisim.md](06_Validation/UAT_Erisim.md) dosyasındadır. Sunucu kurulumu [03_Application/SUNUCU.md](03_Application/SUNUCU.md) dosyasında anlatılır.

## Kurulum ve çalıştırma

Gerekenler: Docker Compose ile birlikte Docker Desktop, Python 3.11 ve Git. Komutlar Windows PowerShell içindir.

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

Deneme Alanı gerçek sağlayıcıya bağlanır ve kullanıcının girdiği API anahtarını kullanır. Testlerde gerçek sağlayıcı çağrılmaz; sistem sahte sağlayıcıyla başlatılır:

```powershell
$env:DENEME_SAGLAYICI = "sahte"
docker compose up -d --build
```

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
| Sistem | `pytest -m system` | Çalışan sistem gerekir. Adres `BASE_URL`, varsayılan http://localhost:8080. Yönetici testleri için `RAGMIMAR_YONETICI_EPOSTA` ve `RAGMIMAR_YONETICI_PAROLA`, kilitleme testi için `RAGMIMAR_KILIT_EPOSTA` ve `RAGMIMAR_KILIT_PAROLA` ortam değişkenleri; değerler repoya yazılmaz |
| Arayüz akışları | `playwright install chromium`, sonra `pytest -m system` | Playwright testleri aynı sistem testleri arasındadır ve gerçek tarayıcıda çalışır |
| Güvenlik | `pytest -m security` | Yalnızca ekibin kendi ortamında çalıştırılır |
| Performans | Sunucuda `sh tools/perf_calistir.sh` ya da GitHub Actions'ta `performans` iş akışı | Locust ile 20 kullanıcı, 5 dakika; sonuçlar `05_Dynamic_Testing/performans/` |
| Statik analiz | Repo kökünde `.\tools\statik_analiz.ps1 HEAD` | Ruff, Radon, ESLint, jscpd, pip-audit, npm audit; ham çıktılar `04_Static_Verification/ham/` |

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
| Test sonuçlarını yürütme kaydına işlemek | `py -3.11 tools/xlsx/sonuc_isle.py v1.1` |
| Bug_Report.xlsx, GitHub Issues'tan | `py -3.11 tools/xlsx/bug_report.py --guncelle` |
| Kalite metrikleri | `py -3.11 tools/metrikler.py` |
| Belgelerin yazım denetimi | `py -3.11 tools/belge/denetle.py` |
| Teslim kontrol listesi | `py -3.11 tools/teslim_kontrol.py` |

Excel dosyaları elle düzenlenmez; kaynakları `02_Test_Planning/kaynak/` altındaki yaml dosyalarıdır.

## Kullanılan araçlar ve sürümler

| Alan | Araç ve sürüm |
|---|---|
| Backend | Python 3.11, FastAPI 0.165, SQLAlchemy 2.1, Alembic 1.20, Pydantic 2.14, psycopg 3.3, PyJWT 2.15, bcrypt 5.1, APScheduler 3.11, Jinja2 3.1 |
| Veritabanı | PostgreSQL 16 |
| Frontend | React 18.3, TypeScript 6.0, Vite 8.4, @xyflow/react 13.0 |
| Test | pytest 9.2, pytest-cov 7.1, httpx 0.29, Playwright 1.65, Locust 2.48 |
| Statik analiz | Ruff 0.17.6, Bandit kuralları dahil; Radon 6.0.1; ESLint 10.16; jscpd 4.0.5; pip-audit 2.9.0; npm audit; gitleaks 8.30.1 |
| Çalıştırma ve CI | Docker Compose, GitHub Actions, nginx, cloudflared |
| Belge üretimi | Node.js ile Markdown'dan PDF; openpyxl ile Excel |

Tam sürümler `03_Application/src/backend/requirements*.txt` ve `03_Application/src/frontend/package.json` dosyalarındadır.

## Üçüncü taraf bileşenler ve lisanslar

Uygulama aşağıdaki açık kaynak bileşenleri kullanır; kodları repoya kopyalanmadı, paket yöneticisiyle kurulur. Lisans bilgileri kurulu paketlerin kendi metadata'sından alındı.

| Bileşen | Sürüm | Lisans |
|---|---|---|
| FastAPI | 0.165.2 | MIT |
| Uvicorn | 0.55.0 | BSD-3-Clause |
| SQLAlchemy, Alembic | 2.1.10, 1.20.1 | MIT |
| Pydantic | 2.14.4 | MIT |
| psycopg | 3.3.9 | LGPL-3.0, kütüphane olarak değiştirilmeden kullanılır |
| PyJWT | 2.15.1 | MIT |
| bcrypt | 5.1.0 | Apache-2.0 |
| APScheduler | 3.11.3 | MIT |
| Jinja2 | 3.1.6 | BSD-3-Clause |
| PyYAML | 6.0.4 | MIT |
| python-multipart | 0.0.34 | Apache-2.0 |
| LangChain core ve community | 1.9.1, 0.4.2 | MIT |
| faiss-cpu | 1.16.1 | MIT |
| tiktoken | 0.14.0 | MIT |
| rank-bm25 | 0.2.2 | Apache-2.0 |
| pypdf, docx2txt, beautifulsoup4 | 7.2.0, 0.9, 4.15.0 | BSD-3-Clause, MIT, MIT |
| openai, anthropic, cohere istemcileri | 3.65.0, 2.17.0, 5.21.1 | Apache-2.0, Apache-2.0, MIT |
| React, React DOM, React Router | 18.3.1, 7.18.7 | MIT |
| @xyflow/react | 13.0.3 | MIT |
| mermaid | 12.4.1 | MIT |
| prism-react-renderer | 2.4.1 | MIT |
| IBM Plex yazı tipleri, @fontsource | 5.3 | OFL-1.1 |
| Vite, ESLint | 8.4.1, 10.16.0 | MIT |
| TypeScript | 6.0.3 | Apache-2.0 |
| pytest, pytest-cov | 9.2.0, 7.1.0 | MIT |
| httpx | 0.29.0 | BSD-3-Clause |
| Playwright | 1.65.3 | Apache-2.0 |
| Locust | 2.48.0 | MIT |
| Ruff, Radon | 0.17.6, 6.0.1 | MIT |
| pip-audit | 2.9.0 | Apache-2.0 |
| gitleaks | 8.30.1 | MIT |
| PostgreSQL | 16 | PostgreSQL License |
| nginx | imajdaki sürüm | BSD-2-Clause |

Tam bağımlılık listesi `03_Application/src/backend/requirements*.txt` ve `03_Application/src/frontend/package.json` dosyalarındadır.

## Belgeler

| Klasör | Teslim belgeleri |
|---|---|
| 01_Requirements | [SRS](01_Requirements/RAGMimar_Gelistirdigimiz_Uygulama/SRS.pdf), [User Stories](01_Requirements/RAGMimar_Gelistirdigimiz_Uygulama/User_Stories.pdf), [Use Case](01_Requirements/RAGMimar_Gelistirdigimiz_Uygulama/Use_Case_Specs.pdf), [Vision](01_Requirements/RAGMimar_Gelistirdigimiz_Uygulama/Project_Vision.pdf), [Requirements_Review](01_Requirements/RAGMimar_Gelistirdigimiz_Uygulama/Requirements_Review.pdf), [SRS_v1](01_Requirements/RAGMimar_Gelistirdigimiz_Uygulama/SRS_v1.pdf) |
| 02_Test_Planning | [Software_Test_Plan.pdf](02_Test_Planning/Software_Test_Plan.pdf), [Test_Design.pdf](02_Test_Planning/Test_Design.pdf), [Risk_Analysis.xlsx](02_Test_Planning/Risk_Analysis.xlsx), [Test_Cases.xlsx](02_Test_Planning/Test_Cases.xlsx), [Traceability_Matrix.xlsx](02_Test_Planning/Traceability_Matrix.xlsx), [Test_Data](02_Test_Planning/Test_Data) |
| 04_Static_Verification | [Code_Review_Report.pdf](04_Static_Verification/Code_Review_Report.pdf), [Static_Analysis_Report.pdf](04_Static_Verification/Static_Analysis_Report.pdf) |
| 05_Dynamic_Testing | [Unit_Test_Report.pdf](05_Dynamic_Testing/Unit_Test_Report.pdf), [Integration_Test_Report.pdf](05_Dynamic_Testing/Integration_Test_Report.pdf), [System_Test_Report.pdf](05_Dynamic_Testing/System_Test_Report.pdf), [Coverage_Report](05_Dynamic_Testing/Coverage_Report) |
| 06_Validation | [UAT_Report.pdf](06_Validation/UAT_Report.pdf), [UAT sonuç formu ve kanıtlar](06_Validation/uat_sonuclari), [UAT_Paketi.md](06_Validation/UAT_Paketi.md), [kullanılabilirlik kayıtları](06_Validation/kullanilabilirlik) |
| 07_Defect_Management | [Bug_Report.xlsx](07_Defect_Management/Bug_Report.xlsx), [Change_Request.pdf](07_Defect_Management/Change_Request.pdf), [Regression_Test_Report.pdf](07_Defect_Management/Regression_Test_Report.pdf) |
| 08_Final_Assessment | [Quality_Metrics_Report.pdf](08_Final_Assessment/Quality_Metrics_Report.pdf), [VV_Summary_Report.pdf](08_Final_Assessment/VV_Summary_Report.pdf), [AI_Usage_Declaration.pdf](08_Final_Assessment/AI_Usage_Declaration.pdf), [Individual_Contributions_Ahmet.pdf](08_Final_Assessment/Individual_Contributions_Ahmet.pdf), [Individual_Contributions_Hakan.pdf](08_Final_Assessment/Individual_Contributions_Hakan.pdf) |
| .github/workflows | backend.yml, frontend.yml, guvenlik.yml, deploy.yml, performans.yml |

Her PDF'in Markdown kaynağı aynı klasörün `kaynak/` alt klasöründedir. Geliştirme kılavuzu ve yorum kararları [GELISTIRME.md](GELISTIRME.md) dosyasındadır.

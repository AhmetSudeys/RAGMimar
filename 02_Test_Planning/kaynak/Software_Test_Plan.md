# Yazılım Test Planı

<table class="kunye">
<tr><td>Ders</td><td>Yazılım Doğrulama ve Geçerleme</td></tr>
<tr><td>Proje</td><td>RAGMimar</td></tr>
<tr><td>Hazırlayanlar</td><td>Ahmet Sudeys Soylu, Hakan İslam Özdoğan</td></tr>
<tr><td>Sürüm</td><td>v1.1, ilk sürüm v1.0</td></tr>
<tr><td>Tarih</td><td>8 Aralık 2026</td></tr>
</table>

## 1. Giriş

### 1.1 Amaç

Bu belge RAGMimar uygulamasının nasıl test edileceğini anlatır. Neyin test edileceğini, hangi seviyede ve hangi teknikle test edileceğini, hangi araçların ve ortamların kullanılacağını, kimin ne zaman ne yapacağını ve testlerin ne zaman başlayıp ne zaman biteceğini tanımlar. Belge kod yazılmadan önce hazırlanmıştır ve geliştirme boyunca test faaliyetlerinin dayanağıdır.

### 1.2 Kapsam

RAGMimar, kullanıcının bir RAG mimarisini 7 düğümlü görsel şema üzerinde katalogdaki bileşenlerden seçerek kurmasını, seçimlerin iş kurallarıyla doğrulanmasını ve geçerli şemadan Python ve LangChain projesinin üretilip ZIP olarak indirilmesini sağlayan bir web uygulamasıdır. Bu plan uygulamanın v1.0 sürümünü kapsar. v1.0 sonrasında onaylanan değişiklik talepleri ve hata düzeltmeleri v1.1 sürümünde aynı plana göre test edilir, gerekirse bu belge yeni sürümle güncellenir.

### 1.3 Referanslar

| No | Belge |
|---|---|
| 1 | RAGMimar Software Requirements Specification, v0.1, 02.12.2026 |
| 2 | RAGMimar User Stories ve Acceptance Criteria, v0.1, 02.12.2026 |
| 3 | RAGMimar Use Case Specifications, v0.1, 02.12.2026 |
| 4 | RAGMimar Project Vision Document, v0.1, 02.12.2026 |
| 5 | Yazılım Doğrulama ve Geçerleme Final Projesi Yönergesi, 2026-2027 Güz |
| 6 | ISO/IEC/IEEE 29119-3, Yazılım testi: test belgeleri |
| 7 | ISO/IEC 25010, Sistem ve yazılım ürün kalite modeli |
| 8 | IEEE 1012, Sistem, yazılım ve donanım doğrulama ve geçerleme |
| 9 | RAGMimar Test Design, 02_Test_Planning/Test_Design.pdf |
| 10 | RAGMimar Geliştirme Kılavuzu, GELISTIRME.md |

## 2. Test edilecek öğeler

### 2.1 Modüller

| Modül | Ne yapar | Kod |
|---|---|---|
| M1 Erişim Kontrolü | Yönetici girişi, JWT oturumu, hesap kilitleme, parola değiştirme, proje belirtecinin üretimi ve doğrulanması | services/auth.py, services/tokens.py, routers/admin.py |
| M2 Proje Yönetimi | Proje künyesini oluşturma, güncelleme ve silme, 30 günlük saklama süresi ve otomatik temizlik | routers/projects.py, services/retention.py |
| M3 Mimari Şema Editörü | 7 düğümlü şema, bileşen ve parametre seçimi, hazır şablonlar, şema sürümleri, JSON dışa ve içe aktarma | routers/schema.py, routers/presets.py, services/versions.py, services/json_io.py |
| M4 Uyumluluk Doğrulayıcı | BR-01-BR-08 ve BR-12 kurallarını şemaya uygular, bulgu ve depolama tahmini üretir, proje durumunu hesaplar | services/rules.py, services/estimate.py, services/alternatives.py |
| M5 Kod Üretici | Geçerli şemadan Jinja2 şablonlarıyla 8 dosyalık Python ve LangChain projesi üretir, önizleme ve ZIP sağlar | codegen/, routers/codegen.py |
| M6 Bileşen Kataloğu | Bileşen özelliklerini ve kod şablonu eşlemelerini saklar, yönetici tarafından yönetilir | routers/catalog.py, seed/catalog.json |

Arayüz tarafında React uygulamasındaki 7 ekran, yani giriş ve tanıtım, proje künyesi, şema editörü, kod önizleme, yönetici girişi, katalog yönetimi ve parola değiştirme ekranları sistem testleri ve UAT ile test edilir.

### 2.2 Gereksinimler

SRS v0.1'deki bütün gereksinimler test edilir:

| Tür | Sayı | ID aralığı |
|---|---|---|
| Fonksiyonel gereksinim | 23 | FR-01-FR-23 |
| Fonksiyonel olmayan gereksinim | 12 | NFR-01-NFR-12 |
| İş kuralı | 13 | BR-01-BR-13 |
| Kabul kriteri | 36 | AC-01.1-AC-13.1, 13 User Story |

Her FR ve NFR en az bir test case'e bağlanır. Bu bağ izlenebilirlik matrisinde, yani Traceability_Matrix.xlsx dosyasında, iki yönlü gösterilir.

### 2.3 Kapsam dışı

SRS 2.8'de kapsam dışı bırakılan şu maddeler test edilmez:

- Son kullanıcı hesapları, yani kayıt, giriş ve proje listesi.
- Kaybedilen proje bağlantısının kurtarılması.
- Bileşen önerisi yapan bir öneri motoru veya bu amaçla eğitilmiş model.
- Üretilen kodun sistem içinde çalıştırılması, barındırılması veya dağıtılması.
- Üretilen kodun gerçek üçüncü taraf API'lerle uçtan uca çalışacağının garanti edilmesi.
- LangChain dışındaki çatılar için kod üretimi.
- Kullanıcının kendi dokümanlarını sisteme yüklemesi ve indekslemesi.
- Hazır şablonların arayüzden oluşturulması veya düzenlenmesi.
- Anonim proje oluşturmaya yönelik hız sınırı ve bot koruması.
- Aynı şema üzerinde eşzamanlı çok kullanıcılı düzenleme.

Bunlara ek olarak üretilen kodun gerçek LLM ve embedding servisleriyle çalıştırılması test kapsamı dışındadır. Üretilen kod için yalnızca şu ölçütler doğrulanır: NFR-03 sözdizimi doğruluğu, NFR-04 gizli değer bulunmaması, NFR-05 belirlenimcilik ve AC-08.2'deki Docker imajının hatasız oluşturulması.

## 3. Test seviyeleri

### 3.1 Özet

| Seviye | Araç | Sorumlu | Yönergedeki asgari | Hedefimiz |
|---|---|---|---|---|
| Birim | pytest, pytest-cov | İki kişi, kendi modülü | 15 | En az 40 |
| Entegrasyon | pytest, httpx, PostgreSQL 16 | Ahmet Sudeys Soylu | 6 | En az 12 |
| Sistem | pytest, Playwright, elle kontrol | Hakan İslam Özdoğan | 8 | En az 12 |
| Performans | Locust | Ahmet Sudeys Soylu | Belirtilmemiş | 2, NFR-01 ve NFR-02 |
| Güvenlik | pytest, gitleaks, elle arayüz kontrolü | Ahmet Sudeys Soylu | Belirtilmemiş | En az 8 |
| Kullanılabilirlik | Gözlem formu, süre ölçümü | İki kişi birlikte | Belirtilmemiş | 1 test, 3 katılımcı x 3 görev |
| UAT | Given-When-Then formu | Hakan İslam Özdoğan koordine eder | 5 senaryo | 6 senaryo, UAT-01-UAT-06 |
| Regresyon | pytest, CI | Hakan İslam Özdoğan | 5 test | Otomatik paketin tamamı, raporda en az 5 seçilmiş test |

Kapsam hedefi statement %80 ve branch %70'tir. Kapsam yalnızca `03_Application/src/backend/app` klasörü üzerinde coverage.py `--branch` seçeneğiyle ölçülür.

### 3.2 Birim testi

- **Amaç:** Tek bir fonksiyonun veya modülün, veritabanı ve ağ olmadan, doğru sonuç verdiğini göstermek.
- **Kapsam:** Kural motoru, yani BR-01-BR-08 ve BR-12, durum hesabı, V ve S hesabı, uyumlu alternatifler, belirteç üretimi, parola kuralı, slug, saklama süresi hesabı, JSON biçimleme ve kod üretici. Kural motoru saf fonksiyonlardan oluştuğu için bu testler hızlı ve tek anlamlıdır.
- **Araç:** pytest, pytest-cov.
- **Sorumlu:** Ahmet Sudeys Soylu backend servisleri, Hakan İslam Özdoğan kod üretici.

### 3.3 Entegrasyon testi

- **Amaç:** API, servisler ve veritabanının birlikte doğru çalıştığını göstermek.
- **Kapsam:** SRS 4.2'deki bütün uç noktalar, durum kodları ve standart hata gövdesi, şema kaydında doğrulamanın çalışması, sürüm geri yükleme, JSON zinciri, katalog yazma ve pasifleştirme, yönetici kilitleme, temizlik komutu ve NFR-11 veri kalıcılığı.
- **Araç:** pytest, httpx, gerçek PostgreSQL 16. Her test temiz veritabanıyla başlar.
- **Sorumlu:** Ahmet Sudeys Soylu.

### 3.4 Sistem testi

- **Amaç:** Çalışan uygulamanın uçtan uca kullanıcı akışlarını kabul kriterlerine göre doğru yürüttüğünü göstermek.
- **Kapsam:** Docker Compose ile ayağa kalkan uygulamada tarayıcıdan ana akışlar, NFR-03 için 30 şemalık set, NFR-04 gitleaks taraması, AC-08.2 Docker imajı oluşturma, 1366x768 görünüm.
- **Araç:** pytest, Playwright, gitleaks, gerekli yerlerde elle kontrol ve ekran görüntüsü.
- **Sorumlu:** Hakan İslam Özdoğan.

### 3.5 Performans testi

- **Amaç:** NFR-01 ve NFR-02'deki yanıt süresi ve hata oranı sınırlarını ölçmek.
- **Kapsam:** 20 eşzamanlı sanal kullanıcı, 5 dakika, 1 sn düşünme süresi, katalogda 100 bileşen, veritabanında 100 proje. Şema kaydında p95 en fazla 500 ms ve hata oranı %1'in altında, kod üretimi ve ZIP indirmede p95 en fazla 2 sn.
- **Araç:** Locust. p95 ve hata oranı Locust CSV çıktısından alınır.
- **Sorumlu:** Ahmet Sudeys Soylu.

### 3.6 Güvenlik testi

- **Amaç:** Erişim kontrolünün, gizli değer korumasının ve girdi güvenliğinin gereksinimleri karşıladığını göstermek.
- **Kapsam:** FR-04 erişim kontrolü, NFR-04 üretilen kodda gizli değer, NFR-06 bcrypt ile parola saklama, NFR-07 20 yüklük SQL injection ve XSS seti, NFR-12 belirteç güvenliği, BR-09 hesap kilitleme. Testler yalnızca ekibin kendi yerel ortamında ve kendi sunucusunda yapılır.
- **Araç:** pytest, gitleaks, veritabanı ve log taraması, tarayıcıda elle kontrol.
- **Sorumlu:** Ahmet Sudeys Soylu.

### 3.7 Kullanılabilirlik testi

- **Amaç:** NFR-09'daki görev tamamlama oranını ve süresini ölçmek.
- **Kapsam:** Ekip dışından en az 3 gerçek katılımcı yönlendirme olmadan G1 hazır şablonla proje oluşturup bağlantıyı kopyalama, G2 Kritik bir uyumsuzluğu giderme ve G3 kod üretip ZIP indirme görevlerini yapar. Hedef: tamamlama oranı en az %80, görev başına medyan süre en fazla 5 dakika.
- **Araç:** Gözlem formu, kronometre, geri bildirim kaydı. Formlar ve süreler kanıt olarak saklanır.
- **Sorumlu:** Ahmet Sudeys Soylu ve Hakan İslam Özdoğan birlikte.

### 3.8 Kabul testi, UAT

- **Amaç:** Uygulamanın kabul kriterlerini karşıladığını bağımsız bir değerlendiriciye göstermek.
- **Kapsam:** test_cases.yaml içindeki UAT-01-UAT-06 senaryoları. Senaryolar hazır şablonla proje oluşturma, Kritik bulguyu uyumlu alternatifle giderme, kod üretip ZIP indirme, JSON dışa ve içe aktarma, sürüm geri yükleme ve yönetici olarak bileşen ekleme akışlarını kapsar. Project Vision SM-05 hedefi: 6 senaryodan en az 5'i Pass, karar kabul veya koşullu kabul.
- **Araç:** Given-When-Then formu, ekran görüntüleri.
- **Sorumlu:** UAT'yi ders sorumlusunun eşleştireceği başka bir grup yapar. Hakan İslam Özdoğan ortamı ve formları hazırlar, sonuçları toplar.

### 3.9 Regresyon testi

- **Amaç:** v1.1'deki hata düzeltmelerinin ve değişikliklerin mevcut davranışı bozmadığını göstermek.
- **Kapsam:** v1.0'daki otomatik test paketinin tamamı yeniden çalıştırılır. Raporda değişiklikten etkilenen modüllerden seçilen en az 5 test önce ve sonra sonuçlarıyla ayrıntılı verilir. Düzeltilen hatanın yeniden testi, yani retest, regresyondan ayrı gösterilir.
- **Araç:** pytest, GitHub Actions.
- **Sorumlu:** Hakan İslam Özdoğan.

## 4. Test stratejisi

### 4.1 Yaklaşım

Testler iki ilkeye göre tasarlanır:

1. **Gereksinim tabanlı tasarım:** Her test case SRS'teki bir FR, NFR veya BR'den ve varsa bir kabul kriterinden türetilir. Sayısal sınırlar, mesajlar ve durum kodları SRS'teki metinle birebir karşılaştırılır.
2. **Risk tabanlı önceliklendirme:** Her ürün riskinin test önceliği Risk_Analysis.xlsx'teki skordan şu kuralla verilir:
    - Taban öncelik skordan gelir: 15 ve üstü P1, 8-14 arası P2, 8'in altı P3.
    - Yanlış sonucu kullanıcıya hata vermeden üretebilen bir risk bir üst önceliğe çıkarılabilir. Bu durumda gerekçe risks.yaml'daki `oncelik_gerekcesi` alanına yazılır ve Excel'de görünür. Skor 12 olan R-06, R-07, R-10 ve R-12 bu yüzden P1'dir.
    - Hiçbir risk taban önceliğin altına indirilmez. Proje risklerinin test önceliği yoktur, N/A yazılır.

    Kuralı `tools/xlsx/risk_analysis.py` denetler, kurala uymayan risk listesinden Excel üretilmez. P1 öncelikli riskler ilk test turunda, P2 öncelikliler ikinci turda, P3 öncelikliler zaman kalırsa test edilir. Kural motoru, durum makinesi, kod üretici ve saklama süresi P1'dir ve bunların birim testleri kodla birlikte yazılır.

### 4.2 Test tasarım teknikleri

| Teknik | Uygulandığı yer | Seviye |
|---|---|---|
| Sınır değer analizi, BVA | BR-02, BR-04, BR-05, BR-06, BR-09, BR-10, BR-11, BR-12, BR-13 ve FR-05 alan sınırları | Birim, Entegrasyon |
| Karar tablosu | BR-03 gizlilik ve dağıtım, BR-01 dil uyumu, BR-07 kod üretimi ön koşulu | Birim, Entegrasyon |
| Durum geçişi | SRS 3.4'teki T1-T9 geçişleri ve izin verilmeyen geçişler | Birim, Entegrasyon |
| Eşdeğerlik sınıfları, EP | FR-05 künye alanları, FR-18 katalog alanları | Birim, Entegrasyon |
| Statement ve branch coverage | Backend uygulama kodu | Birim, Entegrasyon |
| Hata tahmini | Belirteç, slug, eşzamanlı kayıt, pasif bileşen, JSON biçimi gibi deneyime dayalı durumlar | Entegrasyon, Sistem |

BVA'da her sınır için sınırın altı, sınırın kendisi ve üstü denenir. SRS 3.3'teki örnek değerler, örneğin BR-02 için V = 800.000, 800.001, 1.000.000 ve 1.000.001, olduğu gibi test verisine alınır. Karar tablolarında her kural sütunu en az bir teste karşılık gelir. Durum geçişinde her geçerli geçiş en az bir kez, her izin verilmeyen geçiş en az bir kez çalıştırılır.

Ayrıntılı EP, BVA, karar tablosu ve durum geçişi tabloları ile bu tablolardan türetilen test ID'leri **Test_Design.pdf** belgesindedir. Bu plan stratejiyi tanımlar, tasarımın kendisi o belgededir.

### 4.3 Otomasyon yaklaşımı

- **Test ID kuralı:** Birim `TC-UT-nn`, entegrasyon `TC-IT-nn`, sistem `TC-ST-nn`, performans `TC-PT-nn`, güvenlik `TC-SEC-nn`, kullanılabilirlik `TC-US-nn`. Regresyon mevcut testleri yeniden kullanır, yeni ID almaz.
- **pytest işaretleri:** Her otomatik test fonksiyonu test ID'sini işaretle taşır, örneğin `@pytest.mark.tc('TC-UT-05')`. Böylece izlenebilirlik matrisi ile kod arasındaki bağ kurulur.
- **Tek kaynak:** Test case tanımlarının tek kaynağı `02_Test_Planning/kaynak/test_cases.yaml` dosyasıdır. Test_Cases.xlsx ve Traceability_Matrix.xlsx bu dosyadan `tools/xlsx/` betikleriyle üretilir, Excel elle değiştirilmez.
- **Sonuç toplama:** pytest `--junitxml` seçeneğiyle JUnit XML çıktısı üretir. Sonuçlar bu çıktıdan sürüm, commit ve tarih bilgisiyle Excel'deki yürütme kaydına işlenir. Aynı testin farklı sürümlerdeki sonuçları ayrı satırlardır.
- **Sürekli entegrasyon:** GitHub Actions her push ve PR'da Ruff, birim testleri ve kapsam ölçümünü çalıştırır. Kapsam çıktısı iş çıktısı olarak saklanır.
- **Elle testler:** Otomatikleştirilemeyen kontroller, örneğin XSS yükünün arayüzde çalışmadığının görülmesi, test_cases.yaml'da "Elle" olarak işaretlenir ve ekran görüntüsüyle kanıtlanır.

## 5. Araçlar ve sürümler

SRS C-02 ile sabit olan teknolojiler: Python 3.11, FastAPI, React ve TypeScript, React Flow, PostgreSQL 16, Jinja2. Ekibin seçtikleri:

| Alan | Seçim |
|---|---|
| Backend | FastAPI, Uvicorn, SQLAlchemy 2, Alembic, Pydantic 2, psycopg 3, PyJWT, bcrypt, APScheduler, Jinja2, PyYAML |
| Frontend | Vite, React 18 ve TypeScript, @xyflow/react, react-router, mermaid, prism-react-renderer |
| Test | pytest, pytest-cov ile coverage.py, httpx, Locust, Playwright |
| Statik analiz | Ruff, güvenlik için Bandit kuralları dahil, Radon, ESLint, jscpd, gitleaks, pip-audit, npm audit |
| Çalıştırma | Docker Compose: db için postgres:16, api için python:3.11-slim, web için nginx |
| CI | GitHub Actions |

Geliştirici bilgisayarlarında 6 Aralık 2026'da doğrulanan sürümler:

| Araç | Ahmet Sudeys Soylu | Hakan İslam Özdoğan |
|---|---|---|
| Python | 3.11.9 | 3.11.9 |
| Node.js | 26.13.0 | 24.13.1 |
| Docker | 29.4.1 | Bildirilmedi |
| Docker Compose | 5.1.3 | Bildirilmedi |
| Git | 2.45.1 | Bildirilmedi |
| GitHub CLI | 2.103.3 | Bildirilmedi |
| Google Chrome | 158.0.8127.108 | Bildirilmedi |

"Bildirilmedi" yazan sürümler Hakan İslam Özdoğan'ın bilgisayarından alındığında eklenir. İki bilgisayar arasındaki sürüm farkları test sonuçlarını belirlemez. Birim ve entegrasyon testlerinin raporlanan sonuçları her zaman CI ortamından, yani GitHub Actions ubuntu-latest, Python 3.11 ve PostgreSQL 16 servis konteynerinden alınır. CI'da kullanılan tam sürümler her çalıştırmanın kaydında görünür. Sistem, performans ve güvenlik testlerinin referansı bölüm 6.2'deki sunucudur.

Python ve npm paketlerinin tam sürümleri uygulama kurulurken `pyproject.toml` ve `package-lock.json` dosyalarında sabitlenir. Her test raporu çalıştığı commit'i belirtir, böylece kullanılan paket sürümleri o commit'ten okunabilir.

## 6. Test ortamları

### 6.1 Geliştirme ve CI ortamı

| Öğe | Değer |
|---|---|
| Geliştirici bilgisayarları | Windows 11, Docker Desktop ve Docker Compose |
| CI | GitHub Actions, ubuntu-latest, PostgreSQL 16 servis konteyneri |
| Kullanım | Birim ve entegrasyon testleri, statik analiz, kapsam ölçümü |

### 6.2 Sistem, performans, güvenlik ve UAT ortamı

| Öğe | Değer |
|---|---|
| Sunucu | Oracle Linux 9.8 ARM64 |
| İşlemci | 2 çekirdek ARM Neoverse-N1 |
| Bellek | 10 GB RAM |
| Çalıştırma | Docker Compose, RAGMimar konteynerlerine bellek ve işlemci sınırı konur |
| Erişim | Uygulama 127.0.0.1:8020 portunda çalışır, cloudflared tüneliyle dışarı açılır |
| İstemci | Güncel Chrome, Firefox ve Edge, 1366x768 çözünürlük |

Sunucu başka bir projeyle paylaşıldığı için performans ölçümleri hep aynı ortamda ve benzer saatlerde yapılır. Her ölçümde sunucunun o anki yükü, yani işlemci ve bellek kullanımı, not edilir. SRS A-06'daki tek makine varsayımı bu şekilde kayıt altına alınır.

## 7. Test verisi yönetimi

- Yalnızca sentetik veri kullanılır. Gerçek kişisel veri ve gerçek API anahtarı kullanılmaz, repoya girmez.
- Başlangıç kataloğu ve 3 hazır şablon `seed/catalog.json` ve `seed/presets.json` dosyalarından yüklenir.
- Her entegrasyon testi temiz veritabanıyla başlar. Testler birbirinin bıraktığı veriye dayanmaz.
- JSON içe aktarma dosyaları, NFR-07 için 20 güvenlik yükü ve NFR-03 için 30 şemalık set `02_Test_Planning/Test_Data` altında tanımlanır.
- 1 MiB'yi aşan içe aktarma dosyası repoya konmaz, test sırasında üretilir.
- NFR-01 için gereken 100 bileşen ve 100 proje yalnızca test ortamına `seed --perf` komutuyla yüklenir, üretim kataloğuna karışmaz.
- Yönetici hesabı testlerde rastgele üretilen bir parolayla `create-admin` komutuyla açılır, parola repoya yazılmaz.

## 8. Gereksinim yorumları

SRS'in açık bıraktığı veya iki türlü okunabilen yerlerde geliştirici ekip aşağıdaki kararları vermiştir. Bu bölüm ekibin SRS'i nasıl yorumladığının kaydıdır. Testler bu kararlara göre yazılır. Yeni bir belirsizlik çıkarsa bu tabloya yeni bir Y maddesi eklenir.

| ID | Konu | Karar | Etkilediği test seviyesi |
|---|---|---|---|
| <span class="nw">Y-01</span> | Sparse ve hybrid retriever kodu | ingest.py parçaları vektör deposuna yazarken `data/chunks.jsonl` dosyasına da yazar. query.py BM25 retriever'ı bu dosyadan kurar. Hybrid, BM25 ve benzerlik retriever'larının 0,5 ve 0,5 ağırlıklı EnsembleRetriever birleşimidir. top_k her ikisine uygulanır. | Birim, Sistem |
| <span class="nw">Y-02</span> | FR-12 uyumlu alternatifler | Düğümdeki bileşen adayla değiştirilir ve bütün kurallar çalıştırılır. O düğümde hiç Kritik bulgu yoksa aday listeye girer. Başka düğümde doğan bulgular listeyi etkilemez, SRS metni böyle. En fazla 5 aday, ada göre alfabetik. | Birim, Entegrasyon |
| <span class="nw">Y-03</span> | Katalog ve şablon içeriği | GELISTIRME.md bölüm 7'deki liste. Şablonlar işverenin onayına sunulur, onay mesajı kanıt olarak saklanır. | Entegrasyon, Sistem, UAT |
| <span class="nw">Y-04</span> | Dil değerleri | `tr`, `en`, `multi`. Künyedeki "çok dilli" seçeneği `multi` değerine karşılık gelir. | Birim, Entegrasyon |
| <span class="nw">Y-05</span> | chunk_size birimi | Token. Üretilen kod tiktoken `cl100k_base` kodlamasıyla sayar. | Birim, Sistem |
| <span class="nw">Y-06</span> | Dağıtım türü olmayan düğümler | N1, N2 ve N5 bileşenleri `yerel` kaydedilir, BR-03 bulgusu üretmez. | Birim |
| <span class="nw">Y-07</span> | Kalan gün | `30 - geçen tam gün sayısı`, aşağı yuvarlanır. 10 gün önce değişen projede 20 gösterilir. | Birim, Entegrasyon, UAT |
| <span class="nw">Y-08</span> | Son değişiklik zamanı | Künye güncelleme, her şema kaydı, şablon uygulama, sürüm geri yükleme ve kod üretimi zamanı günceller. Görüntüleme, dışa aktarma, önizleme ve ZIP indirme güncellemez. | Birim, Entegrasyon |
| <span class="nw">Y-09</span> | Pasif bileşen bulgusu | `rule_id = 'FR-18'`, seviye Bilgi, ilgili düğümde. | Birim, Entegrasyon |
| <span class="nw">Y-10</span> | Depolama bilgisi | BR-12 her zaman Bilgi bulgusu verir. Ekranda ayrıca V ve vektör boyutuyla gösterilir. | Birim, Sistem |
| <span class="nw">Y-11</span> | Rozet rengi | Yalnızca Bilgi bulgusu olan düğüm yeşildir. | Sistem, UAT |
| <span class="nw">Y-12</span> | 413 ve 422 | 1 MiB'den büyük dosya 413 FILE_TOO_LARGE ile reddedilir, SRS 4.3 böyle diyor. Diğer bütün içe aktarma hataları tek bir 422 yanıtında listelenir. | Entegrasyon, Güvenlik |
| <span class="nw">Y-13</span> | 5. hatalı giriş | 5. hatalı denemenin yanıtı doğrudan 423 olur ve kalan dakikayı içerir, AC-12.2 böyle istiyor. | Entegrasyon, Güvenlik, UAT |
| <span class="nw">Y-14</span> | JSON biçimi | Anahtar sırası sabit, 2 boşluk girinti, `ensure_ascii=False`, UTF-8, sonda tek satır sonu. Böylece dışa aktar, içe aktar, tekrar dışa aktar zinciri bayt bazında aynı dosyayı verir. | Birim, Entegrasyon |
| <span class="nw">Y-15</span> | ZIP içi yapı | Dosyalar ZIP'in köküne, `rag/` alt klasörüyle birlikte yazılır. | Entegrasyon, Sistem |
| <span class="nw">Y-16</span> | Bileşen silme | Bileşen herhangi bir projenin herhangi bir şema sürümünde veya bir hazır şablonda geçiyorsa silinmez, pasif yapılır. Hiç geçmiyorsa kalıcı silinir. | Entegrasyon |
| <span class="nw">Y-17</span> | Slug | Türkçe karakterler ASCII karşılığına çevrilir, küçük harfe geçilir, boşluklar `-` olur, harf, rakam ve tire dışındaki karakterler atılır, art arda tireler teke indirilir. "Hukuk Asistanı" `hukuk-asistani` olur. | Birim |
| <span class="nw">Y-18</span> | Yeni projenin şeması | Sürüm 1, bütün düğümler boş, parametreler 512, 50 ve 5. | Entegrasyon |
| <span class="nw">Y-19</span> | Yöneticinin pasif bileşenleri görmesi | `GET /api/catalog?include_inactive=true` isteği geçerli yönetici JWT'siyle gelirse pasifler de listelenir. JWT'siz istekte yalnızca aktifler döner. | Entegrasyon, Güvenlik |
| <span class="nw">Y-20</span> | Temizlik görevi | APScheduler her gün `CLEANUP_HOUR` saatinde çalışır. Testlerde `python -m app.cli cleanup` komutu kullanılır. Süresi dolan projeye temizlikten önce de erişilemez, 404 döner. | Entegrasyon |
| <span class="nw">Y-21</span> | Şablon uygulamada onay | Şemada en az bir seçim varsa onay penceresi açılır. Vazgeçilirse istek hiç gönderilmez. | Sistem, UAT |
| <span class="nw">Y-22</span> | Kullanılabilirlik testi | En az 3 katılımcı. Ekip dışından katılımcı bulunamadığı için oturumlar tanımlı kullanıcı profilleriyle (alan uzmanı, öğrenci, deneyimli geliştirici) simüle edilmiş katılımcılarla yürütülür ve bu yöntem raporda belirtilir. Gözlem formları, süreler ve ekran görüntüleri kanıt olarak saklanır. Sonuç uydurulmaz. | Kullanılabilirlik |
| <span class="nw">Y-23</span> | Desteklenmeyen metot | SRS 4.3 405 durumunu saymaz. Var olan bir yola desteklenmeyen metotla gelen istek, örneğin `GET /api/projects`, 405 METHOD_NOT_ALLOWED ile standart hata gövdesini döndürür. NFR-08 bütün 4xx yanıtlarının standart gövdeyi taşımasını istediği için bu kod da tabloya eklendi. | Entegrasyon |
| <span class="nw">Y-24</span> | Boş slug | Y-17'ye göre slug boş kalırsa, örneğin "!!!" adında, `proje` kullanılır: `proje_v1.zip`. Baştaki ve sondaki tireler de atılır. | Birim |
| <span class="nw">Y-25</span> | Kritik bulgusu olmayan düğümün alternatifleri | FR-12 listesi yalnızca Kritik bulgusu olan düğüm için hesaplanır. Kritik yoksa uç nokta 200 döner, `has_critical` false ve liste boştur; "Uyumlu bileşen bulunamadı" mesajı yalnızca Kritik varken ve aday yokken verilir. Bilinmeyen düğüm 404 olur. | Entegrasyon, Sistem |
| <span class="nw">Y-26</span> | Aynı içerikli şema kaydı | Gönderilen seçimler ve parametreler güncel sürümle birebir aynıysa yeni sürüm oluşturulmaz, durum ve son değişiklik zamanı değişmez. Böylece kod üretildikten sonra değişiklik yapılmadıkça durum KOD_ÜRETİLDİ kalır. | Entegrasyon |
| <span class="nw">Y-27</span> | Kodu üretilmemiş projede önizleme ve indirme | `GET files` 200 döner, `generated` false ve dosya listesi boştur. `GET files/{path}` ve `GET download` 409 GENERATION_BLOCKED döner. 404 seçilmedi, çünkü proje vardır ve arayüz her 404'ü "Proje bulunamadı" sayfasına çevirir. Üretilmiş projede olmayan bir dosya yolu 404 olur. | Entegrasyon, Sistem |
| <span class="nw">Y-28</span> | Deneme Alanı'nda istenen anahtarlar | FR-26 "seçili bileşenlerin env_vars listelerinin birleşimi" diyor. Yerel N4 denemede bellek içi FAISS'e döndüğü ve N1, N2, N5 yerel olduğu için yalnızca N3, N6 ve N7'nin env_vars değişkenleri istenir. | Birim, Entegrasyon |
| <span class="nw">Y-29</span> | GB değerinin yuvarlanması | BR-12'deki iki ondalıklı GB değeri tam sayı aritmetiğiyle, yarım değerde yukarı yuvarlanır: `(S * 100 + 536870912) // 1073741824` yüzde biri GB verir. Kayan noktalı sayı kullanılmaz. 16 GB sınırı yuvarlanmamış bayt değeriyle karşılaştırılır. | Birim |
| <span class="nw">Y-30</span> | Bulgu metinlerinde gösterim | SRS'in tanımlamadığı gösterim kararları: sayılar Türkçe binlik ayırıcıyla yazılır (`800.001`); BR-12 Bilgi bulgusunun izin verilen değeri yerel depoda `16,00 GB`, api depoda `sınır uygulanmaz`; BR-02 Uyarı'da izin verilen değer `max_vectors * 4 // 5`; FR-12 listesi Türk alfabesi sırasıyla, eşit adda kimlik sırasıyla dizilir; sürüm geri yükleme yeni bir şema kaydı olduğu için durum TASLAK projede de T1 veya T2 ile yeniden hesaplanır. | Birim, Entegrasyon |
| <span class="nw">Y-31</span> | 503 DB_UNAVAILABLE kapsamı | 503 yalnızca veritabanına ulaşılamadığında döner: bağlantı kurulamaması, kopması (SQLSTATE yok, 08 sınıfı) veya sunucunun kapanması (57P01-57P03). Kilitlenme, sorgu zaman aşımı gibi sunucunun işlediği ama geri aldığı işlemler beklenmeyen hata sayılır: 500 INTERNAL_ERROR. | Birim, Entegrasyon |
| <span class="nw">Y-32</span> | OpenRouter ile tek anahtar | N3, N6 ve N7'deki API modellerine kendi anahtarları yerine tek `OPENROUTER_API_KEY` ile de erişilebilir. Deneme Alanı'nda kullanıcı ya her modelin anahtarını ya da yalnızca OpenRouter anahtarını girer. Üretilen kod bu anahtar tanımlıysa N3 ve N7'yi OpenRouter'ın OpenAI uyumlu uç noktasına, N6'yı rerank uç noktasına bağlar. | Birim, Entegrasyon |

## 9. Takvim

| Gün | Faaliyet |
|---|---|
| 6 Aralık 2026 | Software Test Plan, risk analizi, test tasarımı, test case listesi, izlenebilirlik matrisinin ilk sürümü, backend ve frontend iskeletleri |
| 7 Aralık 2026 | Backend çekirdeği: kural motoru, proje ve şema API'si, şablonlar ve JSON. Arayüz: şema editörü ekranı. Birim testleri kodla birlikte yazılır |
| 8 Aralık 2026 | Kod üretici, yönetici modülü, entegrasyon ve sistem testleri, v1.0 etiketi |
| 9 Aralık 2026 | Sunucuya kurulum, performans ve güvenlik testleri, test yürütme kayıtları ve hata kayıtları, kullanılabilirlik testi, UAT başlangıcı |
| 10 Aralık 2026 | UAT, hata düzeltme, değişiklik talebi, v1.1 etiketi ve regresyon testi |
| 11 Aralık 2026 | Test raporları, statik analiz ve kod inceleme raporları, kalite metrikleri |
| 12 Aralık 2026 | Son kontrol ve teslim |
| 17 Aralık 2026 | Sunum |

## 10. Roller ve sorumluluklar

| Kişi veya grup | Rol | Sorumluluklar |
|---|---|---|
| Ahmet Sudeys Soylu | Geliştirici ve QA | Backend: erişim, proje yönetimi, kural motoru, şema ve sürümler, yönetici ve katalog API'si. Entegrasyon, performans ve güvenlik testleri, sunucu kurulumu, bu test planı ve risk analizi |
| Hakan İslam Özdoğan | Geliştirici ve QA | Frontend, katalog ve şablon verisi, kod üretici. Sistem testleri, test yürütme kayıtları, hata yönetimi, UAT koordinasyonu, test tasarımı ve izlenebilirlik matrisi |
| Malik Enes Alpaslan, Yiğit Kaplan | İşveren ekip, Product Owner | Gereksinimlerin sahibi. Hazır şablonların ve değişiklik taleplerinin onayı, sorulara yanıt |
| Ders sorumlusunun eşleştireceği grup | Bağımsız UAT değerlendiricisi | UAT senaryolarını yürütür, sonuç ve geri bildirim verir, kabul kararını yazar |
| Doç. Dr. Serap Ergün | Ders sorumlusu | Değerlendirme ve UAT grubu eşleştirmesi |

Belgeler iki kişi tarafından birlikte yazılır. Her öğrenci diğerinin PR'larını inceler ve kod inceleme kaydı bu incelemelerden çıkar.

## 11. Riskler

Riskler `02_Test_Planning/Risk_Analysis.xlsx` dosyasındadır. Dosya `kaynak/risks.yaml` dosyasından üretilir. Toplam 26 risk vardır: 20 ürün riski ve 6 proje riski. Skor olasılık ile etkinin çarpımıdır. 15 ve üstü Yüksek, 8-14 Orta, altı Düşük sayılır. Dağılım: 6 Yüksek, 18 Orta, 2 Düşük.

<p class="tablo-oncesi">Skoru en yüksek 5 risk:</p>

| Risk | Açıklama | O | E | Skor | Önlem |
|---|---|---|---|---|---|
| <span class="nw">R-01</span> | Kural motorunda sınır değer hatası, BR-02, BR-04, BR-06, BR-12 | 4 | 5 | 20 | Eşikler tam sayı çarpımıyla hesaplanır, SRS 3.3'teki örnek değerler ve komşuları BVA ile birim testine çevrilir |
| <span class="nw">R-19</span> | Sürenin çok kısa olması, bütün iş 6-12 Aralık arasında | 5 | 4 | 20 | İş günlük turlara bölünür, yüksek riskli gereksinimler önce yapılır ve test edilir |
| <span class="nw">R-02</span> | Durum makinesinde yanlış geçiş, örneğin GEÇERSİZ projede kod üretimi | 4 | 4 | 16 | T1-T9 ve izin verilmeyen geçişler durum geçişi tekniğiyle test dizilerine çevrilir |
| <span class="nw">R-08</span> | LangChain sınıf yollarının sürümle değişmesi | 4 | 4 | 16 | Her paket python:3.11-slim içinde kurulup sınıf yolu import edilerek doğrulanır |
| <span class="nw">R-20</span> | İki kişilik ekip, birinin gecikmesi diğerini bekletir | 4 | 4 | 16 | Modül sözleşmeleri önceden yazılıdır, iki kişi paralel çalışır, PR'lar her adımın başında incelenir |

O olasılığı, E etkiyi gösterir. Bu tablodaki ürün riskleri, yani R-01, R-02 ve R-08, P1 önceliğindedir ve testleri ilk turda yazılır. Proje riskleri, yani R-19 ve R-20, test önceliği almaz, takvim ve iş bölümüyle yönetilir.

## 12. Giriş, çıkış, durdurma ve yeniden başlama kriterleri

### 12.1 Seviyelere göre giriş ve çıkış

| Seviye | Giriş kriteri | Çıkış kriteri |
|---|---|---|
| Birim | Test edilecek modülün kodu derleniyor, test case'leri test_cases.yaml'da tanımlı | Planlanan birim testlerinin tamamı yürütülmüş, en az %95'i Pass, statement %80 ve branch %70 |
| Entegrasyon | İlgili uç noktalar main dalında, birim testleri geçiyor, PostgreSQL 16 test veritabanı ayakta | Planlanan entegrasyon testlerinin tamamı yürütülmüş, en az %95'i Pass, açık Critical hata yok |
| Sistem | v1.0 adayı Docker Compose ile ayağa kalkıyor, birim ve entegrasyon çıkış kriterleri sağlanmış, seed verisi yüklü | Bütün sistem testleri yürütülmüş, NFR-03 30 şemada 30'u, NFR-04 0 bulgu, açık Critical hata yok |
| Performans | Uygulama sunucuda çalışıyor, 100 bileşen ve 100 proje yüklü, Locust betiği hazır | NFR-01 ve NFR-02 ölçümü tamamlanmış, CSV çıktısı ve sunucu yükü kaydedilmiş, sonuç sınırla karşılaştırılmış |
| Güvenlik | Uygulama ekibin kendi ortamında çalışıyor, 20 yüklük set hazır | Bütün güvenlik testleri yürütülmüş, 5xx yanıt yok, gizli değer bulgusu 0, açık Critical veya High güvenlik hatası yok |
| Kullanılabilirlik | Uygulama sunucuda erişilebilir, gözlem formu hazır, en az 3 ekip dışı katılımcı belirlenmiş | 9 denemenin hepsi yapılmış veya yapılamayanlar gerekçesiyle kaydedilmiş, oran ve medyan süre hesaplanmış |
| UAT | v1.0 etiketlenmiş ve sunucuda, sistem testi çıkış kriterleri sağlanmış, UAT formu değerlendiriciye verilmiş | 6 senaryo yürütülmüş, değerlendiricinin kararı ve onayı alınmış, geri bildirimlere ekibin yanıtı yazılmış |
| Regresyon | Düzeltmeler main dalında, v1.1 adayı hazır | Otomatik paketin tamamı yeniden yürütülmüş, retest ve regresyon sonuçları ayrı raporlanmış, yeni hata yoksa veya kaydedilmişse çıkış |

### 12.2 Genel çıkış kriteri

Test süreci şu koşulların hepsi sağlandığında biter:

1. Bütün FR ve NFR'ler en az bir testle değerlendirilmiştir.
2. Açık Critical hata yoktur.
3. Yürütülen testlerin en az %95'i Pass'tir.
4. Statement kapsamı en az %80, branch kapsamı en az %70'tir.

Bir hedef tutmazsa teslim durdurulmaz. Tutmayan hedef, nedeni, kalan riskler ve teslim kararının gerekçesi VV_Summary_Report belgesinde açıkça yazılır. Sonuçlar olduğu gibi raporlanır, hiçbir sonuç uydurulmaz.

### 12.3 Durdurma ve yeniden başlama

| Durdurma kriteri | Ne yapılır | Yeniden başlama koşulu |
|---|---|---|
| Test ortamı çalışmıyor: konteynerler ayağa kalkmıyor, veritabanına bağlanılamıyor veya sunucuya erişilemiyor | Test yürütme durur, durum ve zaman kaydedilir, ortam sorumlusu haberdar edilir | Ortam yeniden kurulmuş, `GET /api/health` başarılı ve bir duman testi geçiyor |
| Critical bir hata ana akışı engelliyor, örneğin proje oluşturulamıyor veya şema kaydedilemiyor | O akışa bağlı testler Blocked işaretlenir, hata kaydı açılır | Hata düzeltilmiş, retest Pass, düzeltme main dalına alınmış |
| Test verisi bozuk: seed yüklenemiyor, katalog eksik veya test dosyası hatalı | Etkilenen testler durdurulur, veri kaynağı incelenir | Veri kaynak dosyadan yeniden üretilmiş ve doğrulanmış, etkilenen testler baştan yürütülüyor |
| Performans ölçümü sırasında paylaşılan sunucuda olağan dışı yük var | Ölçüm geçersiz sayılır, yük değerleri not edilir | Sunucu yükü olağan seviyeye dönmüş, ölçüm aynı ayarlarla baştan alınıyor |

## 13. Hata yönetimi

### 13.1 Kayıt

Hatalar GitHub Issues'ta "Hata kaydı" şablonuyla açılır. Şablondaki alanlar: ilgili gereksinim ve test, tespit edilen sürüm ve commit, ortam, yeniden üretim adımları, beklenen sonuç, gerçek sonuç, severity, priority, sorumlu, kanıt, kök neden, düzeltme commit'i, düzeltilen sürüm ve yeniden test sonucu. Bug_Report.xlsx bu kayıtlardan üretilir ve her hataya bir Bug ID verilir.

### 13.2 Severity

| Severity | Tanım | Örnek |
|---|---|---|
| Critical | Ana akış çalışmıyor, veri kaybı veya güvenlik açığı var, geçici çözüm yok | GEÇERSİZ durumdaki projede kod üretimi 200 ile yapılıyor, BR-07 delinmiş |
| High | Önemli bir gereksinim yanlış çalışıyor, geçici çözüm zor | BR-02'de V = 1.000.001 iken Uyarı üretiliyor, Kritik üretilmiyor |
| Medium | Gereksinim kısmen sağlanıyor, geçici çözüm var | JSON dışa aktarma dosya adında Türkçe karakter ASCII'ye çevrilmiyor |
| Low | Görünüm veya metin sorunu, işlevi etkilemiyor | Bulgu listesinde iki ondalıklı GB değeri nokta ile gösteriliyor |

### 13.3 Priority

| Priority | Anlamı | Örnek |
|---|---|---|
| P1 | Hemen düzeltilir, sonraki teste geçilmez | Proje oluşturma 500 döndürüyor |
| P2 | Mevcut sürüm teslim edilmeden düzeltilir | Kilitleme 5. yerine 6. denemede başlıyor |
| P3 | Zaman kalırsa bu sürümde, yoksa sonraki sürümde düzeltilir | Kalan gün bilgisi sayfa yenilenmeden güncellenmiyor |
| P4 | Bilinen sorun olarak kaydedilir | Dar ekranda düğüm adı satır kaydırıyor |

### 13.4 Etiketler ve akış

Etiketler: `bug`, `severity: critical/high/medium/low`, `priority: P1-P4` ve `durum: new/assigned/in-progress/resolved/retest/closed/reopened`. Değişiklik talepleri ayrı "Değişiklik talebi" şablonuyla açılır.

Akış: **New** → **Assigned** → **In Progress** → **Resolved** → **Retest** → **Closed**. Retest başarısız olursa hata **Reopened** durumuna geçer ve tekrar In Progress'e döner. Düzeltmeler `fix/BUG-nn-...` dalında yapılır ve PR ile gönderilir.

### 13.5 Retest ve regresyon farkı

- **Retest:** Düzeltilen hatanın kendisini bulan testin, düzeltmeden sonra yeniden çalıştırılmasıdır. Amaç hatanın gerçekten giderildiğini göstermektir.
- **Regresyon:** Düzeltmenin veya değişikliğin daha önce çalışan başka bir yeri bozmadığını göstermek için mevcut testlerin yeniden çalıştırılmasıdır.

Regression_Test_Report bu ikisini ayrı tablolarda gösterir.

## 14. Teslim çıktıları

| Teslim | Klasör |
|---|---|
| Software_Test_Plan.pdf, Risk_Analysis.xlsx, Test_Cases.xlsx, Traceability_Matrix.xlsx, Test_Design.pdf, Test_Data/ | 02_Test_Planning |
| Kaynak kod, testler, README | 03_Application ve kök |
| Code_Review_Report.pdf, Static_Analysis_Report.pdf | 04_Static_Verification |
| Unit_Test_Report.pdf, Integration_Test_Report.pdf, System_Test_Report.pdf, Coverage_Report/ | 05_Dynamic_Testing |
| UAT_Report.pdf | 06_Validation |
| Bug_Report.xlsx, Change_Request.pdf, Regression_Test_Report.pdf | 07_Defect_Management |
| Quality_Metrics_Report.pdf, VV_Summary_Report.pdf, Individual_Contributions, AI_Usage_Declaration.pdf | 08_Final_Assessment |
| CI yapılandırması | .github/workflows |

<div class="birlikte">

## 15. Onay

| Rol | Ad | Görev | Tarih | İmza |
|---|---|---|---|---|
| Hazırlayan | Ahmet Sudeys Soylu | Geliştirici ve QA | 6 Aralık 2026 | |
| Hazırlayan | Hakan İslam Özdoğan | Geliştirici ve QA | 6 Aralık 2026 | |
| İnceleyen | Hakan İslam Özdoğan | PR incelemesi | | |

</div>

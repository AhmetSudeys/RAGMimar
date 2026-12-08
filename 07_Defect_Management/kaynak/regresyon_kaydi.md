# Retest ve regresyon kaydı

RAGMimar

Hazırlayanlar: Ahmet Sudeys Soylu, Hakan İslam Özdoğan

Sürüm: v1.0 ile v1.1 adayı, 7 Aralık 2026

Bu dosya ham kayıttır. Regression_Test_Report bu kayıttan yazılacak.

## 1. Karşılaştırılan sürümler

| Sürüm | Commit | Kayıt |
|---|---|---|
| v1.0 | 4cd4133 (etiket v1.0) | `05_Dynamic_Testing/sonuclar/v1.0/`, `02_Test_Planning/kaynak/elle_sonuclar_v1.0.yaml` |
| v1.1 adayı | d767802 (etiket v1.1-aday) | `05_Dynamic_Testing/sonuclar/v1.1-aday/`, `02_Test_Planning/kaynak/elle_sonuclar_v1.1-aday.yaml` |

Her iki sürümün satırları `02_Test_Planning/kaynak/yurutme_kaydi.yaml` dosyasında ayrı durur; Test_Cases.xlsx ve Traceability_Matrix.xlsx bu kayıttan üretildi.

Ortam: yerel Docker Compose (Windows 11, Docker Desktop), `DENEME_SAGLAYICI=sahte`, Python 3.11, pytest, Playwright 1.65.3 ve Chromium. Yönetici testleri için her çalıştırmada geçici yerel hesaplar açıldı, bilgileri repoya yazılmadı.

## 2. v1.0'dan sonra giren değişiklikler

| PR | Değişiklik | Etkilenen yer |
|---|---|---|
| #30 | CR-01 Deneme Alanı backend (FR-24-FR-28, BR-14, BR-15, NFR-13) | routers/deneme.py, services/deneme/, main.py, config.py, errors.py, requirements.txt |
| #31 | CR-01 Deneme Alanı arayüzü; nginx gövde sınırı 2m'den 12m'ye | Şema editörü, yeni sayfa, nginx.conf, docker-compose.yml |
| #32 | BUG-06: README başlığında proje adındaki satır sonları | codegen/generator.py, README.md.j2 |
| #33 | BUG-05: torch CPU kaynağından kuruluyor | codegen/generator.py, Dockerfile.j2, README.md.j2 |
| #34 | Yapay zeka destekli kullanılabilirlik ön değerlendirmesi | Yalnızca belge |
| #36 | BUG-07: nginx 413 yanıtında standart hata gövdesi | nginx.conf |
| #38 | BUG-08: nginx api adını her istekte yeniden çözüyor | nginx.conf |

## 3. Retest

Her hata için, hatayı ilk gösteren test güncel adayda yeniden çalıştırıldı.

| Hata | Issue | Test | İlk sonuç | v1.1 adayı | Not |
|---|---|---|---|---|---|
| BUG-05 | #21 | TC-ST-20 | Fail (v1.0, 4cd4133): yerel şablonda CUDA'lı torch, disk doldu | Pass | Üç şablon derlendi, 659 sn; yerel imajda torch 2.15.0+cpu, nvidia paketi 0. Birim testi TC-UT-99 eklendi. |
| BUG-06 | #24 | TC-SEC-05 | v1.0'da Pass, ama test XSS-09'da diyagram beklemiyordu; hata geliştirme sırasında elle görüldü | Pass | Test güçlendirildi: 9 yükün hepsinde tek mermaid diyagramı çiziliyor. Birim testi TC-UT-68'e eklendi. |
| BUG-07 | #35 | TC-ST-09 (`test_nginx_siniri_ustu_standart_govde`) | Fail (aday 7e4374b): 13 MiB istekte text/html 413 | Pass | Kanıt: `05_Dynamic_Testing/kanit/br13_nginx_govde_siniri_v1.1.txt`. |
| BUG-08 | #37 | TC-IT-30 | Fail (aday 7311826): restart sonrası nginx 502 | Pass | Kesin yeniden üretim ve düzeltme sonrası kayıt: `bug08_yeniden_uretim.txt`, `bug08_duzeltme_sonrasi.txt`. |

BUG-01-BUG-04 v1.0 öncesinde kapatıldı ve bu turda ayrıca retest edilmedi. Arayüz akışlarını kapsayan 24 sistem testi tam pakette yeniden geçti.

## 4. Regresyon

Seçilen testler ve gerekçeleri. "Önce" sütunu v1.0 etiketinde (4cd4133) yapılan ve `yurutme_kaydi.yaml`'a işlenen çalıştırmadır; v1.0 bu turda yeniden çalıştırılmadı. "Sonra" sütunu v1.1 adayındaki çalıştırmadır.

| Test | Gereksinim | Gerekçe | Önce (v1.0) | Sonra (v1.1 adayı) |
|---|---|---|---|---|
| TC-IT-03 | FR-04 | `/api/p/{belirteç}` altına deneme uç noktaları eklendi; geçersiz belirteçte aynı 404 korunmalı. | Pass | Pass |
| TC-SEC-01 | FR-04, NFR-12 | Belirteç tahmini ve değiştirilmiş belirteç yeni yollarda da 404 vermeli. | Pass | Pass |
| TC-SEC-02 | NFR-12 | Belirteç veritabanında ve logda bulunmamalı; yeni uç noktalar ve nginx değişikliği logları etkilemesin. | Pass | Pass |
| TC-UT-54 | NFR-12 | nginx.conf üç kez değişti; erişim logundaki maskeleme korunmalı. | Pass | Pass |
| TC-IT-05 | FR-08, FR-09, FR-13 | Şema editörü değişti (Deneme Alanı düğmesi); bileşen seçimi ve sürüm oluşturma bozulmamalı. | Pass | Pass |
| TC-IT-07 | FR-08, FR-11 | Deneme uygunluğu doğrulamayı yeniden çalıştırıyor; bulgu ve durum hesabı aynı kalmalı. | Pass | Pass |
| TC-ST-02 | FR-08, FR-11, FR-12 | Uçtan uca şema kaydı, Kritik bulgu ve uyumlu alternatif. | Pass | Pass |
| TC-UT-65 | FR-14 | BUG-05 ve BUG-06 kod üreticiyi değiştirdi; 8 dosya üretimi korunmalı. | Pass | Pass |
| TC-UT-66 | FR-14 | BUG-05 requirements bilgisini yeniden kullanıyor; sıralama ve tekrar kuralı korunmalı. | Pass | Pass |
| TC-UT-68 | FR-14, FR-15 | BUG-06 README şablonunu değiştirdi; tek mermaid bloğu kuralı korunmalı. | Pass (2/2) | Pass (3/3, BUG-06 testi eklendi) |
| TC-UT-72 | NFR-05, FR-14 | Yeni filtre ve pip seçeneği belirlenimciliği bozmamalı. | Pass | Pass |
| TC-IT-17 | FR-14, BR-07 | Kod üretimi ve 409 davranışı yeni hata kodlarından etkilenmemeli. | Pass | Pass |
| TC-IT-19 | FR-16, FR-14 | ZIP indirme ve dosya adı. | Pass | Pass |
| TC-ST-05 | FR-14, FR-15, FR-16 | Arayüzden kod üretimi, önizleme ve ZIP. | Pass | Pass |
| TC-SEC-04 | NFR-07 | SQL injection ve XSS yükleri künye, katalog ve JSON içe aktarmada; yeni uç noktalar eklendi. | Pass | Pass |
| TC-SEC-09 | NFR-07, NFR-08 | Hata yanıtlarında yığın izi veya SQL ifadesi olmamalı; yeni 502 ve 503 hataları eklendi. | Pass | Pass |
| TC-IT-14 | BR-13, FR-22 | JSON içe aktarma kuralları; nginx sınırı değişti. | Pass | Pass |
| TC-IT-15 | BR-13, NFR-08 | 1 MiB sınırı uygulamada; nginx 12m olunca da 413 FILE_TOO_LARGE dönmeli. | Pass | Pass |
| TC-ST-09 | BR-13 | nginx üzerinden içe aktarma; ayrıca 1 MiB ile 13 MiB arası boyutlar denendi. | Pass | Pass |
| TC-IT-29 | NFR-08 | Standart hata gövdesi; yeni hata kodları eklendi, mevcut 401-423 yanıtları korunmalı. | Pass | Pass |
| TC-ST-13, TC-ST-14 | FR-07, FR-08, FR-09 | Tanıtım ve şema editörü ekranları değişen sayfa düzeninde bozulmamalı. | Pass | Pass |

Sonuç: 22 regresyon testinin hepsi iki sürümde de Pass. Bu testlerde regresyon görülmedi.

## 5. Yeni testler

Regresyon sayılmaz, v1.1'de ilk kez yürütüldü. Hepsi Pass.

| Test | Kaynak |
|---|---|
| TC-UT-94-TC-UT-98, TC-IT-31-TC-IT-36, TC-SEC-10 | CR-01 backend (PR #30) |
| TC-ST-23, TC-ST-24 | CR-01 arayüzü (PR #31) |
| TC-UT-99 | BUG-05 düzeltmesi |

Mevcut test case'lere eklenen yeni pytest testleri: TC-UT-68'e BUG-06 testi, TC-ST-09'a BUG-07 testi. TC-SEC-05 güçlendirildi.

## 6. Tam paket sonuçları

v1.1 adayında bütün paket çalıştırıldı:

| Paket | Sonuç |
|---|---|
| Birim ve entegrasyon (TC-IT-30 dahil) | 343 geçti, 0 başarısız |
| Güvenlik | 9 geçti |
| Sistem (yavaş olmayanlar) | 24 geçti |
| TC-ST-20, docker build | 1 geçti |
| Kapsam | statement %97,0 (2113/2178), branch %91,1 (421/462) |
| Ruff ve radon | 0 bulgu; 281 bloğun hepsi CC 10 veya altında |

Test case bazında (172 test case):

| Durum | v1.0 (157 test case) | v1.1 adayı (172 test case) |
|---|---|---|
| Pass | 155 | 169 |
| Fail | 1 (TC-ST-20, BUG-05) | 0 |
| Blocked | 0 | 0 |
| Not Run | 1 (TC-US-01) | 3 (TC-PT-01, TC-PT-02, TC-US-01) |

## 7. Bu turda çıkan yeni hatalar

| Hata | Issue | Nasıl bulundu | Durum |
|---|---|---|---|
| BUG-07 | #35 | BR-13 regresyonunda 13 MiB istek denenince | Düzeltildi (PR #36), retest Pass |
| BUG-08 | #37 | Tam pakette TC-IT-30 api ve db'yi yeniden başlatınca IP'ler yer değiştirdi | Düzeltildi (PR #38), retest Pass |

İki hatanın kök nedeni de v1.0'dan beri vardı. BUG-08, v1.0 çalıştırmasında api aynı IP'yi geri aldığı için görünmemişti; tek bir başarılı çalıştırmanın her koşulu kanıtlamadığını gösteriyor.

## 8. Kalan riskler

- TC-PT-01 ve TC-PT-02, yani yük testleri, v1.1 adayında yeniden yürütülmedi. v1.0'da sunucuda Pass idi. CR-01 ölçülen yolları değiştirmedi, ama deneme oturumları aynı api sürecinde çalışıyor ve yük altında ölçülmedi.
- TC-US-01 gerçek katılımcılarla yapılmadı. Yapay zeka ön değerlendirmesi engelleyici sorun bulmadı, bileşen seçme davranışında orta önemde bir sorun gördü (K-01).
- UAT işveren ekip tarafından yapılacak.
- Deneme Alanı yalnızca sahte sağlayıcıyla test edildi. Gerçek OpenAI, Cohere ve Anthropic çağrıları kullanıcının kendi anahtarıyla çalışır, otomatik testlerde denenmedi.
- nginx'teki resolver değişikliği sunucuya dağıtımla gitti; sunucuda api yeniden başlatma denemesi ayrıca yapılmadı.

## 9. v1.1 son çalıştırma (commit bbd6d34)

v1.1 adayından sonra main'e şu değişiklikler girdi; bunların ardından bütün paket yeniden çalıştırıldı:

| PR | Değişiklik |
|---|---|
| #40 | İyileştirme notları: araçlar, hata yönetimi (N-11, Y-31), belgeler |
| #41 | Arayüzün yeniden tasarımı (N-29, N-30) |
| #42 | Kullanılabilirlik oturumları ve bulguların düzeltmeleri (B-01-B-05) |
| #43 | Kod üreticide karmaşıklık düzeltmesi (NFR-10) |

| Paket | Sonuç |
|---|---|
| Birim ve entegrasyon (TC-IT-30 dahil) | 346 geçti, 0 başarısız |
| Güvenlik | 9 geçti |
| Sistem (Playwright dahil) | 24 geçti; ekran görüntüleri `05_Dynamic_Testing/kanit/ui_v1.1/` |
| TC-SEC-06 | 30 paket, gitleaks 0 bulgu |
| TC-ST-20 | Pass; derlemeye giren dosyalar 7e4374b ile aynı (`tc_st_20_v1.1_dosya_karsilastirmasi.txt`) |
| TC-US-01 | Pass; 3 katılımcı, %100 tamamlama |
| Kapsam | statement %97,0 (2124/2190), branch %91,0 (424/466) |
| Ruff ve radon | 0 bulgu; 283 bloğun hepsi CC 10 veya altında |

Test case bazında: v1.0 155 Pass, 1 Fail, 1 Not Run (157). v1.1 172 Pass, 0 Fail, 0 Blocked, 0 Not Run (172).

Regresyon için seçilen 22 test v1.1'de de Pass. Yeni hata çıkmadı.

TC-PT-01 ve TC-PT-02 sunucuda `performans` iş akışıyla ölçüldü (https://github.com/AhmetSudeys/RAGMimar/actions/runs/47904614951). Ölçüm e446e5f'de yapıldı; bu commit'in uygulama kodu bbd6d34 ile aynıdır.

- TC-PT-01: PUT schema 5884 istek, p95 31 ms, hata %0. v1.0'da p95 33 ms idi.
- TC-PT-02: generate p95 68 ms, download p95 39 ms, hata %0. v1.0'da 52 ms ve 30 ms idi.

Her iki ölçüm de eşiklerin çok altında. GitHub Actions ölçümden önce bir süre iş başlatmadı (`startup_failure`), sonra kendiliğinden düzeldi.

## 10. Son değişiklikler ve v1.1 son çalıştırması (uygulama kodu cc44918)

bbd6d34'ten sonra v1.1'e şu değişiklikler girdi:

| PR | Değişiklik |
|---|---|
| #46 | Üretilen README'de kurulum Docker ile yedi adıma indirildi |
| #48, #49 | OpenRouter ile tek anahtar seçeneği: Deneme Alanı'nda ve üretilen kodda (Y-32) |
| #48 | Kataloğa OpenRouter üzerinden çalışan BGE-M3 ve beş dil modeli eklendi |
| #50 | Qdrant Cloud katalogda pasif yapıldı (FR-18) |
| #51 | UAT erişim bilgisi güncellendi |
| #52 | İki fonksiyonun karmaşıklığı 10'un altına indirildi (NFR-10) |
| #54 | BUG-09 düzeltmesi |

### BUG-09

Son çalıştırmada TC-ST-23 başarısız oldu: yeni başlatılan API konteynerinde ilk Deneme Alanı kurulumu 103 saniye sürdü. Neden, tiktoken kodlama dosyasının ilk kullanımda internetten indirilmesiydi. Hata #53 olarak kaydedildi ve PR #54 ile düzeltildi: dosya artık imaj derlenirken indiriliyor. Retest: TC-ST-23, sıfırdan başlatılan konteynerde Pass.

### Son çalıştırma

| Paket | Sonuç |
|---|---|
| Birim ve entegrasyon (TC-IT-30 dahil) | 352 geçti |
| Güvenlik | 9 geçti |
| Sistem (Playwright dahil) | 24 geçti |
| TC-ST-20 | Bulut ve Minimum yeniden derlendi, çıkış kodu 0; yerel şablonun dosyaları 7e4374b ile aynı |
| TC-SEC-06 | 30 paket, gitleaks 0 bulgu |
| TC-PT-01, TC-PT-02 | Sunucuda p95 33 ms, 64 ms ve 36 ms, hata %0 |
| Kapsam | statement %97,0 (2176/2243), branch %91,0 (435/478) |
| Ruff ve radon | 0 bulgu; 292 bloğun hepsi CC 10 veya altında |

Regresyon için seçilen 22 test bu çalıştırmada da Pass. v1.1 kaydı: 172/172 Pass.

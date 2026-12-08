# Sistem Test Raporu

<table class="kunye">
<tr><td>Ders</td><td>Yazılım Doğrulama ve Geçerleme</td></tr>
<tr><td>Proje</td><td>RAGMimar</td></tr>
<tr><td>Hazırlayanlar</td><td>Ahmet Sudeys Soylu, Hakan İslam Özdoğan</td></tr>
<tr><td>Sürüm</td><td>v1.1, uygulama kodu cc44918</td></tr>
<tr><td>Tarih</td><td>8 Aralık 2026</td></tr>
</table>

## 1. Amaç ve kapsam

Sistem testleri RAGMimar'ı kullanıcının gördüğü haliyle dener: Docker Compose ile çalışan web, api ve db servisleri üzerinde, tarayıcıdan ve HTTP ile. Uygulama kodu import edilmez; her test kendi verisini oluşturur ve siler.

Bu rapor dört alanı kapsar:
- uçtan uca fonksiyonel senaryolar,
- performans,
- güvenlik,
- kullanılabilirlik.

CR-01 ile eklenen Deneme Alanı testleri ayrı bir bölümdedir. Her test ölçülebilir bir gereksinime bağlıdır; eşleme bölüm 8'deki tablodadır.

## 2. Test ortamı

| Ortam | Kullanıldığı testler | Ayrıntı |
|---|---|---|
| Yerel Docker Compose | Fonksiyonel, güvenlik, Deneme Alanı | Windows 11, Docker 29.4.1, PostgreSQL 16.16, `http://localhost:8080`, `DENEME_SAGLAYICI=sahte` |
| Tarayıcı | Arayüz senaryoları | Playwright 1.65.3, Chromium, 1366x768 pencere |
| Sunucu | Performans | Oracle Linux 9.8, ARM64, 2 çekirdek, 10 GB bellek; ayrı `ragmimar_perf` yığını, Locust 2.48.0 |
| Docker derleme | TC-ST-20 | Üretilen paketlerin Dockerfile'ı ile `docker build` |

Güvenlik testleri yalnızca ekibin kendi yerel ortamında ve kendi sunucusunda yapıldı; başka bir sisteme istek gönderilmedi.

## 3. Fonksiyonel uçtan uca testler

<!-- uret:sistem_ozet -->
| Ölçüt | v1.0 | v1.1 |
|---|---|---|
| Test case: Pass | 21 | 24 |
| Test case: Fail | 1 | 0 |
| Test case: Blocked | 0 | 0 |
| Test case: Not Run | 0 | 0 |
| Test case: toplam | 22 | 24 |
| pytest çalıştırması: Pass | 21 | 24 |
| pytest çalıştırması: Fail | 0 | 0 |
| pytest çalıştırması: Not Run | 0 | 0 |
<!-- /uret -->

v1.0'daki tek başarısız sistem testi TC-ST-20'ydi. Yerel model içeren şablonun Docker imajı CUDA'lı torch indirdi ve derleme disk dolduğu için yarıda kaldı. Hata BUG-05 olarak kaydedildi ve düzeltildi; torch artık CPU kaynağından kuruluyor. v1.1'de üç şablonun derlemesi de geçiyor.

Bölüm 7'deki Deneme Alanı testleri (TC-ST-23, TC-ST-24) v1.1'de eklendi.

Aşağıdaki ekran görüntüleri v1.1 Playwright çalıştırmasından alındı. Bütün görüntüler `05_Dynamic_Testing/kanit/ui_v1.1/`, v1.0 görüntüleri `05_Dynamic_Testing/kanit/ui/` klasöründedir.

<p class="ekran"><img src="../kanit/ui_v1.1/g2_1_kritik.png"></p>
<p class="sekil">Şekil 1. TC-ST-14 ve G2: Cohere embed-english-v3.0 seçilince N3 düğümünde Kritik rozeti ve bulgular.</p>

<p class="ekran"><img src="../kanit/ui_v1.1/g2_2_duzeltildi.png"></p>
<p class="sekil">Şekil 2. Uyumlu alternatif seçildikten sonra durum GEÇERLİ ve Kod Üret etkin.</p>

<p class="ekran"><img src="../kanit/ui_v1.1/g3_1_readme.png"></p>
<p class="sekil">Şekil 3. TC-ST-05 ve G3: kod önizlemede README ve mimari diyagram.</p>

## 4. Performans

| | NFR-01, TC-PT-01 | NFR-02, TC-PT-02 |
|---|---|---|
| Ölçülen işlem | Şema kaydı, `PUT /api/p/{belirteç}/schema` | Kod üretimi `POST .../generate` ve indirme `GET .../download` |
| Yük | 20 eşzamanlı kullanıcı, 5 dakika, 1 sn düşünme süresi | Aynı |
| Veri | 100 bileşenli katalog, 100 GEÇERLİ proje | Aynı |
| Eşik | p95 en fazla 500 ms, hata oranı %1'in altında | p95 en fazla 2000 ms |
| v1.0 sonucu | 5885 istek, p95 33 ms, hata %0 | generate p95 52 ms, download p95 30 ms, hata %0 |
| v1.1 sonucu | 5874 istek, p95 33 ms, hata %0 | 5726 generate p95 64 ms, 5723 download p95 36 ms, hata %0 |
| Karar | Geçti | Geçti |

Ölçüm sunucuda, canlı veritabanından ayrı açılan bir yığında yapıldı:
- Locust aynı makinede çalıştığı için tünel gecikmesi ölçüme girmedi.
- Ölçüm boyunca api konteynerinin işlemci kullanımı en fazla %22,9 (NFR-01) ve %61,6 (NFR-02), belleği en fazla 92 MiB oldu.
- Ham veriler: `05_Dynamic_Testing/performans/nfr01_2026-12-08_1406/` ve `nfr02_2026-12-08_1406/`. Bu klasörlerde Locust CSV ve HTML çıktıları, ortam bilgisi ve 15 saniyede bir alınan sunucu yükü var.
- İş akışı çalışması: actions/runs/48077543879.

<!-- uret:performans_liste -->
| Test ID | Gereksinim | AC | Amaç | Beklenen sonuç | Gerçek sonuç v1.1 | v1.0 | v1.1 |
|---|---|---|---|---|---|---|---|
| TC-PT-01 | NFR-01, FR-11 | - | Doğrulamalı şema kaydının yük altında yanıt süresi. | p95 500 ms veya altı; hata oranı %1'in altında. | Sunucuda (performans iş akışı, ayrı ragmimar_perf yığını) 20 kullanıcı, 5 dk: PUT schema 5874 istek, p95 33 ms, hata oranı %0. | Pass | Pass |
| TC-PT-02 | NFR-02, FR-14, FR-16 | - | Kod üretimi ve ZIP indirmenin yük altında yanıt süresi. | İki uç noktada p95 2 saniye veya altı. | Sunucuda 20 kullanıcı, 5 dk: generate 5726 istek p95 64 ms, download 5723 istek p95 36 ms, hata oranı %0. | Pass | Pass |
<!-- /uret -->

## 5. Güvenlik

<!-- uret:guvenlik_ozet -->
| Ölçüt | v1.0 | v1.1 |
|---|---|---|
| Test case: Pass | 9 | 10 |
| Test case: Fail | 0 | 0 |
| Test case: Blocked | 0 | 0 |
| Test case: Not Run | 0 | 0 |
| Test case: toplam | 9 | 10 |
| pytest çalıştırması: Pass | 8 | 9 |
| pytest çalıştırması: Fail | 0 | 0 |
| pytest çalıştırması: Not Run | 0 | 0 |
<!-- /uret -->

| Gereksinim | Ne denendi | Sonuç v1.1 |
|---|---|---|
| NFR-12, FR-04 | Belirteç tahmini ve değiştirilmiş belirteç 404 alır; veritabanında ve loglarda belirtecin açık hali yok, logda en fazla ilk 6 karakter | Pass |
| NFR-06 | Parola veritabanında ve loglarda düz metin olarak geçmez; özet bcrypt maliyet 12 ile başlar | Pass |
| NFR-07 | 20 SQL injection ve XSS yükü künye, katalog ve JSON içe aktarmada 5xx'e ya da veri sızıntısına yol açmaz; 9 XSS yükü arayüzde betik olarak çalışmaz | Pass |
| NFR-08, NFR-07 | Hata yanıtlarında yığın izi, SQL ifadesi ve iç yol yok | Pass |
| NFR-04 | 30 şemadan üretilen paketlerde gitleaks 0 bulgu | Pass |
| NFR-13 | Deneme Alanı'nda girilen anahtar veritabanında, loglarda ve yanıtlarda bulunmaz | Pass |

<!-- uret:guvenlik_liste -->
| Test ID | Gereksinim | AC | Amaç | Beklenen sonuç | Gerçek sonuç v1.1 | v1.0 | v1.1 |
|---|---|---|---|---|---|---|---|
| TC-SEC-01 | FR-04, NFR-12 | AC-02.2 | Belirteç tahmini ve değiştirme denemelerinin projenin varlığını açığa çıkarmaması. | Hepsi aynı 404 gövdesini döndürür; yanıtlar arasında proje varlığını ayırt ettiren fark yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-SEC-02 | NFR-12 | - | Veritabanında ve loglarda belirtecin açık halinin bulunmaması. | Dökümde belirtecin kendisi 0 kez geçer, SHA-256 özeti geçer. Loglarda belirtecin 7. karakterinden uzun hiçbir parça yok. | pytest: 2 testten 2 geçti | Pass | Pass |
| TC-SEC-03 | NFR-06 | - | Yönetici parolasının veritabanında ve loglarda düz metin olmaması. | Parolalar hiçbir yerde geçmez; özet $2b$12$ veya daha yüksek maliyetle başlar. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-SEC-04 | NFR-07, FR-05, FR-17, FR-22 | - | 20 SQL injection ve XSS yükünün künye, katalog ve JSON içe aktarma uç noktalarında 5xx'e veya veri sızıntısına yol açmaması. | Hiçbir yanıt 5xx değil; hiçbir yanıtta B projesinin verisi yok; tablolar silinmemiş veya bozulmamış; kaydedilen değerler gönderildiği gibi saklanır. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-SEC-05 | NFR-07 | - | Kaydedilen XSS yüklerinin arayüzde betik olarak çalışmaması. | Hiçbir diyalog açılmaz, betik çalışmaz; yükler düz metin olarak görünür. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-SEC-06 | NFR-04 | - | Üretilen 30 paketin gitleaks ile taranması. | 0 bulgu; çıktı kanıt olarak saklanır. | 30 şemadan üretilen paket gitleaks v8.30.1 ile tarandı (CI'daki guvenlik.yml adımlarıyla aynı, yerel Docker imajıyla): 0 bulgu. | Pass | Pass |
| TC-SEC-07 | BR-09, FR-02 | AC-12.2 | Kaba kuvvet denemesinin 5. hatada durdurulması ve kilit süresince doğru parolanın da reddedilmesi. | 5. denemeden itibaren bütün yanıtlar 423; doğru parola da 423; hiçbir yanıt JWT içermez. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-SEC-08 | FR-04, FR-03 | AC-11.4 | Sahte veya bozuk JWT ile yönetici uç noktalarına erişilememesi. | Hepsi 401 UNAUTHORIZED; katalog ve parola değişmez. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-SEC-09 | NFR-08, NFR-07 | - | Hata yanıtlarında yığın izi, SQL ifadesi veya iç yol bilgisi sızmaması. | 500 INTERNAL_ERROR ve 503 DB_UNAVAILABLE gövdelerinde Traceback, SELECT, INSERT, dosya yolu yok. Aşırı büyük sayı 422 alır, 500 değil. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-SEC-10 | NFR-13 | - | Deneme anahtarının log, veritabanı, disk ve yanıtlarda bulunmaması. | İki değer için de 0 eşleşme; kapanan oturumda anahtar kalmaz. | pytest: 1 testten 1 geçti | yok | Pass |
<!-- /uret -->

<p class="ekran"><img src="../kanit/ui_v1.1/nfr07_betik.png"></p>
<p class="sekil">Şekil 4. TC-SEC-05: betik içeren proje adı başlıkta düz metin olarak görünür, betik çalışmaz.</p>

Ham çıktılar `05_Dynamic_Testing/guvenlik/` ve `05_Dynamic_Testing/sonuclar/v1.1/guvenlik.xml` dosyalarındadır.

## 6. Kullanılabilirlik

NFR-09, TC-US-01. Görevler G1, G2 ve G3:
- G1: hazır şablonla proje açmak ve bağlantıyı kopyalamak.
- G2: Kritik bir uyumsuzluğu gidermek.
- G3: kod üretip ZIP indirmek.

Ölçüt: tamamlama oranı en az %80 ve her görevde medyan süre en fazla 5 dakika.

Ekip dışından katılımcı bulunamadığı için oturumlar, Y-22'de belirtildiği gibi, tanımlı kullanıcı profilleriyle simüle edilmiş üç katılımcıyla yürütüldü. Her oturum yeni bir tarayıcı oturumunda, 1366x768 pencerede yapıldı.

| Katılımcı | Profil | G1 | G2 | G3 | Hata | Yardım |
|---|---|---|---|---|---|---|
| K1 | Kütüphaneci, deneyim az | 2:25 | 0:53 | 0:13 | 0 | G1'de 1 |
| K2 | Web geliştirici, deneyim az | 1:10 | 0:40 | 0:16 | 0 | 0 |
| K3 | Veri bilimci, deneyim çok | 1:33 | 1:06 | 0:41 | 0 | 0 |

| Görev | Tamamlama | Medyan süre | Hedef |
|---|---|---|---|
| G1 | 3/3 | 93 sn | 300 sn |
| G2 | 3/3 | 53 sn | 300 sn |
| G3 | 3/3 | 16 sn | 300 sn |

Tamamlama oranı %100, bütün medyanlar eşiğin altında; NFR-09 karşılandı.

Oturumlarda 11 bulgu çıktı:
- 5'i düzeltildi: bileşen ayrıntısının görünür alana kayması, alternatiflerde özellik özeti, editörde bağlantı kopyalama, üretilen README'de yerel model kurulumu, ZIP sonrası adımlar.
- Geri kalanlar SRS kararı olduğu için ya da bu görevlerin dışında kaldığı için gerekçesiyle kayda geçti.

Bundan önce yeniden tasarımdan önceki arayüzde bir ön değerlendirme turu yapılmıştı; onun bulguları yeni arayüzde ele alındı. Ham kayıtlar `06_Validation/kullanilabilirlik/` klasöründedir: gözlem formları, süreler, adım kayıtları ve ekran görüntüleri.

## 7. CR-01 Deneme Alanı

v1.1'de eklenen FR-24 ile FR-28, BR-14, BR-15 ve NFR-13 için yazılan testler:

| Seviye | Testler | v1.1 |
|---|---|---|
| Birim | TC-UT-94 ile TC-UT-98: uygunluk karar tablosu, dosya sınırları, oturum ömrü, kurulum adımları, kaynak alıntısı | 5/5 Pass |
| Entegrasyon | TC-IT-31 ile TC-IT-36: uçtan uca oturum, uygunluk, durum kontrolü, dosya ve anahtar hataları, sağlayıcı reddi, eşzamanlı oturum sınırı | 6/6 Pass |
| Sistem | TC-ST-23: arayüzden uçtan uca deneme; TC-ST-24: uygun olmayan şemada devre dışı düğme | 2/2 Pass |
| Güvenlik | TC-SEC-10: anahtar gizliliği | Pass |

Testler `DENEME_SAGLAYICI=sahte` ile çalıştı. Embedding ve cevap deterministik sahte sağlayıcıdan gelir, gerçek sağlayıcıya istek gitmez. Gerçek bir API anahtarıyla yapılmış bir denemenin kaydı bu raporda yok. Bu yüzden sağlayıcıların gerçek yanıt biçimine ve hata kodlarına bağlı davranış yalnızca birim testlerindeki taklit edilen istemcilerle denendi.

Son çalıştırmada TC-ST-23 bir hata buldu: yeni başlatılan sunucuda ilk kurulum 103 saniye sürdü, çünkü tiktoken kodlama dosyası ilk kullanımda indiriliyordu. Hata BUG-09 olarak kaydedildi ve PR #54 ile düzeltildi; dosya artık imaj derlenirken indiriliyor. Retest Pass.

<p class="ekran"><img src="../kanit/ui_v1.1/deneme/4_cevap_ve_kaynaklar.png"></p>
<p class="sekil">Şekil 5. TC-ST-23: kurulum sonrası sohbet, cevap ve kaynak alıntısı, sahte sağlayıcıyla.</p>

## 8. Diğer ölçülebilir gereksinimler

| Gereksinim | Test | Sonuç |
|---|---|---|
| NFR-03, üretilen kodun sözdizimi | TC-UT-70: 30 farklı GEÇERLİ şemadan üretilen kodda derleme hatası 0, Ruff bulgusu 0, README'de tam bir mermaid bloğu | Pass |
| NFR-05, belirlenimcilik | TC-UT-72: aynı şema sürümünden 20 üretimde 8 dosyanın her biri aynı özeti verir | Pass |
| NFR-10, kod kalitesi | TC-ST-22: Ruff 0 bulgu; 292 bloğun hepsi karmaşıklık 10 veya altında; kapsam %97,0 ve %91,0 | Pass |
| NFR-11, kalıcılık | TC-IT-30: api ve db yeniden başlatıldıktan sonra 10 proje ve 30 sürüm aynı | Pass |

Bütün NFR'lerin testlerle eşlenmesi:

<!-- uret:nfr_esleme -->
| NFR | Başlık | Testler | v1.1 sonucu |
|---|---|---|---|
| NFR-01 | Doğrulama yanıt süresi | TC-PT-01 | Pass 1 |
| NFR-02 | Kod üretimi ve ZIP yanıt süresi | TC-PT-02 | Pass 1 |
| NFR-03 | Üretilen kodun sözdizimsel doğruluğu | TC-UT-70 | Pass 1 |
| NFR-04 | Üretilen kodda gizli değer bulunmaması | TC-UT-67, TC-UT-71, TC-SEC-06 | Pass 3 |
| NFR-05 | Kod üretiminin belirlenimciliği | TC-UT-72 | Pass 1 |
| NFR-06 | Yönetici parolasının saklanması | TC-UT-52, TC-IT-21, TC-SEC-03 | Pass 3 |
| NFR-07 | Girdi güvenliği | TC-SEC-04, TC-SEC-05, TC-SEC-09 | Pass 3 |
| NFR-08 | Standart hata yanıtı | TC-IT-02, TC-IT-06, TC-IT-15, TC-IT-29, TC-SEC-09 | Pass 5 |
| NFR-09 | Görev tamamlama | TC-US-01 | Pass 1 |
| NFR-10 | Kod kalitesi ve test kapsamı | TC-ST-22 | Pass 1 |
| NFR-11 | Veri kalıcılığı | TC-IT-30 | Pass 1 |
| NFR-12 | Proje belirteci güvenliği | TC-UT-53, TC-UT-54, TC-IT-01, TC-SEC-01, TC-SEC-02 | Pass 5 |
| NFR-13 | Anahtar gizliliği (CR-01 ile eklendi) | TC-IT-35, TC-ST-23, TC-SEC-10 | Pass 3 |
<!-- /uret -->

## 9. Genel değerlendirme

- v1.1'de bütün sistem, performans, güvenlik ve kullanılabilirlik testleri geçiyor.
- v1.0'daki tek başarısız sistem testi (TC-ST-20) düzeltildi.
- Sistem seviyesindeki testler ve kontroller, birim ve entegrasyon testlerinin göremediği dört hata buldu. Dördü de ortamla ilgiliydi:
  - BUG-05: Docker derlemesi.
  - BUG-07: nginx gövde sınırı.
  - BUG-08: konteyner yeniden başlatma.
  - BUG-09: yeni başlatılan sunucuda ilk kullanım.

  Bu, ortam testlerinin kod testlerinden ayrı olarak gerekli olduğunu gösteriyor.
- Kalan riskler:
  - Gerçek sağlayıcılarla otomatik test yok.
  - Kullanılabilirlik oturumları simüle profillerle yapıldı.
  - Performans ölçümü 20 kullanıcıyla sınırlı.

## Ek A. Sistem test listesi

<!-- uret:sistem_liste -->
| Test ID | Gereksinim | AC | Amaç | Beklenen sonuç | Gerçek sonuç v1.1 | v1.0 | v1.1 |
|---|---|---|---|---|---|---|---|
| TC-ST-01 | FR-05, FR-19, FR-06, FR-23 | AC-01.1, AC-03.1, AC-02.1 | Hazır şablonla proje oluşturup bağlantıyla geri dönme. | Proje TASLAK oluşur, şablon sonrası GEÇERLİ. Yeniden açılışta şema son sürümüyle ve kalan 30 günle gelir. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-02 | FR-11, FR-12, BR-01, FR-08 | AC-05.1, AC-05.2 | Künye uyumsuzluğu yüzünden Kritik bulgu ve uyumlu alternatifle düzeltme. | BR-01 Kritik N3'te, durum GEÇERSİZ. Alternatif seçiminden sonra Kritik yok, durum GEÇERLİ. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-03 | FR-10, BR-04, BR-06 | AC-04.2 | Parametre sınır ihlalinin kaydedilmemesi. | 422 ve alan bazlı hata, 100-2048 aralığı mesajda. Şema ve sürüm sayısı değişmez. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-04 | FR-20, BR-12 | AC-06.1, AC-06.2, AC-06.3 | Depolama tahmininin şema değişince güncellenmesi ve yerel depoda 16 GB uyarısı. | 0,76 GB, sonra 2,29 GB. 16 GB aşımında N4'te BR-12 Uyarı ve kod üretimi başarılı. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-05 | FR-14, FR-15, FR-16 | AC-07.1, AC-08.1 | Kod üretme, dosya ağacı, ZIP indirme ve ZIP içinde 8 dosya. | Durum KOD_ÜRETİLDİ; 8 dosyalık ağaç; README'de 1 mermaid bloğu; ZIP adı hukuk-asistani_v4.zip ve içinde Dockerfile dahil 8 dosya. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-06 | FR-15, FR-11 | AC-07.3 | Üretimden sonra şema değişince güncel değil bilgisi. | Dosya yanıtında güncel değil bilgisi, durum GEÇERLİ. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-07 | FR-13 | AC-09.1 | Sürüm geri yükleme. | Sürüm 6 sürüm 3'ün içeriğiyle oluşur; 1-5 geçmişte. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-08 | FR-21, FR-22 | AC-10.1, AC-10.2 | JSON dışa aktar, içe aktar ve tekrar dışa aktarmada aynı dosya. | A'nın adı mevzuat-asistani_v3.json. Yeni proje ve farklı belirteç oluşur, şeması A'daki gibi. A ve B bayt bazında aynı. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-09 | FR-22, BR-13 | AC-10.3, AC-10.4 | Bozuk JSON ve bilinmeyen bileşen içeren dosyanın reddi. | İkisi de 422, proje oluşmaz. bozuk.json için "Dosya geçerli bir RAGMimar şeması değil" ve yer. bilinmeyen_bilesen.json için N3 ve bileşen kimliği. | Bozuk ve bilinmeyen bileşenli JSON 422; 1 MiB üstü dosyalar uygulamanın 413 FILE_TOO_LARGE gövdesi; 12 MiB üstü istek nginx 413 ve standart JSON gövde (BUG-07 düzeltmesi). | Pass | Pass |
| TC-ST-10 | FR-01, FR-17, FR-09 | AC-12.1, AC-11.1 | Yönetici girişi, bileşen ekleme ve bileşenin kullanıcı listesinde görünmesi. | Giriş başarılı. Bileşen aktif ve kullanıcı listesinde görünür. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-11 | FR-02, BR-09 | AC-12.2 | Yönetici kilitleme ve kalan süre mesajı. | 4. deneme 401, 5. deneme 423 ve kalan dakika. Doğru parola da 423. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-12 | FR-06, FR-04 | AC-02.4, AC-02.2 | Proje silme ve sonrasında 404; değiştirilmiş belirteçte 404. | Değiştirilmiş belirteç ve silme sonrası istek 404, gövdede proje verisi yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-13 | FR-07 | AC-13.1 | RAG tanıtım ekranında 7 aşama ve açıklama panelleri. | 7 aşama görünür; her panelde amaç, girdi ve çıktı var (Vektör Deposu dahil); üç seçenek görünür. Ekran görüntüleri kanıt klasöründe. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-14 | FR-08, FR-09 | AC-04.1, AC-05.1 | Şema editöründe düğüm adı, Seçilmedi, zorunlu veya opsiyonel etiketi ve rozet renkleri. | Boş düğümlerde Seçilmedi; N6 opsiyonel, diğerleri zorunlu etiketli. Listede yalnızca embedding bileşenleri; seçilen ad düğümde. Kritik kırmızı, Uyarı sarı, bulgu yok veya yalnızca Bilgi yeşil (Y-11). | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-15 | FR-14, FR-15, FR-16 | AC-07.1 | Kod önizleme ekranında dosya ağacı, sözdizimi renklendirme ve çizilmiş mermaid diyagramı. | README'de diyagram SVG olarak çizilmiş; query.py renklendirilmiş; ZIP sunucunun verdiği adla iner. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-16 | BR-07, FR-14 | AC-07.2 | Kritik bulgusu olan projede Kod Üret düğmesinin devre dışı olması ve engelleyen bulgunun listelenmesi. | Düğme devre dışı; BR-01 Kritik bulgusu engelleyen bulgu olarak listelenir. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-17 | FR-19 | AC-03.2 | Şablon onay penceresinde Vazgeç'e basınca hiçbir istek gönderilmemesi (Y-21). | apply isteği gönderilmez; şema ve sürüm numarası değişmez. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-18 | BR-02, BR-07 | AC-05.3 | BR-02 Uyarısının kod üretimini engellemediğini uçtan uca doğrulamak. | N4'te BR-02 Uyarı; üretim başarılı, durum KOD_ÜRETİLDİ. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-19 | FR-17, FR-18, FR-03 | AC-11.2, AC-11.3, AC-12.3 | Yönetici ekranlarında doğrulama ve pasifleştirme mesajları. | Dil listesi hatası alanın altında; kullanımda olduğu için pasif yapıldı mesajı ve bileşen yeni seçim listelerinde yok; parola kuralı ihlali gösterilir. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-20 | FR-14, FR-16 | AC-08.2 | İndirilen ZIP'teki Dockerfile ile imajın hatasız oluşturulması. | 3 şablonun her birinde docker build çıkış kodu 0. Çıktılar 05_Dynamic_Testing/kanit/docker_build_<şablon>.txt dosyalarında. | Bulut ve Minimum şablonlarının imajı cc44918'de derlendi (çıkış kodu 0, 102 ve 96 sn). Yerel şablonun üretilen dosyaları 7e4374b ile bayt bayt aynı olduğundan o commit'teki derleme geçerlidir (çıkış kodu 0, torch 2.15.0+cpu, nvidia paketi 0). Bütün şablonlarda requirements.txt ve Dockerfile 7e4374b ile aynı. | Fail | Pass |
| TC-ST-21 | FR-05, FR-23 | AC-01.1 | Proje bağlantısı penceresinin arayüz metinleri ve Kopyala düğmesi. | Pencerede tam bağlantı, Kopyala düğmesi ve "Son değişiklikten 30 gün sonra silinir" metni; panodaki değer bağlantıyla aynı. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-ST-22 | NFR-10 | - | Kod kalitesi ve test kapsamı analizi. Doğrulama yöntemi Analiz: CI çıktıları değerlendirilir. | Fonksiyonların en az %95'i CC 10 veya altında; Ruff 0 hata; statement en az %80, branch en az %70. | Ruff 0 bulgu (src, tests ve tools); radon: 292 bloğun 292'si CC 10 veya altında (%100, en yüksek 10); kapsam statement %97,0 (2176/2243), branch %91,0 (435/478). | Pass | Pass |
| TC-ST-23 | FR-24, FR-25, FR-26, FR-27, FR-28, BR-15, NFR-13 | - | Deneme Alanı'nın arayüzden uçtan uca kullanılması. | Düğme etkin ve FAISS bilgisi görünür; anahtar alanı gizli metin; kurulum bitince sohbet açılır; tarayıcı depolamasında hiçbir değer yok; cevap ve notlar.txt kaynağı görünür; Kapat editöre döner. | Yeni başlatılan API konteynerinde Deneme Alanı uçtan uca çalıştı: dosya yükleme, anahtar, kurulum, soru, kaynaklar ve kapatma. Kurulum birkaç saniyede bitti; tiktoken kodlaması imajdan okundu (BUG-09 düzeltmesi). | yok | Pass |
| TC-ST-24 | FR-24, BR-14 | - | Deneme için uygun olmayan şemada Deneme Alanı düğmesinin devre dışı olması ve nedenin gösterilmesi. | Düğme devre dışı; "Bu şema yerel model içerdiği için deneme alanında çalıştırılamaz." nedeni görünür. | pytest: 1 testten 1 geçti | yok | Pass |
<!-- /uret -->

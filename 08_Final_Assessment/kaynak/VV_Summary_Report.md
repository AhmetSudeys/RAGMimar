# Doğrulama ve Geçerleme Özet Raporu

<table class="kunye">
<tr><td>Ders</td><td>Yazılım Doğrulama ve Geçerleme</td></tr>
<tr><td>Proje</td><td>RAGMimar</td></tr>
<tr><td>Hazırlayanlar</td><td>Ahmet Sudeys Soylu, Hakan İslam Özdoğan</td></tr>
<tr><td>Sürüm</td><td>v1.1</td></tr>
<tr><td>Tarih</td><td>11 Aralık 2026</td></tr>
</table>

## 1. Amaç

Bu rapor RAGMimar için yapılan bütün doğrulama ve geçerleme faaliyetlerini bir arada verir. Her iddianın hangi kanıta dayandığını, hedeflenen ve gerçekleşen metrikleri, v1.0 ile v1.1 arasındaki farkı, kalan riskleri ve kabul kararını özetler. Ayrıntılar ilgili raporlardadır; bu rapordaki bütün sayılar o raporlardan alınmıştır.

- **Doğrulama:** Ürünü doğru mu yapıyoruz? Kodun ve belgelerin SRS'e uyup uymadığına bakılır.
- **Geçerleme:** Doğru ürünü mü yapıyoruz? Ürünün kullanıcının gerçek ihtiyacını karşılayıp karşılamadığına bakılır.

## 2. Doğrulama faaliyetleri

| Faaliyet | Ne yapıldı | Sonuç | Kanıt |
|---|---|---|---|
| Gereksinim incelemesi | SRS, User Stories, Use Case ve Vision okundu; belirsiz ya da iki türlü okunabilen yerler için yorum kararları verildi | 32 yorum kararı, Y-01 ile Y-32 | GELISTIRME.md bölüm 9; Software_Test_Plan.pdf |
| İşveren gereksinim incelemesi | İşveren grubu SRS v0.1, User Stories, Use Case ve Vision'ı ISO/IEC/IEEE 29148 ölçütleriyle inceledi | 18 bulgu: 1 Yüksek, 8 Orta, 9 Düşük. Belgelerin v1.0 sürümü yayımlanmadığı için hepsi Açık. Karar: gereksinimler geliştirme için yeterli. RR-08, RR-09, RR-11, RR-12 ve RR-13'te belirtilen belirsizlikler geliştirmede Y-16, Y-11, Y-17 ve Y-24, Y-14, Y-26 yorum kararlarıyla ele alınmıştı | 01_Requirements/RAGMimar_Gelistirdigimiz_Uygulama/Requirements_Review.pdf, SRS_v1.pdf |
| Risk analizi | 26 risk olasılık ve etkiyle puanlandı; yüksek riskli gereksinimler önce test edildi | 13 risk 12 ve üstü puanla P1 | 02_Test_Planning/Risk_Analysis.xlsx |
| Test tasarımı | EP, BVA, karar tablosu, durum geçişi ve hata tahmini | Her teknik en az bir kuralda tablo halinde | 02_Test_Planning/Test_Design.pdf |
| Kod incelemesi | Her öğrenci diğerinin PR'larını inceledi | 15 PR incelendi, 21 bulgu, 17 düzeltme | 04_Static_Verification/Code_Review_Report.pdf |
| Statik analiz | Ruff, Radon, ESLint, jscpd, pip-audit, npm audit, gitleaks | v1.1'de Ruff ve ESLint 0 bulgu, karmaşıklığı 10'u aşan fonksiyon 0, bilinen açık 0 | 04_Static_Verification/Static_Analysis_Report.pdf |
| Birim testleri | Kural motoru, hesaplar, kod üretici, servisler | v1.1'de 99/99 Pass | 05_Dynamic_Testing/Unit_Test_Report.pdf |
| Entegrasyon testleri | API, veritabanı ve servislerin birlikte çalışması | v1.1'de 36/36 Pass | 05_Dynamic_Testing/Integration_Test_Report.pdf |
| Sistem testleri | Docker Compose ile çalışan sistemde uçtan uca senaryolar, arayüz akışları | v1.1'de 24/24 Pass | 05_Dynamic_Testing/System_Test_Report.pdf |
| Performans testleri | 20 eşzamanlı kullanıcıyla 5 dakika, sunucuda | NFR-01 p95 33 ms, NFR-02 p95 64 ms ve 36 ms, hata %0 | System_Test_Report.pdf; 05_Dynamic_Testing/performans/ |
| Güvenlik testleri | Belirteç, parola, kilitleme, girdi, gizli değer taramaları | v1.1'de 10/10 Pass | System_Test_Report.pdf; 05_Dynamic_Testing/guvenlik/ |
| Sürekli entegrasyon | Her push ve PR'da birim, entegrasyon, statik analiz ve gizli değer taraması | Bir başarılı ve bir kontrollü başarısız çalışma açıklandı | 05_Dynamic_Testing/kaynak/ci_kaniti.md; .github/workflows/ |
| Regresyon | Düzeltmelerin yeniden testi ve mevcut testlerin yeniden yürütülmesi | 5 hata için retest Pass, 31 regresyon testi Pass | 07_Defect_Management/Regression_Test_Report.pdf |

## 3. Geçerleme faaliyetleri

| Faaliyet | Ne yapıldı | Sonuç | Kanıt |
|---|---|---|---|
| Kabul kriterleri | 13 kullanıcı hikayesinin 36 Given-When-Then kriteri test case'lere bağlandı | 36 kriterin hepsi en az bir testle eşleşiyor | Traceability_Matrix.xlsx |
| İşveren onayı | CR-01 Deneme Alanı işverene sunuldu | 7 Aralık 2026'da onaylandı | 07_Defect_Management/kanit/ |
| Kullanılabilirlik | 3 görev, 3 katılımcı, Y-22'deki yöntemle | Tamamlama %100, medyan süreler 16 ile 93 sn arası, hedef 300 sn; 11 bulgudan 5'i düzeltildi | 06_Validation/kullanilabilirlik/ |
| Gerçek sağlayıcıyla deneme | Deneme Alanı, Hakan İslam Özdoğan'ın bilgisayarında gerçek API anahtarlarıyla denendi | Doküman yükleme, kurulum ve kaynaklı cevaplar çalıştı | Bu rapor; System_Test_Report bölüm 7 |
| Bağımsız UAT | İşveren grubu, ekipten bağımsız olarak ve yönlendirme olmadan, canlı sistemde 6 senaryoyu yürüttü | 25 kriterden 24 Pass, 0 Fail, 1 Not Run; 6 senaryodan 5'i Pass; 8 iyileştirme önerisi; karar koşullu kabul | 06_Validation/UAT_Report.pdf; uat_sonuclari/ |

## 4. İddialar ve kanıtlar

| İddia | Kanıt |
|---|---|
| Bütün FR ve NFR'ler en az bir testle değerlendirildi | Quality_Metrics_Report, bölüm 3.2: 41/41; Traceability_Matrix.xlsx |
| v1.1'de bütün testler geçti | yurutme_kaydi.yaml: 172 Pass, 0 Fail, 0 Blocked, 0 Not Run; JUnit çıktıları 05_Dynamic_Testing/sonuclar/v1.1/ |
| Uyumluluk kuralları SRS'teki sınır değerlerle çalışıyor | Unit_Test_Report: BVA tabloları ve TC-UT testleri |
| Üretilen kod çalışır ve gizli değer içermez | TC-UT-70: 30 şemada derleme hatası 0, Ruff 0; TC-SEC-06: 30 pakette gitleaks 0; TC-ST-20: Docker derlemesi |
| Kod üretimi belirlenimci | TC-UT-72: aynı şemadan 20 ardışık üretimde 8 dosyanın özetleri aynı, NFR-05 |
| Yanıt süreleri hedefin çok altında | 05_Dynamic_Testing/performans/: Locust çıktıları |
| Proje belirteci, parolalar ve deneme anahtarları sızmıyor | TC-SEC-01, TC-SEC-02, TC-SEC-03 ve TC-SEC-10: veritabanı, log ve yanıt taramaları; TC-SEC-07 ve TC-SEC-08: kilitleme ve JWT |
| Kod bakım yapılabilir | Static_Analysis_Report: ortalama karmaşıklık 3,04, en yüksek 10, bakım yapılabilirlik indeksi 41 dosyanın hepsinde A |
| Bulunan bütün hatalar kapatıldı | Bug_Report.xlsx: 9 hata, 9 Closed; GitHub Issues |
| Değişiklik talebi kontrollü uygulandı | Change_Request.pdf: onay, etki analizi, testler, regresyon |

## 5. Hedef ve gerçekleşen metrikler

| Metrik | Hedef | v1.0 | v1.1 |
|---|---|---|---|
| Test Pass Rate | en az %95 | %99,36 | %100 |
| Requirements Coverage, FR ve NFR | %100 | %97,14 | %100 |
| Statement Coverage | en az %80 | %97,69 | %97,01 |
| Branch Coverage | en az %70 | %91,06 | %91,00 |
| Defect Density, hata/KLOC | hedef yok | 2,94 | 3,39 |
| Defect Closure Rate | açık kritik hata yok | %66,67 | %100 |
| Birim testi sayısı | en az 15 | 93 | 99 |
| Entegrasyon testi sayısı | en az 6 | 30 | 36 |
| Sistem testi sayısı | en az 8 | 22 | 24 |
| Regresyon testi | en az 5 | yok | 31 |

Test sonuçlarının dağılımı:
- **v1.0:** 155 Pass, 1 Fail, 0 Blocked, 1 Not Run.
- **v1.1:** 172 Pass, 0 Fail, 0 Blocked, 0 Not Run.

Hesapların ayrıntısı Quality_Metrics_Report'tadır.

## 6. v1.0 ve v1.1 karşılaştırması

| Konu | v1.0 | v1.1 |
|---|---|---|
| Kapsam | SRS v0.1'deki bütün gereksinimler | Hata düzeltmeleri ve CR-01 Deneme Alanı |
| Gereksinim | 23 FR, 12 NFR, 13 BR | 28 FR, 13 NFR, 15 BR |
| Test case | 157 | 172 |
| Başarısız veya yürütülmemiş test | TC-ST-20 Fail, TC-US-01 Not Run | yok |
| Açık hata | BUG-05 ve BUG-06 | yok |
| Backend SLOC | 2039 | 2652 |
| Karmaşıklığı 10'u aşan fonksiyon | 0 | 0 |

v1.1'de 3 yeni hata bulundu ve düzeltildi:
- **BUG-07:** 12 MiB üstü istekte nginx'in standart hata gövdesi döndürmemesi.
- **BUG-08:** api konteyneri yeni IP ile başlayınca nginx'in eski adrese gitmesi.
- **BUG-09:** Yeni başlatılan sunucuda ilk Deneme Alanı kurulumunun yavaş olması.

Üçü de ortamla ilgiliydi ve sistem testleriyle bulundu. Regresyon testlerinde mevcut davranışta bozulma görülmedi.

## 7. Açık hatalar ve kalan riskler

Açık hata yoktur. Kalan riskler:

| Risk | Açıklama | Önlem veya durum |
|---|---|---|
| Sağlayıcı değişiklikleri | Otomatik testler sahte sağlayıcı kullanır; sağlayıcılar yanıt biçimini değiştirirse otomatik testler bunu yakalamaz | Gerçek sağlayıcılarla elle deneme yapıldı; sürümler sabitlendi |
| Paylaşılan sunucu | Canlı sistem başka bir projeyle aynı sunucuda | Konteynerlere bellek ve işlemci sınırı kondu |
| Geçici adres | Canlı adres hesapsız cloudflared tüneliyle veriliyor ve yeniden başlatmada değişebilir | Adres UAT_Erisim.md'de güncel tutuluyor |
| Bağımlılık açıkları | Bugün 0 bilinen açık var; ileride yeni açıklar çıkabilir | pip-audit ve npm audit CI'da çalışıyor |
| UAT koşulu | AC-02.1'in "kalan 20 gün" kısmı değerlendiricilerce gözlenemedi; koşullu kabulün koşulu açık | Davranış TC-UT-56 ve TC-IT-27 ile sabitlenmiş saatle iki sürümde de doğrulandı. Kök neden işverenin gereksinim incelemesinde RR-03 olarak kayıtlı |

## 8. Yüksek kapsam hatasızlık demek değildir

v1.1'de satır kapsamı %97, dal kapsamı %91 ve bütün testler başarılı. Bu sonuçlar yazılımın hatasız olduğunu göstermez:
- Kapsam, bir satırın çalıştırıldığını ölçer; doğru sonucun kontrol edildiğini ölçmez. Zayıf bir doğrulama içeren test de kapsamı artırır.
- BUG-05, BUG-08 ve BUG-09 yüksek kapsama rağmen birim ve entegrasyon testlerinde görünmedi. Hata Docker imajında, nginx yapılandırmasında ve ilk açılış davranışındaydı; bunlar kapsam ölçümünün dışında kalır.
- Kod incelemesinde bulunan hataların dördü testlerle yakalanmayacak türdendi: FR-12 alfabe sıralamasında `q` harfi, `lxml` eksikliği, künyenin tekrar gönderilmesi, README'deki sekme karakteri.
- Testler yalnızca bizim düşündüğümüz senaryoları kapsar. Gereksinimi yanlış anladıysak test de aynı yanlışı yapar. Bu yüzden yorum kararları açıkça yazıldı ve işverene sunuldu.

Bu nedenle güvenimiz tek bir metriğe değil, birbirini tamamlayan faaliyetlere dayanır: inceleme, statik analiz, farklı seviyelerde test, regresyon ve kullanıcı geçerlemesi.

## 9. Standartlara yaklaşım

Bu proje aşağıdaki standartlara tam uygunluk iddia etmez. Ders yönergesi bu standartların içeriğini uyarlanmış bir biçimde istiyor; biz de onları bu şekilde kullandık.

| Standart | Nasıl kullanıldı |
|---|---|
| ISO/IEC/IEEE 29148, gereksinim mühendisliği | Gereksinimlerin tek anlamlı, doğrulanabilir ve izlenebilir olması incelendi. Belirsizlikler yorum kararlarıyla giderildi; her gereksinim RTM'de testlere bağlandı |
| ISO/IEC/IEEE 29119-2, test süreçleri | Planlama, tasarım, yürütme, raporlama ve kapanış adımları izlendi; giriş, çıkış, durdurma ve yeniden başlama kriterleri STP'de tanımlandı |
| ISO/IEC/IEEE 29119-3, test belgeleri | Test planı, test tasarımı, test case'ler, yürütme kayıtları, hata kayıtları ve raporlar bu belgedeki yapıya yakın hazırlandı |
| ISO/IEC/IEEE 29119-4, test teknikleri | EP, BVA, karar tablosu, durum geçişi, hata tahmini, statement ve branch kapsamı kullanıldı |
| ISO/IEC 25010, ürün kalitesi | NFR'ler kalite özelliklerine eşlendi: performans verimliliği, güvenlik, bakım yapılabilirlik, kullanılabilirlik, güvenilirlik |
| IEEE 1012, doğrulama ve geçerleme | Doğrulama ve geçerleme faaliyetleri ayrı planlandı; her faaliyetin sonucu kanıtla kaydedildi ve bu raporda bir araya getirildi |

## 10. Kabul kararı

Geliştirici ve QA ekibi olarak v1.1'i teslime uygun buluyoruz:
- Bütün gereksinimler test edildi ve bütün testler geçti.
- Açık hata yok.
- Kapsam ve kod kalitesi hedefleri karşılandı.
- Değişiklik talebi onaylandı, uygulandı ve regresyonla doğrulandı.

İşveren grubu 10 ve 11 Aralık 2026'da bağımsız UAT'yi yürüttü:
- 25 kabul kriterinden 24'ü Pass, hiçbiri Fail.
- 6 senaryodan 5'i Pass. Project Vision SM-05'e göre en az 5 senaryo Pass ise kabul veya koşullu kabul verilebilir; bu kural sağlanıyor.
- Tamamlanamayan tek kriter AC-02.1'dir. Geliştirici ekibin gönderdiği projenin son değişikliği 10 gün önce değil aynı gün yapılmıştı, bu yüzden ön koşul sağlanmadı ve sonuç Not Run oldu. Şemanın son sürümüyle açıldığı gözlendi. Kalan süre davranışı otomatik testlerde iki sürümde de geçti.
- Değerlendiricilerin 8 iyileştirme önerisi v1.2 listesine alındı, Issue #64. Hiçbiri kabul kriteri ihlali değil.

**Değerlendirici grubun kararı koşullu kabuldür.** Onay Malik Enes Alpaslan ve Yiğit Kaplan tarafından 11 Aralık 2026'da verildi. Koşul, AC-02.1'in son değişikliği gerçekten 10 gün önce yapılmış bir projeyle yeniden yürütülmesidir. Koşul 7. bölümde kalan riskler arasında izleniyor. Ayrıntılar UAT_Report.pdf'in 5. ve 6. bölümlerindedir.

## 11. Çıkarılan dersler

- **Testleri erken yazmak işe yaradı.** Test tasarımı koddan önce yazıldığı için kural motorundaki sınır değerler ilk sürümde doğru çıktı.
- **Ortam testleri birim testlerinin yerini tutmuyor, birim testleri de ortam testlerinin.** v1.1'deki üç hatanın üçü de çalışan sistemde bulundu.
- **Kod incelemesi testlerin göremediğini görüyor.** Karşılıklı inceleme dört gerçek hatayı canlıya çıkmadan buldu.
- **Yorum kararlarını yazmak tartışmayı kısalttı.** SRS'in sustuğu 32 yerde kararı bir kez yazıp herkesin aynı yere bakması tutarsızlıkları önledi.
- **Zamana bağlı kriterlerin test verisi önceden hazırlanmalı.** AC-02.1 için gereken 10 günlük proje uygulamada oluşturulamıyor; bu tür kriterlerin ön koşulu UAT başlamadan hazır olmalı. İşverenin gereksinim incelemesi de aynı sorunu RR-03 olarak buldu.
- **Kanıtı işin sırasında saklamak gerekiyor.** Sonradan kanıt toplamak, ham çıktıları o anda kaydetmekten çok daha zor oldu.

## 12. Gelecekte yapılabilecek iyileştirmeler

- Deneme Alanı için gerçek sağlayıcılarla CI'da düzenli çalışan bir duman testi.
- Daha geniş bir kullanıcı grubuyla kullanılabilirlik testi.
- Mutasyon testiyle testlerin hata yakalama gücünün ölçülmesi.
- Kalıcı bir alan adı ve sabit adresli barındırma.
- Arayüz kodu için kapsam ölçümü.

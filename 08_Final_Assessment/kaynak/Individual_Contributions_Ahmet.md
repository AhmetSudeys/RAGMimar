# Bireysel Katkı Raporu: Ahmet Sudeys Soylu

<table class="kunye">
<tr><td>Ders</td><td>Yazılım Doğrulama ve Geçerleme</td></tr>
<tr><td>Proje</td><td>RAGMimar</td></tr>
<tr><td>Hazırlayanlar</td><td>Ahmet Sudeys Soylu, Hakan İslam Özdoğan</td></tr>
<tr><td>Sürüm</td><td>v1.1</td></tr>
<tr><td>Tarih</td><td>8 Aralık 2026</td></tr>
</table>

## 1. Özet

| Bilgi | Değer |
|---|---|
| Öğrenci | Ahmet Sudeys Soylu |
| GitHub | AhmetSudeys |
| Ana sorumluluk | Backend: erişim, proje yönetimi, kural motoru, şema ve sürümler, yönetici ve katalog API'si, entegrasyon testleri, performans ve güvenlik testleri, sunucu |
| Commit | 150, birleştirme commit'leri hariç; 6 Aralık 2026 ile 8 Aralık 2026 arası |
| Açtığı PR | 32, hepsi birleşti |
| İncelediği PR | 8 |
| Açtığı Issue | 8 hata kaydı ve 1 değişiklik talebi |

Ham veri `08_Final_Assessment/ham/katki_AhmetSudeys.json` dosyasındadır: commit listesi, klasörlere göre dağılım, PR'lar, incelemeler ve Issue'lar. Commit sayısı tek başına katkının ölçüsü değildir; aşağıda işin içeriği anlatılıyor. PR bağlantıları `https://github.com/AhmetSudeys/RAGMimar/pull/<no>` biçimindedir.

## 2. İşveren aşaması

EmlakAsistan için işveren belgeleri ekip olarak hazırlandı ve `01_Requirements/EmlakAsistan_Isveren_Belgelerimiz/` klasörüne eklendi. Repo yapısını ve geliştirme kılavuzunun ilk halini kurarken bu belgeleri repoya koydu: 9542b8e, c33a6a9, 788ea0d.

## 3. Geliştirme

| Alan | Yaptığı iş | PR |
|---|---|---|
| Backend temeli | FastAPI uygulaması, veritabanı modeli ve göçler, standart hata yanıtı, sağlık kontrolü, ilk CI | #4 |
| Kural motoru | BR-01 ile BR-08 ve BR-12, durum hesabı, V ve S hesapları, uyumlu alternatifler | #6 |
| Proje ve şema API'si | Proje belirteci, künye doğrulaması, şema kaydı ve sürümler, saklama süresi ve temizlik | #8 |
| Şablonlar ve JSON | Hazır şablon uygulama, JSON dışa ve içe aktarma, BR-13 | #9 |
| Yönetici ve katalog API'si | JWT, bcrypt, hesap kilitleme, parola kuralı, katalog yönetimi | #11 |
| CR-01 Deneme Alanı | Backend: oturumlar, uygunluk, sağlayıcılar, deneme hattı. Arayüz: yükleme, anahtar, kurulum ve sohbet ekranı | #30, #31 |
| Arayüz yeniden tasarımı | Bütün ekranların yeni tasarıma geçirilmesi | #41 |
| Hata düzeltmeleri | BUG-05, BUG-06, BUG-07, BUG-08 ve BUG-09 | #32, #33, #36, #38, #54 |
| Kod kalitesi | Karmaşıklığı 10'u aşan fonksiyonların sadeleştirilmesi, araçlardaki Ruff bulguları | #40, #43, #52 |
| Üretilen kod | Üretilen README'de kolay kurulum anlatımı | #46 |

## 4. Testler

| Seviye | Yaptığı iş |
|---|---|
| Birim | Kural motoru, hesaplar, belirteç, künye, sürümler, JSON ve kimlik doğrulama testleri; CR-01 birim testleri |
| Entegrasyon | Entegrasyon test takımı, kapsam ölçümü ve kalite eşikleri: #14. CR-01 entegrasyon testleri |
| Sistem | CR-01 sistem testleri; BUG-07 ve BUG-08'i yeniden üreten testler |
| Performans | Sunucuda performans iş akışı ve v1.1 yük testleri: #44, #45 |
| Regresyon | Hataların yeniden testi ve regresyon seçimi: #39 |
| Kullanılabilirlik | Kullanılabilirlik oturumlarının yürütülmesi ve bulguların düzeltilmesi: #34, #42 |
| Yürütme kayıtları | v1.0'da TC-IT-30, v1.1'in bütün sonuçları: #28, #44, #47, #55 |

## 5. Belgeler

| Belge | PR |
|---|---|
| Software_Test_Plan ve Risk_Analysis | #1 |
| Unit, Integration ve Coverage raporları, CI kanıtı | #56 |
| System_Test_Report ve Regression_Test_Report | #57 |
| Static_Analysis_Report ve Code_Review_Report | #58 |
| Bug_Report, Change_Request ve Quality_Metrics_Report | #59 |
| VV_Summary_Report, AI_Usage_Declaration, README ve teslim kontrolü | #60 |
| GELISTIRME.md yorum kararları | çeşitli PR'larda |

## 6. Kod incelemesi

Hakan İslam Özdoğan'ın 8 PR'ını inceledi:

| PR | Konu | Sonuç |
|---|---|---|
| #2 | Test tasarımı | Değişiklik istedi: 3 bulgu, hepsi düzeltildi |
| #3 | Test önceliği güncellemesi | Onayladı |
| #7 | Katalog ve şablonlar | 2 bulgu: `lxml` eksikliği ve atlanan test, ikisi de düzeltildi |
| #10 | Kod üretici | Onayladı |
| #12 | Proje ve şema editörü ekranı | Onayladı |
| #13 | Kod üretim API'si ve yönetici ekranları | Onayladı |
| #15 | Sistem testleri | 3 bulgu: `size_gb` biçimi, seçici, Playwright sürümü; hepsi düzeltildi |
| #16 | Sunucu ve deploy | 2 bulgu: Vercel kullanımı ve sunucu anahtarı |

Kendi PR'larında Hakan'ın bulgularına yanıt verdi ve düzeltmeleri ayrı commit'lerle yaptı: #1, #4, #6, #8, #9, #11, #14.

## 7. Hata ve değişiklik yönetimi

- **Hata kayıtları:** BUG-01, BUG-02, BUG-03, BUG-04, BUG-05, BUG-07, BUG-08 ve BUG-09'u açtı. Hepsinde yeniden üretim adımlarını ve kök nedeni yazdı; düzeltme ve yeniden test sonucunu yorumla kaydetti.
- **Değişiklik talebi:** CR-01'i hazırladı, işverene sundu, onaydan sonra uyguladı ve regresyonunu yaptı. Issue #29.

## 8. UAT

UAT paketi ve erişim bilgisi Hakan İslam Özdoğan tarafından hazırlandı. Ahmet, UAT'ye açılan v1.1'in testlerini tamamladı ve canlı sistemin güncel sürümle çalışmasını sağladı. Değerlendiriciler için rehber dosyasını hazırladı. UAT sonuçlarını UAT_Report'a işledi, geri bildirimlere ekibin yanıtını yazdı ve iyileştirme önerilerini Issue #64'te topladı.

# Bireysel Katkı Raporu: Hakan İslam Özdoğan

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
| Öğrenci | Hakan İslam Özdoğan |
| GitHub | HakaniOzdogan |
| Ana sorumluluk | Frontend, katalog ve şablon verisi, kod üretici, sistem testleri, test yürütme kayıtları, hata yönetimi, UAT |
| Commit | 76, birleştirme commit'leri hariç; 6 Aralık 2026 ile 8 Aralık 2026 arası |
| Açtığı PR | 18, hepsi birleşti |
| İncelediği PR | 7 |
| Açtığı Issue | 1 hata kaydı |

Ham veri `08_Final_Assessment/ham/katki_HakaniOzdogan.json` dosyasındadır: commit listesi, klasörlere göre dağılım, PR'lar, incelemeler ve Issue'lar. Commit sayısı tek başına katkının ölçüsü değildir; aşağıda işin içeriği anlatılıyor. PR bağlantıları `https://github.com/AhmetSudeys/RAGMimar/pull/<no>` biçimindedir.

## 2. İşveren aşaması

EmlakAsistan için işveren belgeleri ekip olarak hazırlandı ve `01_Requirements/EmlakAsistan_Isveren_Belgelerimiz/` klasöründe duruyor.

## 3. Geliştirme

| Alan | Yaptığı iş | PR |
|---|---|---|
| Frontend temeli | React ve Vite yapısı, yönlendirme, giriş ve RAG tanıtım ekranı | #5 |
| Katalog ve şablonlar | Başlangıç kataloğu, 3 hazır şablon, seed komutu, paketlerin sabit sürümlerle doğrulanması | #7 |
| Kod üretici | Jinja2 şablonları, 8 dosyalık paket, requirements birleştirme, mermaid akışı, belirlenimcilik | #10 |
| Şema editörü | Proje oluşturma, künye formu, şema editörü ekranı | #12 |
| Kod üretim API'si ve ekranlar | Üretim, önizleme ve ZIP uç noktaları; kod önizleme ve yönetici ekranları | #13 |
| Sunucu | Sunucu kurulumu, main'e bağlı otomatik deploy, kaynak sınırları, tünel | #16, #22 |
| Statik analiz düzeltmeleri | v1.0 statik analizinde çıkan sorunların düzeltilmesi | #26 |
| OpenRouter seçeneği | N3, N6 ve N7 modellerine tek anahtarla erişim, Y-32; Qdrant Cloud'un pasif yapılması | #48, #49, #50 |

## 4. Testler

| Seviye | Yaptığı iş |
|---|---|
| Test tasarımı | EP, BVA, karar tablosu ve durum geçişi tasarımları; test listesi ve izlenebilirlik tablosu: #2, #3 |
| Birim | Kod üretici ve katalog testleri |
| Sistem | Sistem test takımı, Playwright ile arayüz akışları: #15 |
| Performans ve güvenlik | Locust senaryoları, güvenlik testleri, v1.0 ölçümleri: #23 |
| Yürütme kayıtları | v1.0 test sonuçları, elle yürütme formu, yönetici gerektiren sistem testleri: #25, #27 |
| Statik analiz | v1.0 ölçümleri ve statik analiz betiği: #26 |

## 5. Belgeler

| Belge | PR |
|---|---|
| Test_Design, Test_Cases ve Traceability_Matrix | #2 |
| Sunucu kılavuzu, SUNUCU.md | #16, #22 |
| UAT paketi, sonuç formu ve erişim bilgisi | #25, #51 |
| Kullanılabilirlik testi materyalleri: görev metinleri, gözlemci formu, bilgilendirme formu | #25 |

## 6. Kod incelemesi

Ahmet Sudeys Soylu'nun 7 PR'ını inceledi:

| PR | Konu | Sonuç |
|---|---|---|
| #1 | Test planı ve risk analizi | Değişiklik istedi: test önceliği kuralı ve iki küçük bulgu, hepsi düzeltildi |
| #4 | Backend temeli | Onayladı; iki öneri, biri sonraki adımda uygulandı |
| #6 | Kural motoru | FR-12 sıralamasında `q` harfi eksikliğini buldu, düzeltildi |
| #8 | Proje ve şema API'si | Künye tekrar kaydında KOD_ÜRETİLDİ durumunun bozulmasını buldu, düzeltildi |
| #9 | Şablonlar ve JSON | Onayladı; bir not |
| #11 | Yönetici API'si | Onayladı; zamanlama üzerinden hesap tahmini notu |
| #14 | Entegrasyon testleri | 2 bulgu: README yolları ve test temizliği, ikisi de düzeltildi |

Kendi PR'larında Ahmet'in bulgularına yanıt verdi ve düzeltmeleri ayrı commit'lerle yaptı: #2, #7, #15, #16.

## 7. Hata ve değişiklik yönetimi

- **Hata kayıtları:** BUG-06'yı açtı: proje adındaki satır sonunun üretilen README'de ikinci bir mermaid bloğu açması.
- **Değişiklik talebi:** CR-01 uygulandıktan sonra Deneme Alanı'na OpenRouter seçeneğini ekledi: #48, #49.

## 8. UAT ve kullanılabilirlik

- UAT paketini hazırladı: 6 senaryo, User Stories'ten alınan kabul kriterleri ve sonuç formu: 5e661be.
- İşveren grubunun erişeceği canlı adresi, sürüm ve sunucu bilgisini yazdı ve v1.1'e güncelledi: acf66c2, 1f49274.
- Kullanılabilirlik testinin görev metinlerini, gözlemci formunu ve özet betiğini hazırladı: 588d30e.

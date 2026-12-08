# Kod İnceleme Raporu

<table class="kunye">
<tr><td>Ders</td><td>Yazılım Doğrulama ve Geçerleme</td></tr>
<tr><td>Proje</td><td>RAGMimar</td></tr>
<tr><td>Hazırlayanlar</td><td>Ahmet Sudeys Soylu, Hakan İslam Özdoğan</td></tr>
<tr><td>Sürüm</td><td>v1.0 ve v1.1</td></tr>
<tr><td>Tarih</td><td>8 Aralık 2026</td></tr>
</table>

## 1. İnceleme süreci

Her iş kendi dalında yapıldı ve GitHub'da Pull Request olarak gönderildi. İş adımlar halinde ilerledi; bir adımı bir öğrenci, sonrakini diğeri yaptı. Sıradaki adımı yapacak öğrenci, kendi adımına başlamadan önce diğerinin PR'ını inceledi.

İncelemede bakılan ölçütler:

| Ölçüt | Ne kontrol edildi |
|---|---|
| Algoritmik doğruluk | Kodun ve testlerin SRS'teki kurallarla, sınır değerlerle ve yorum kararlarıyla aynı olması |
| Okunabilirlik | Adlandırma, açıklamalar, fonksiyonların tek iş yapması |
| Modülerlik | Katmanların ayrılması: yönlendirici, servis, kural motoru, veri |
| Tekrar | Aynı mantığın birden fazla yerde yazılmaması |
| Hata yönetimi | Standart hata gövdesi, istisnaların doğru koda çevrilmesi, temizlik |
| Güvenlik | Belirteç ve parola saklama, girdi doğrulama, gizli değer, log içeriği |
| Test yeterliliği | Testlerin gereksinimi gerçekten ölçmesi, atlanan veya yanlış seçici kullanan test |

İnceleyen kişi:
1. Dalı kendi bilgisayarında çalıştırdı; testleri ve gerektiğinde Docker'daki uygulamayı denedi.
2. Bulguları PR'a önem derecesi ve ölçütüyle yazdı.
3. Düzeltme gerekiyorsa "Request changes" ile geri gönderdi. Düzeltmeler aynı dalda ayrı commit'lerle yapıldı ve hangi bulgunun hangi commit'le kapandığı yorumla bildirildi.
4. CI yeşil olunca onaylayıp birleştirdi.

PR'ın sahibi bulgulara kısa bir yanıt yazdı. Ham veriler `04_Static_Verification/ham/kod_inceleme/` klasöründedir: PR listesi, incelemeler, yorumlar ve satır yorumları, `gh` ile alındı.

## 2. Özet

| Ölçü | Değer |
|---|---|
| Birleşmiş PR | 47 |
| Diğer öğrencinin incelediği PR | 15: Ahmet'in açtığı 7, Hakan'ın açtığı 8 |
| Değişiklik istenen PR | 2: #1 ve #2 |
| İncelemede yazılan bulgu | 21 |
| Düzeltilen bulgu | 17 |
| Not olarak bırakılan veya kabul edilen | 4 |

Her öğrenci diğerinin kodunu birden fazla PR'da inceledi:
- Ahmet Sudeys Soylu'nun incelediği PR'lar: #2, #3, #7, #10, #12, #13, #15, #16.
- Hakan İslam Özdoğan'ın incelediği PR'lar: #1, #4, #6, #8, #9, #11, #14.

## 3. İncelenen PR'lar ve bulgular

Bağlantılar `https://github.com/AhmetSudeys/RAGMimar/pull/<no>` biçimindedir.

| PR | Açan, inceleyen | Bulgu | Ölçüt, önem | Geliştirici yanıtı ve kapanış |
|---|---|---|---|---|
| #1 Test planı ve risk analizi | Ahmet, Hakan | Aynı skorlu riskler farklı test önceliği almış; STP'deki "skora göre öncelik" kuralı uygulanamıyor | Doğruluk, izlenebilirlik; Orta | Haklı bulundu. Kural risks.yaml'a yazıldı ve betikte denetleniyor: 36c4be5, 2a4ce0b |
| #1 | Ahmet, Hakan | "Bu riskler P1 önceliğindedir" cümlesi tablodaki değerlerle çelişiyor | Doğruluk; Düşük | Düzeltildi: 9603796 |
| #1 | Ahmet, Hakan | Sürüm tablosu iki geliştirme bilgisayarını ayırmıyor | Okunabilirlik; Düşük | Aynı turda düzeltildi, Hakan ikinci incelemede onayladı |
| #2 Test tasarımı ve test listesi | Hakan, Ahmet | BR-03 api dağıtımlı vektör deposu için test edilmiyor | Test yeterliliği; Orta | TC-UT-76 eklendi: 6aa63c1 |
| #2 | Hakan, Ahmet | TC-UT-20 iki ayrı kontrolü birleştiriyor | Test yeterliliği; Düşük | Ayrıldı, teknik sayıları güncellendi: a195db4 |
| #2 | Hakan, Ahmet | TASLAK durumunda künye değişikliği tabloda yok | Doğruluk; Düşük | TC-UT-40'a eklendi: 5284110 |
| #4 Backend temeli | Ahmet, Hakan | Tabloda olmayan 400 durumu `INTERNAL_ERROR` koduyla dönebilir | Hata yönetimi; öneri | Sonraki adımda düzeltildi: 400 artık 422, f217adf |
| #4 | Ahmet, Hakan | Sağlık kontrolü istekleri erişim logunu dolduruyor | Okunabilirlik; öneri | Not olarak bırakıldı |
| #6 Kural motoru | Ahmet, Hakan | FR-12 sıralamasında Türk alfabesi dizisinde `q` eksik; Q ile başlayan bileşenler başa diziliyor ve 5 adaylık sınırda uyumlu bir aday listeden düşüyor | Algoritmik doğruluk; Orta | Düzeltildi, test genişletildi: da04781 |
| #7 Katalog ve şablonlar | Hakan, Ahmet | HTML ve Karma Yükleyici üretilen kodda `lxml` olmadan çalışmıyor; doğrulama aracı yalnızca import ettiği için yakalamıyor | Algoritmik doğruluk, test yeterliliği; Orta | `lxml` çekirdek paketlere eklendi, araç gerçek bir HTML okuyor: 2119d9b |
| #7 | Hakan, Ahmet | TC-UT-74'ün kabul kriteri kısmı koşulsuz atlanıyor | Test yeterliliği; Orta | Kural motoruyla tamamlandı: bcb3855 |
| #8 Proje ve şema API'si | Ahmet, Hakan | Aynı künyenin tekrar gönderilmesi KOD_ÜRETİLDİ durumunu bozuyor | Algoritmik doğruluk; Orta | Künye değişmediyse durum korunuyor, test eklendi: bfc2269 |
| #9 Şablonlar ve JSON | Ahmet, Hakan | `ice_aktar` async tanımlı ama senkron veritabanı oturumu kullanıyor | Modülerlik; Bilgi | Not olarak bırakıldı; engel değil |
| #11 Yönetici API'si | Ahmet, Hakan | Kayıtlı olmayan e-postada bcrypt çalışmadığı için yanıt süresinden hesabın varlığı tahmin edilebilir | Güvenlik; Bilgi | Ödev kapsamında kabul edildi, not bırakıldı |
| #14 Entegrasyon testleri | Ahmet, Hakan | README'deki `..\tools\...` yollarında `\t` sekmeye dönüşmüş | Doğruluk; Orta | Düzeltildi: e4878de |
| #14 | Ahmet, Hakan | Kalıcılık testinde hata olursa test projeleri gerçek sistemde kalıyor | Hata yönetimi; Düşük | `try` kapsamı genişletildi: 432aabe |
| #15 Sistem testleri | Hakan, Ahmet | Test `size_gb` değerini yanlış biçimde bekliyor; API `"0,76 GB"` döndürüyor | Algoritmik doğruluk; Orta | Düzeltildi: 0f44ab1 |
| #15 | Hakan, Ahmet | `get_by_label` seçicisi iki öğe buluyor, test her zaman başarısız | Test yeterliliği; Orta | Rol tabanlı seçiciye geçildi: 74993b5 |
| #15 | Hakan, Ahmet | Playwright bağımlılıklarda sabitlenmemiş | Test ortamı; Düşük | `playwright==1.65.3` eklendi: 42605e0 |
| #16 Sunucu ve deploy | Hakan, Ahmet | Canlı kurulum Vercel'e dayanıyor, kılavuz Vercel kullanılmamasını istiyor | Uyum; Orta | Tünel adresine geçildi, P15'in kalanında |
| #16 | Hakan, Ahmet | Sunucu anahtarı her çalıştırmada ilk görüşte güvenilerek alınıyor | Güvenlik; Düşük | Öğrenci projesi için kabul edildi |

Bulgu çıkmayan incelemeler:
- #3: test önceliği güncellemesi.
- #10: kod üretici. İnceleyen; algoritmik doğruluğu, bağımlılıkları, gizli değer güvenliğini ve belirlenimciliği kontrol etti.
- #12: proje ve şema editörü ekranı. Backend uyumu, arayüz metinleri ve HTML basmama kontrol edildi.
- #13: kod üretim API'si. BR-07, Y-08, FR-16 ve hata zinciri kontrol edildi.

## 4. İnceleme dışında kalan PR'lar

- **#5, frontend temeli:** İncelenmeden birleşti. Bu durum iyileştirme notlarına N-15 olarak yazıldı. Telafi için Hakan'ın sonraki frontend PR'ları, yani #12, #13 ve #15, satır satır incelendi.
- **7 Aralık akşamından sonraki 31 PR, #22 ile #57 arası:** İş bölümü değişti; kalan adımları büyük ölçüde bir öğrenci yürüttü. Bu PR'lar ikinci bir öğrencinin incelemesi olmadan, açan kişi tarafından birleştirildi. Bunun yerine:
  - Her PR'da birim, entegrasyon ve statik analiz CI işleri yeşil olmadan birleştirme yapılmadı.
  - Arayüzü değiştiren her PR'da Playwright sistem testleri çalışan sisteme karşı yürütüldü.
  - Hata düzeltmelerinde önce hatayı gösteren test ayrı commit'te kaydedildi.
  - Bulunan hatalar GitHub Issues'ta kayıt altına alındı: BUG-05 ile BUG-09.

  Bu dönemdeki PR açıklamaları, her değişikliğin nasıl doğrulandığını ve hangi testlerin çalıştığını yazar. Bağımsız insan incelemesinin yokluğu kalan bir süreç riskidir ve V&V özetinde yer alır.

## 5. İncelemenin bulduğu hataların etkisi

İncelemede bulunan hataların dördü testler tarafından yakalanmayacak türdendi:
- `q` harfi: yalnızca Q ile başlayan bir bileşen 5. sıraya düştüğünde görünür.
- `lxml`: yalnızca HTML dosyası okunduğunda ortaya çıkar.
- Künye tekrar gönderimi: yalnızca kod üretildikten sonra aynı künye kaydedildiğinde görünür.
- README'deki sekme karakteri.

İnceleme bu hataları canlıya çıkmadan buldu. Ayrıca test kodunda üç hata yakalandı. Atlanan test ve yanlış seçici gibi bu hatalar, testlerin geçmesini değil, gerçekten ölçmesini sağladı.

## 6. Değerlendirme

- İlk aşamada iki öğrenci birbirinin kodunu düzenli olarak inceledi: 15 PR, 21 bulgu, 17 düzeltme. Her düzeltmenin commit'i ve geliştiricinin yanıtı PR'da kayıtlı.
- Bulguların çoğu algoritmik doğruluk ve test yeterliliği ölçütlerindeydi; güvenlikle ilgili iki bulgu düşük riskli olarak kabul edildi.
- Sonraki aşamada bağımsız inceleme yerini otomatik denetimlere bıraktı. Bu denetimler CI, sistem testleri ve statik analiz eşikleriydi. Bu aşamada bulunan BUG-07, BUG-08 ve BUG-09'un üçü de otomatik testler sayesinde bulundu. Yine de iki kişinin bakışı bazı tasarım sorunlarını daha erken yakalayabilirdi.

# Yapay Zeka Kullanım Beyanı

<table class="kunye">
<tr><td>Ders</td><td>Yazılım Doğrulama ve Geçerleme</td></tr>
<tr><td>Proje</td><td>RAGMimar</td></tr>
<tr><td>Hazırlayanlar</td><td>Ahmet Sudeys Soylu, Hakan İslam Özdoğan</td></tr>
<tr><td>Sürüm</td><td>v1.1</td></tr>
<tr><td>Tarih</td><td>8 Aralık 2026</td></tr>
</table>

## 1. Kullanılan araç

| Araç | Nasıl kullanıldı |
|---|---|
| Anthropic Claude, Claude Code | Repo üzerinde çalışan kodlama asistanı. Dosya okuma ve yazma, test ve araç çalıştırma, git ve GitHub komutları |

Yapay zeka desteğiyle oluşturulan commit'ler `Co-Authored-By: Claude` satırını taşır; bu satır git geçmişinde görülebilir.

## 2. Kullanım amaçları

| Alan | Yapay zekanın katkısı | Ekibin işi |
|---|---|---|
| Uygulama kodu | Backend servisleri, API uç noktaları, arayüz bileşenleri ve kod üretici şablonlarının yazımı | Mimari ve modül sınırları, veri modeli, her PR'ın çalıştırılarak kontrolü |
| Testler | Birim, entegrasyon, sistem, güvenlik ve performans testlerinin kodu | Test tasarımı, önceliklendirme, beklenen sonuçların SRS'ten belirlenmesi, sonuçların değerlendirilmesi |
| Belgeler | Test planı, test tasarımı ve raporların taslakları, tabloların ham verilerden üretilmesi | Belgelerin içeriğinin, sayıların ve kararların kontrolü; düzeltme istekleri |
| Üretim betikleri | Excel ve PDF üreten betikler, metrik ve tablo betikleri | Hangi çıktının hangi kaynaktan üretileceğinin belirlenmesi |
| Kod incelemesi | İncelenen PR'da dalın çalıştırılması ve olası sorunların listelenmesi | Bulguların doğrulanması, PR'a yazılması, kabul veya ret kararı |
| Statik analiz ve hata ayıklama | Araç çıktılarının yorumlanması, karmaşıklığı yüksek fonksiyonların sadeleştirilmesi, hataların kök neden analizi | Hangi bulgunun düzeltileceğine ve önceliğine karar verilmesi |
| Kullanılabilirlik | Tanımlı kullanıcı profilleriyle simüle edilen oturumların yürütülmesi, Y-22 | Profillerin ve görevlerin tanımı, bulguların değerlendirilmesi |

Kullanılabilirlik oturumlarındaki üç katılımcı gerçek kişi değildir. Yapay zeka, alan uzmanı, öğrenci ve deneyimli geliştirici profillerinde arayüzü kullanarak görevleri yürüttü. Bu yöntem Y-22'de ve ilgili raporlarda açıkça yazılıdır. Gerçek kullanıcı geçerlemesi, işveren grubunun bağımsız UAT'siyle yapılır.

## 3. Ekibin verdiği kararlar

Aşağıdaki kararlar ekip tarafından verildi; yapay zeka bu kararlarda seçenek ve gerekçe sunmakla sınırlı kaldı:
- **Mimari:** FastAPI, PostgreSQL, React ve Docker Compose yapısı; saf fonksiyonlu kural motoru; tek işçili api ve bellekte tutulan deneme oturumları.
- **Yorum kararları:** SRS'in açık bıraktığı 32 nokta, Y-01 ile Y-32. Örneğin chunk_size'ın token olması, alternatif listesinin sınırı, 405 ve 409 yanıtlarının kullanımı.
- **Katalog içeriği:** Hangi bileşenlerin katalogda olacağı, hazır şablonların seçimi, OpenRouter seçeneğinin eklenmesi.
- **Test önceliği:** Risk puanları, P1 testlerin seçimi, kapsam dışı bırakılanlar.
- **Değişiklik talebi:** CR-01'in kapsamı ve işverene sunulması.
- **Teslim kararları:** Hangi hatanın hangi sürümde düzeltileceği, hangi riskin kabul edileceği.

## 4. Çıktıların nasıl doğrulandığı

Yapay zekanın ürettiği hiçbir çıktı doğrudan doğru kabul edilmedi. Doğrulama yolları:

| Yol | Ne sağladı |
|---|---|
| Otomatik testler | 172 test case; birim, entegrasyon, sistem, güvenlik ve performans |
| CI | Her push ve PR'da testler, Ruff, Radon, ESLint ve gitleaks; kırmızı CI ile birleştirme yapılmadı |
| Statik analiz | Karmaşıklık, tekrar, kod kokusu ve bağımlılık açıkları; eşikler CI'da zorunlu |
| Karşılıklı PR incelemesi | 15 PR'da ikinci öğrencinin incelemesi; 21 bulgu |
| Elle yürütülen testler | Docker derlemeleri, nginx sınırları, kalıcılık, arayüzde gerçek tıklamalar |
| SRS ile karşılaştırma | Her sayısal sınır, mesaj ve durum kodu SRS PDF'inden okunup testteki beklenen sonuçla karşılaştırıldı |
| Ham kanıt | Her rapordaki sayı, ilgili klasörde saklanan araç çıktısından gelir |

## 5. Yapılan düzeltme örnekleri

Yapay zekanın ürettiği kodda ve belgelerde bulunan, sonra düzeltilen gerçek hatalardan örnekler:

| Nerede bulundu | Sorun | Düzeltme |
|---|---|---|
| PR #6 incelemesi | FR-12 sıralamasında Türk alfabesi dizisinde `q` harfi yoktu | da04781 |
| PR #7 incelemesi | HTML yükleyicisi `lxml` olmadan çalışmıyordu; doğrulama aracı yalnızca import ettiği için yakalamamıştı | 2119d9b |
| PR #8 incelemesi | Aynı künyenin tekrar kaydedilmesi KOD_ÜRETİLDİ durumunu bozuyordu | bfc2269 |
| PR #15 incelemesi | Sistem testi `size_gb` değerini yanlış biçimde bekliyordu; bir seçici iki öğe bulup testi hep başarısız kılıyordu | 0f44ab1, 74993b5 |
| PR #14 incelemesi | README'deki Windows yollarında `\t` sekme karakterine dönüşmüştü | e4878de |
| BUG-05 | Üretilen Dockerfile, torch'u CUDA paketleriyle birlikte birkaç GB indiriyordu | PR #33 |
| BUG-06 | Proje adındaki satır sonu, üretilen README'de ikinci bir mermaid bloğu açıyordu | PR #32 |
| BUG-09 | tiktoken dosyası imajda yoktu; ilk deneme kurulumu indirmeyi bekliyordu | 7768b74 |
| Statik analiz | İki fonksiyonun karmaşıklığı 10'u aşmıştı: 15 ve 13 | PR #52 |
| Rapor kontrolü | Taslak raporlarda yanlış commit numarası, yanlış test ID'si ve doğrulanmamış iddialar vardı; kaynak kayıtlarla karşılaştırılıp düzeltildi | İlgili rapor commit'leri |

Bu örnekler, yapay zeka çıktısının kontrol edilmeden kullanılmasının neden doğru olmayacağını gösteriyor. Düzeltmelerin çoğu insan incelemesinden ya da çalışan sistemde yapılan testten çıktı.

## 6. Sorumluluk

Teslim edilen kodun, testlerin ve belgelerin sorumluluğu ekibe aittir. Ekip üyeleri:
- kendi alanlarındaki modülleri, testleri ve kararları açıklayabilir;
- bir testin neyi ölçtüğünü ve neden o sonucu beklediğini anlatabilir;
- raporlardaki her sayının hangi ham çıktıdan geldiğini gösterebilir.

Repoya parola, API anahtarı veya kişisel veri girmedi. Yapay zekaya gerçek API anahtarı ya da parola verilmedi. Testlerde kullanılan geçici yönetici hesapları rastgele parolayla açıldı ve parolalar hiçbir yere yazılmadı; canlı sistemdeki yönetici hesapları ve gizli değerler ekip tarafından oluşturuldu.

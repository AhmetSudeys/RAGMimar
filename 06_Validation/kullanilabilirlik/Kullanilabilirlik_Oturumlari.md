# Kullanılabilirlik oturumları kaydı

RAGMimar

Hazırlayanlar: Ahmet Sudeys Soylu, Hakan İslam Özdoğan

Sürüm: v1.1 adayı, 7 Aralık 2026

Bu dosya NFR-09 ve TC-US-01 için yürütülen oturumların ham kaydıdır. Kullanılabilirlik bölümü raporlarda bu kayıttan yazılacak.

## 1. Yöntem

- Görevler, okunan metin ve ölçütler `gorev_metinleri.md` ve `gozlemci_formu.md` dosyalarındaki gibidir: G1, G2 ve G3; görev başına en fazla 10 dakika; tamamlama oranı en az %80 ve her görevde medyan süre en fazla 5 dakika.
- Ekip dışından katılımcı bulunamadığı için oturumlar, Y-22'de belirtildiği gibi, tanımlı kullanıcı profilleriyle simüle edilmiş üç katılımcıyla yürütüldü. Bu yüzden `bilgilendirme_ve_onay.md` formu kullanılmadı.
- Her oturum birbirinden bağımsız, yeni bir tarayıcı oturumuyla, 1366x768 pencerede yapıldı. Katılımcı yalnızca ekranda gördüğüne göre ilerledi; uygulamanın kaynak koduna ve belgelerine erişmedi.
- Süreler görev metni okunduktan sonra başlayıp görev bitince duran gerçek saat süreleridir.
- Uygulama: v1.1 adayı (main 125c9af), yerel Docker Compose, `http://localhost:8080`.

| Kod | Profil | Deneyim |
|---|---|---|
| K1 | Belediye arşiv ve bilgi yönetimi biriminde çalışan kütüphaneci | az |
| K2 | E-ticaret şirketinde web yazılım geliştiricisi | az |
| K3 | Bankanın veri bilimi ekibinde kıdemli veri bilimci | çok |

Bu turdan önce, yeniden tasarımdan önceki arayüzde bir ön değerlendirme turu yapıldı (`yz_on_degerlendirme/ozet.md`). O turun bulguları (K-01-K-09) yeni arayüzde ele alındı.

## 2. Sonuçlar

| Katılımcı | G1 | G2 | G3 | Hata | Tekrar | Yardım |
|---|---|---|---|---|---|---|
| K1 | 2:25 | 0:53 | 0:13 | 0 | 0 | G1'de 1 |
| K2 | 1:10 | 0:40 | 0:16 | 0 | 0 | 0 |
| K3 | 1:33 | 1:06 | 0:41 | 0 | 0 | 0 |

| Görev | Deneme | Tamamlayan | Oran | Medyan süre |
|---|---|---|---|---|
| G1 | 3 | 3 | %100 | 93 sn |
| G2 | 3 | 3 | %100 | 53 sn |
| G3 | 3 | 3 | %100 | 16 sn |

- Toplam tamamlama oranı %100 (9/9), eşik %80. Her görevde medyan süre 300 saniyenin altında.
- NFR-09 ölçütü karşılandı. Özet: `Kullanilabilirlik_Sonuclari.xlsx`, `tools/xlsx/kullanilabilirlik.py` çıktısı.
- K1'in G1 süresinin yaklaşık 45 saniyesi, oturumu yürüten betikteki bir Türkçe karakter kodlama hatasından geldi. Kullanıcı hatası sayılmadı. Proje adı alanının etiketi alanına doğru bağlıdır; ayrıca denetlendi, `get_by_label("Proje adı")` tek alan buluyor.
- K1'in G1'deki yardım isteği: editörde bağlantıyı yeniden kopyalayacak bir düğme aradı. Bağlantıyı zaten oluşturma penceresinde kopyalamıştı.

Ayrıntılar katılımcı klasörlerinde: `oturumlar/K1-K3/gozlem_formu.md`, `sonuc.yaml`, `adimlar.jsonl` ve ekran görüntüleri.

## 3. Bulgular ve geliştirici yanıtı

| No | Bulgu | Gören | Önem | Yanıt |
|---|---|---|---|---|
| B-01 | Bileşen ayrıntısı açılınca "Bu bileşeni seç" düğmesi sağ sütunda görünür alanın altında kalabiliyor. | K2, K3 | Orta | Düzeltildi: açılan ayrıntı görünür alana kaydırılıyor (4322bc9). |
| B-02 | Uyumlu alternatifler arasında fark gösterilmiyor; seçim tahminle yapılıyor. | K1, K2, K3 | Orta | Düzeltildi: her alternatifin altında boyut, token sınırı, diller ve dağıtım türü yazıyor (4322bc9). |
| B-03 | Proje bağlantısı oluşturma penceresi kapandıktan sonra editörde kopyalanamıyor. | K1 | Orta | Düzeltildi: editörün bilgi satırında "Proje bağlantısını kopyala" var (8931dd5). Ön değerlendirmede de görülmüştü (K-02). |
| B-04 | Üretilen README, Ollama modelinin kurulmasını ve Docker'dan Ollama'ya bağlanmayı anlatmıyor. | K3 | Orta | Düzeltildi: Ollama veya HuggingFace modeli seçiliyse README'de "Yerel modeller" bölümü var. Önce başarısız olan test 3b2ecfc, düzeltme 52fce78. |
| B-05 | ZIP indirildikten sonra ne yapılacağı belli değil. | K1 | Düşük | Düzeltildi: kod önizlemede sonraki adımlar kısaca yazıyor (af92250). |
| B-06 | Embedding, retriever, api, yerel gibi terimler ve BR-01 gibi kural kodları az deneyimli kullanıcıya yabancı. | K1 | Düşük | Kısmen. Düğüme tıklanınca aşamanın ne yaptığı anlatılıyor, künye sayfasında künyenin hangi kuralları etkilediği yazıyor. Kural kodlarının gösterilmesi FR-11'in gereği. |
| B-07 | Depolama tahmini 1024 tabanlı hesaplanıyor ama "GB" yazıyor. | K3 | Düşük | Değiştirilmedi: BR-12 GB değerini `S / 1073741824` olarak tanımlıyor (Y-29). |
| B-08 | Parça uzunluğu cl100k_base ile sayılıyor, embedding modelinin kendi tokenizer'ı farklı. | K3 | Düşük | Değiştirilmedi: Y-05 kararı. Bilinen sınırlama olarak raporlanacak. |
| B-09 | `config.yaml`'da Karma Yükleyici için DirectoryLoader yazıyor, kod uzantıya göre yükleyici seçiyor. | K3 | Düşük | Kısmen. README tablosu kodda kullanılan yükleyicileri gösteriyor (N-30). `config.yaml` katalogdaki sınıf yolunu taşır (GELISTIRME.md 6.6). |
| B-10 | Kod önizlemedeki mimari diyagramda N3'ten N4'e iki ok çiziliyor. | K2 | Düşük | Değiştirilmedi: diyagram GELISTIRME.md 6.6'daki iki akışı (indeksleme ve sorgu) ayrı ayrı çizer, iki akış da N3 ve N4'ten geçer. |
| B-11 | Deneme Alanı kutusunun neden kapalı olduğu ilk bakışta anlaşılmıyor. | K1 | Düşük | Nedenler kutunun içinde listeleniyor (FR-24). Bu görevlerin kapsamı dışında. |

Düzeltmelerden sonra bütün sistem testleri yeniden çalıştırıldı: 24/24 geçti. Birim testleri: 268/268.

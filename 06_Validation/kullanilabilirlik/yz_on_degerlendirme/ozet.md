# Yapay zeka destekli kullanılabilirlik ön değerlendirmesi

RAGMimar

Hazırlayanlar: Ahmet Sudeys Soylu, Hakan İslam Özdoğan

Sürüm: v1.1 öncesi (yerel, main eccc4ee), 7 Aralık 2026

## Bu çalışma nedir, ne değildir

Bu çalışma NFR-09 ve TC-US-01'in istediği insan katılımlı kullanılabilirlik testi **değildir** ve onun yerine geçmez. Ekip dışından üç gerçek katılımcı bulunamadığı için, insan testinden önce arayüzdeki sorunları bulmak amacıyla üç ayrı yapay zeka ajanı farklı kullanıcı profilleriyle uygulamayı kullandı.

- Katılımcılar insan değildir: A1, A2 ve A3 birer yapay zeka ajanıdır (Claude Code alt ajanları).
- Her ajan ayrı çalıştı, birbirinin sonucunu görmedi. Kaynak koda, repodaki belgelere ve API'ye erişmemesi istendi. Uygulamayı yalnızca tarayıcıdan kullandı: Playwright ve Chromium, 1366x768 pencere. Her adımdan sonra ekran görüntüsüne bakarak karar verdi.
- Görev metinleri insan testindekiyle aynıdır (`../gorev_metinleri.md`, G1-G3).
- Süreler ajanın gerçek saatle ölçülen süreleridir. Betik yazma ve ekran görüntüsü inceleme süresini de içerir. Bir insanın süresiyle karşılaştırılamaz, NFR-09'un 5 dakikalık ölçütüne kanıt sayılmaz.
- Bu yüzden `../sonuclar.yaml` dosyasına yazılmadı. Bulgular arayüzün yeniden tasarımında ele alındı; TC-US-01'in asıl oturumları yeni arayüzde yapıldı: `../Kullanilabilirlik_Oturumlari.md`.

## Profiller

| Kod | Profil |
|---|---|
| A1 | Avukat. Bilgisayarı ofis programları düzeyinde kullanıyor, RAG terimlerini bilmiyor. |
| A2 | Bilgisayar mühendisliği öğrencisi. Web uygulamalarını rahat kullanıyor, RAG'i kulaktan biliyor. |
| A3 | Deneyimli makine öğrenmesi mühendisi. LangChain ile RAG kurmuş, eleştirel bakıyor. |

## Sonuçlar

| Görev | A1 | A2 | A3 | Tamamlayan |
|---|---|---|---|---|
| G1: proje, şablon, bağlantı | 1:59 | 1:48 | 3:55 | 3/3 |
| G2: Kritik uyumsuzluğu giderme | 1:32 | 1:21 | 1:14 | 3/3 |
| G3: kod üretme ve ZIP indirme | 0:14 | 0:25 | 0:44 | 3/3 |

Kullanıcı hatası ve tekrar sayısı her görevde 0. A1 ve A3'te otomasyondan kaynaklanan iki aksaklık oldu ve kullanıcı hatası sayılmadı: "Yeni Proje" bağlantısının düğme sanılması ve Türkçe karakterlerin ilk denemede bozuk yazılması. Ayrıntılar her ajanın `form.md`, `sonuc.yaml` ve `adimlar.jsonl` dosyalarında. Ekran görüntüleri de aynı klasörlerde.

Üç ajan G1'de "Türkçe – Tamamen Yerel" şablonunu seçti. G2'de "Uyumlu alternatifler" listesinden BGE-M3'ü seçerek Kritik bulguları giderdi.

## Ortak bulgular ve geliştirici yanıtı

| No | Bulgu | Gören | Önem | Geliştirici yanıtı |
|---|---|---|---|---|
| K-01 | Tam listede bileşene tıklamak yalnızca ayrıntıyı gösteriyor. "Bu bileşeni seç" düğmesi 1366x768 ekranda görünen alanın altında kalıyor. Uyumlu alternatife tıklamak ise doğrudan seçiyor, yani iki davranış farklı. | A1, A2, A3 | Orta | Kabul edildi. İyileştirme notlarına eklendi. SRS davranışı değişmeden düğmenin görünür kalması sağlanabilir; v1.1 sonrasına bırakıldı. |
| K-02 | Proje bağlantısı yalnızca proje oluşturulunca açılan pencerede kopyalanabiliyor, editörde kopyalama düğmesi yok. | A1, A2, A3 | Orta | SRS böyle tanımlıyor: FR-05 bağlantıyı oluşturma penceresinde veriyor. Editörün adresi bağlantının kendisi. SRS'te olmayan özellik eklenmedi; insan testinde tekrar gözlenirse değişiklik talebi olarak değerlendirilecek. |
| K-03 | Kayıt ve alternatif hesaplama sırasında "İşlem sürüyor..." yazısı sayfanın üstünde çıkıyor, kullanıcının baktığı panelin yanında gösterge yok. | A1, A2, A3 | Düşük | Kabul edildi, iyileştirme notlarına eklendi. |
| K-04 | Embedding, retriever, chunk_size, top_k gibi terimler ve bulgulardaki BR kodları açıklamasız. | A1, A2 | Orta | Kısmen kabul. Giriş sayfasındaki RAG tanıtımı (FR-07) bu terimleri anlatıyor ama editörde açıklama yok. İyileştirme notlarına eklendi. |
| K-05 | Şablon uygulanınca ve ZIP indirilince ekranda onay mesajı çıkmıyor. | A1, A2 | Düşük | İyileştirme notlarına eklendi. |
| K-06 | README'deki bileşen tablosunda Karma Yükleyici için `DirectoryLoader` yazıyor, üretilen `components.py` ise uzantıya göre yükleyici seçiyor. | A3 | Düşük | Doğrulandı: tablo katalogdaki sınıf yolunu yazıyor. İyileştirme notlarına eklendi. |
| K-07 | chunk_size cl100k_base ile sayılıyor, embedding modelinin kendi tokenizer'ı farklı. 512 token sınırlı modelde parçalar kırpılabilir. | A3 | Düşük | Y-05 kararı böyle. BR-04 sınırı SRS'teki gibi uygulanıyor. Bilinen kısıt olarak kalan risklere yazılacak. |
| K-08 | "GB" değeri 1024 tabanlı hesaplanıyor; vektör boyutu bir yerde "1024", bir yerde "1.024" yazıyor. | A3 | Düşük | GB hesabı SRS BR-12'deki formülle aynı: `S / 1073741824`. Sayı biçimi tutarsızlığı iyileştirme notlarına eklendi. |
| K-09 | Proje açılınca oluşan ilk sürümün kaynağı "manuel" görünüyor. | A3 | Düşük | İyileştirme notlarına eklendi. |

## Sonuç

Üç ajan da üç görevi yardım almadan tamamladı. Engelleyici bir sorun bulunmadı. En sık görülen sorun bileşen seçme davranışının tutarsız olması (K-01). Bu bulgular gerçek katılımcılarla yapılacak teste girdi olarak kullanılacak, gözlemci formunda bu noktalara özellikle dikkat edilecek.

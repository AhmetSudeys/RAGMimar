# Yapay zeka destekli ön değerlendirme, katılımcı A3 (insan değil)

Bu form bir yapay zeka ajanının, aşağıdaki profili canlandırarak uygulamayı tarayıcıdan kullanmasıyla doldurulmuştur. İnsan katılımcı yerine geçmez.

**Profil:** Bir şirkette çalışan deneyimli makine öğrenmesi mühendisi. LangChain ile RAG sistemleri kurmuş; embedding modelleri, vektör depoları, chunk_size, top_k ve reranker kavramlarını iyi biliyor. Araçlara eleştirel bakıyor.

**Tarih:** 2026-12-07

**Uygulama adresi ve sürüm:** http://localhost:8080, yerel, main eccc4ee

**Yöntem:** Python Playwright ile 1366x768 boyutunda yeni bir Chromium oturumu açıldı. Her adımdan sonra ekran görüntüsü alınıp okundu, kararlar ekrandan verildi. Süreler gerçek duvar saati süreleridir ama betik yazma ve görüntü okuma beklemesini de içerir; insan süresiyle doğrudan karşılaştırılmamalıdır. Otomasyon aracından kaynaklanan iki aksaklık (Türkçe karakterli metnin ilk denemede bozuk yazılması ve "Yeni Proje" bağlantısının düğme diye aranması) kullanıcı hatası sayılmadı.

## Görev tablosu

| Görev | Süre (dk:sn) | Tamamladı | Hata | Tekrar | Gözlem |
|---|---|---|---|---|---|
| G1 Proje aç, şablon uygula, bağlantıyı kopyala | 3:55 | Evet | 0 | 0 | Form sade, sınırlar görünüyor (en az 50 karakter sayacı). Bağlantı penceresi açıkça uyarıyor. Bağlantıyı şablondan önce, pencerede kopyaladım; editörde bağlantıyı tekrar kopyalayacak bir öğe yok. Hazır şablonlar sağ sütunun en altında, iki kez kaydırdım. Şablon açıklamaları hangi model ve depoyu kurduğunu söylemiyor. Şablon uygulanınca düğmenin yanında bir onay görünmedi, sonuç sayfanın üstünde. |
| G2 Cohere seç, sorunu gider | 1:14 | Evet | 0 | 0 | Cohere'e tıklamak yalnızca önizleme yaptı, "Bu bileşeni seç" düğmesi ekranın altındaydı. Seçimden sonra N3 için iki Kritik bulgu çıktı (BR-01 dil, BR-03 api ve yüksek gizlilik), mesajlar net. "Uyumlu alternatifler" 3-5 saniyede yüklendi, gösterge yok. Alternatif olan BGE-M3'e tıklamak bu sefer doğrudan kaydetti. Durum GEÇERLİ oldu. |
| G3 Kod üret, ZIP indir | 0:44 | Evet | 0 | 0 | Kod Üret doğrudan önizlemeye götürdü, ZIP İndir ile hukuk-asistani_v4.zip indi, içinde 8 dosya var. README diyagramı indeksleme ve sorgu yolunu tek zincir gibi gösteriyor. README tablosunda N1 için DirectoryLoader yazıyor ama components.py bunu kullanmıyor. |

## Sorular

**1. En çok nerede zorlandınız?**

Zorlandığım yer akıştan çok sayfa düzeniydi. Hazır şablonlar ve bileşen ayrıntı paneli sağ sütunda Deneme Alanı kutusunun altına itilmiş, her işlemde aşağı kaydırıp sonra sonucu görmek için yukarı çıkmam gerekti. Bir de şablonları uygulamadan önce içlerinde hangi embedding, hangi LLM olduğunu göremedim; "çok dilli embedding" demek bana yetmiyor, multilingual-e5 mi BGE-M3 mü bilmem lazım. Uyguladıktan sonra şemadan okudum.

**2. Beklediğiniz gibi çalışmayan bir şey oldu mu?**

Evet, birkaç tane:
- Bileşen seçimi iki farklı davranıyor. Tam listede tıklamak önizleme, seçmek için ayrı düğme var; "Uyumlu alternatifler" listesinde tıklamak doğrudan kaydediyor. Alternatife sadece bakmak istesem şemam değişmiş olurdu.
- Kayıt ve alternatif hesaplama birkaç saniye sürüyor, "İşlem sürüyor..." yazısı sayfanın en üstünde çıkıyor, ben paneldeyken göremiyorum. İlk tıklamada bir şey olmadı sandım.
- Görev "en sonda bağlantıyı kopyala" diyordu. Editörde bağlantıyı kopyalama düğmesi yok, sadece ilk açılan pencerede var. Ben önceden kopyaladığım için sorun olmadı ama sırayla giden biri adres çubuğuna mecbur kalır.
- Teknik açıdan: chunk_size cl100k_base, yani OpenAI tokenizer'ıyla sayılıyor, ama seçilen embedding modelleri (e5, BGE-M3) kendi tokenizer'larını kullanıyor. Türkçede bu sayılar ciddi farklı. Varsayılan Türkçe şablonda multilingual-e5-large (en fazla 512 token) ile chunk_size 512 birlikte geliyor; parçalar modelde sessizce kırpılabilir. Kural motoru bunu "Uygun" sayıyor.
- README'deki bileşen tablosu N1 için DirectoryLoader sınıfını yazıyor, components.py ise kendi uzantı eşlemesiyle PyPDFLoader, Docx2txtLoader gibi sınıfları kullanıyor. Belge ile kod tutarsız.
- README'deki mimari diyagramda N2 ve "Soru" ikisi de N3'e giriyor, N4'ten N5'e düz bir zincir var. Ana sayfadaki şema indeksleme ve sorgu yollarını ayırıyordu, üretilen diyagram ayırmıyor.
- Depolama tahmininde "GB" yazıyor ama hesap 1024 tabanlı (0,38 GB = 409,6 MB, yani GiB). Aynı ekranda vektör boyutu bir yerde "1024", bulgu satırında "1.024" yazılmış.

**3. Uygulamayı bir arkadaşınıza önerir misiniz? Neden?**

RAG'e yeni başlayan bir ekip arkadaşıma öneririm. Uyumluluk kuralları hızlı geri bildirim veriyor, Kritik bulgu mesajları ölçülen ve izin verilen değerle birlikte geliyor, alternatif önerisi işe yarıyor ve üretilen kod okunur, sürümleri sabitlenmiş bir LangChain iskeleti. Deneyimli birine ise çekinceyle öneririm: tokenizer uyumsuzluğu gibi gerçek sorunları kural motoru görmüyor, README ile kod arasında tutarsızlık var, şablon içerikleri önceden görünmüyor. İskelet olarak iyi, ama üretime aynen alınacak bir çıktı gibi sunulmamalı.

## Bulunan kullanılabilirlik sorunları

| No | Ekran | Sorun | Önem | Kanıt |
|---|---|---|---|---|
| 1 | Şema editörü, bileşen paneli | Tam listede tıklamak önizleme yapıyor ve ayrıca "Bu bileşeni seç" gerekiyor; "Uyumlu alternatifler" listesinde tıklamak doğrudan kaydediyor. Aynı türden işlem iki farklı davranıyor. | Orta | g2_02.png, g2_03.png, g2_07.png, g2_08.png |
| 2 | Şema editörü | Kayıt ve alternatif hesaplama 3-5 saniye sürüyor; "İşlem sürüyor..." yazısı sayfanın üstünde, kullanıcının baktığı panelin yanında gösterge yok. | Orta | g2_06.png, g2_07.png |
| 3 | Üretilen kod, components.py ve parametreler | chunk_size OpenAI cl100k_base tokenizer'ıyla sayılıyor, embedding modeli farklı tokenizer kullanıyor. Türkçe şablondaki multilingual-e5-large (512 token) ile chunk_size 512 birlikte "Uygun" görünüyor ama parçalar kırpılabilir. | Orta | g3_03.png, g1_09.png |
| 4 | Kod önizleme, README.md | Bileşen tablosu N1 sınıfı olarak DirectoryLoader yazıyor, components.py bu sınıfı kullanmıyor. | Orta | g3_01.png, g3_03.png |
| 5 | Kod önizleme, README.md | Mimari diyagram indeksleme ve sorgu yollarını tek zincirde gösteriyor (N2 ve Soru ikisi de N3'e giriyor, N4 doğrudan N5'e). | Düşük | g3_01.png |
| 6 | Şema editörü | Proje bağlantısını editörde tekrar kopyalayacak bir öğe yok; bağlantı yalnızca proje oluşturma penceresinde kopyalanabiliyor. | Orta | g1_05.png, g1_09.png |
| 7 | Şema editörü, hazır şablonlar | Şablon açıklamaları kurulacak somut bileşenleri (model, depo adı) göstermiyor; şablonlar ve bileşen paneli ekranın altında, kaydırma gerekiyor. | Düşük | g1_07.png |
| 8 | Şema editörü, hazır şablonlar | Boş şemaya şablon uygulanınca düğmenin yanında bir onay görünmüyor, değişiklik sayfanın üstünde kalıyor. | Düşük | g1_08.png |
| 9 | Şema editörü, depolama tahmini ve bulgular | "GB" birimi 1024 tabanlı hesaplanıyor (GiB); vektör boyutu aynı ekranda "1024" ve "1.024" olarak iki biçimde yazılıyor. | Düşük | g1_08.png |
| 10 | Şema editörü, sürüm geçmişi | Proje açılırken otomatik oluşan ilk sürümün kaynağı "manuel" yazıyor, kullanıcı hiçbir şey seçmemişti. | Düşük | g1_07.png |

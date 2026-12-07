# Yapay zeka destekli ön değerlendirme, katılımcı A2 (insan değil)

Bu form bir yapay zeka ajanının bir kullanıcı profilini canlandırarak uygulamayı arayüzden kullanmasıyla doldurulmuştur. Gerçek bir katılımcının yerine geçmez.

- Profil: Bilgisayar mühendisliği 3. sınıf öğrencisi. Web uygulamalarını rahat kullanıyor, Python biliyor. ChatGPT kullanmış, RAG'i kulaktan duymuş. Embedding kelimesini birkaç kez görmüş; vektör deposu, reranker, chunk gibi terimleri tam bilmiyor. Hızlı ilerliyor, uzun metinleri okumadan önce düğmelere bakıyor.
- Tarih: 2026-12-07
- Uygulama adresi ve sürüm: http://localhost:8080, yerel, main eccc4ee
- Tarayıcı: Playwright ile Chromium, pencere 1366x768
- Süre notu: Süreler gerçek saatle ölçüldü. Her adımda ekran görüntüsü alıp inceleme süresi de içindedir, bu yüzden bir insanın süresiyle birebir karşılaştırılmamalıdır.

## Görev tablosu

| Görev | Süre (dk:sn) | Tamamladı | Hata | Tekrar | Gözlem |
|---|---|---|---|---|---|
| G1 Proje aç, şablon uygula, bağlantıyı kopyala | 1:48 | Evet | 0 | 0 | Form anlaşılır. Proje bağlantısı penceresi "tek yol" uyarısı verdiği için bağlantıyı şablondan önce, pencerede Kopyala ile kopyaladım. Hazır şablonlar sağ altta, sayfa kaydırılınca görünüyor. "Türkçe – Tamamen Yerel" şablonu açıklamasından yüksek gizlilik için uygun olduğu anlaşıldı. Uygulayınca durum GEÇERLİ oldu. Şema editöründe bağlantıyı tekrar kopyalamak için bir düğme aradım, bulamadım. |
| G2 Cohere embedding seç, sorunu gider | 1:21 | Evet | 0 | 0 | Listede Cohere satırına tıklamak bileşeni seçmedi, yalnızca ayrıntıyı gösterdi. "Bu bileşeni seç" düğmesi ekranın altında kalıyordu, kaydırınca buldum. Seçince iki Kritik bulgu çıktı (dil ve gizlilik). "Uyumlu alternatifler"e bastım, 1 saniye sonra ekranda değişiklik göremedim; sayfanın başına kaydırınca liste görünür oldu. BGE-M3'e tıklayınca doğrudan uygulandı ve durum GEÇERLİ oldu. |
| G3 Kod üret ve ZIP indir | 0:25 | Evet | 0 | 0 | Kod Üret yeni sayfaya geçti, kısa süre "İşlem sürüyor..." yazdı, sonra 8 dosyalık önizleme geldi. Aynı yerdeki düğme ZIP İndir oldu. ZIP (hukuk-asistani_v4.zip, 5136 bayt) indi. |

## Sorular

1. En çok nerede zorlandınız?
Embedding seçiminde. Listede Cohere'e tıkladım, seçildi sandım ama düğümde hâlâ eski model yazıyordu. Seçim düğmesi ekranın altında kalmıştı, aşağı kaydırınca gördüm. Sonra "Uyumlu alternatifler"e bastım ve ilk anda bir şey olmadı sandım. Ayrıca bulgu tablosundaki "BR-01", "BR-03", "BR-12" kodları bana bir şey ifade etmedi; açıklama metni yeterliydi ama kod sütunu kafa karıştırdı. "Retriever", "Reranker", "chunk_size", "top_k" gibi terimleri şablon kullandığım için anlamam gerekmedi, ama kendim seçseydim zorlanırdım.

2. Beklediğiniz gibi çalışmayan bir şey oldu mu?
Evet, iki şey. Bileşen listesinde bir satıra tıklamak seçim yapmıyor ama "Uyumlu alternatifler" altındaki bir ada tıklamak doğrudan seçiyor; iki listede tıklama farklı davranıyor. İkincisi, alternatifler düğmesine bastıktan hemen sonra görünür bir tepki yoktu, liste biraz sonra çıktı. Bir de şema editöründe proje bağlantısını kopyalayacak düğme yok; ilk penceredeki Kopyala'yı kaçırsaydım adres çubuğundan almam gerekecekti.

3. Uygulamayı bir arkadaşınıza önerir misiniz? Neden?
Evet. RAG'i bilmeyen biri bile şablonla birkaç dakikada geçerli bir tasarım yapıp kodu indirebiliyor. Kırmızı ve yeşil rozetler ve üstteki "Kod üretimi için şunlar düzeltilmeli" kutusu neyin yanlış olduğunu net söylüyor. Alternatif önerisi sorunu tek tıkla çözdü. Seçim düğmesinin yeri ve terimlerin açıklaması iyileşirse daha da rahat olur.

## Bulunan kullanılabilirlik sorunları

| No | Ekran | Sorun | Önem | Kanıt |
|---|---|---|---|---|
| 1 | Şema editörü, düğüm paneli | Bileşen listesinde bir satıra tıklamak seçimi uygulamıyor; asıl "Bu bileşeni seç" düğmesi 1366x768 ekranda görünür alanın altında kalıyor. Kullanıcı seçtiğini sanıp ilerleyebilir. | Yüksek | g2_02.png, g2_03.png |
| 2 | Şema editörü, düğüm paneli | Listedeki bileşen iki adımda (tıkla, sonra Bu bileşeni seç), uyumlu alternatif ise tek tıkla uygulanıyor. Aynı paneldeki iki listenin tıklama davranışı tutarsız. | Orta | g2_06.png, g2_07.png |
| 3 | Şema editörü, Uyumlu alternatifler | Düğmeye basıldıktan yaklaşık 1 saniye sonra görünür bir değişiklik ya da yükleniyor işareti yoktu; liste daha sonra görünür oldu. Kullanıcı düğmenin çalışmadığını düşünebilir. | Orta | g2_05.png, g2_06.png |
| 4 | Şema editörü, üst kısım | Proje bağlantısını tekrar kopyalayacak bir düğme yok. Bağlantı yalnızca proje oluşturulunca açılan pencerede veriliyor. | Orta | g1_09.png |
| 5 | Şema editörü, Bulgular tablosu | "Kural" sütunundaki BR-01, BR-03, BR-12 kodları yeni kullanıcıya anlam ifade etmiyor; Ölçülen ve İzin verilen sütunlarında "api", "yerel", "en", "tr" gibi kısa değerler açıklamasız. | Düşük | g2_04.png |
| 6 | Şema editörü, düğüm panelinin yeri | Düğüme tıklayınca açılan panel sağda Deneme Alanı kutusunun altında çıkıyor; tıklanan düğümden uzak olduğu için ilk anda nereye bakılacağı belli değil. | Düşük | g2_01.png |
| 7 | Kod önizleme | ZIP İndir'e basınca sayfada indirmenin başladığını söyleyen bir mesaj yok; indirme tamamen tarayıcıya bırakılmış. | Düşük | g3_03.png |

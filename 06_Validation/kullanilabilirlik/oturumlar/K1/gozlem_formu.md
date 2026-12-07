# Kullanılabilirlik testi gözlem formu, K1

Katılımcı kodu: K1
Tarih: 2026-12-07
Uygulama sürümü: v1.1 adayı (main 125c9af), http://localhost:8080
Katılımcının RAG veya yapay zeka deneyimi: az
Profil: Belediye arşiv ve bilgi yönetimi biriminde çalışan, doküman türlerini ve gizliliği iyi bilen, ofis ve web uygulamalarını rahat kullanan ama RAG terimlerini bilmeyen 41 yaşında bir kütüphaneci.

Not: Bu oturum, tanımlı kullanıcı profiliyle simüle edilmiş bir katılımcıyla yapıldı. Tarayıcı Python Playwright ile 1366x768 pencerede sürüldü. Her adımdan sonra ekran görüntüsüne bakılarak karar verildi.

| Görev | Başlangıç saati | Bitiş saati | Süre (dk:sn) | Tamamladı mı | Hata sayısı | Tekrar sayısı | Yardım istedi mi | Gözlem ve yorum |
|---|---|---|---|---|---|---|---|---|
| G1 | 22:05:24 | 22:07:49 | 02:25 | Evet | 0 | 0 | Evet | Form ve şablon seçimi kolay oldu. "Türkçe – Tamamen Yerel" şablonunun açıklamasındaki "yüksek gizlilikli Türkçe projeler" ifadesi seçimi kolaylaştırdı. Bağlantı, proje oluşunca açılan pencerede hemen kopyalandı. Görev "son olarak" kopyalamayı istediği için editörde bağlantıyı kopyalayacak bir yer arandı ama bulunamadı; panodaki bağlantıyla yetinildi. Sürenin yaklaşık 45 saniyesi otomasyon aksaklığından geldi: proje adı alanı etiketle bulunamadı (30 saniye bekleme) ve ilk yazımda Türkçe karakterler bozuldu, alanlar yeniden yazıldı. Bunlar kullanıcı hatası sayılmadı. |
| G2 | 22:07:55 | 22:08:48 | 00:53 | Evet | 0 | 0 | Hayır | Embedding Modeli kutusu ve açıklaması anlaşıldı. Cohere seçilince kırmızı Kritik işareti ve üstteki iki maddelik uyarı hemen görüldü. "Uyumlu alternatifler" düğmesi sorunun nasıl giderileceğini açıkça gösterdi. İki aday (BGE-M3 ve multilingual-e5-large) arasındaki fark anlaşılmadı; şablonun ilk seçtiği model tercih edildi. |
| G3 | 22:08:53 | 22:09:06 | 00:13 | Evet | 0 | 0 | Hayır | Kod Üret ve ZIP İndir düğmeleri sağ üstte, doğrudan bulundu. hukuk-asistani_v4.zip indirildi. İndirilen dosyayla bundan sonra ne yapılacağı ve sayfadaki LangChain, Docker, sınıf adları anlaşılmadı. |

## Görev sonrası sorulara verilen cevaplar

1. En çok nerede zorlandınız?
   Şema ekranındaki kelimelerde. Embedding, Retriever, Reranker, Üretici LLM, chunk_size, top_k, token, api, yerel, HuggingFace, Ollama gibi ifadeleri bilmiyorum. Embedding kutusuna tıklayınca çıkan açıklama iyiydi, keşke diğerlerinde de görünür olsaydı. Bir de uyarı mesajlarındaki BR-01, BR-03, BR-12 gibi kodlar bana bir şey ifade etmedi. Embedding için iki seçenek önerildiğinde hangisinin daha iyi olduğunu bilemedim, önceki seçilene döndüm.

2. Beklediğiniz gibi çalışmayan bir şey oldu mu?
   Bağlantıyı en sonda kopyalamam istendi ama proje ekranında bağlantıyı gösteren ya da kopyalayan bir düğme göremedim. Neyse ki proje oluşunca çıkan pencerede kopyalamıştım. O pencereyi kopyalamadan kapatsaydım tarayıcının adres çubuğuna bakmam gerektiğini düşünemeyebilirdim. Ayrıca sağdaki "Deneme Alanı" kutusu soluktu, altındaki yazıdan bunun benim şemamla neden çalışmadığını tam anlayamadım.

3. Uygulamayı bir arkadaşınıza önerir misiniz? Neden?
   Konuyu biraz bilen birine öneririm. Adımlar sırayla gidiyor, hazır şablon ve "Uyumlu alternatifler" düğmesi beni teknik ayrıntıya girmeden doğru sonuca götürdü, renkler de neyin yanlış olduğunu gösterdi. Ama benim gibi hiç bilmeyen biri indirilen dosyayla ne yapacağını bilemez; onu kuracak birinin yardımı gerekir.

## Gözlemcinin notları

| No | Ekran | Sorun | Önem | Kanıt |
|---|---|---|---|---|
| 1 | Şema editörü | Proje bağlantısı yalnızca proje oluşturulunca açılan pencerede kopyalanabiliyor. Editörde bağlantıyı gösteren veya kopyalayan bir öğe yok. Katılımcı görevin sonunda bunu aradı, bulamadı, yardım istemek istedi. | Orta | g1_04.png, g1_07.png |
| 2 | Şema editörü | Düğüm adları (Embedding Modeli, Retriever, Reranker, Üretici LLM) ve parametre adları (chunk_size, chunk_overlap, top_k, token) RAG bilmeyen kullanıcıya yabancı. Açıklama ancak düğüme tıklanınca görünüyor. | Orta | g1_06.png, g2_01.png |
| 3 | Şema editörü, uyarı kutusu ve Bulgular | Mesajlarda BR-01, BR-03, BR-12 gibi kural kodları ve "dağıtım türü api" ifadesi geçiyor; kullanıcı için anlamsız. Mesajın geri kalanı (dil desteklenmiyor, gizlilik yüksek) anlaşılır. | Düşük | g2_02.png |
| 4 | Uyumlu alternatifler listesi | Önerilen iki aday arasında fark açıklanmıyor; az deneyimli kullanıcı seçimi rastgele veya önceki seçime göre yapıyor. | Düşük | g2_03.png |
| 5 | Şema editörü, Deneme Alanı kutusu | Kutu devre dışı ve altında "yerel model", "ZIP'i indirip kendi bilgisayarınızda çalıştırın" gibi ifadeler var; katılımcı nedenini tam anlamadı. Görevlerin dışında olduğu için akışı etkilemedi. | Düşük | g1_06.png |
| 6 | Kod önizleme | İndirme sorunsuz. Ancak ZIP'in ne işe yaradığı ve nasıl çalıştırılacağı az deneyimli kullanıcı için belirsiz (README içeriği teknik). | Düşük | g3_01.png, g3_02.png |
| 7 | Yeni Proje formu (otomasyon) | Form alanları otomasyon aracında etiket adıyla bulunamadı; etiketlerin alanlara bağlı olmadığını düşündürüyor. Ekran okuyucu kullanıcıları için de sorun olabilir. Kullanıcı hatası sayılmadı. Ayrıca ilk yazımdaki Türkçe karakter bozulması otomasyonun kodlama hatasıydı, uygulamayla ilgisi yok. | Düşük | g1_02.png |

Olumlu gözlemler: Künye formu ve sağdaki "Künye neyi etkiler?" kutusu anlaşılır. Şablon açıklaması doğru şablonu seçtirdi. Kritik durum kırmızı rozet, GEÇERSİZ durumu ve soluk Kod Üret düğmesiyle açıkça görüldü. Her işlemden sonra sağ altta kısa bir bildirim çıktı.

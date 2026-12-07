# Yapay zeka destekli ön değerlendirme, katılımcı A1 (insan değil)

Bu form bir yapay zeka ajanının, aşağıdaki profili canlandırarak uygulamayı tarayıcıdan kullanmasıyla doldurulmuştur. İnsan katılımcı yerine geçmez.

**Profil:** Hukuk bürosunda çalışan bir avukat. Bilgisayarı ofis programları düzeyinde kullanıyor. Yapay zeka, RAG, embedding, vektör deposu gibi terimleri bilmiyor. Ekrandaki yazıları okuyarak ilerliyor.

**Tarih:** 2026-12-07

**Uygulama adresi ve sürüm:** http://localhost:8080, yerel, main eccc4ee

**Not:** Süreler ajanın duvar saati süreleridir. Her adımdan sonra ekran görüntüsü alma ve inceleme süresi de içindedir, insan süreleriyle doğrudan karşılaştırılamaz.

## Görev tablosu

| Görev | Süre (dk:sn) | Tamamladı | Hata | Tekrar | Gözlem |
|---|---|---|---|---|---|
| G1 Proje aç, şablon uygula, bağlantıyı kopyala | 1:59 | Evet | 0 | 0 | Form anlaşılır. Bağlantı penceresi açık bir uyarı veriyor, bağlantıyı hemen kopyaladım. Hazır şablonlar ilk ekranda görünmüyor, kaydırınca buldum. "Türkçe – Tamamen Yerel" açıklamasında "Yüksek gizlilikli Türkçe projeler için" yazması seçimi kolaylaştırdı. Şablon uygulanınca onay mesajı görmedim. |
| G2 Cohere embed-english-v3.0 seç, sorunu gider | 1:32 | Evet | 0 | 0 | Listede bileşene tıklamak onu seçmiyor, "Bu bileşeni seç" düğmesi aşağıda kalıyor. Hata mesajında dil sorununu anladım, "BR-01", "BR-03", "dağıtım türü api" ifadelerini anlamadım. "Uyumlu alternatifler" düğmesine basınca liste bir an gecikmeyle çıktı. Önerilen BGE-M3'e tıklayınca doğrudan seçildi, durum GEÇERLİ oldu. |
| G3 Kod üret ve ZIP indir | 0:14 | Evet | 0 | 0 | "Kod Üret" ve "ZIP İndir" düğmeleri kolay bulundu. hukuk-asistani_v4.zip indi. Önizlemedeki dosya ve sınıf adları bana bir şey ifade etmedi. İndirmeden sonra sayfada onay mesajı yok. |

Tamamlanma kanıtları: G1 için pano içeriği `http://localhost:8080/p/...` bağlantısı ve şablon sonrası durum GEÇERLİ (g1_06.png, g1_10.png). G2 için N3'te Kritik yok ve durum GEÇERLİ (g2_10.png). G3 için `hukuk-asistani_v4.zip` bu klasörde (g3_02.png).

## Sorular

**1. En çok nerede zorlandınız?**

Embedding modelini değiştirdiğim yerde. Listede Cohere'e tıkladım ama hiçbir şey olmadı sandım; seçmek için aşağıdaki "Bu bileşeni seç" düğmesini bulmam için sayfayı kaydırmam gerekti. Sonra çıkan kırmızı mesajda "BR-01" ve "BR-03" diye kodlar, "dağıtım türü api" ve "yerel" gibi ifadeler vardı. Dilin uymadığını anladım ama gizlilikle "api" kelimesinin ne ilgisi olduğunu anlamadım. Genel olarak ekrandaki Embedding, Retriever, Reranker, LLM, chunk_size, top_k gibi kelimeleri hiç bilmiyorum.

**2. Beklediğiniz gibi çalışmayan bir şey oldu mu?**

Evet. Ana listede bir bileşene tıklayınca seçilmiyor, ayrıca düğmeye basmak gerekiyor; ama "Uyumlu alternatifler" altındaki öneriye tıklayınca hemen seçildi. İkisi farklı davranıyor. "Uyumlu alternatifler" düğmesine basınca ilk anda bir şey değişmedi sandım, öneriler biraz sonra çıktı. Şablonu uyguladığımda ve ZIP'i indirdiğimde "tamam, oldu" diyen bir mesaj görmedim. Bir de projeye geri dönmek için bağlantıyı sonradan kopyalamak istesem editörde bir düğme yok, sadece ilk açılan pencerede var.

**3. Uygulamayı bir arkadaşınıza önerir misiniz? Neden?**

Teknik bilgisi olan bir arkadaşıma önerirdim. Adımlar sırayla ilerliyor, hazır şablonlar ve sistemin önerdiği alternatifler sayesinde ne yaptığımı tam anlamasam da işi bitirebildim. Benim gibi teknik bilgisi olmayan bir meslektaşıma ise tek başına önermem; terimler açıklanmadan kullanılıyor ve sonunda indirdiğim dosyayla ne yapacağımı bilmiyorum.

## Bulunan kullanılabilirlik sorunları

| No | Ekran | Sorun | Önem | Kanıt |
|---|---|---|---|---|
| 1 | Şema editörü, genel | Embedding, Vektör Deposu, Retriever, Reranker, LLM, chunk_size, chunk_overlap, top_k, "V = 100.000", "Pip paketi" gibi terimler açıklamasız. Giriş ekranındaki tanıtım yalnızca kutuya tıklayınca açılıyor, editörde böyle bir yardım yok. | Yüksek | g1_07.png, g2_03.png |
| 2 | Şema editörü, bulgu ve "Kod üretimi için şunlar düzeltilmeli" kutusu | Mesajlar "BR-01", "BR-03" kodlarıyla ve "dağıtım türü api / yerel" diliyle yazılmış. Gizlilik ile "api" arasındaki bağ, yani verinin dışarıdaki bir servise gönderileceği, söylenmiyor. | Orta | g2_06.png |
| 3 | Şema editörü, düğüm paneli | Listede bir bileşene tıklamak onu seçmiyor; "Bu bileşeni seç" düğmesi 1366x768 ekranda görünür alanın altında kalıyor. "Uyumlu alternatifler" önerisine tıklamak ise doğrudan seçiyor. İki davranış tutarsız. | Orta | g2_02.png, g2_03.png, g2_09.png |
| 4 | Şema editörü | Proje bağlantısını yeniden kopyalayacak bir düğme yok. Bağlantı yalnızca proje oluşturulurken açılan pencerede veriliyor; o an kopyalamayan kullanıcı adres çubuğunu bilmiyorsa projeyi kaybedebilir. | Orta | g1_05.png, g1_10.png |
| 5 | Şema editörü | "Hazır şablonlar" bölümü ilk ekranda görünmüyor, sağ sütunda kaydırınca çıkıyor. Yeni kullanıcı için en kolay yol bu iken görünür değil. | Orta | g1_07.png, g1_08.png |
| 6 | Şema editörü, düğüm paneli | "Uyumlu alternatifler" düğmesine basınca öneriler gecikmeyle geliyor, bekleme işareti görmedim. Önerilerin birbirinden farkı ve neden uygun oldukları yazmıyor. | Düşük | g2_07.png, g2_08.png |
| 7 | Şema editörü, hazır şablonlar | Şablon uygulandıktan sonra düğmenin yakınında başarı mesajı yok; değişiklik yalnızca şemadaki rozetlerden anlaşılıyor. | Düşük | g1_09.png |
| 8 | Kod önizleme | ZIP indirildikten sonra sayfada bir onay yok. Önizleme Python sınıf yolları ve dosya adları gösteriyor; teknik olmayan kullanıcıya indirdiği dosyayla ne yapacağı anlatılmıyor. | Düşük | g3_01.png, g3_02.png |
| 9 | Şema editörü, Deneme Alanı kutusu | Sağ üstte devre dışı "Deneme Alanı" düğmesi ve "yerel çalışan bir model" açıklamaları en görünür yerde duruyor; görevle ilgisi olmayan bu kutu dikkat dağıttı. | Düşük | g1_10.png |

Ek not: G3'ten sonra şema editörüne dönüldüğünde alınan g3_03.png ekran görüntüsü "Yükleniyor..." anına denk geldi; proje durumunun KOD_ÜRETİLDİ olup olmadığı bu çalışmada ekrandan doğrulanmadı.

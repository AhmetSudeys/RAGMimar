# Kullanılabilirlik testi gözlem formu, K3

Katılımcı kodu: K3
Tarih: 2026-12-07
Uygulama sürümü: v1.1 adayı (main 125c9af), http://localhost:8080
Katılımcının RAG veya yapay zeka deneyimi: çok
Profil: Bir bankanın veri bilimi ekibinde LangChain ve LlamaIndex ile üretimde RAG sistemleri kurmuş, 35 yaşında, araçlara eleştirel bakan kıdemli veri bilimci.

Not: Bu oturum tanımlı kullanıcı profiliyle simüle edilmiş bir katılımcıdır. Tarayıcı Playwright ile 1366x768 pencerede, her adımdan sonra ekran görüntüsüne bakılarak adım adım sürüldü. Süreler bu simülasyonun gerçek duvar saati süreleridir; gerçek bir kişinin okuma ve fare hareketi süresini birebir yansıtmaz.

## Görevler

| Görev | Başlangıç saati | Bitiş saati | Süre (dk:sn) | Tamamladı mı | Hata sayısı | Tekrar sayısı | Yardım istedi mi | Gözlem ve yorum |
|---|---|---|---|---|---|---|---|---|
| G1 | 22:05:18 | 22:06:52 | 1:33 | Evet | 0 | 0 | Hayır | Form tek seferde dolduruldu, açıklamanın en az 50 karakter olduğu sayaçla belli. Bağlantı penceresinde Kopyala ile bağlantı panoya alındı, "Bağlantı panoya kopyalandı." onayı göründü. Şema editöründe "Türkçe – Tamamen Yerel" şablonu uygulandı, durum GEÇERLİ oldu. Pano sonda da proje bağlantısını içeriyordu. Depolama tahmini 0,38 GB olarak doğru hesaplanmış ama birim aslında GiB. |
| G2 | 22:06:56 | 22:08:02 | 1:06 | Evet | 0 | 0 | Hayır | N3 düğümüne tıklandı, Cohere satırı açıldı, seçim düğmesi görünür alanın altında kaldığı için sağ panel kaydırıldı. Seçimden sonra iki Kritik bulgu (BR-01 dil, BR-03 gizlilik) ve "Uyumlu alternatifler" düğmesi çıktı. Listeden BGE-M3 "Hemen uygula" ile seçildi, durum GEÇERLİ. Alternatif listesinde boyut ve token sınırı gösterilmediği için seçim katalog listesine bakarak yapıldı. |
| G3 | 22:08:08 | 22:08:49 | 0:41 | Evet | 0 | 0 | Hayır | Bulgular tablosuna bakmak için sayfa kaydırılınca Kod Üret düğmesi görünmez oldu, yukarı dönülüp basıldı. Önizleme sayfasında README ve requirements.txt incelendi, ZIP İndir ile hukuk-asistani_v4.zip indirildi. ZIP incelemesinde config.yaml ile kod arasında yükleyici sınıfı tutarsızlığı ve README'de Ollama kurulum adımının eksikliği görüldü. |

## Görev sonrası sorulara verilen cevaplar

1. En çok nerede zorlandınız?
Açıkçası ciddi zorlanmadım, akış kısa. Tek takıldığım yer N3'te bileşene tıklayınca seçim olmaması oldu; satır açılıyor, "Bu bileşeni seç" düğmesi ekranın altında kalıyor, kaydırmam gerekti. Alternatifler listesinde de sadece isim var. BGE-M3 ile e5-large arasında 8192 ve 512 token farkı benim için önemli, bunu görmek için aşağıdaki kataloğa bakmam gerekti.

2. Beklediğiniz gibi çalışmayan bir şey oldu mu?
Teknik olarak birkaç şey dikkatimi çekti. Depolama tahmini "GB" diyor ama 1024 tabanlı hesaplıyor, yani GiB. Parça sayısı sayfa başına 500 token varsayımına dayanıyor, bu ekranda yazmıyor. Üretilen kod chunk_size'ı tiktoken cl100k_base ile sayıyor, oysa BGE-M3'ün tokenizer'ı farklı; Türkçede bu fark büyük olabilir. config.yaml'da N1 sınıfı DirectoryLoader yazıyor ama kod uzantıya göre ayrı yükleyiciler kullanıyor. README'de Ollama'yı kurup modeli çekmek ve Docker içinden makinedeki Ollama'ya bağlanmak anlatılmıyor; yerel şablonu seçen biri ilk çalıştırmada orada takılır. Bir de ekranda BR-12, BR-01 gibi iç kural kodları kullanıcıya gösteriliyor.

3. Uygulamayı bir arkadaşınıza önerir misiniz? Neden?
Ekibe yeni katılan ya da RAG'e yeni başlayan birine öneririm. Uyumsuzluk kontrolü hızlı ve doğru yönlendiriyor, gizlilik ve dil kurallarını iyi yakalıyor, kod paketi sabit sürümlü ve temiz. Kendi ekibimde üretim için ise başlangıç iskeleti olarak kullanırım, olduğu gibi değil; tokenizer uyumu, Ollama kurulumu ve birim tutarlılığı düzelirse daha rahat öneririm.

## Gözlemcinin notları

| Ekran | Sorun | Önem | Kanıt |
|---|---|---|---|
| Şema editörü, N3 paneli | Katalog satırına tıklamak seçim yapmıyor, ayrıntıyı açıyor; "Bu bileşeni seç" düğmesi 768 piksel yükseklikte görünür alanın altında kalıyor, sağ paneli kaydırmak gerekiyor. | orta | g2_01.png |
| Şema editörü, Uyumlu alternatifler | Aday listesinde yalnızca bileşen adı ve "Hemen uygula" var; boyut, token sınırı, dağıtım gibi karşılaştırma bilgisi yok. | düşük | g2_03.png |
| Şema editörü, Depolama tahmini ve Bulgular | Değer 1024 tabanlı hesaplanıyor (0,38) ama birim GB yazılıyor; sayfa başına 500 token varsayımı ekranda belirtilmiyor. | düşük | g1_07.png |
| Şema editörü, genel | BR-12, BR-01, BR-03 gibi iç kural kodları kullanıcıya gösteriliyor; deneyimli kullanıcı için anlamsız etiket. | düşük | g2_02.png, g3_01.png |
| Şema editörü, düzen | Fare tekerleği sağ sütunda yalnızca o sütunu kaydırıyor; sayfa aşağı kayınca Kod Üret düğmesi görünmez oluyor. Kritik uyarı kutusu açılınca diyagram aşağı kayıyor. N7 kutusu diyagramın sağ kenarına yapışık. | düşük | g3_01.png, g2_02.png |
| Kod önizleme, README diyagramı | N3 ile N4 arasında iki paralel ok çiziliyor; indeksleme ve sorgu akışı ayırt edilemiyor. | düşük | g3_02.png |
| İndirilen ZIP, config.yaml | N1 sınıfı "langchain_community.document_loaders.DirectoryLoader" yazıyor, oysa README ve components.py uzantıya göre PyPDFLoader, Docx2txtLoader, BSHTMLLoader, TextLoader kullanıyor. Terim ve teknik bilgi tutarsızlığı. | orta | hukuk-asistani_v4.zip |
| İndirilen ZIP, README | Yerel LLM (Qwen2.5 7B, Ollama) seçili olduğu halde Ollama kurulumu, modelin çekilmesi ve Docker içinden makinedeki Ollama'ya bağlanma anlatılmıyor; .env.example'da yalnızca OLLAMA_BASE_URL var. | orta | hukuk-asistani_v4.zip |
| İndirilen ZIP, components.py | chunk_size tiktoken cl100k_base ile sayılıyor, seçilen BGE-M3 modelinin tokenizer'ı farklı; HuggingFaceEmbeddings langchain_community'den alınıyor, güncel paket langchain_huggingface. | düşük | hukuk-asistani_v4.zip |
| Otomasyon notu | İlk denemede Yeni Proje öğesi düğme olarak arandı, bağlantı olduğu için seçici değiştirildi; ilk adım kaydı bu yüzden birkaç saniye geç yazıldı. Kullanıcı hatası sayılmadı. | düşük | g1_01.png |

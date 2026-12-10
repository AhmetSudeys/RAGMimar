# Kullanıcı Kabul Testi Raporu

<table class="kunye">
<tr><td>Ders</td><td>Yazılım Doğrulama ve Geçerleme</td></tr>
<tr><td>Proje</td><td>RAGMimar</td></tr>
<tr><td>Hazırlayanlar</td><td>Ahmet Sudeys Soylu, Hakan İslam Özdoğan</td></tr>
<tr><td>Sürüm</td><td>v1.1</td></tr>
<tr><td>Tarih</td><td>11 Aralık 2026</td></tr>
</table>

## 1. Özet

| Bilgi | Değer |
|---|---|
| Değerlendirici grup | İşveren grubu: Malik Enes Alpaslan, Yiğit Kaplan |
| Değerlendirilen uygulama | RAGMimar v1.1, canlı sunucu |
| Yürütme tarihi | 10 ve 11 Aralık 2026 |
| Senaryo | 6 senaryo, 25 kabul kriteri |
| Kriter sonuçları | 24 Pass, 0 Fail, 1 Not Run |
| Senaryo sonuçları | 5 senaryo Pass, 1 senaryo tamamlanmadı |
| Kabul kuralı | Project Vision SM-05: 6 senaryodan en az 5'i Pass ise kabul veya koşullu kabul verilebilir |
| Değerlendirici kararı | Koşullu kabul, 11 Aralık 2026 |

Hiçbir kabul kriteri başarısız olmadı. Tamamlanamayan tek kriter AC-02.1'dir. Değerlendiriciler bu kriteri 11 Aralık'ta geliştirici ekibin gönderdiği projeyle yürüttü. Şemanın son sürümüyle açıldığını gördüler. Ancak projenin son değişikliği 10 gün önce değil, aynı gün yapılmıştı. Bu yüzden ön koşul sağlanmadı ve sonucu Not Run olarak yazdılar. Değerlendirici grup uygulamayı koşullu kabul etti. Koşul, AC-02.1'in son değişikliği gerçekten 10 gün önce yapılmış bir projeyle yeniden yürütülmesidir.

## 2. Yöntem

- **Bağımsızlık:** UAT'yi uygulamayı geliştirmeyen işveren grubu yaptı. Değerlendiriciler kullanıcı rolünü üstlendi; arayüzde nereye tıklayacakları söylenmedi, yalnızca senaryonun amacı verildi.
- **Kabul kriterleri:** Senaryolar User_Stories.pdf'teki Given-When-Then kabul kriterlerinden birebir alındı. Her senaryoda başarılı ve başarısız durumlar birlikte yer alıyor.
- **Ortam:** Uygulama, ekibin sunucusunda çalışan v1.1'di. Değerlendiriciler kendi bilgisayarlarından tarayıcıyla bağlandı; AC-08.2 için üretilen kodu kendi bilgisayarlarında Docker ile derlediler.
- **Değerlendiricilere verilenler:** Rehber, UAT paketi, sonuç formu ve UAT-04 için iki test dosyası. Paket ve form `06_Validation/` klasöründedir.
- **Kayıt:** Değerlendiriciler her kriter için gözlediklerini, Pass veya Fail kararını, geri bildirimlerini ve kanıt dosyasının adını sonuç formuna yazdı.

Değerlendiricilerin doldurduğu form `06_Validation/uat_sonuclari/UAT_Sonuc_Formu_Doldurulmus.xlsx`, ekran görüntüleri ve diğer kanıtlar `06_Validation/uat_sonuclari/Kanitlar/` klasöründedir. Bir kanıt dosyasındaki proje belirteci, repo herkese açık olduğu için maskelendi.

## 3. Senaryo sonuçları

<!-- uret:uat_ozet -->
| Senaryo | Ad | Kriter | Pass | Fail | Not Run | Senaryo sonucu |
|---|---|---|---|---|---|---|
| UAT-01 | Hazır şablonla proje oluşturup proje bağlantısını kopyalamak | 4 | 3 | 0 | 1 | Tamamlanmadı |
| UAT-02 | Kritik bulguyu uyumlu alternatifle gidermek | 4 | 4 | 0 | 0 | Pass |
| UAT-03 | Kod üretip ZIP indirmek | 5 | 5 | 0 | 0 | Pass |
| UAT-04 | Şemayı JSON olarak dışa ve içe aktarmak | 4 | 4 | 0 | 0 | Pass |
| UAT-05 | Şema sürümünü geri yüklemek ve projeyi silmek | 3 | 3 | 0 | 0 | Pass |
| UAT-06 | Yönetici olarak bileşen eklemek | 5 | 5 | 0 | 0 | Pass |
| Toplam | | 25 | 24 | 0 | 1 | |
<!-- /uret -->

Bir senaryo, bütün kabul kriterleri Pass ise Pass sayılır. UAT-01'in üç kriteri Pass. AC-02.1'in ön koşulu sağlanmadığı için senaryo tamamlanmadı.

## 4. Kabul kriteri sonuçları

Aşağıdaki tablo değerlendiricilerin formundan olduğu gibi alınmıştır.

<!-- uret:uat_sonuclar -->
| Senaryo | AC | Given | When | Then | Gerçek sonuç | Sonuç | Kullanıcı geri bildirimi | Kanıt |
|---|---|---|---|---|---|---|---|---|
| UAT-01 | AC-01.1 | giriş ekranındayım | künyeyi geçerli değerlerle doldurup projeyi oluşturduğumda | proje TASLAK durumunda oluşturulur; proje bağlantısı, 'Kopyala' düğmesi ve 'Son değişiklikten 30 gün sonra silinir' bilgisi gösterilir | Künye (Hukuk Asistanı; tr; pdf+docx; 10.000 doküman; 20 sayfa; gizlilik yüksek) dolduruldu, 'Projeyi Oluştur'a basıldı. 'Proje bağlantısı' penceresi açıldı: bağlantı, 'Kopyala' düğmesi ve 'Son değişiklikten 30 gün sonra silinir' bilgisi görüldü. Şema editöründe durum TASLAK, şema sürümü 1. | Pass | Bağlantının tek erişim yolu olduğu uyarısı açık ve yerinde. Doküman sayısı/sayfa sayısı alanları önceden 1 ve 10 değerleriyle dolu geliyor; alana tıklayıp yazınca değer sona ekleniyor (ör. 100010000). Alanlar boş gelmeli ya da tıklayınca içerik seçilmeli. | AC-01.1.png, AC-01.1_taslak.png |
| UAT-01 | AC-03.1 | içerik dili 'tr', gizliliği 'yüksek' olan boş şemalı bir projem var | 'Türkçe – Tamamen Yerel' şablonunu uyguladığımda | 7 düğüm ve parametreler dolar, yeni sürüm oluşur ve proje GEÇERLİ olur | Boş şemalı (tr, yüksek) projede 'Türkçe – Tamamen Yerel' şablonu uygulandı. 7 düğüm doldu (Karma Yükleyici, Recursive Splitter, multilingual-e5-large, Chroma, Hibrit BM25, BGE Reranker v2 M3, Qwen2.5 7B), parametreler 512/50/5 oldu, sürüm 2 oluştu ('şablon'), durum GEÇERLİ. | Pass | Boş şemada onay sorulmadan doğrudan uygulanması pratik. 'Şablon uygulandı' bildirimi görünüyor. | AC-03.1.png |
| UAT-01 | AC-03.2 | şemamda seçili bileşenler var | bir şablon seçip onay penceresinde 'Vazgeç'e bastığımda | şemam ve sürüm numarası değişmez | Dolu şemada 'Minimum – Hızlı Başlangıç' için 'Uygula'ya basıldı. 'Şablonu uygula' onay penceresi çıktı. 'Vazgeç'e basıldı: şema aynı kaldı, sürüm 2'de kaldı, geçmişe yeni sürüm eklenmedi. | Pass | Onay penceresi, mevcut şemanın geçmişte kalacağını açıkça söylüyor. | AC-03.2_onay.png, AC-03.2.png |
| UAT-01 | AC-02.1 | son değişikliğini 10 gün önce yaptığım bir projenin bağlantısı elimde | bağlantıyı açtığımda | şema son sürümüyle açılır ve kalan saklama süresi '20 gün' olarak gösterilir | Geliştirici ekibin gönderdiği 'Personel Yönetmeliği Asistanı' bağlantısı 11.12.2026 00:15'te açıldı; projede hiçbir değişiklik yapılmadı. Proje ve şema açıldı; şema en son sürüm olan sürüm 3 ile geldi (Sürüm Geçmişi: 3 'güncel', 2 şablon, 1 ilk sürüm). Ancak Sürüm Geçmişi'ndeki üç sürümün tarihi de 10.12.2026 22:54; projenin API bilgisi de oluşturma ve son değişiklik zamanını 2026-12-10T19:54 UTC (22:54 TSİ) gösteriyor. Yani son değişiklik 10 gün önce değil, açılıştan yaklaşık 1 saat 20 dakika önce yapılmış. Ekranda 'Kalan saklama süresi: 30 gün' yazıyor; beklenen '20 gün' görülmedi. Uygulamanın gösterdiği 30 gün, bu projenin gerçek son değişiklik tarihiyle tutarlı. Sorun uygulamada değil, test verisinde: Given koşulu ('son değişikliği 10 gün önce yapılmış proje') sağlanmadığı için Then'in '20 gün' kısmı doğrulanamadı. | Not Run | Kriterin ilk kısmı gözlendi: şema son sürümle açılıyor. Kalan süre kısmı için son değişiklik tarihi gerçekten 10 gün önce olan bir proje gerekiyor. Bu proje uygulamada oluşturulamaz, örneğin veritabanında last_modified_at değerinin 10 gün geriye alınması gerekir. Geliştirici ekipten böyle bir projeyle kriterin yeniden yürütülmesi rica edilir. O zamana kadar sonuç Not Run (ön koşul sağlanmadı) olarak bırakıldı. | AC-02.1.png |
| UAT-02 | AC-04.1 | TASLAK durumundaki projemin şema ekranındayım | Embedding düğümüne tıklayıp listeden bir model seçtiğimde | yalnızca embedding bileşenleri listelenir, seçilen modelin adı düğümde görünür ve şema yeni sürüm olarak kaydedilir | TASLAK durumundaki 'Mevzuat Asistanı' projesinde (sürüm 1) Embedding düğümüne tıklandı. Sağ panelde yalnızca 7 embedding bileşeni listelendi. multilingual-e5-large seçildi: model adı N3 düğümünde göründü, 'N3 Embedding Modeli güncellendi' bildirimi çıktı, sürüm 2 ('manuel') oluştu. | Pass | Bileşene tıklamak önce ayrıntıları açıyor, seçim için ayrıca 'Bu bileşeni seç'e basmak gerekiyor. Bu iki adım ilk kullanımda anlaşılmayabilir. Ayrıntılarda boyut, token, dil ve pip paketi bilgisi verilmesi faydalı. | AC-04.1_liste.png, AC-04.1.png |
| UAT-02 | AC-05.1 | projemin içerik dili 'tr' | yalnızca 'en' destekleyen bir embedding modeli seçtiğimde | Embedding düğümü kırmızı rozetle işaretlenir, BR-01 Kritik bulgusu listelenir ve proje GEÇERSİZ olur | İçerik dili tr olan projede yalnızca 'en' destekleyen all-MiniLM-L6-v2 seçildi. N3 düğümünde kırmızı 'Kritik' rozeti çıktı, Bulgular tablosunda BR-01 Kritik ('Bileşenin dilleri: en. Gerekli dil: tr.') listelendi, durum GEÇERSİZ oldu (sürüm 3). Ayrıca N2'de BR-04 Kritik bulgusu da çıktı (chunk_size 512 > modelin 256 token sınırı). | Pass | Bulguların ölçülen/izin verilen değerlerle gösterilmesi çok anlaşılır. Kod Üret düğmesinin üstünde düzeltilmesi gerekenlerin listelenmesi faydalı. | AC-05.1.png |
| UAT-02 | AC-05.2 | Embedding düğümünde BR-01 Kritik bulgusu var | uyumlu alternatifler listesinden 'tr' destekleyen bir model seçtiğimde | bulgu kaybolur, rozet yeşile döner ve başka Kritik bulgu yoksa proje GEÇERLİ olur | BR-01'li N3 panelinde 'Uyumlu alternatifler'e basıldı. Yalnızca tr destekleyen yerel modeller önerildi (BGE-M3 HuggingFace, multilingual-e5-large). BGE-M3 için 'Hemen uygula'ya basıldı: BR-01 (ve BR-04) kayboldu, rozetler yeşil 'Uygun' oldu, başka Kritik bulgu kalmadığı için durum GEÇERLİ oldu (sürüm 4). | Pass | Alternatif listesinin gizlilik seviyesini de dikkate alıp yalnızca yerel modelleri önermesi beğenildi. | AC-05.2_alternatifler.png, AC-05.2.png |
| UAT-02 | AC-06.1 | tahmini vektör sayısı 200.000 ve seçili embedding modelinin boyutu 1024 | şema ekranına baktığımda | 'Tahmini indeks boyutu: 0,76 GB' ve hesaplamada kullanılan değerler gösterilir | Künye 10.000 doküman × 20 sayfa, chunk_size 512, embedding multilingual-e5-large (1024 boyut), vektör deposu Chroma. Depolama tahmini kartında 'Tahmini indeks boyutu: 0,76 GB', 'Vektör sayısı V = 200.000' ve 'Vektör boyutu 1.024' gösterildi. BR-12 Bilgi bulgusunda 16,00 GB uyarı sınırı da yazıyor. | Pass | Depolama tahmini kartının köşesinde yalnızca 'BR-12' yazması, kullanıcı için anlamsız bir etiket gibi duruyor. | AC-06.1.png |
| UAT-03 | AC-07.1 | projem GEÇERLİ durumda | 'Kod Üret' düğmesine bastığımda | 8 dosyalık proje üretilir, dosya ağacı görünür, README önizlemesinde mimarimin diyagramı çizilir ve proje KOD_ÜRETİLDİ olur | GEÇERLİ projede (Hukuk Asistanı, sürüm 4) 'Kod Üret'e basıldı. 'Kod önizleme (şema sürümü 4)' ekranı açıldı: '8 dosya'; dosya ağacında README.md, requirements.txt, config.yaml, .env.example, Dockerfile, rag/components.py, rag/ingest.py, rag/query.py görüldü. README önizlemesinde N1–N7 mimari diyagramı çizildi. Editöre dönünce durum KOD_ÜRETİLDİ. | Pass | README'deki Docker ve Docker'sız kurulum adımları Windows/macOS için ayrı ayrı yazılmış; çok açıklayıcı. | AC-07.1.png, AC-07.1_durum.png |
| UAT-03 | AC-07.2 | projemde 1 Kritik bulgu var | kod üretmek istediğimde | 'Kod Üret' düğmesi devre dışıdır ve üretimi engelleyen bulgu listelenir | İçe aktarılan Mevzuat Asistanı projesinde chunk_size 1024 yapılarak tek bir Kritik bulgu oluşturuldu (N2 BR-04: chunk_size 1.024 > multilingual-e5-large için 512). Durum GEÇERSİZ; 'Kod Üret' düğmesi devre dışı (disabled); düğmenin üstünde 'Kod üretimi için şunlar düzeltilmeli' kutusunda BR-04 bulgusu listelendi. | Pass |  | AC-07.2.png |
| UAT-03 | AC-07.3 | kod üretildikten sonra top_k değerini değiştirdim | önizleme ekranını açtığımda | 'Kod güncel değil, yeniden üretin' uyarısını görürüm | Kod üretildikten sonra şemada top_k 5'ten 8'e değiştirilip kaydedildi (sürüm 5, durum GEÇERLİ'ye döndü). Önizleme ekranı açıldığında 'Kod güncel değil, yeniden üretin' uyarısı göründü. | Pass | Uyarıya rağmen önizlemede 'ZIP İndir' hâlâ etkin ve eski (v4) kodu indiriyor. Düğme pasif yapılabilir ya da indirmeden önce uyarı gösterilebilir. | AC-07.3.png |
| UAT-03 | AC-08.1 | 'Hukuk Asistanı' projesi için şema sürüm 4'ten kod üretildi | 'ZIP İndir' düğmesine bastığımda | 'hukuk-asistani_v4.zip' dosyası iner ve içinde Dockerfile dahil 8 dosya bulunur | Hukuk Asistanı sürüm 4 kod önizlemesinde 'ZIP İndir'e basıldı. Sunucu 'hukuk-asistani_v4.zip' adlı dosyayı verdi (6.225 bayt). ZIP içinde Dockerfile dahil 8 dosya var: README.md, requirements.txt, config.yaml, .env.example, Dockerfile, rag/components.py, rag/ingest.py, rag/query.py. | Pass |  | AC-08.1.txt, AC-07.1.png |
| UAT-03 | AC-08.2 | indirdiğim ZIP'i Docker kurulu bir makinede açtım | README'deki 'docker build' komutunu çalıştırdığımda | imaj hatasız oluşturulur | Değerlendiricinin Windows bilgisayarında (Docker Desktop 4.99.0, Engine 29.9.3) uygulamadan üretilen ZIP (mevzuat-asistani_v5.zip, 8 dosya; Hukuk Asistanı projesi AC-02.4'te silindiği için aynı şablonla kurulan Mevzuat Asistanı projesinden üretildi) açıldı ve README'deki 'docker build -t rag-projesi .' komutu çalıştırıldı. Derleme 252 saniyede hatasız tamamlandı (çıkış kodu 0, 6/6 adım). 'rag-projesi:latest' imajı oluştu (2,73 GB). | Pass | README'deki adımlar takip edilerek imaj sorunsuz oluştu. pip bağımlılıklarının kurulumu yaklaşık 3 dakika sürdü; imaj boyutu büyük (2,73 GB). README'de ilk derlemenin süresi ve gereken disk alanı belirtilebilir. | AC-08.2.png, AC-08.2_docker/docker_build_log_utf8.txt |
| UAT-04 | AC-10.1 | 'Mevzuat Asistanı' projemin şeması sürüm 3'te | 'JSON Dışa Aktar'a bastığımda | 'mevzuat-asistani_v3.json' dosyası iner ve künye ile şemayı içerir | Mevzuat Asistanı şeması sürüm 3'teyken 'JSON Dışa Aktar'a basıldı. 'mevzuat-asistani_v3.json' dosyası geldi ('Şema dosyası indirildi' bildirimi). Dosyada künye (ad, açıklama, dil, formatlar, doküman/sayfa sayısı, gizlilik) ve şema (N1–N7 bileşen kimlik/adları, parametreler) var. | Pass |  | AC-10.1.png, mevzuat-asistani_v3.json |
| UAT-04 | AC-10.2 | elimde dışa aktarılmış geçerli bir JSON dosyası var | giriş ekranında 'JSON İçe Aktar' ile dosyayı yüklediğimde | yeni bir proje bağlantısıyla yeni proje oluşturulur ve şeması dosyadakiyle aynıdır | Giriş ekranında 'JSON İçe Aktar' ile mevzuat-asistani_v3.json yüklendi. Yeni proje bağlantısı (farklı belirteç) verildi. Yeni projenin dışa aktarılan şeması ve künyesi kaynak dosyayla birebir aynı. Proje GEÇERLİ açıldı. | Pass | İçe aktarılan proje sürüm 1'den başlıyor; sürüm geçmişi taşınmıyor. Bu beklenen davranışsa README veya pencerede belirtilebilir. | AC-10.2_ice_aktar.png, AC-10.2_baglanti.png, AC-10.2.png |
| UAT-04 | AC-10.3 | JSON yapısı bozuk bir dosyam var | dosyayı içe aktardığımda | proje oluşturulmaz ve 'Dosya geçerli bir RAGMimar şeması değil' mesajı hatanın yeriyle gösterilir | Test_Dosyalari/bozuk.json içe aktarıldı. Proje oluşturulmadı; pencerede 'Dosya geçerli bir RAGMimar şeması değil' başlığı ve 'file: Dosya geçerli bir RAGMimar şeması değil: satır 29, sütun 1.' hata yeri gösterildi. | Pass | Hata satırında İngilizce 'file:' öneki görünüyor; Türkçe 'Dosya:' olabilir. | AC-10.3.png |
| UAT-04 | AC-10.4 | dosyadaki Embedding bileşeni katalogda yok | dosyayı içe aktardığımda | proje oluşturulmaz ve hangi düğümdeki hangi bileşen kimliğinin bulunamadığı gösterilir | Test_Dosyalari/bilinmeyen_bilesen.json içe aktarıldı. Proje oluşturulmadı; 'Dosya geçerli bir RAGMimar şeması değil' ve 'N3: N3 düğümündeki 999 kimlikli bileşen katalogda bulunamadı.' mesajı gösterildi. | Pass | Hangi düğüm ve hangi kimlik olduğu açıkça yazıyor. | AC-10.4.png |
| UAT-05 | AC-09.1 | şemamın 5 sürümü var | sürüm 3'ü geri yüklediğimde | sürüm 3'ün içeriğiyle sürüm 6 oluşturulur ve 1–5 arası sürümler geçmişte kalır | Hukuk Asistanı şemasında 5 sürüm oluştu (1 ilk sürüm, 2 şablon, 3–5 manuel). Sürüm 3 için 'Geri Yükle'ye basılıp onaylandı. Sürüm 6 'geri yükleme' kaynağıyla oluştu; içeriği sürüm 3 ile aynı (N3 all-MiniLM-L6-v2, top_k 5, durum GEÇERSİZ). Sürüm 1–5 geçmişte duruyor. | Pass | Onay penceresi 'Geçmiş silinmez' diyerek güven veriyor. | AC-09.1_onay.png, AC-09.1.png |
| UAT-05 | AC-02.2 | proje bağlantısındaki belirtecin bir karakteri değiştirilmiş | bağlantıyı açtığımda | 'Proje bulunamadı' sayfası gösterilir ve hiçbir projenin verisi görüntülenmez | Proje bağlantısındaki belirtecin son karakteri değiştirilerek (…htE4 → …htE5) açıldı. '404 – Proje bulunamadı' sayfası gösterildi; hiçbir proje verisi görüntülenmedi (API istekleri de 404 döndü). | Pass |  | AC-02.2.png |
| UAT-05 | AC-02.4 | kendi projemin şema ekranındayım | 'Projeyi Sil'e basıp onayladığımda | proje silinir ve aynı bağlantı artık 'Proje bulunamadı' gösterir | Hukuk Asistanı şema ekranında 'Projeyi Sil'e basıldı. 'Proje bütün sürümleriyle kalıcı olarak silinecek. Bu işlem geri alınamaz.' onayı verildi. Proje silindi; aynı bağlantı yeniden açıldığında 'Proje bulunamadı' gösterildi. | Pass |  | AC-02.4_onay.png, AC-02.4.png |
| UAT-06 | AC-12.1 | kilitli olmayan bir Yönetici hesabım var | doğru e-posta ve parolayla giriş yaptığımda | katalog yönetim ekranına yönlendirilirim | Kilitli olmayan yönetici hesabıyla (ahmet@ragmimar.test) /admin ekranından doğru e-posta ve parolayla giriş yapıldı (parolayı değerlendirici kendisi girdi). Doğrudan /admin/katalog 'Katalog yönetimi' ekranına yönlendirildi (35 bileşen, 2 pasif). | Pass | Hesap bilgileri YONETICI_HESABI.txt dosyasında boş geldi; geliştirici ekipten ayrıca alındı. Dosyanın doldurulması gerekir. | AC-12.1.png |
| UAT-06 | AC-11.1 | Yönetici olarak giriş yaptım | tüm zorunlu alanları geçerli bir embedding modeli kaydı ekleyip kaydettiğimde | bileşen aktif olarak kataloğa eklenir ve kullanıcıların Embedding listesinde görünür | Aynı forma Diller tr, en, multi işaretlenip 'Kaydet'e basıldı. 'UAT multilingual-e5-base (HuggingFace)' N3 Embedding Modeli listesine 'Aktif' olarak eklendi (36 bileşen). Kullanıcı tarafında bir projenin Embedding düğümünde katalog listesinde '768 boyut · 512 token · en, multi, tr' bilgisiyle göründü ve seçilebildi. | Pass | Geliştirici ekipten yönetici hesap bilgisi istendi. | AC-11.1_katalog.png, AC-11.1.png |
| UAT-06 | AC-11.2 | Yönetici olarak giriş yaptım | dil listesi boş bir bileşen kaydetmek istediğimde | kayıt reddedilir ve dil listesinin en az 1 eleman içermesi gerektiği belirtilir | 'Yeni Bileşen' formunda N3 seçildi, ad/vektör boyutu (768)/en fazla token (512)/model/sınıf yolu/pip paketi dolduruldu, Diller (tr/en/multi) boş bırakılıp 'Kaydet'e basıldı. Kayıt reddedildi: Diller alanının altında 'Dil listesi en az 1 eleman içermelidir.', formun altında 'Bileşen kaydı geçersiz.' yazdı. Bileşen sayısı 35'te kaldı. | Pass | Hata mesajı ilgili alanın hemen altında; anlaşılır. | AC-11.2.png, AC-11.2_b.png |
| UAT-06 | AC-11.3 | silmek istediğim bileşen 2 projenin şemasında kullanılıyor | bileşeni sildiğimde | bileşen silinmez, pasif yapılır ve yeni seçim listelerinde görünmez | AC-11.1'de eklenen bileşen iki ayrı projede (Mevzuat Asistanı ve içe aktarılan kopyası) N3 olarak seçildi. Yönetici ekranında bileşen için 'Sil'e basıldı. Bileşen silinmedi; durumu 'Pasif' oldu, '…kullanımda olduğu için pasif yapıldı.' mesajı çıktı (36 bileşen, 3 pasif). Kullanıcı tarafında Embedding seçim listesinde artık görünmüyor; kullanan projede 'Seçili bileşen pasif. Şemada korunur ama yeniden seçilemez.' uyarısı var. | Pass | Yönetici ekranında 'Sil'e basınca onay penceresi çıkmadan işlem yapılıyor. Kullanılmayan bir bileşen kalıcı silineceği için onay sorulması önerilir. | AC-11.3_once.png, AC-11.3.png, AC-11.3_kullanici_listesi.png |
| UAT-06 | AC-12.3 | parola değiştirme ekranındayım | 'admin123' (büyük harf yok) parolasını belirlemek istediğimde | parola değiştirilmez ve ihlal edilen kural gösterilir | Yönetici olarak /admin/parola ekranında mevcut parola girilip yeni parola olarak 'admin123' (büyük harf yok) denendi (değerlendirici kendisi yazdı). Parola değiştirilmedi (sunucu HTTP 422 döndü); ekranda 'Yeni parola kurallara uymuyor.' ve 'new_password: Parola en az bir büyük harf içermelidir.' mesajı gösterildi. | Pass | Kural ekranda önceden yazıyor; ihlal edilen kural açıkça belirtiliyor. Mesajdaki İngilizce 'new_password:' öneki Türkçe alan adıyla değiştirilebilir. | AC-12.3.txt |
<!-- /uret -->

## 5. Kabul kararı ve değerlendirici onayı

Değerlendiricilerin formdaki Değerlendirici ve Karar sayfaları:

<!-- uret:uat_karar -->
| Alan | Değerlendiricinin yazdığı |
|---|---|
| Değerlendirici grup adı | Enes ve Yiğit (RAGMimar işveren ekibi) |
| Üyeler | Malik Enes Alpaslan, Yiğit Kaplan |
| Uygulama | RAGMimar |
| Uygulama sürümü | v1.1 |
| Yürütme tarihi | 10.12.2026 – 11.12.2026 |
| Kural | SM-05: 6 senaryodan en az 5'i Pass ise kabul veya koşullu kabul. Senaryo, bütün AC'leri Pass ise Pass sayılır. |
| Pass olan senaryo sayısı | 5 / 6 senaryo Pass: UAT-02, UAT-03, UAT-04, UAT-05, UAT-06. UAT-01 Pass sayılmadı, çünkü AC-02.1 Not Run (ön koşul sağlanmadı); UAT-01'in diğer 3 kriteri Pass. Toplam: 25 kriterden 24 Pass, 0 Fail, 1 Not Run. |
| Karar (Kabul / Koşullu kabul / Ret) | Koşullu kabul |
| Koşullar veya ret gerekçesi | Koşul: AC-02.1, son değişikliği gerçekten 10 gün önce yapılmış bir projeyle yeniden yürütülmeli ve 'Kalan saklama süresi: 20 gün' gösterildiği doğrulanmalıdır. Gönderilen 'Personel Yönetmeliği Asistanı' projesinin son değişikliği 10.12.2026 22:54'te yapıldığı için ekranda 30 gün görüldü, ön koşul sağlanmadı. Kabulü etkilemeyen iyileştirme önerileri Senaryolar sayfasındaki geri bildirim sütununda yer almaktadır. |
| Değerlendirici onayı (ad, tarih) | Malik Enes Alpaslan, Yiğit Kaplan – 11.12.2026 |
<!-- /uret -->

Değerlendirici grup 6 senaryodan 5'inin Pass olduğunu yazdı ve **koşullu kabul** kararı verdi. Karar, SM-05 kabul kuralına uygundur. Değerlendirici onayı Malik Enes Alpaslan ve Yiğit Kaplan tarafından 11 Aralık 2026 tarihiyle verildi.

İlk gönderilen formda Üyeler alanına yanlışlıkla geliştirici ekibin adları yazılmıştı. Değerlendiriciler bu alanı formun son halinde kendi adlarıyla düzeltti. Yukarıdaki tablo formun son halinden alınmıştır.

## 6. Geliştirici ekibin yanıtı ve kararları

### 6.1 Süreçle ilgili konular

| ID | Konu | Yanıt ve karar |
|---|---|---|
| UG-09 | AC-02.1 için gereken, son değişikliği 10 gün önce yapılmış proje ilk yürütmede değerlendiricilere verilmedi | Haklı. Bu durum uygulamada oluşturulamıyor ve hazırlanması bizim sorumluluğumuzdaydı. 10 Aralık'ta canlı sunucuda bir proje hazırlanıp bağlantısı değerlendiricilere iletildi. AC-02.1'in sonucu ve koşul UG-11'de ele alınmıştır |
| UG-11 | Koşullu kabulün koşulu: AC-02.1 gerçekten 10 günlük bir projeyle yeniden yürütülmeli | Kabul edildi. Değerlendiricilerin gözlemi doğru: ekranda görülen 30 gün, projenin gerçek son değişiklik tarihiyle tutarlıdır. Bu bir uygulama hatası değil, test verisi eksikliğidir. Kriterin "kalan 20 gün" kısmı otomatik testlerde sabitlenmiş saatle doğrulanmaktadır. TC-UT-56 kalan gün hesabını, TC-IT-27 aynı davranışı API üzerinden sınır değerleriyle test eder. İkisi de v1.0 ve v1.1'de geçti. Kriterin "şema son sürümüyle açılır" kısmı değerlendiricilerce gözlendi. Aynı kök neden, işveren grubunun Gereksinim İnceleme Raporu'nda RR-03 bulgusu olarak da tespit edildi. SRS zamana bağlı kriterlerin nasıl test edileceğini tanımlamıyor |
| UG-10 | Yönetici hesap dosyası boş geldi | Haklı. Hesap bilgisi değerlendiricilere ayrıca iletildi; UAT-06 bu hesapla tamamlandı |

### 6.2 Uygulamayla ilgili geri bildirimler

Hiçbir geri bildirim kabul kriteri ihlali değildir, bu yüzden hata kaydı açılmadı. İyileştirmeler GitHub Issue #64'te izleniyor.

| ID | Kriter | Geri bildirim | Yanıt ve karar |
|---|---|---|---|
| UG-01 | AC-01.1 | Doküman ve sayfa sayısı alanları dolu geliyor, yazılan değer sona ekleniyor | Kabul edildi. Yanlış bir sayı oluşsa bile künye doğrulaması 1 ile 1.000.000 aralığını denetlediği için hatalı kayıt oluşmaz. Alana odaklanınca değerin seçilmesi v1.2'ye alındı |
| UG-02 | AC-04.1 | Bileşen seçimi iki adımlı, ilk kullanımda anlaşılmayabilir | Bilinçli tasarım: önce ayrıntı gösterilerek yanlış seçim azaltılıyor. Çift tıklamayla doğrudan seçim v1.2'de değerlendirilecek |
| UG-03 | AC-06.1 | Depolama kartındaki 'BR-12' etiketi kullanıcıya bir şey anlatmıyor | Kabul edildi, v1.2'de açıklayıcı bir etiketle değiştirilecek |
| UG-04 | AC-07.3 | Kod güncel değilken 'ZIP İndir' eski kodu indiriyor | AC-07.3 bu durumda uyarı gösterilmesini istiyor ve uyarı gösteriliyor. Son üretilen paketin indirilebilmesi bilinçli. İndirme öncesi onay v1.2'ye alındı |
| UG-05 | AC-08.2 | Üretilen README'de ilk derleme süresi ve disk alanı yazmıyor | Kabul edildi, v1.2'de üretilen README'ye eklenecek |
| UG-06 | AC-10.2 | İçe aktarılan proje sürüm 1'den başlıyor | Beklenen davranış: dışa aktarılan JSON yalnızca künyeyi ve güncel şemayı taşır, sürüm geçmişini taşımaz. Bunun pencerede belirtilmesi v1.2'ye alındı |
| UG-07 | AC-10.3, AC-12.3 | Hata mesajlarında 'file:' ve 'new_password:' gibi İngilizce alan adları görünüyor | Kabul edildi. Bunlar standart hata gövdesindeki alan adlarıdır; arayüzde Türkçe etiketlerle gösterilmeleri v1.2'ye alındı |
| UG-08 | AC-11.3 | Yönetici ekranında 'Sil' onay sormadan çalışıyor | Kabul edildi. Kullanılan bileşen silinmez, pasif yapılır; ama kullanılmayan bileşen kalıcı silindiği için onay penceresi v1.2'ye alındı |

Değerlendiricilerin olumlu bulduğu noktalar da kayda geçti:
- Bulguların ölçülen ve izin verilen değerlerle gösterilmesi.
- Uyumlu alternatiflerin gizlilik seviyesini de dikkate alması.
- Onay pencerelerinin geçmişin silinmeyeceğini açıkça söylemesi.
- Üretilen README'deki kurulum adımlarının açıklığı.

## 7. Sonuç

- 25 kabul kriterinin 24'ü Pass, hiçbiri Fail.
- 6 senaryodan 5'i Pass; SM-05 kabul kuralı sağlanıyor.
- 8 iyileştirme önerisi v1.2 listesine alındı; hiçbiri teslimi engellemiyor.
- Değerlendirici grubun kararı **koşullu kabul**dür. Onay Malik Enes Alpaslan ve Yiğit Kaplan tarafından 11 Aralık 2026'da verildi.
- Koşul AC-02.1'in gerçekten 10 günlük bir projeyle yeniden yürütülmesidir. Kriterin süre kısmı otomatik testlerle, TC-UT-56 ve TC-IT-27 ile doğrulanmaktadır.

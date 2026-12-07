# UAT Paketi

RAGMimar

Hazırlayanlar: Ahmet Sudeys Soylu, Hakan İslam Özdoğan

Sürüm: v1.0, 7 Aralık 2026

## Uygulama

RAGMimar, bir RAG sisteminin mimarisini görsel olarak tasarlamayı sağlayan bir web uygulamasıdır. Seçilen bileşenlerin projeyle ve birbiriyle uyumunu denetler, uyumlu bir tasarımdan çalıştırılabilir LangChain kodu üretir.

## Erişim

- Adres: https://assume-occasions-designing-clark.trycloudflare.com
- Sürüm: v1.0
- Kullanıcı hesabı gerekmez; her proje kendi bağlantısıyla açılır. Yönetici senaryosu için hesap bilgisini bizden isteyin.
- Adres değişirse güncel adres `06_Validation/UAT_Erisim.md` dosyasındadır.

## Nasıl yürütülür

Her senaryoda amacı kendi yönteminizle gerçekleştirin; arayüzde nereye tıklayacağınızı biz söylemiyoruz. Senaryodaki her kabul kriteri için gözlediğiniz sonucu `UAT_Sonuc_Formu.xlsx` dosyasına yazın, Pass veya Fail işaretleyin, varsa geri bildiriminizi ve ekran görüntüsü gibi kanıtın adını ekleyin.

Kabul kararı (Project Vision, SM-05): 6 senaryodan en az 5'i Pass ise kabul veya koşullu kabul verilebilir. Bir senaryo, bütün kabul kriterleri Pass ise Pass sayılır.

## UAT-01: Hazır şablonla proje oluşturup proje bağlantısını kopyalamak

**Amaç:** Türkçe ve gizliliği yüksek bir proje için yeni bir proje açın, size verilen proje bağlantısını saklayın, projeye hazır bir mimari şablon uygulayın ve bağlantıyla projeye geri dönün.

| AC | Tür | Given | When | Then |
|---|---|---|---|---|
| AC-01.1 | Başarılı | giriş ekranındayım | künyeyi geçerli değerlerle doldurup projeyi oluşturduğumda | proje TASLAK durumunda oluşturulur; proje bağlantısı, 'Kopyala' düğmesi ve 'Son değişiklikten 30 gün sonra silinir' bilgisi gösterilir |
| AC-03.1 | Başarılı | içerik dili 'tr', gizliliği 'yüksek' olan boş şemalı bir projem var | 'Türkçe – Tamamen Yerel' şablonunu uyguladığımda | 7 düğüm ve parametreler dolar, yeni sürüm oluşur ve proje GEÇERLİ olur |
| AC-03.2 | Başarılı | şemamda seçili bileşenler var | bir şablon seçip onay penceresinde 'Vazgeç'e bastığımda | şemam ve sürüm numarası değişmez |
| AC-02.1 | Başarılı | son değişikliğini 10 gün önce yaptığım bir projenin bağlantısı elimde | bağlantıyı açtığımda | şema son sürümüyle açılır ve kalan saklama süresi '20 gün' olarak gösterilir |

## UAT-02: Kritik bulguyu uyumlu alternatifle gidermek

**Amaç:** Türkçe bir projede yalnızca İngilizce destekleyen bir embedding modeli seçin, sistemin bunu nasıl bildirdiğini inceleyin ve sistemin önerdiği uyumlu bir bileşenle sorunu giderin.

| AC | Tür | Given | When | Then |
|---|---|---|---|---|
| AC-04.1 | Başarılı | TASLAK durumundaki projemin şema ekranındayım | Embedding düğümüne tıklayıp listeden bir model seçtiğimde | yalnızca embedding bileşenleri listelenir, seçilen modelin adı düğümde görünür ve şema yeni sürüm olarak kaydedilir |
| AC-05.1 | Başarısız | projemin içerik dili 'tr' | yalnızca 'en' destekleyen bir embedding modeli seçtiğimde | Embedding düğümü kırmızı rozetle işaretlenir, BR-01 Kritik bulgusu listelenir ve proje GEÇERSİZ olur |
| AC-05.2 | Başarılı | Embedding düğümünde BR-01 Kritik bulgusu var | uyumlu alternatifler listesinden 'tr' destekleyen bir model seçtiğimde | bulgu kaybolur, rozet yeşile döner ve başka Kritik bulgu yoksa proje GEÇERLİ olur |
| AC-06.1 | Başarılı | tahmini vektör sayısı 200.000 ve seçili embedding modelinin boyutu 1024 | şema ekranına baktığımda | 'Tahmini indeks boyutu: 0,76 GB' ve hesaplamada kullanılan değerler gösterilir |

## UAT-03: Kod üretip ZIP indirmek

**Amaç:** Geçerli bir mimari için kod üretin, üretilen dosyaları inceleyin ve paketi indirin. İsterseniz paketi kendi bilgisayarınızda Docker ile derleyin.

| AC | Tür | Given | When | Then |
|---|---|---|---|---|
| AC-07.1 | Başarılı | projem GEÇERLİ durumda | 'Kod Üret' düğmesine bastığımda | 8 dosyalık proje üretilir, dosya ağacı görünür, README önizlemesinde mimarimin diyagramı çizilir ve proje KOD_ÜRETİLDİ olur |
| AC-07.2 | Başarısız | projemde 1 Kritik bulgu var | kod üretmek istediğimde | 'Kod Üret' düğmesi devre dışıdır ve üretimi engelleyen bulgu listelenir |
| AC-07.3 | Başarılı | kod üretildikten sonra top_k değerini değiştirdim | önizleme ekranını açtığımda | 'Kod güncel değil, yeniden üretin' uyarısını görürüm |
| AC-08.1 | Başarılı | 'Hukuk Asistanı' projesi için şema sürüm 4'ten kod üretildi | 'ZIP İndir' düğmesine bastığımda | 'hukuk-asistani_v4.zip' dosyası iner ve içinde Dockerfile dahil 8 dosya bulunur |
| AC-08.2 | Başarılı | indirdiğim ZIP'i Docker kurulu bir makinede açtım | README'deki 'docker build' komutunu çalıştırdığımda | imaj hatasız oluşturulur |

## UAT-04: Şemayı JSON olarak dışa ve içe aktarmak

**Amaç:** Bir projenin şemasını dosya olarak dışarı aktarın, ardından bu dosyadan yeni bir proje oluşturun; geçersiz bir dosyayla da deneyin.

| AC | Tür | Given | When | Then |
|---|---|---|---|---|
| AC-10.1 | Başarılı | 'Mevzuat Asistanı' projemin şeması sürüm 3'te | 'JSON Dışa Aktar'a bastığımda | 'mevzuat-asistani_v3.json' dosyası iner ve künye ile şemayı içerir |
| AC-10.2 | Başarılı | elimde dışa aktarılmış geçerli bir JSON dosyası var | giriş ekranında 'JSON İçe Aktar' ile dosyayı yüklediğimde | yeni bir proje bağlantısıyla yeni proje oluşturulur ve şeması dosyadakiyle aynıdır |
| AC-10.3 | Başarısız | JSON yapısı bozuk bir dosyam var | dosyayı içe aktardığımda | proje oluşturulmaz ve 'Dosya geçerli bir RAGMimar şeması değil' mesajı hatanın yeriyle gösterilir |
| AC-10.4 | Başarısız | dosyadaki Embedding bileşeni katalogda yok | dosyayı içe aktardığımda | proje oluşturulmaz ve hangi düğümdeki hangi bileşen kimliğinin bulunamadığı gösterilir |

## UAT-05: Şema sürümünü geri yüklemek ve projeyi silmek

**Amaç:** Şemada birkaç değişiklik yapın, eski bir sürüme geri dönün; başkasının bağlantısını tahmin etmeyi deneyin ve sonunda projeyi silin.

| AC | Tür | Given | When | Then |
|---|---|---|---|---|
| AC-09.1 | Başarılı | şemamın 5 sürümü var | sürüm 3'ü geri yüklediğimde | sürüm 3'ün içeriğiyle sürüm 6 oluşturulur ve 1–5 arası sürümler geçmişte kalır |
| AC-02.2 | Başarısız | proje bağlantısındaki belirtecin bir karakteri değiştirilmiş | bağlantıyı açtığımda | 'Proje bulunamadı' sayfası gösterilir ve hiçbir projenin verisi görüntülenmez |
| AC-02.4 | Başarılı | kendi projemin şema ekranındayım | 'Projeyi Sil'e basıp onayladığımda | proje silinir ve aynı bağlantı artık 'Proje bulunamadı' gösterir |

## UAT-06: Yönetici olarak bileşen eklemek

**Amaç:** Yönetici olarak giriş yapın, kataloğa yeni bir bileşen ekleyin, parolayla ilgili kuralları deneyin. Yönetici hesabı bilgisini geliştirici ekipten isteyin.

| AC | Tür | Given | When | Then |
|---|---|---|---|---|
| AC-12.1 | Başarılı | kilitli olmayan bir Yönetici hesabım var | doğru e-posta ve parolayla giriş yaptığımda | katalog yönetim ekranına yönlendirilirim |
| AC-11.1 | Başarılı | Yönetici olarak giriş yaptım | tüm zorunlu alanları geçerli bir embedding modeli kaydı ekleyip kaydettiğimde | bileşen aktif olarak kataloğa eklenir ve kullanıcıların Embedding listesinde görünür |
| AC-11.2 | Başarısız | Yönetici olarak giriş yaptım | dil listesi boş bir bileşen kaydetmek istediğimde | kayıt reddedilir ve dil listesinin en az 1 eleman içermesi gerektiği belirtilir |
| AC-11.3 | Başarılı | silmek istediğim bileşen 2 projenin şemasında kullanılıyor | bileşeni sildiğimde | bileşen silinmez, pasif yapılır ve yeni seçim listelerinde görünmez |
| AC-12.3 | Başarısız | parola değiştirme ekranındayım | 'admin123' (büyük harf yok) parolasını belirlemek istediğimde | parola değiştirilmez ve ihlal edilen kural gösterilir |

# Kullanılabilirlik testi görev metinleri

RAGMimar

Hazırlayanlar: Ahmet Sudeys Soylu, Hakan İslam Özdoğan

Sürüm: v1.0, 7 Aralık 2026

Bu metinler NFR-09 ve TC-US-01 içindir. Gözlemci her görevi katılımcıya olduğu gibi okur ve yazılı olarak verir. Arayüzle ilgili hiçbir ipucu vermez, soru gelirse "Ekranda gördüğünüze göre karar verin" der. Süre, görev metni okunduktan sonra başlar ve katılımcı "bitti" dediğinde ya da 10 dakika dolduğunda durur.

Uygulama adresi: `06_Validation/UAT_Erisim.md`. Her katılımcı yeni bir tarayıcı penceresiyle başlar.

## Başlamadan önce katılımcıya okunacak metin

"Bu uygulama, bir yapay zeka soru cevap sisteminin parçalarını seçip tasarlamaya ve bu tasarımdan kod üretmeye yarıyor. Sizi değil uygulamayı test ediyoruz; zorlandığınız yer bizim için en değerli bilgidir. Size üç görev vereceğim. Lütfen düşündüklerinizi sesli söyleyin. Görev sırasında yardım edemiyorum."

## G1

"Bir hukuk bürosu için Türkçe belgeler üzerinde çalışacak ve gizliliği yüksek olan yeni bir proje açın. Proje adı Hukuk Asistanı olsun; açıklamayı kendiniz yazın, belgeler pdf ve docx biçiminde, yaklaşık 5000 belge ve belge başına ortalama 20 sayfa. Projeye hazır mimari şablonlardan uygun olanını uygulayın. Son olarak projeye daha sonra geri dönebilmek için gereken bağlantıyı kopyalayın."

Tamamlandı sayılır: proje oluşmuş, bir şablon uygulanmış ve proje bağlantısı panoya kopyalanmış.

## G2

"Bu projede embedding modeli olarak Cohere embed-english-v3.0'ı seçin. Sistem bir sorun bildirecek. Sorunu sistemin size sunduğu imkanlarla giderin."

Tamamlandı sayılır: Embedding düğümünde Kritik bulgu kalmamış ve proje durumu GEÇERLİ.

## G3

"Bu tasarımdan çalıştırılabilir kod üretin ve kodu bilgisayarınıza indirin."

Tamamlandı sayılır: kod üretilmiş ve ZIP dosyası indirilmiş.

## Görevlerden sonra sorulacak sorular

1. En çok nerede zorlandınız?
2. Beklediğiniz gibi çalışmayan bir şey oldu mu?
3. Uygulamayı bir arkadaşınıza önerir misiniz? Neden?

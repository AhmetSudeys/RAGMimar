# Kullanılabilirlik testi gözlem formu, K2

Katılımcı kodu: K2

Tarih: 2026-12-07

Uygulama sürümü: v1.1 adayı (main 125c9af), http://localhost:8080

Katılımcının RAG veya yapay zeka deneyimi: az

Profil: Bir e-ticaret şirketinde React ve Node.js ile çalışan, arayüzleri hızlı tarayan, RAG'i birkaç blog yazısından bilen ama vektör deposu ve reranker seçimini hiç yapmamış 29 yaşında web geliştiricisi.

Not: Bu oturum, tanımlı kullanıcı profiliyle simüle edilmiş bir katılımcıdır. Tarayıcı Playwright ile sürüldü. Her adımdan sonra ekran görüntüsüne bakılarak karar verildi. Süreler duvar saatiyle ölçüldü ve her adımdaki ekran inceleme ile komut gönderme gecikmesini de içerir; gerçek bir kişinin okuma ve yazma süresiyle birebir aynı değildir.

## Görevler

| Görev | Başlangıç saati | Bitiş saati | Süre (dk:sn) | Tamamladı mı | Hata sayısı | Tekrar sayısı | Yardım istedi mi | Gözlem ve yorum |
|---|---|---|---|---|---|---|---|---|
| G1 | 22:05:21 | 22:06:31 | 1:10 | Evet | 0 | 0 | Hayır | Yeni Proje düğmesi hemen bulundu. Form sade; içerik dili zaten Türkçe geliyordu, gizlilik "düşük" varsayılanı "yüksek" yapıldı. Proje oluşunca açılan "Proje bağlantısı" penceresindeki Kopyala düğmesine görevin sırasından önce, pencere "tek yoludur" dediği için hemen basıldı; "Bağlantı panoya kopyalandı." onayı görüldü. Şema editöründe sağdaki "Hazır şablonlar" panelinde "Türkçe – Tamamen Yerel" açıklaması "yüksek gizlilikli Türkçe projeler" dediği için tereddütsüz seçildi. Onay penceresi çıkmadı, durum TASLAK'tan GEÇERLİ'ye geçti. Görev sonunda panoda proje bağlantısı vardı. |
| G2 | 22:06:37 | 22:07:17 | 0:40 | Evet | 0 | 0 | Hayır | N3 düğümüne tıklayınca sağda katalog açıldı. Cohere satırına tıklamak bileşeni seçmedi, satırın altında ayrıntı ve "Bu bileşeni seç" düğmesi açıldı; bu düğmeyi görmek için panel içinde biraz aşağı kaydırmak gerekti. Seçimden sonra durum GEÇERSİZ oldu, sarı kutuda BR-01 dil ve BR-03 gizlilik nedenleri açıkça yazıyordu, N3 rozeti "Kritik" oldu. Panelde "Uyumlu alternatifler" düğmesi bulundu, listeden BGE-M3 için "Hemen uygula" seçildi. Durum GEÇERLİ, N3 "Uygun". |
| G3 | 22:07:22 | 22:07:38 | 0:16 | Evet | 0 | 0 | Hayır | Sağ üstteki "Kod Üret" doğrudan kod önizleme sayfasını açtı: 8 dosya, README önizlemesi ve mimari diyagram. "ZIP İndir" ile hukuk-asistani_v4.zip indi, "ZIP dosyası indirildi." bildirimi göründü. ZIP içinde 8 dosya var. |

## Görev sonrası sorulara verilen cevaplar

1. En çok nerede zorlandınız?
   Pek zorlanmadım. Tek duraksadığım yer embedding listesindeki Cohere satırına tıkladığımda seçilmemesiydi. Tıklayınca seçilir sandım, ayrıntı açıldı. Seç düğmesi de panelin altına düştüğü için kaydırıp bulmam gerekti. Bir de BGE-M3 ile multilingual-e5-large arasında hangisini seçeceğimi bilmiyordum; ikisi de "Hemen uygula" diyordu, token sınırı yüksek olduğu için BGE-M3'ü aldım ama farkı açıklayan bir şey olsa iyi olurdu.

2. Beklediğiniz gibi çalışmayan bir şey oldu mu?
   Satıra tıklayınca seçim yerine ayrıntının açılması beklemediğim bir şeydi, ama zararsız. Düğümleri sürükleyip bağlayabilirim diye düşünmüştüm, şema sabit; ama görevler için gerek kalmadı. Kod önizlemedeki diyagramda N3'ten N4'e iki ok çizilmiş, ilk bakışta neden iki ok olduğunu anlamadım; sonra biri indeksleme biri soru akışı diye tahmin ettim.

3. Uygulamayı bir arkadaşınıza önerir misiniz? Neden?
   Evet. RAG'e yeni başlayan biri için hangi parçanın neyle uyumsuz olduğunu nedeniyle söylemesi ve tek tıkla uyumlu alternatif önermesi çok işe yarıyor. Şablon ve ZIP indirme hızlı. Bileşenler arasındaki farkı anlatan kısa notlar olsa daha da iyi olurdu.

## Gözlemcinin notları

| Ekran | Sorun | Önem | Kanıt |
|---|---|---|---|
| Şema editörü, N3 katalog paneli | Bileşen satırına tıklamak seçim yapmıyor, ayrıntı açıyor. Katılımcı tıklamanın seçim olmasını bekledi. Hata sayılmadı çünkü bu tıklama seçim düğmesine götüren adım. | düşük | g2_02.png |
| Şema editörü, N3 katalog paneli | "Bu bileşeni seç" düğmesi 1366x768 ekranda ilk görünümde ekranın altında kalıyor, görmek için panel kaydırılmalı. | düşük | g2_02.png |
| Şema editörü, uyumlu alternatifler | İki alternatif arasındaki farkı açıklayan bir ipucu yok; deneyimi az kullanıcı seçimini tahminle yaptı. | düşük | g2_04.png |
| Kod önizleme, mimari diyagram | N3'ten N4'e çift ok çiziliyor, indeksleme ve soru akışı ayırt edilmiyor; ilk bakışta kafa karıştırdı. | düşük | g3_01.png |
| Proje bağlantısı penceresi | Olumlu: pencere bağlantının tek erişim yolu olduğunu vurguladığı için katılımcı bağlantıyı hemen kopyaladı, onay metni göründü. | düşük | g1_05.png |
| Otomasyon | Aksaklık olmadı; bütün seçiciler ilk denemede çalıştı. Tarayıcı oturumu bitince kapatılırken sürücüde zararsız bir NameError görüldü, görevleri etkilemedi. | düşük | yok |

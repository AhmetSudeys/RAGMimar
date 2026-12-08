# Test Tasarımı

<table class="kunye">
<tr><td>Ders</td><td>Yazılım Doğrulama ve Geçerleme</td></tr>
<tr><td>Proje</td><td>RAGMimar</td></tr>
<tr><td>Hazırlayanlar</td><td>Ahmet Sudeys Soylu, Hakan İslam Özdoğan</td></tr>
<tr><td>Sürüm</td><td>v1.1, ilk sürüm v1.0</td></tr>
<tr><td>Tarih</td><td>8 Aralık 2026</td></tr>
</table>

## Giriş

Bu belge RAGMimar testlerinin gereksinimlerden nasıl türetildiğini gösterir. Her kara kutu tekniği için tasarım tablosu ve tablodan çıkan test ID'leri verilir. Test case'lerin ayrıntısı, yani ön koşul, adımlar ve beklenen sonuç, `02_Test_Planning/kaynak/test_cases.yaml` dosyasındadır. Bu dosya tek kaynaktır, Test_Cases.xlsx ondan üretilir. Test stratejisi ve test seviyeleri Software_Test_Plan.pdf belgesindedir.

Kaynaklar: RAGMimar SRS, User Stories ve Use Case Specifications v0.1 (02.12.2026), GELISTIRME.md bölüm 6.5 ve bölüm 9'daki yorum kararları (Y-01-Y-22).

Genel kurallar:

- SRS 1.5 gereği sayısal sınırlar aksi yazmadıkça dahildir.
- Oranlı eşikler tam sayı çarpımıyla karşılaştırılır. Örneğin BR-02'de `V <= 0,80 x max_vektör` koşulu `5 x V <= 4 x max_vektör` olarak test edilir. Böylece 800.000 ile 800.001 arasındaki fark ondalık yuvarlamaya takılmaz.
- Test önceliği risk analizinden gelir: önceliği P1 olan riskin gereksinimleri Yüksek, P2 olanlar Orta, P3 olanlar Düşük önceliklidir.

| Teknik | Uygulandığı yer | Test sayısı |
|---|---|---|
| Eşdeğerlik sınıfları (EP) | FR-05 künye alanları, FR-18 katalog alanları, parametre türleri, içe aktarma dosyaları | 13 |
| Sınır değer analizi (BVA) | BR-02, BR-04, BR-05, BR-06, BR-09, BR-10, BR-11, BR-12, BR-13, FR-05, FR-12 | 30 |
| Karar tablosu | BR-03, BR-01, BR-07, BR-08, BR-12 dağıtım ayrımı, Y-16 silme | 20 |
| Durum geçişi | SRS 3.4 proje durum modeli, T1-T9 ve izin verilmeyen geçişler | 13 |
| Hata tahmini | Belirteç, slug, eşzamanlılık, silme, JSON ve kodlama hataları | 9 |
| Gereksinim tabanlı | Sayısal sınırı veya koşul tablosu olmayan gereksinimler | 55 |

## a. Eşdeğerlik sınıfları

### a.1 FR-05 künye alanları

Her geçersiz sınıf için test verisi, geçerli bir künyenin yalnızca o alanı bozularak hazırlanır. Örnekler `Test_Data/kunye_ornekleri.json` dosyasındadır.

| Alan | Geçerli sınıflar | Geçersiz sınıflar | Test ID |
|---|---|---|---|
| Proje adı | G1: 3-80 karakter metin, Türkçe karakter dahil | E1: boş. E2: 1-2 karakter. E3: 81 ve üstü karakter. E4: metin olmayan tür | TC-UT-59, TC-IT-02 |
| Açıklama | G2: 50-2000 karakter metin | E5: boş. E6: 1-49 karakter (AC-01.2). E7: 2001 ve üstü karakter | TC-UT-59, TC-IT-02 |
| İçerik dili | G3: tr. G4: en. G5: multi (çok dilli, Y-04) | E8: listede olmayan değer (de). E9: boş veya null | TC-UT-61 |
| Doküman formatları | G6: pdf, txt, md, html, docx kümesinden 1 eleman. G7: kümenin 2-5 elemanı | E10: boş liste. E11: kümede olmayan format (xlsx). E12: liste yerine tek metin | TC-UT-61 |
| Doküman sayısı | G8: 1-1.000.000 tam sayı | E13: 0 ve altı (AC-01.3). E14: 1.000.001 ve üstü. E15: ondalık sayı. E16: sayı biçiminde metin. E17: aşırı büyük sayı | TC-UT-60, TC-IT-02, TC-SEC-09 |
| Ortalama sayfa | G9: 1-500 tam sayı | E18: 0 ve altı. E19: 501 ve üstü. E20: tam sayı olmayan değer | TC-UT-60 |
| Gizlilik seviyesi | G10: düşük. G11: orta. G12: yüksek | E21: listede olmayan değer. E22: boş | TC-UT-61 |

### a.2 FR-18 katalog alanları

| Alan | Geçerli sınıflar | Geçersiz sınıflar | Test ID |
|---|---|---|---|
| Zorunlu alanlar: ad, düğüm türü, dağıtım, sınıf yolu, pip paketi | K1: hepsi dolu | K2: herhangi biri eksik veya boş | TC-UT-62, TC-IT-25 |
| Düğüm türü | K3: N1-N7 | K4: N0, N8 veya başka metin | TC-UT-62 |
| Pozitif tam sayı alanlar: dimension, max_token, max_vectors, max_dimension, context_window | K5: 1 ve üstü tam sayı | K6: 0. K7: negatif. K8: ondalık. K9: metin | TC-UT-62 |
| Dil listesi (N3, N6, N7) | K10: tr, en, multi değerlerinden en az 1 eleman | K11: boş liste (AC-11.2). K12: listede olmayan değer | TC-UT-62, TC-IT-25, TC-ST-19 |
| Pip paketi | K13: `ad==sürüm` biçimi | K14: sürümsüz ad. K15: `>=` gibi başka işleç. K16: boş | TC-UT-62, TC-IT-25 |
| Dağıtım türü | K17: api veya yerel | K18: başka değer | TC-UT-62 |

### a.3 Diğer eşdeğerlik tasarımları

| Konu | Sınıflar | Test ID |
|---|---|---|
| Parametre türü | Geçerli: tam sayı. Geçersiz: ondalık, metin, null, mantıksal değer | TC-UT-09 |
| BR-11 parola karakter sınıfları | Geçerli: büyük harf, küçük harf ve rakam içeren. Geçersiz: büyük harf yok (admin123, AC-12.3), küçük harf yok, rakam yok | TC-UT-51, TC-IT-23 |
| BR-13 içe aktarma dosyası | Geçerli: FR-21 biçiminde UTF-8 JSON. Geçersiz: bozuk sözdizimi, format_version 1 değil, bilinmeyen bileşen, UTF-8 olmayan kodlama, boş dosya, künye veya parametre hatası | TC-UT-64, TC-IT-15, TC-ST-09 |
| Yönetici girişi | Doğru e-posta ve parola; doğru e-posta yanlış parola; kayıtlı olmayan e-posta. Son iki sınıf aynı mesajı almalı | TC-IT-21 |
| JWT | Geçerli; başlık yok; süresi dolmuş; yanlış anahtarla imzalı | TC-IT-26, TC-SEC-08 |
| Slug girdisi (Y-17) | Türkçe karakterli, çok boşluklu, özel karakterli, art arda tireli adlar | TC-UT-58 |
| Depolama tahmini girdisi | N3 ve N4 dolu; N3 boş; N4 boş; ikisi de boş | TC-UT-34 |

## b. Sınır değer analizi

Her sınır için sınırın altı, sınırın kendisi ve sınırın üstü denenir. SRS 3.3'teki örnek değerlerin hepsi tabloda vardır.

| Kural | Koşul | Değer | Beklenen sonuç | Test ID |
|---|---|---|---|---|
| BR-02 | max_vektör 1.000.000 | V = 800.000 | Bulgu yok | TC-UT-01 |
| | | V = 800.001 | N4 Uyarı | TC-UT-02 |
| | | V = 900.000 (AC-05.3) | N4 Uyarı, üretim engellenmez | TC-UT-03, TC-ST-18 |
| | | V = 1.000.000 | N4 Uyarı | TC-UT-03 |
| | | V = 1.000.001 | N4 Kritik | TC-UT-04 |
| V formülü | ceil(avg_pages x 500 / chunk_size) | 500/500, 500/499, 5000/512 | 1, 2, 10 | TC-UT-05 |
| BR-04 chunk_size | 100-2048 tam sayı | 99 | 422 | TC-UT-06 |
| | | 100, 101 | Kabul | TC-UT-06 |
| | | 2047, 2048 | Kabul | TC-UT-07 |
| | | 2049 (AC-04.2) | 422, 100-2048 mesajda | TC-UT-07, TC-IT-06, TC-ST-03 |
| BR-04 chunk_overlap | 0 ile chunk_size // 2 arası | -1 | 422 | TC-UT-08 |
| | chunk_size 512 | 0, 256 | Kabul | TC-UT-08 |
| | | 257 | 422 | TC-UT-08, TC-IT-06 |
| | chunk_size 101, tek sayıda aşağı yuvarlama | 50 kabul, 51 ret | 51 için 422 | TC-UT-08 |
| BR-04 max_token | max_token 512 | chunk_size 512 | Bulgu yok | TC-UT-10 |
| | | chunk_size 513 | N2 Kritik | TC-UT-10 |
| BR-05 | max_boyut 2000 | boyut 1999, 2000 | Bulgu yok | TC-UT-11 |
| | | boyut 2001 | N4 Kritik | TC-UT-11 |
| BR-06 top_k | 1-50 tam sayı | 0 | 422 | TC-UT-12, TC-ST-03 |
| | | 1, 2 | Kabul | TC-UT-12 |
| | | 49, 50 | Kabul | TC-UT-13 |
| | | 51 | 422 | TC-UT-13, TC-IT-06 |
| BR-06 bağlam | bağlam 10.000, chunk_size 750 | top_k 10 (7.500) | Bulgu yok | TC-UT-14 |
| | | top_k 11 (8.250) | N5 Uyarı | TC-UT-14 |
| BR-09 | Ardışık başarısız giriş | 4. deneme | 401, kilit yok | TC-IT-22, TC-ST-11 |
| | | 5. deneme | 423, 15 dakika kilit (Y-13) | TC-IT-22, TC-ST-11, TC-SEC-07 |
| | Kilitten sonra geçen süre | 14 dk 59 sn | Doğru parola da 423 | TC-UT-55, TC-IT-22 |
| | | 15 dk 00 sn | Giriş mümkün | TC-UT-55, TC-IT-22 |
| BR-10 | Son değişiklikten sonra | 29 g 23 sa 59 dk | Erişilebilir | TC-UT-57, TC-IT-27 |
| | | 30 g 00 sa 00 dk | 404 (AC-02.3) | TC-UT-57, TC-IT-27 |
| | Kalan gün (Y-07) | 10 g önce değişmiş | 20 gün (AC-02.1) | TC-UT-56, TC-IT-27 |
| | | 0 sn, 10 g 23 sa 59 dk, 29 g 23 sa 59 dk | 30, 20, 1 | TC-UT-56 |
| BR-11 | Parola uzunluğu 8-64 | 7 | Ret | TC-UT-50 |
| | | 8, 64 | Kabul | TC-UT-50 |
| | | 65 | Ret | TC-UT-50 |
| BR-12 | Vektör boyutu 1024, yerel N4 | V = 4.194.304 (tam 16 GB) | Yalnızca Bilgi | TC-UT-32 |
| | | V = 4.194.305 | N4 Uyarı (AC-06.3) | TC-UT-32, TC-ST-04 |
| | GB gösterimi | V = 200.000, boyut 1024 | "0,76 GB" (AC-06.1) | TC-UT-30, TC-IT-12 |
| | | V = 200.000, boyut 3072 | "2,29 GB" (AC-06.2) | TC-UT-31, TC-IT-12 |
| BR-13 | Dosya boyutu en fazla 1.048.576 bayt | 1.048.576 bayt | Kabul | TC-IT-16 |
| | | 1.048.577 bayt | 413 FILE_TOO_LARGE (Y-12) | TC-IT-16 |
| | format_version | 1 | Kabul | TC-IT-14 |
| | | 2 | 422 | TC-UT-64, TC-IT-15 |
| FR-05 ad | 3-80 karakter | 2, 3, 80, 81 | 2 ve 81 ret | TC-UT-59 |
| FR-05 açıklama | 50-2000 karakter | 49, 50, 2000, 2001 | 49 ve 2001 ret | TC-UT-59, TC-IT-02 |
| FR-05 doküman sayısı | 1-1.000.000 | 0, 1, 1.000.000, 1.000.001 | 0 ve 1.000.001 ret | TC-UT-60, TC-IT-02 |
| FR-05 ortalama sayfa | 1-500 | 0, 1, 500, 501 | 0 ve 501 ret | TC-UT-60 |
| FR-12 | En fazla 5 aday | 0 uyumlu aday | Boş liste, "Uyumlu bileşen bulunamadı" | TC-UT-48 |
| | | 5 uyumlu aday | 5 aday, alfabetik | TC-UT-47 |
| | | 6 uyumlu aday | İlk 5 aday, alfabetik | TC-UT-47 |

## c. Karar tabloları

### c.1 BR-03 gizlilik ve dağıtım

3 gizlilik seviyesi x 2 dağıtım türü = 6 kural. Kural her api bileşen için ayrı ayrı uygulanır. N1, N2 ve N5 bileşenleri her zaman yerel kaydedildiği için bulgu üretmez (Y-06).

| Koşul ve sonuç | K1 | K2 | K3 | K4 | K5 | K6 |
|---|---|---|---|---|---|---|
| Gizlilik | yüksek | yüksek | orta | orta | düşük | düşük |
| Bileşenin dağıtımı | api | yerel | api | yerel | api | yerel |
| Sonuç | Kritik | Bulgu yok | Uyarı | Bulgu yok | Bulgu yok | Bulgu yok |
| Test ID | TC-UT-15 | TC-UT-16 | TC-UT-17 | TC-UT-18 | TC-UT-19 | TC-UT-20 |

Kural yalnızca N3, N6 ve N7'ye değil, dağıtımı api olan her düğüme uygulanır. Ek testler: yüksek gizlilikte N3, N6, N7 ve N4 api ise, yani vektör deposu Qdrant Cloud ise, 4 ayrı Kritik (TC-UT-76). İngilizce Bulut API şablonu yüksek gizlilikli projede BR-03 Kritik üretir (AC-03.3, TC-UT-74, TC-IT-10).

### c.2 BR-01 dil uyumu

Kural N3, N6 ve N7 için ayrı ayrı çalışır. Boş N6 için çalışmaz.

| Koşul ve sonuç | K1 | K2 | K3 | K4 | K5 | K6 |
|---|---|---|---|---|---|---|
| İçerik dili | tr | tr | en | en | multi | multi |
| Bileşen listesinde aranan değer | tr var | tr yok | en var | en yok | multi var | multi yok |
| Sonuç | Bulgu yok | Kritik | Bulgu yok | Kritik | Bulgu yok | Kritik |
| Test ID | TC-UT-21 | TC-UT-22 | TC-UT-23 | TC-UT-24 | TC-UT-25 | TC-UT-26 |

Ek testler: düğüm bazında sayım ve boş N6 (TC-UT-27); K6'da tr ve en'in birlikte bulunması multi yerine geçmez (TC-UT-26); uçtan uca AC-05.1 ve AC-05.2 (TC-IT-07, TC-ST-02).

### c.3 BR-07 kod üretimi ön koşulu

| Koşul ve sonuç | K1 | K2 | K3 | K4 |
|---|---|---|---|---|
| Eksik zorunlu düğüm (N1-N5, N7) | Var | Var | Yok | Yok |
| Açık Kritik bulgu | Var | Yok | Var | Yok |
| Proje durumu | TASLAK | TASLAK | GEÇERSİZ | GEÇERLİ veya KOD_ÜRETİLDİ |
| Sonuç | 409, eksikler ve Kritikler listelenir | 409, eksikler listelenir | 409, Kritikler listelenir | Üretim yapılır |
| Test ID | TC-UT-46 | TC-UT-46, TC-IT-17 | TC-UT-46, TC-IT-17, TC-ST-16 | TC-UT-46, TC-IT-17, TC-ST-05 |

Uyarı ve Bilgi bulguları üretimi engellemez: BR-02 Uyarı (TC-ST-18), BR-12 Uyarı (TC-ST-04), pasif bileşen Bilgisi (TC-IT-20).

### c.4 Diğer karar tabloları

| Kural | Koşullar | Sonuç | Test ID |
|---|---|---|---|
| BR-08 | Künyedeki bütün formatlar yükleyicide var | Bulgu yok | TC-UT-29 |
| | En az bir format yükleyicide yok | N1 için tek Kritik, eksik formatlar mesajda | TC-UT-28 |
| BR-12 dağıtım | N4 yerel ve S > 16 GB | Bilgi ve Uyarı | TC-UT-32 |
| | N4 api ve S > 16 GB | Yalnızca Bilgi | TC-UT-33 |
| Mermaid akışı | N6 dolu | N5 --> N6 --> N7 | TC-UT-68 |
| | N6 boş | N5 --> N7 | TC-UT-68 |
| Y-16 bileşen silme | Bir şema sürümünde kullanılıyor | Pasif yapılır | TC-IT-25 |
| | Bir hazır şablonda kullanılıyor | Pasif yapılır | TC-IT-25 |
| | Hiçbir yerde kullanılmıyor | Kalıcı silinir | TC-IT-25 |

## d. Durum geçişi

### d.1 Durumlar

| Durum | Anlamı | Kod üretimi |
|---|---|---|
| TASLAK | En az bir zorunlu düğüm boş | Engelli |
| GEÇERSİZ | Zorunlu düğümler dolu, en az bir Kritik bulgu var | Engelli |
| GEÇERLİ | Zorunlu düğümler dolu, Kritik yok, Uyarı olabilir | İzinli |
| KOD_ÜRETİLDİ | Güncel şemadan kod üretildi | İzinli, yeniden üretim |

### d.2 Geçiş tablosu

| ID | Kaynak durum | Olay ve koşul | Hedef durum | Test ID |
|---|---|---|---|---|
| T1 | TASLAK | Şema kaydı, eksik yok, Kritik yok | GEÇERLİ | TC-UT-40, TC-IT-07 |
| T2 | TASLAK | Şema kaydı, eksik yok, Kritik var | GEÇERSİZ | TC-UT-40 |
| T3 | GEÇERLİ | Şema veya künye değişikliği, Kritik var | GEÇERSİZ | TC-UT-41, TC-IT-07 |
| T4 | GEÇERSİZ | Şema veya künye değişikliği, Kritik yok | GEÇERLİ | TC-UT-41, TC-IT-07 |
| T5 | GEÇERLİ | Kod üret | KOD_ÜRETİLDİ | TC-UT-42, TC-IT-17 |
| T6 | KOD_ÜRETİLDİ | Kod üret, yeniden | KOD_ÜRETİLDİ | TC-UT-42, TC-IT-17 |
| T7 | KOD_ÜRETİLDİ | Şema veya künye değişikliği, Kritik yok | GEÇERLİ | TC-UT-43, TC-IT-18, TC-ST-06 |
| T8 | KOD_ÜRETİLDİ | Şema veya künye değişikliği, Kritik var | GEÇERSİZ | TC-UT-43, TC-IT-04 |
| T9 | GEÇERLİ, GEÇERSİZ, KOD_ÜRETİLDİ | Eksik düğümlü sürümün geri yüklenmesi | TASLAK | TC-UT-44, TC-IT-09 |

### d.3 İzin verilmeyen geçişler

| Kaynak durum | Olay | Beklenen davranış | Test ID |
|---|---|---|---|
| TASLAK | Kod üret | 409 GENERATION_BLOCKED, durum değişmez | TC-UT-45, TC-IT-17 |
| GEÇERSİZ | Kod üret | 409 GENERATION_BLOCKED, durum değişmez | TC-UT-45, TC-IT-17, TC-ST-16 |

Tablodan türetilen ek kontrol: TASLAK durumunda eksik düğüm sürerken yapılan şema kaydı veya künye güncellemesi durumu TASLAK bırakır. SRS 3.4 bu olayları listelemez, sonuç FR-11'deki durum kuralından gelir (TC-UT-40).

### d.4 Bütün geçişleri kapsayan test dizileri

Her dizi tek bir projede sırayla çalıştırılır. İki dizi birlikte T1-T9'un ve iki izin verilmeyen geçişin hepsini en az bir kez kapsar.

| Dizi | Adımlar ve durumlar | Kapsanan geçişler | Test ID |
|---|---|---|---|
| D1 | TASLAK: kod üret, 409 → şema kaydı, Kritik var: GEÇERSİZ → kod üret, 409 → düzeltme: GEÇERLİ → kod üret: KOD_ÜRETİLDİ → yeniden üret: KOD_ÜRETİLDİ → top_k değişikliği: GEÇERLİ → boş sürüm 1'i geri yükle: TASLAK | İzinsiz TASLAK, T2, izinsiz GEÇERSİZ, T4, T5, T6, T7, T9 | TC-IT-17, TC-IT-18, TC-IT-09 |
| D2 | TASLAK → şema kaydı, Kritik yok: GEÇERLİ → uyumsuz seçim: GEÇERSİZ → uyumlu seçim: GEÇERLİ → kod üret: KOD_ÜRETİLDİ → künye değişikliği, Kritik var: GEÇERSİZ | T1, T3, T4, T5, T8 | TC-IT-07, TC-IT-04 |

Birim seviyesinde her geçiş ayrıca `next_status` fonksiyonuyla tek tek denenir (TC-UT-40-TC-UT-45).

## e. Hata tahmini

Bu bölüm isteğe bağlıdır. Ekibin deneyimine göre geliştiricinin sık yaptığı hatalar seçildi, her birinin gerekçesi yazıldı.

| No | Tahmin edilen hata | Gerekçe | Test ID |
|---|---|---|---|
| H1 | Belirtecin sonuna boşluk eklenince veya harf büyüklüğü değişince projenin açılması | Yol parametresini kırpmak veya küçük harfe çevirmek sık yapılan bir kolaylıktır, belirtecin entropisini düşürür | TC-IT-03, TC-SEC-01 |
| H2 | Türkçe karakterli adlardan bozuk slug | Python'da "İ".lower() birleşik nokta karakteri verir; ı, ğ, ş gibi harfler unicodedata ile ASCII'ye çevrilmez | TC-UT-58 |
| H3 | Aynı anda iki şema kaydında aynı sürüm numarası | Sürüm numarası "en büyük + 1" diye okunup yazılırsa iki istek aynı numarayı alır; (project_id, version_no) benzersizliği 500'e yol açabilir | Test case olarak değil, P07 kod incelemesinde kontrol edilir |
| H4 | Şablonda kullanılan bileşenin kalıcı silinmesi | Y-16 kontrolü yalnızca schema_versions tablosuna bakarsa presets tablosu atlanır | TC-IT-25 |
| H5 | JSON'da fazladan alanın sessizce kabul edilmesi veya dışa aktarmada kaybolması | Bayt eşitliği (FR-22) fazladan alan varsa bozulur | TC-UT-64 |
| H6 | Çok büyük sayının 500 hatası vermesi | 10^30 gibi bir değer PostgreSQL integer alanına yazılırken taşar | TC-SEC-09 |
| H7 | Boş dosyanın 500 hatası vermesi | Boş gövdede JSON ayrıştırıcı istisnası yakalanmazsa | TC-IT-15 |
| H8 | UTF-8 olmayan dosyanın yanlış mesajla veya 500 ile dönmesi | Windows-1254 kodlu Türkçe metin decode aşamasında hata verir | TC-IT-15 |
| H9 | Boş düğümde kural motorunun istisna atması | None değerinden attributes okunmaya çalışılır | TC-UT-35 |
| H10 | Görüntüleme, dışa aktarma veya indirmenin saklama süresini uzatması | last_modified_at alanının her istekte güncellenmesi kolay yapılan bir hatadır (Y-08) | TC-IT-27 |
| H11 | 5xx gövdesinde yığın izi veya SQL ifadesi | FastAPI'nin varsayılan hata yakalayıcısı geliştirme modunda ayrıntı döndürebilir | TC-SEC-09 |
| H12 | Log satırında belirtecin tam görünmesi | Uvicorn erişim logu yolu olduğu gibi yazar | TC-UT-54, TC-SEC-02 |
| H13 | README önizlemesinde mermaid veya Markdown üzerinden betik çalışması | Bileşen adı yöneticiden gelir ve diyagrama yazılır | TC-SEC-05 |
| H14 | Tek sayılı chunk_size'da chunk_overlap sınırının yukarı yuvarlanması | chunk_size / 2 yerine chunk_size // 2 kullanılmalı | TC-UT-08 |

Açık soru: Y-17 slug kuralına göre yalnızca özel karakterlerden oluşan bir ad, örneğin "!!!", boş slug verir ve dosya adı `_v1.zip` olur. Ad 3 karakter kuralını geçtiği için bu durum gerçekleşebilir. SRS ve Y-17 bunu tanımlamıyor. Karar verilince GELISTIRME.md bölüm 9'a Y maddesi olarak eklenmeli ve TC-UT-58'e bu durum eklenmelidir.

## f. Kapsam hedefleri

| Ölçüt | Hedef | Nasıl ölçülür |
|---|---|---|
| Statement coverage | En az %80 | `pytest -m "unit or integration" --cov=app --cov-branch --cov-report=xml --cov-report=html`, yalnızca `03_Application/src/backend/app` üzerinde |
| Branch coverage | En az %70 | Aynı çalıştırmada coverage.py branch ölçümü |
| Kural motoru kapsamı | rules.py, estimate.py, alternatives.py için statement ve branch en az %95 | Aynı rapor, dosya bazında |
| Gereksinim kapsamı | 23 FR ve 12 NFR'nin %100'ü en az bir testle | Traceability_Matrix.xlsx Kapsam Özeti sayfası |
| Kabul kriteri kapsamı | 36 kabul kriterinin %100'ü en az bir test case'te | test_cases.yaml kabul_kriterleri alanı |

Ölçüm CI'da her push ve PR'da yapılır. coverage.xml, htmlcov ve JUnit XML çıktıları artifact olarak saklanır. Raporlanan kapsam değeri `05_Dynamic_Testing/Coverage_Report/` altına kopyalanır. Yüksek kapsam hatasızlık anlamına gelmez; bu yüzden kapsam hedefinin yanında sınır değer ve karar tablosu testleri de zorunludur.

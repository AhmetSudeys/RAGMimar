# Kalite Metrikleri Raporu

<table class="kunye">
<tr><td>Ders</td><td>Yazılım Doğrulama ve Geçerleme</td></tr>
<tr><td>Proje</td><td>RAGMimar</td></tr>
<tr><td>Hazırlayanlar</td><td>Ahmet Sudeys Soylu, Hakan İslam Özdoğan</td></tr>
<tr><td>Sürüm</td><td>v1.0 ve v1.1</td></tr>
<tr><td>Tarih</td><td>8 Aralık 2026</td></tr>
</table>

## 1. Amaç ve yöntem

Bu rapor yönergenin istediği kalite metriklerini v1.0 ve v1.1 için aynı tanımla ve aynı kapsamda verir. Bütün değerler `tools/metrikler.py` ile ham kayıtlardan hesaplandı; hesap tablosu `08_Final_Assessment/ham/metrikler.json` dosyasındadır.

| Metrik | Kaynak |
|---|---|
| Test sayıları ve Test Pass Rate | `02_Test_Planning/kaynak/yurutme_kaydi.yaml` |
| Requirements Coverage | `gereksinimler.yaml`, `test_cases.yaml`, `yurutme_kaydi.yaml` |
| Defect Density ve Defect Closure Rate | GitHub Issues'tan alınan `07_Defect_Management/kaynak/hatalar.json`; KLOC için `04_Static_Verification/ham/<sürüm>/radon_raw.json` |
| Statement ve Branch Coverage | `05_Dynamic_Testing/Coverage_Report/coverage_v1.0.xml` ve `coverage_v1.1.xml` |

Payda sıfır olsaydı değer N/A yazılacaktı; bu raporda böyle bir durum yok.

## 2. Özet

| Metrik | Hedef | v1.0 | v1.1 |
|---|---|---|---|
| Test Pass Rate | en az %95 | %99,36 | %100 |
| Requirements Coverage, FR ve NFR | %100 | %97,14 | %100 |
| Defect Density, hata/KLOC | hedef yok | 2,94 | 3,39 |
| Defect Closure Rate | açık kritik hata yok | %66,67 | %100 |
| Statement Coverage | en az %80 | %97,69 | %97,01 |
| Branch Coverage | en az %70 | %91,06 | %91,00 |

| Test sonucu | v1.0 | v1.1 |
|---|---|---|
| Pass | 155 | 172 |
| Fail | 1 | 0 |
| Blocked | 0 | 0 |
| Not Run | 1 | 0 |
| Toplam test case | 157 | 172 |

## 3. Metrikler

### 3.1 Test Pass Rate

**Tanım:** `Pass / (Pass + Fail) x 100`. Not Run ve Blocked paydaya girmez.

| | v1.0 | v1.1 |
|---|---|---|
| Hesap | 155 / (155 + 1) | 172 / (172 + 0) |
| Değer | %99,36 | %100 |

v1.0'daki tek başarısız test TC-ST-20'dir: BUG-05, yerel şablonun Docker derlemesi. v1.0'daki tek yürütülmeyen test TC-US-01'dir, kullanılabilirlik. İkisi de v1.1'de tamamlandı. Hedef olan %95 iki sürümde de aşıldı.

### 3.2 Requirements Coverage

**Tanım:** En az bir tamamlanmış testle değerlendirilen gereksinim / toplam gereksinim x 100. Tamamlanmış test, sonucu Pass veya Fail olan testtir.

| Gereksinim türü | v1.0 | v1.1 |
|---|---|---|
| FR | 23/23, %100 | 28/28, %100 |
| NFR | 11/12, %91,67 | 13/13, %100 |
| FR ve NFR | 34/35, %97,14 | 41/41, %100 |
| BR, ek bilgi | 13/13, %100 | 15/15, %100 |

v1.0'da kapsanmayan tek gereksinim NFR-09'dur. Testi TC-US-01 o sürümde yürütülmemişti. v1.1'deki 5 FR, 1 NFR ve 2 BR, CR-01 ile eklenen gereksinimlerdir; v1.0'un paydasına girmezler.

**Gereksinim kapsamı başarı oranı değildir.** Bir gereksinim, testi Fail olsa da "değerlendirilmiş" sayılır. Örneğin v1.0'da FR-14 ve FR-16'nın testlerinden TC-ST-20 Fail idi, ama iki gereksinim de kapsanmış sayıldı. Hangi gereksinimin hangi sonuçla test edildiği Traceability_Matrix.xlsx'te ayrıca görülür.

### 3.3 Defect Density

**Tanım:** Doğrulanmış benzersiz hata / KLOC.

- **Hata sayısı:** O sürümün testleri bitene kadar GitHub Issues'a kaydedilen, yeniden üretilmiş ve doğrulanmış hatalar.
- **KLOC:** Radon `raw` çıktısındaki SLOC'un 1000'e bölümü. Yalnızca backend `03_Application/src/backend/app` klasörü sayıldı. Arayüz, testler ve araç betikleri dışarıda.

| | v1.0 | v1.1 |
|---|---|---|
| Hatalar | BUG-01 ile BUG-06, 6 hata | BUG-01 ile BUG-09, 9 hata |
| SLOC | 2039 | 2652 |
| KLOC | 2,039 | 2,652 |
| Değer | 2,94 hata/KLOC | 3,39 hata/KLOC |

v1.1 değeri birikimlidir, yani bütün hataları içerir. Yalnızca v1.1 testlerinde bulunan 3 hata sayılırsa yoğunluk 1,13 hata/KLOC olur.

Bu sayıyı yorumlarken iki şeyi bilmek gerekir:
- Hataların bir kısmı arayüzde ya da altyapıdaydı ve backend SLOC'una girmeyen dosyalardan kaynaklanıyordu: BUG-01 ile BUG-04 arayüz, BUG-07 ve BUG-08 nginx yapılandırması, BUG-09 Docker imajı. KLOC yalnızca backend'i saydığı için yoğunluk olduğundan yüksek görünür.
- Daha çok test eden bir ekip daha çok hata bulur. Yoğunluğun artması kalitenin düştüğünü değil, v1.1'de ortam testlerinin genişlediğini gösterir.

### 3.4 Defect Closure Rate

**Tanım:** Kapatılan hata / raporlanan doğrulanmış hata x 100. Sürüm yayımlandığı andaki durum ölçülür.

| | v1.0 | v1.1 |
|---|---|---|
| Raporlanan | 6 | 9 |
| Kapatılan | 4: BUG-01 ile BUG-04 | 9 |
| Değer | %66,67 | %100 |

v1.0 yayımlandığında iki hata açıktı:
- BUG-05: medium.
- BUG-06: low.

İkisi de kritik değildi ve v1.1'de düzeltildi. Çıkış ölçütü olan "açık kritik hata yok" iki sürümde de sağlandı. Tek kritik hata BUG-01'di ve v1.0'dan önce kapandı.

Hataların severity dağılımı: 1 critical, 1 high, 3 medium, 4 low. Ayrıntı Bug_Report.xlsx'in "Özet" sayfasındadır.

### 3.5 Statement ve Branch Coverage

**Tanım:** coverage.py'nin ölçtüğü satır kapsamı ve dal kapsamı. Ölçüm yalnızca `03_Application/src/backend/app` üzerinde, birim ve entegrasyon testleri birlikte çalıştırılarak yapıldı. Branch Coverage, coverage.py'nin `--branch` ölçümüdür: her koşulun iki yönünün de çalışıp çalışmadığına bakar.

| | v1.0 | v1.1 |
|---|---|---|
| Statement | 1649/1688, %97,69 | 2176/2243, %97,01 |
| Branch | 326/358, %91,06 | 435/478, %91,00 |

Ölçülen satır sayısı %33 arttığı halde kapsam iki sürümde de aynı düzeyde kaldı. Hedefler, statement %80 ve branch %70, iki sürümde de aşıldı.

Kapsam, testin hangi satırı çalıştırdığını ölçer; doğru sonucu kontrol edip etmediğini ölçmez. Örneğin BUG-05, BUG-08 ve BUG-09 bu yüksek kapsama rağmen birim ve entegrasyon testlerinde görünmedi; üçü de ortamla ilgiliydi ve sistem testlerinde bulundu.

## 4. Değerlendirme

- v1.1 bütün hedefleri karşılıyor:
  - Test Pass Rate %100.
  - Gereksinim kapsamı %100.
  - Açık hata yok.
  - Kapsam hedeflerin çok üstünde.
- v1.0'dan v1.1'e:
  - Başarısız ve yürütülmeyen test kalmadı.
  - Kapsanmayan gereksinim kalmadı.
  - Bütün hatalar kapatıldı.
- Kapsam değerlerindeki küçük düşüş, Deneme Alanı'nda yalnızca gerçek sağlayıcıyla çalışan kodun sahte sağlayıcıyla test edilmesinden geliyor.
- Metrikler sınırlı bir resim verir:
  - Yüksek kapsam ve %100 başarı oranı hatasızlık anlamına gelmez.
  - Hata yoğunluğu yalnızca bulunan hataları sayar.
  - Gereksinim kapsamı, bir gereksinimin ne kadar derin test edildiğini göstermez.

  Bu yüzden metrikler kod incelemesi, statik analiz ve kullanıcı geçerlemesiyle birlikte okunmalıdır. Hepsinin özeti V&V Summary Report'tadır.

# Birim Test Raporu

<table class="kunye">
<tr><td>Ders</td><td>Yazılım Doğrulama ve Geçerleme</td></tr>
<tr><td>Proje</td><td>RAGMimar</td></tr>
<tr><td>Hazırlayanlar</td><td>Ahmet Sudeys Soylu, Hakan İslam Özdoğan</td></tr>
<tr><td>Sürüm</td><td>v1.1, uygulama kodu cc44918</td></tr>
<tr><td>Tarih</td><td>8 Aralık 2026</td></tr>
</table>

## 1. Amaç ve kapsam

Bu rapor RAGMimar backend'inin birim testlerini, v1.0 ve v1.1 sonuçlarını, kod kapsamını ve CI çalışmalarını anlatır.

Birim testleri veritabanı, ağ ve Docker olmadan çalışır. Bir fonksiyonu ya da sınıfı tek başına dener. En çok test edilen yerler:
- kural motoru: BR-01 ile BR-08 ve BR-12,
- durum hesabı ve geçişler,
- depolama tahmini,
- parametre sınırları,
- kod üretici,
- künye doğrulaması,
- parola kuralı ve belirteç,
- JSON içe aktarma kuralları,
- Deneme Alanı'nın uygunluk ve oturum kuralları.

Kapsam yalnızca `03_Application/src/backend/app` üzerinde ölçülür; dışarıda bırakılan dosya yoktur. Arayüz kodu birim düzeyinde ölçülmez; arayüz Sistem Test Raporu'ndaki Playwright testleriyle denenir.

Test case tanımlarının tek kaynağı `02_Test_Planning/kaynak/test_cases.yaml`, sonuçların kaynağı `yurutme_kaydi.yaml` dosyasıdır. Bu rapordaki tablolar `tools/belge/tablolar.py` ile bu dosyalardan üretildi.

## 2. Test ortamı ve araçlar

| Öğe | Sürüm veya değer |
|---|---|
| İşletim sistemi | Windows 11 Pro; CI'da Ubuntu, GitHub Actions `ubuntu-latest` |
| Python | 3.11.9 |
| pytest | 9.2.0 |
| pytest-cov ve coverage.py | 7.1.0 ve 7.18.0, branch ölçümü açık |
| Ruff ve Radon | 0.17.6 ve 6.0.1 |
| Çalıştırma komutu | `pytest -m "unit or integration" --cov=src/backend/app --cov-branch`, 03_Application klasöründe |
| Test kimliği | Her test `@pytest.mark.tc("TC-UT-nn")` işaretini taşır; JUnit XML'de `tc` özelliği olarak yazılır |

v1.0 ölçümü v1.0 etiketinden (4cd4133), v1.1 ölçümü uygulama kodu cc44918 olan son commit'ten yapıldı.

## 3. Test tasarımı

Test case'ler test tasarım belgesindeki tekniklerle türetildi. Birim seviyesindeki dağılım:

<!-- uret:birim_teknik -->
| Teknik | Test case sayısı |
|---|---|
| BVA | 29 |
| Karar tablosu | 22 |
| Gereksinim tabanlı | 22 |
| EP | 11 |
| Durum geçişi | 10 |
| Hata tahmini | 5 |
| Toplam | 99 |

Pozitif test 48, negatif test 51.
<!-- /uret -->

Testler 23 dosyada toplanır. En yoğun dosyalar şunlar:
- `test_rules.py`: 33 test, kural motoru,
- `test_codegen.py`: 15 test, kod üretici,
- `test_deneme.py`: 13 test, Deneme Alanı kuralları,
- `test_status.py`: 11 test, durum geçişleri.

Birkaç dosyadaki testler test case kimliği taşımaz, çünkü belirli bir gereksinimi değil yardımcı davranışı dener: erişim logu maskeleme, saat ve zamanlayıcı, hata gövdesi yardımcıları, cli. Bunlar pytest sayılarına girer, test case sayılarına girmez.

## 4. Sonuç özeti

<!-- uret:birim_ozet -->
| Ölçüt | v1.0 | v1.1 |
|---|---|---|
| Test case: Pass | 93 | 99 |
| Test case: Fail | 0 | 0 |
| Test case: Blocked | 0 | 0 |
| Test case: Not Run | 0 | 0 |
| Test case: toplam | 93 | 99 |
| pytest çalıştırması: Pass | 241 | 273 |
| pytest çalıştırması: Fail | 0 | 0 |
| pytest çalıştırması: Not Run | 0 | 0 |
<!-- /uret -->

v1.0'da 93 birim test case vardı. v1.1'de 6 test case eklendi:
- TC-UT-94 ile TC-UT-98: CR-01 Deneme Alanı kuralları.
- TC-UT-99: BUG-05 düzeltmesi.

İki sürümde de başarısız birim test yoktur. Bir test case'e birden çok pytest testi bağlı olabildiği için pytest çalıştırması sayısı test case sayısından büyüktür.

## 5. Hataları ortaya çıkaran ve doğrulayan birim testleri

Birim seviyesinde v1.0 ve v1.1 sonuçlarında başarısız test yok. Hata düzeltmelerinde önce hatayı gösteren test yazıldı, düzeltmeden önce kırmızı olduğu görüldü ve ayrı commit'te kaydedildi:

| Hata | Test | Testin commit'i | Düzeltme commit'i | Sonuç |
|---|---|---|---|---|
| BUG-05 | TC-UT-99 `test_torch_cpu_kaynagindan_kurulur` | a2ac4a3 | 16eb62f | Düzeltmeden önce Fail, sonra Pass |
| BUG-06 | TC-UT-68 `test_proje_adindaki_satir_sonu_readme_yapisini_bozmaz` | d95a595 | 19cf59a | Düzeltmeden önce Fail, sonra Pass |
| Y-31, 503 kapsamı | `test_kilitlenme_503_degil_500` | 830f583 | 1e9872a | Düzeltmeden önce 503, sonra 500 |

Hata kayıtlarının tamamı Bug_Report.xlsx'te ve GitHub Issues'tadır.

## 6. Araç çıktısı

v1.1 çalıştırmasının özeti, `05_Dynamic_Testing/sonuclar/v1.1/birim_entegrasyon_cikti.txt` dosyasından:

```
TOTAL                                                    2243     67    478     37    96%
========== 352 passed, 34 deselected, 1 warning in 119.30s (0:01:59) ==========
```

Bu çalıştırma birim ve entegrasyon testlerini birlikte içerir: 273 birim, 79 entegrasyon. Tek uyarı, Deneme Alanı'nın kullandığı `langchain-community` paketinin bakım durumuyla ilgili bir DeprecationWarning'dir; testlerin sonucunu etkilemez.

Ham çıktılar: `05_Dynamic_Testing/sonuclar/v1.0/` ve `05_Dynamic_Testing/sonuclar/v1.1/` klasörlerinde JUnit XML, kapsam özeti ve radon çıktısı.

## 7. Kod kapsamı

Kapsam, birim ve entegrasyon testleri birlikte çalıştırılarak ölçülür. İki sürüm aynı ayarla ölçüldü: `.coveragerc`, kaynak `src/backend/app`, branch açık.

<!-- uret:kapsam -->
| Klasör | Satır v1.0 | Statement v1.0 | Branch v1.0 | Satır v1.1 | Statement v1.1 | Branch v1.1 |
|---|---|---|---|---|---|---|
| app | 327 | %97,6 | %83,3 | 345 | %96,8 | %82,4 |
| codegen | 50 | %100,0 | %100,0 | 71 | %100,0 | %100,0 |
| codegen/templates | 16 | %56,2 | %0,0 | 16 | %56,2 | %0,0 |
| routers | 443 | %99,3 | %95,1 | 556 | %98,4 | %95,4 |
| seed | 83 | %100,0 | %100,0 | 83 | %100,0 | %100,0 |
| services | 769 | %97,3 | %89,7 | 786 | %97,3 | %89,8 |
| services/deneme | - | - | - | 386 | %95,1 | %90,0 |
| Toplam | 1688 | %97,7 (1649/1688) | %91,1 (326/358) | 2243 | %97,0 (2176/2243) | %91,0 (435/478) |
<!-- /uret -->

Hedef statement %80 ve branch %70'tir; iki sürüm de hedefin üstündedir.

Kapsanmayan 67 satırın yarısından fazlası dört dosyadadır:
- `services/deneme/saglayicilar.py`: 12 satır. Yalnızca gerçek sağlayıcıyla çalışan kollar bunlar; testler sahte sağlayıcı kullanır.
- `services/katalog.py`: 11 satır.
- `services/json_io.py`: 9 satır.
- `cli.py`: 7 satır.

Hangi satırların kapsanmadığı HTML raporunda dosya dosya görülebilir.

`codegen/templates` satırı gerçek uygulama kodu değildir. Jinja2 şablonları Python koduna derleyip şablon dosyasının adıyla çalıştırdığı için coverage `query.py.j2` dosyasını da ölçer.

v1.0'ın ilk kaydında branch değeri 330/358 olarak yazılmıştı. Bu rapor için v1.0 etiketinde aynı ayarlarla yeniden ölçüldü ve 326/358 çıktı. Tabloda yeniden ölçülen değer kullanıldı.

HTML raporu `05_Dynamic_Testing/Coverage_Report/html/index.html`, XML çıktıları aynı klasörde `coverage_v1.0.xml` ve `coverage_v1.1.xml`.

## 8. Sürekli entegrasyon

Push ve PR'larda `backend.yml` iş akışı iki iş çalıştırır:
- Statik analiz: Ruff, Radon ve karmaşıklık eşiği.
- Testler: PostgreSQL 16 servisiyle birim ve entegrasyon testleri, kapsam ölçümü. Statement %80 ve branch %70 eşiklerinden biri tutmazsa iş kırmızı olur.

Ayrıca `frontend.yml` arayüzü derler, `guvenlik.yml` gitleaks taraması yapar.

| | Başarılı çalışma | Başarısız çalışma |
|---|---|---|
| Bağlantı | actions/runs/48075962082 | actions/runs/48066579419 |
| Tarih | 8 Aralık 2026, 13:58 UTC | 8 Aralık 2026, 13:06 UTC |
| Tetikleyen | main'e push, cc44918 | `ci/kontrollu-basarisizlik` dalına push, 78acb7d |
| Sonuç | 351 test geçti, kapsam %97,0 ve %91,0, Ruff 0 bulgu | 1 test başarısız, 351 geçti |

Başarısız çalışma kontrollüdür ve öyle etiketlendi. Dalda tek bir birim testi bilerek yanlış değer bekler: `format_int(1_000_000)` için `1,000,000`; doğru değer `1.000.000`. CI testi yakaladı, işi kırmızıya çevirdi ve hatanın yerini gösterdi:

```
FAILED tests/unit/test_kontrollu_basarisizlik.py::test_kontrollu_basarisizlik_binlik_ayirici
AssertionError: assert '1.000.000' == '1,000,000'
```

Dal main'e birleştirilmedi. Bunun dışında doğal bir başarısızlık da yaşandı: 6 Aralık'ta deploy iş akışı sunucunun SSH anahtarını reddetmesi yüzünden kırmızı oldu; anahtar ayarı düzeltildikten sonraki deploy'ların hepsi geçti. Bütün ayrıntılar `05_Dynamic_Testing/kaynak/ci_kaniti.md` dosyasındadır.

## 9. Değerlendirme

- Birim seviyesinde 99 test case'in hepsi v1.1'de Pass; v1.0'daki 93 test case'in hepsi de Pass idi.
- Kapsam hedefleri iki sürümde de karşılandı.
- Testler sınır değerleri ve karar tablolarını tek tek denediği için kural motorundaki hesap hataları erken yakalandı. BR-02 ve BR-12'deki tam sayı aritmetiği, kayan noktalı karşılaştırma hatalarını baştan engelledi.
- Yüksek kapsam hatasızlık anlamına gelmez. Örneğin:
  - BUG-05, Docker derlemesinde ortaya çıktı.
  - BUG-08, konteyner yeniden başlatıldığında ortaya çıktı.
  - BUG-09, yeni başlatılan bir sunucuda ortaya çıktı.

  Bu üç hata birim testlerinin göremeyeceği ortamlara bağlıydı ve sistem testlerinde bulundu.

## Ek A. Birim test listesi

Tanımlar test_cases.yaml'dan, sonuçlar yurutme_kaydi.yaml'dan alınmıştır.

<!-- uret:birim_liste -->
| Test ID | Gereksinim | Amaç | Teknik | Tür | Test verisi | Beklenen sonuç | Gerçek sonuç v1.1 | v1.0 | v1.1 |
|---|---|---|---|---|---|---|---|---|---|
| TC-UT-01 | BR-02, FR-11 | BR-02 alt sınırı. V = 0,80 x max_vektör iken bulgu üretilmediğini doğrulamak. | BVA | Pozitif | max_vectors = 1.000.000, V = 800.000 | N4 için BR-02 bulgusu yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-02 | BR-02, FR-11 | BR-02 sınırın hemen üstü. V = 0,80 x max_vektör + 1 iken Uyarı üretildiğini doğrulamak. | BVA | Negatif | max_vectors = 1.000.000, V = 800.001 | N4 için tek bir BR-02 Uyarı bulgusu, ölçülen 800.001, izin verilen 800.000. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-03 | BR-02, FR-11 | BR-02 üst sınırın kendisi. V = max_vektör iken Kritik değil Uyarı üretildiğini doğrulamak. | BVA | Negatif | max_vectors = 1.000.000, V = 1.000.000; ayrıca AC-05.3 için V = 900.000 | İki durumda da N4 için BR-02 Uyarı, Kritik yok. Durum GEÇERLİ kalır, kod üretimi engellenmez. | pytest: 2 testten 2 geçti | Pass | Pass |
| TC-UT-04 | BR-02, FR-11 | BR-02 üst sınırın hemen üstü. V > max_vektör iken Kritik üretildiğini doğrulamak. | BVA | Negatif | max_vectors = 1.000.000, V = 1.000.001 | N4 için tek bir BR-02 Kritik bulgusu, durum GEÇERSİZ. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-05 | BR-02, BR-12, FR-20 | V formülünün tam sayı aritmetiğiyle ve yukarı yuvarlayarak hesaplandığını doğrulamak. | BVA | Pozitif | (a) doc_count 1000, avg_pages 10, chunk_size 512: ceil(5000/512) = 10, V = 10.000. (b) doc_count 1000, avg_pages 1, chunk_size 500: ceil(500/500) = 1, V = 1.000. (c) doc_count 1000, avg_pages 1, chunk_size 499: ceil(500/499) = 2, V = 2.000. (d) doc_count 1.000.000, avg_pages 500, chunk_size 100: V = 2.500.000.000 | V değerleri sırasıyla 10.000, 1.000, 2.000 ve 2.500.000.000. Sonuç tam sayı, ondalık hata yok. | pytest: 4 testten 4 geçti | Pass | Pass |
| TC-UT-06 | BR-04, FR-10 | chunk_size alt sınırı. 99 reddedilir, 100 ve 101 kabul edilir. | BVA | Negatif | chunk_size = 99, 100, 101 | 99 için chunk_size alanında BR-04 hatası, izin verilen 100-2048. 100 ve 101 için hata yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-07 | BR-04, FR-10 | chunk_size üst sınırı. 2047 ve 2048 kabul, 2049 ret. | BVA | Negatif | chunk_size = 2047, 2048, 2049 | 2047 ve 2048 için hata yok. 2049 için chunk_size alanında BR-04 hatası, izin verilen 100-2048. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-08 | BR-04, FR-10 | chunk_overlap sınırları. -1 ve chunk_size//2 + 1 reddedilir, 0 ve chunk_size//2 kabul edilir; tek sayılı chunk_size'da aşağı yuvarlama. | BVA | Negatif | chunk_size 512 iken chunk_overlap = -1, 0, 256, 257. chunk_size 101 iken chunk_overlap = 50, 51. | -1, 257 ve (101, 51) için chunk_overlap alanında BR-04 hatası. 0, 256 ve (101, 50) için hata yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-09 | BR-04, BR-06, FR-10 | Parametrelerde tam sayı olmayan değerlerin reddedildiğini doğrulamak (EP geçersiz sınıflar). | EP | Negatif | chunk_size 512.5, chunk_size "abc", chunk_size null, top_k 5.0, chunk_overlap true | Her değer ilgili alanda hata verir. Hata listesi alan adını içerir. | pytest: 5 testten 5 geçti | Pass | Pass |
| TC-UT-10 | BR-04, FR-11 | chunk_size ile embedding max_token karşılaştırması. Eşitlikte bulgu yok, bir fazlasında N2 Kritik. | BVA | Negatif | chunk_size = 512 ve 513 | 512 için BR-04 bulgusu yok. 513 için N2 düğümünde BR-04 Kritik, ölçülen 513, izin verilen 512. | pytest: 2 testten 2 geçti | Pass | Pass |
| TC-UT-11 | BR-05, FR-11 | Embedding boyutu ile vektör deposu max_dimension karşılaştırması. | BVA | Negatif | N3 dimension = 1999, 2000, 2001 | 1999 ve 2000 için bulgu yok. 2001 için N4 düğümünde BR-05 Kritik. | pytest: 3 testten 3 geçti | Pass | Pass |
| TC-UT-12 | BR-06, FR-10 | top_k alt sınırı. 0 ret, 1 ve 2 kabul. | BVA | Negatif | top_k = 0, 1, 2 | 0 için top_k alanında BR-06 hatası, izin verilen 1-50. 1 ve 2 için hata yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-13 | BR-06, FR-10 | top_k üst sınırı. 49 ve 50 kabul, 51 ret. | BVA | Negatif | top_k = 49, 50, 51 | 49 ve 50 için hata yok. 51 için top_k alanında BR-06 hatası. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-14 | BR-06, FR-11 | top_k x chunk_size ile 0,75 x bağlam penceresi karşılaştırması. | BVA | Negatif | top_k = 10 (7.500) ve 11 (8.250) | 10 için BR-06 bulgusu yok. 11 için N5 düğümünde BR-06 Uyarı, ölçülen 8.250, izin verilen 7.500. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-15 | BR-03, FR-11 | BR-03 karar tablosu kural 1: gizlilik yüksek, dağıtım api. | Karar tablosu | Negatif | privacy = yüksek, N7 deployment = api | N7 için BR-03 Kritik. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-16 | BR-03, FR-11 | BR-03 karar tablosu kural 2: gizlilik yüksek, dağıtım yerel. | Karar tablosu | Pozitif | privacy = yüksek, N7 deployment = yerel | BR-03 bulgusu yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-17 | BR-03, FR-11 | BR-03 karar tablosu kural 3: gizlilik orta, dağıtım api. | Karar tablosu | Negatif | privacy = orta, N3 deployment = api | N3 için BR-03 Uyarı, Kritik yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-18 | BR-03, FR-11 | BR-03 karar tablosu kural 4: gizlilik orta, dağıtım yerel. | Karar tablosu | Pozitif | privacy = orta, bütün bileşenler yerel | BR-03 bulgusu yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-19 | BR-03, FR-11 | BR-03 karar tablosu kural 5: gizlilik düşük, dağıtım api. | Karar tablosu | Pozitif | privacy = düşük, N3, N6, N7 deployment = api | BR-03 bulgusu yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-20 | BR-03, FR-11 | BR-03 karar tablosu kural 6: gizlilik düşük, dağıtım yerel. | Karar tablosu | Pozitif | privacy = düşük, bütün bileşenler yerel | BR-03 bulgusu yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-21 | BR-01, FR-11 | BR-01 karar tablosu: içerik dili tr, bileşen listesinde tr var. | Karar tablosu | Pozitif | language = tr, N3 languages = [en, multi, tr] | BR-01 bulgusu yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-22 | BR-01, FR-11 | BR-01 karar tablosu: içerik dili tr, bileşen listesinde tr yok. | Karar tablosu | Negatif | language = tr, N3 languages = [en] | N3 için tek bir BR-01 Kritik, durum GEÇERSİZ. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-23 | BR-01, FR-11 | BR-01 karar tablosu: içerik dili en, bileşen listesinde en var. | Karar tablosu | Pozitif | language = en, N3 languages = [en] | BR-01 bulgusu yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-24 | BR-01, FR-11 | BR-01 karar tablosu: içerik dili en, bileşen listesinde en yok. | Karar tablosu | Negatif | language = en, N7 languages = [tr] | N7 için BR-01 Kritik. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-25 | BR-01, FR-11 | BR-01 karar tablosu: içerik dili çok dilli, bileşen listesinde multi var. | Karar tablosu | Pozitif | language = multi, N3, N6, N7 languages = [en, multi, tr] | BR-01 bulgusu yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-26 | BR-01, FR-11 | BR-01 karar tablosu: içerik dili çok dilli, listede multi yok. tr ve en'in birlikte olması multi yerine geçmez. | Karar tablosu | Negatif | language = multi, N6 languages = [en, tr] | N6 için BR-01 Kritik. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-27 | BR-01, FR-11 | BR-01'in N3, N6 ve N7'ye ayrı ayrı uygulandığını ve boş N6'da kuralın çalışmadığını doğrulamak. | Karar tablosu | Negatif | (a) language = tr, N3 ve N7 yalnızca en, N6 boş. (b) language = tr, N1 ve N2 dil özelliği taşımıyor. | (a) N3 ve N7 için birer BR-01 Kritik, toplam 2; N6 için bulgu yok. (b) N1, N2, N4, N5 için BR-01 bulgusu yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-28 | BR-08, FR-11 | Künyedeki formatlardan biri yükleyicide yoksa tek Kritik ve mesajda eksik format. | Karar tablosu | Negatif | formats = {pdf, docx}, N1 formats = {pdf}; ayrıca formats = {pdf, docx, html}, N1 formats = {pdf} | Her durumda N1 için TEK bir BR-08 Kritik. Mesajda ilkinde docx, ikincisinde docx ve html geçer. | pytest: 2 testten 2 geçti | Pass | Pass |
| TC-UT-29 | BR-08, FR-11 | Bütün formatlar yükleyicide varsa bulgu üretilmediğini doğrulamak. | Karar tablosu | Pozitif | formats = {pdf, docx}, N1 formats = {pdf, docx}; formats = {md}, N1 formats = {pdf, txt, md, html, docx} | BR-08 bulgusu yok. | pytest: 2 testten 2 geçti | Pass | Pass |
| TC-UT-30 | BR-12, FR-20 | S değerinin GB olarak iki ondalık ve Türkçe virgülle gösterildiğini doğrulamak. | BVA | Pozitif | V = 200.000, dimension = 1024 | S = 819.200.000 bayt, metin "0,76 GB". N4 için BR-12 Bilgi bulgusu. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-31 | BR-12, FR-20 | Embedding boyutu değişince tahminin güncellendiğini doğrulamak. | BVA | Pozitif | V = 200.000, dimension = 3072 | S = 2.457.600.000 bayt, metin "2,29 GB". | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-32 | BR-12, FR-11 | Yerel vektör deposunda 16 GB sınırı. Tam 16 GB'da Uyarı yok, bir vektör fazlasında Uyarı. | BVA | Negatif | V = 4.194.304 (S = 17.179.869.184) ve V = 4.194.305 | 4.194.304 için yalnızca Bilgi. 4.194.305 için N4 düğümünde BR-12 Uyarı ve Bilgi. Kod üretimi engellenmez. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-33 | BR-12, FR-11 | api dağıtımlı vektör deposunda 16 GB aşılsa da Uyarı üretilmediğini doğrulamak. | Karar tablosu | Pozitif | V = 4.194.305, dimension = 1024 | N4 için yalnızca BR-12 Bilgi, BR-12 Uyarı yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-34 | FR-20, BR-12 | N3 veya N4 boşken tahmin yerine hesaplanamadı sonucunun döndüğünü doğrulamak. | EP | Negatif | (a) N3 boş, N4 dolu. (b) N3 dolu, N4 boş. (c) ikisi de boş. | Üç durumda da sonuç hesaplanamadı, metin "Hesaplanamadı: embedding ve vektör deposu seçin". BR-12 bulgusu yok. | pytest: 3 testten 3 geçti | Pass | Pass |
| TC-UT-35 | FR-11 | Bir kuralın ihtiyaç duyduğu düğüm boşken kuralın çalışmadığını ve hata vermediğini doğrulamak. | Hata tahmini | Negatif | Bütün düğümler boş şema; ayrıca yalnızca N7 dolu şema | İstisna yok. Boş şemada bulgu listesi boş. Yalnızca N7 dolu şemada BR-02, BR-04, BR-05, BR-06, BR-08 ve BR-12 bulgusu yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-36 | FR-11, FR-18 | Pasif bileşen içeren düğüm için FR-18 Bilgi bulgusu üretildiğini doğrulamak (Y-09). | Gereksinim tabanlı | Pozitif | N5 bileşeni status = pasif | N5 için rule_id = FR-18, seviye Bilgi. Bu bulgu durumu değiştirmez. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-37 | FR-11 | Her bulgunun rule_id, severity, node, message, measured ve allowed alanlarını taşıdığını doğrulamak. | Gereksinim tabanlı | Pozitif | Aynı anda BR-01, BR-02 ve BR-12 bulgusu üreten şema | Bütün bulgularda 6 alan dolu. Mesaj Türkçe ve ölçülen ile izin verilen değeri içerir. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-38 | FR-11 | Durum hesabı. Zorunlu düğüm boşsa TASLAK; N6 boşluğu TASLAK yapmaz. | Durum geçişi | Pozitif | (a) N4 boş. (b) N1-N5 ve N7 dolu, N6 boş, bulgu yok. | (a) TASLAK. (b) GEÇERLİ. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-39 | FR-11 | Durum hesabı. Kritik varsa GEÇERSİZ; yalnızca Uyarı veya Bilgi varsa GEÇERLİ. | Durum geçişi | Negatif | (a) 1 Kritik. (b) 2 Uyarı ve 1 Bilgi. | (a) GEÇERSİZ. (b) GEÇERLİ. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-40 | FR-11 | TASLAK durumundan çıkan geçişler T1 ve T2; eksik düğüm sürdükçe durumun TASLAK kalması. | Durum geçişi | Pozitif | T1: şema kaydı, eksik yok, Kritik yok. T2: şema kaydı, eksik yok, Kritik var. Ayrıca eksik düğüm sürerken şema kaydı ve künye güncellemesi. | T1 GEÇERLİ, T2 GEÇERSİZ. Eksik düğüm sürerken şema kaydında da künye güncellemesinde de durum TASLAK kalır (FR-11). | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-41 | FR-11 | GEÇERLİ ile GEÇERSİZ arasındaki geçişler T3 ve T4. | Durum geçişi | Pozitif | T3: GEÇERLİ, şema veya künye değişikliği, Kritik var. T4: GEÇERSİZ, değişiklik, Kritik yok. | T3 GEÇERSİZ, T4 GEÇERLİ; şema ve künye değişikliği aynı sonucu verir. | pytest: 2 testten 2 geçti | Pass | Pass |
| TC-UT-42 | FR-14, BR-07 | Kod üretimi geçişleri T5 ve T6. | Durum geçişi | Pozitif | T5: GEÇERLİ + kod üret. T6: KOD_ÜRETİLDİ + kod üret. | İkisi de KOD_ÜRETİLDİ. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-43 | FR-11, FR-15 | KOD_ÜRETİLDİ durumundan değişiklikle çıkan geçişler T7 ve T8. | Durum geçişi | Pozitif | T7: değişiklik, Kritik yok. T8: değişiklik, Kritik var. | T7 GEÇERLİ, T8 GEÇERSİZ. | pytest: 2 testten 2 geçti | Pass | Pass |
| TC-UT-44 | FR-13, FR-11 | Eksik düğümlü sürümün geri yüklenmesi T9, üç kaynak durumdan. | Durum geçişi | Pozitif | Kaynak durum GEÇERLİ, GEÇERSİZ ve KOD_ÜRETİLDİ; olay eksik düğümlü sürümün geri yüklenmesi | Üçünde de TASLAK. | pytest: 3 testten 3 geçti | Pass | Pass |
| TC-UT-45 | BR-07, FR-14 | İzin verilmeyen geçişler. TASLAK ve GEÇERSİZ durumunda kod üretme olayı reddedilir, durum değişmez. | Durum geçişi | Negatif | Kaynak durum TASLAK ve GEÇERSİZ; olay kod üret | Fonksiyon reddi belirtir (API'de 409 karşılığı). Durum TASLAK ve GEÇERSİZ olarak kalır. | pytest: 2 testten 2 geçti | Pass | Pass |
| TC-UT-46 | BR-07, FR-14 | BR-07 karar tablosunun 4 kuralı. Eksik zorunlu düğüm ve Kritik bulgu kombinasyonları. | Karar tablosu | Negatif | Eksik var ve Kritik var; eksik var ve Kritik yok; eksik yok ve Kritik var; eksik yok ve Kritik yok | Yalnızca son kombinasyonda üretime izin verilir. Diğer üçünde ret, eksik düğümler ve Kritik bulgular listelenir. | pytest: 4 testten 4 geçti | Pass | Pass |
| TC-UT-47 | FR-12 | Uyumlu aday sayısı 5'i aşınca ada göre alfabetik ilk 5'in döndüğünü doğrulamak. | BVA | Pozitif | Uyumlu aday sayısı 5 ve 6; adlar alfabetik olmayan sırada | 5 adayda 5 aday, 6 adayda ilk 5; ikisinde de ada göre alfabetik sıra. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-48 | FR-12 | Uyumlu aday yoksa boş liste döndüğünü doğrulamak. | BVA | Negatif | Uyumlu aday sayısı 0 | Boş liste. Arayüz "Uyumlu bileşen bulunamadı" gösterir. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-49 | FR-12, FR-18 | Başka düğümdeki bulguların listeyi etkilemediğini ve pasif adayların listelenmediğini doğrulamak (Y-02). | Gereksinim tabanlı | Negatif | Aday A: tr destekli, 1024 boyut. Aday B: tr destekli, boyutu N4 sınırını aşıyor. Aday C: tr destekli, pasif. | A ve B listede, C listede değil. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-50 | BR-11, FR-03 | Parola uzunluk sınırları. | BVA | Negatif | Büyük harf, küçük harf ve rakam içeren 7, 8, 64 ve 65 karakterlik parolalar | 7 ve 65 ret, uzunluk kuralı ihlali listelenir. 8 ve 64 kabul. | pytest: 4 testten 4 geçti | Pass | Pass |
| TC-UT-51 | BR-11, FR-03 | Parola karakter sınıfı kuralları (EP). | EP | Negatif | admin123 (büyük harf yok), ADMIN123 (küçük harf yok), Adminadmin (rakam yok), Admin1234 (geçerli) | İlk üçü ret ve her birinde eksik sınıfı belirten kural listelenir. Admin1234 kabul. | pytest: 4 testten 4 geçti | Pass | Pass |
| TC-UT-52 | NFR-06 | Parola özetinin bcrypt ve maliyet 12 ile üretildiğini doğrulamak. | Gereksinim tabanlı | Pozitif | Parola Admin1234 | Özet $2b$12$ ile başlar, düz parolayı içermez; doğru parola doğrulanır, yanlış parola doğrulanmaz. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-53 | NFR-12, FR-04 | Belirtecin 43 karakter URL güvenli olduğunu, özetin SHA-256 olduğunu ve 10.000 üretimde çakışma olmadığını doğrulamak. | Gereksinim tabanlı | Pozitif | 10.000 belirteç üretimi | Hepsi 43 karakter ve [A-Za-z0-9_-] kümesinde; 10.000 benzersiz; özet 64 karakter hex ve sha256 ile aynı. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-54 | NFR-12 | Log maskeleme fonksiyonunun belirtecin yalnızca ilk 6 karakterini bıraktığını doğrulamak. | Hata tahmini | Negatif | /api/p/<43 karakter>/schema, /api/p/<43 karakter>, /api/p/<43 karakter>/files/rag/query.py yolları | Çıktıda belirtecin ilk 6 karakteri ve maske var; 7. karakterden sonrası hiçbir çıktıda yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-55 | BR-09, FR-02 | Kilit süresi hesabının sınır anları (saf fonksiyon, sabit saat). | BVA | Negatif | Kilitten 14 dk 59 sn ve 15 dk 00 sn sonra; kalan dakika hesabı | 14 dk 59 sn sonra kilitli, kalan süre 1 dakika olarak verilir. 15 dk 00 sn sonra kilitli değil. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-56 | BR-10, FR-23 | Kalan gün hesabı (Y-07). | BVA | Pozitif | Son değişiklikten 0 sn, 10 g 00 sa, 10 g 23 sa 59 dk, 29 g 23 sa 59 dk sonra | Sırasıyla 30, 20, 20, 1. | pytest: 4 testten 4 geçti | Pass | Pass |
| TC-UT-57 | BR-10, FR-23 | 30 x 24 saat sınırı. Son dakikada erişilebilir, tam sınırda süresi dolmuş. | BVA | Negatif | Son değişiklikten 29 g 23 sa 59 dk ve 30 g 00 sa 00 dk sonra | İlki erişilebilir, ikincisi süresi dolmuş. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-58 | FR-16, FR-21 | Slug üretimi (Y-17). | EP | Pozitif | Hukuk Asistanı, Mevzuat Asistanı, ÇĞİÖŞÜ çğıöşü, "  Çok   Boşluk  ", Proje #1 (Taslak)!, a--b | hukuk-asistani, mevzuat-asistani, cgiosu-cgiosu, cok-bosluk, proje-1-taslak, a-b. Çıktıda harf, rakam ve tire dışında karakter yok, art arda tire yok. | pytest: 6 testten 6 geçti | Pass | Pass |
| TC-UT-59 | FR-05, FR-06 | Künye metin alanlarının uzunluk sınırları. | BVA | Negatif | ad 2, 3, 80, 81 karakter; açıklama 49, 50, 2000, 2001 karakter | ad 2 ve 81, açıklama 49 ve 2001 ret; hata ilgili alanda ve izin verilen aralık mesajda. Diğerleri kabul. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-60 | FR-05, FR-06 | Künye sayı alanlarının sınırları. | BVA | Negatif | doc_count 0, 1, 1.000.000, 1.000.001; avg_pages 0, 1, 500, 501; doc_count 10.5 ve "10" | 0, 1.000.001, 501 ve tam sayı olmayan değerler ret; doc_count hatasında 1-1.000.000 aralığı mesajda. Diğerleri kabul. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-61 | FR-05 | Künye seçim alanlarının eşdeğerlik sınıfları. | EP | Negatif | language tr, en, multi, de, boş; formats [pdf], [pdf, txt, md, html, docx], [], [xlsx], [pdf, pdf]; privacy düşük, orta, yüksek, kritik | language de ve boş, formats [] ve [xlsx], privacy kritik ret. Geçerli sınıflar kabul. [pdf, pdf] tekrarsız {pdf} olarak kabul edilir. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-62 | FR-18, FR-17 | Katalog bileşeni doğrulamasının eşdeğerlik sınıfları. | EP | Negatif | Eksik name; dimension 0, -1, 1.5; languages []; pip_package langchain-openai (sürümsüz), langchain-openai>=0.3, langchain-openai==0.3.1 (geçerli); node_type N8 | Geçerli kayıt dışındakilerin hepsi ret ve hata ilgili alanda. Boş dil listesinde en az 1 eleman gerektiği belirtilir. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-63 | FR-21, FR-22 | Dışa aktarma biçiminin sabit olduğunu doğrulamak (Y-14). | Gereksinim tabanlı | Pozitif | Türkçe karakterli künye ve 6 dolu, N6 boş şema | format_version 1; anahtar sırası sabit; 2 boşluk girinti; Türkçe karakterler kaçışsız; UTF-8; sonda tek satır sonu; belirteç, zaman damgası ve sürüm geçmişi yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-64 | BR-13, FR-22 | İçe aktarma doğrulamasının bütün hataları tek listede alan ve düğüm bazında topladığını doğrulamak. | EP | Negatif | Test_Data/json_ice_aktarma altındaki bozuk.json, format_v2.json, bilinmeyen_bilesen.json; ayrıca künye ve parametre hatası birlikte olan dosya | bozuk.json için "Dosya geçerli bir RAGMimar şeması değil" ve hatanın satır ve sütunu. format_v2.json için format_version hatası. bilinmeyen_bilesen.json için N3 ve bileşen kimliği. Çok hatalı dosyada bütün hatalar tek listede. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-65 | FR-14 | Üretimin tam olarak 8 dosya verdiğini doğrulamak. | Gereksinim tabanlı | Pozitif | Minimum – Hızlı Başlangıç şablonu | Anahtarlar tam olarak README.md, requirements.txt, config.yaml, .env.example, Dockerfile, rag/components.py, rag/ingest.py, rag/query.py. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-66 | FR-14 | requirements.txt'in tekrarsız, alfabetik ve ad==sürüm biçiminde olduğunu doğrulamak. | Gereksinim tabanlı | Pozitif | Türkçe – Tamamen Yerel şablonu; çekirdek paketlerle çakışan bir bileşen paketi | Her satır ad==sürüm; tekrar yok; satırlar alfabetik; core_packages.txt'teki bütün paketler var. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-67 | FR-14, NFR-04 | .env.example'ın yalnızca değişken adlarını boş değerle içerdiğini doğrulamak. | Gereksinim tabanlı | Pozitif | İngilizce – Bulut API şablonu. OpenRouter seçeneği de denenir (Y-32). | Her satır AD= biçiminde, eşittirden sonra değer yok; adlar tekrarsız ve alfabetik. | pytest: 2 testten 2 geçti | Pass | Pass |
| TC-UT-68 | FR-14, FR-15 | README'de tam bir mermaid bloğu olduğunu ve N6 boşken N5'in doğrudan N7'ye bağlandığını doğrulamak. | Karar tablosu | Pozitif | (a) N6 dolu şema. (b) N6 boş şema. | Her ikisinde tam 1 mermaid bloğu ve seçili bileşen adları. (a) N5 --> N6 --> N7. (b) N6 yok, N5 --> N7. | pytest: 6 testten 6 geçti | Pass | Pass |
| TC-UT-69 | FR-14 | config.yaml'ın şemadaki bütün seçimleri ve parametreleri içerdiğini doğrulamak. | Gereksinim tabanlı | Pozitif | N6 boş, parametreler 700, 100, 8 olan şema | 7 düğüm anahtarı var; dolu düğümlerde bileşen adı, sınıf yolu, model ve dağıtım şemayla aynı; N6 null; chunk_size 700, chunk_overlap 100, top_k 8. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-70 | NFR-03, FR-14 | 30 farklı GEÇERLİ şemadan üretilen kodun sözdizimsel doğruluğu. Her şema ayrı test sonucu verir. | Gereksinim tabanlı | Pozitif | 30 şema (3 hazır şablon dahil) | 30/30 şema için derleme hatası 0, ruff bulgusu 0, iki dosya ayrıştırılır, README'de tam 1 mermaid bloğu. | pytest: 30 testten 30 geçti | Pass | Pass |
| TC-UT-71 | NFR-04, FR-14 | 30 paketin hiçbirinde gizli değer olmadığını regex ile, anahtarların os.environ ile okunduğunu doğrulamak. | Gereksinim tabanlı | Negatif | Regex: sk-, sk-ant-, AKIA, ghp_, Bearer, api_key = "...", password = "..." ve 20+ karakterlik rastgele görünen değerler | Regex eşleşmesi 0; anahtar okuyan her satır os.environ kullanır; Dockerfile'da ENV ile değer atanmış gizli değişken yok. | pytest: 30 testten 30 geçti | Pass | Pass |
| TC-UT-72 | NFR-05, FR-14 | Aynı şema sürümünden 20 ardışık üretimde dosyaların aynı olduğunu doğrulamak. | Gereksinim tabanlı | Pozitif | Türkçe – Tamamen Yerel şablonu, 20 üretim | 8 dosyanın her biri için 20 özet aynı (%100). | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-73 | FR-17, FR-18, FR-09 | Seed kataloğunun yapısını doğrulamak. | Gereksinim tabanlı | Pozitif | Seed kataloğu | Her düğüm türünde en az 2 aktif bileşen; her pip_package ad==sürüm; N1, N2, N5 yerel; dil listeleri Y-04'e uygun; adlar tekrarsız. | pytest: 7 testten 7 geçti | Pass | Pass |
| TC-UT-74 | FR-19, BR-01, BR-03 | Hazır şablonların katalogla tutarlı olduğunu ve kabul kriterlerini sağladığını kural motoruyla doğrulamak. | Gereksinim tabanlı | Pozitif | Künye: language tr, privacy yüksek, formats [pdf, docx] | Bütün şablon bileşenleri katalogda ve aktif; parametreler 512, 50, 5. Türkçe – Tamamen Yerel GEÇERLİ. İngilizce – Bulut API'de BR-01 ve BR-03 Kritik, durum GEÇERSİZ. | pytest: 3 testten 3 geçti | Pass | Pass |
| TC-UT-75 | FR-19, FR-18 | Pasif bileşen içeren şablonun kullanılamaz olarak işaretlendiğini doğrulamak. | Gereksinim tabanlı | Negatif | Minimum – Hızlı Başlangıç şablonunda N1 bileşeni (Metin ve Markdown Yükleyici) pasif; N5 İngilizce – Bulut API şablonunda da geçtiği için seçilmez | O şablon kullanılamaz, diğerleri kullanılabilir. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-76 | BR-03, FR-11 | BR-03'ün dağıtımı api olan her bileşen için, vektör deposu dahil, ayrı ayrı uygulandığını doğrulamak. | Karar tablosu | Negatif | privacy = yüksek; N3, N6 ve N7 api; N4 Qdrant Cloud, api | N3, N4, N6 ve N7 için ayrı ayrı 4 BR-03 Kritik; N1, N2, N5 için bulgu yok (Y-06). | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-77 | BR-12, FR-11 | Varsayılan şemada yalnızca BR-12 Bilgi bulgusu üretildiğini ve durumun GEÇERLİ olduğunu doğrulamak. | Gereksinim tabanlı | Pozitif | Varsayılan künye ve varsayılan şema | Tek bulgu: BR-12, Bilgi, N4. Durum GEÇERLİ, eksik düğüm yok. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-78 | FR-11, FR-09 | Kural motorunun durum ve seviye sabitlerinin veri modeliyle aynı olduğunu doğrulamak. | Gereksinim tabanlı | Pozitif | Proje durumları, bulgu seviyeleri, düğüm ve format listeleri | Durum ve seviye kümeleri, DUGUMLER ve FORMATLAR iki modülde aynı. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-79 | BR-12, FR-20 | BR-12 Bilgi bulgusunun ölçülen değer ve mesajında GB metnini taşıdığını doğrulamak. | Gereksinim tabanlı | Pozitif | V = 200.000, varsayılan şema | measured alanı '0,76 GB'; mesaj 'Tahmini indeks boyutu: 0,76 GB' ifadesini içerir. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-80 | FR-11 | Bulguların önce düğüm sırasına, sonra seviyeye (Kritik, Uyarı, Bilgi) göre sıralandığını doğrulamak. | Gereksinim tabanlı | Pozitif | Çok bulgulu şema | Anahtar listesi kendi sıralı haline eşit. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-81 | BR-04, FR-10 | Geçersiz parametreyle kural motorunun ValueError verdiğini doğrulamak. | Hata tahmini | Negatif | chunk_size = 99 | ValueError, mesajında chunk_size geçer. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-82 | BR-12, FR-20 | GB metninin yuvarlama ve binlik ayırıcı kurallarını doğrulamak. | BVA | Pozitif | Parametreli bayt değerleri; örn. GB/200 + 1 için 0,01 GB, 1234 GB için 1.234,00 GB | Metinler ondalık virgül ve binlik noktasıyla, iki basamağa yuvarlanmış. | pytest: 6 testten 6 geçti | Pass | Pass |
| TC-UT-83 | BR-02, BR-12 | Tavan bölmenin ve yerel uyarı sınırının (16 GB) doğruluğunu doğrulamak. | BVA | Pozitif | Pay 1, 5, 6, 10; bölen 5 | Sonuçlar 1, 1, 2, 2; sınır 17.179.869.184 bayt. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-84 | BR-04, BR-06, FR-10 | Varsayılan parametrelerin (512, 50, 5) doğrulamadan hatasız geçtiğini doğrulamak. | Gereksinim tabanlı | Pozitif | chunk_size 512, chunk_overlap 50, top_k 5 | Hata listesi boş. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-85 | BR-04, BR-06, FR-10 | Eksik alanların ve birden fazla hatanın tek listede, alan sırasıyla döndüğünü doğrulamak. | EP | Negatif | (a) boş sözlük. (b) chunk_size 99, chunk_overlap -1, top_k 51 | İki durumda da alanlar sırasıyla chunk_size, chunk_overlap, top_k. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-86 | BR-04, FR-10 | chunk_size geçersizken chunk_overlap için yalnızca negatiflik ve tür kontrolünün yapıldığını doğrulamak. | Karar tablosu | Negatif | (a) chunk_size 5000, overlap 1000. (b) chunk_size 5000, overlap 'x' | (a) yalnızca chunk_size hatası. (b) chunk_size ve chunk_overlap hatası. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-87 | BR-07, FR-14 | Durum ile güncel değerlendirme tutarsızken (Kritik bulgu var) kod üretiminin reddedildiğini doğrulamak. | Durum geçişi | Negatif | Durum GEÇERLİ, olay KOD_URET, bir Kritik bulgu | Durum GEÇERLİ kalır, izin verilmez. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-88 | FR-11 | Geçiş tablosunda olmayan kendine dönüş geçişinin geçiş kimliği taşımadığını ve geri yüklemenin T1 olduğunu doğrulamak. | Durum geçişi | Pozitif | (a) GEÇERLİ + SEMA_KAYDI + Uyarı. (b) TASLAK + GERI_YUKLEME, bulgu yok | (a) durum GEÇERLİ, gecis_id yok. (b) durum GEÇERLİ, gecis_id T1. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-89 | FR-12 | Farklı düğüm türündeki adayların alternatif listesinden elendiğini doğrulamak. | EP | Negatif | N3 için bir N7 ve bir N3 adayı | Yalnızca N3 adayı döner. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-90 | FR-12, BR-04 | Alternatifler değerlendirilirken düğümün kendi kuralının uygulandığını doğrulamak. | Karar tablosu | Negatif | N2 için iki parçalayıcı adayı | Kritik N2'de sürdüğü için boş liste. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-91 | FR-12 | Bilinmeyen düğüm kimliğiyle alternatif istenince hata verildiğini doğrulamak. | Hata tahmini | Negatif | Düğüm N8 | ValueError. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-92 | FR-12, FR-11 | Alternatif hesaplamasının asıl şemayı değiştirmediğini doğrulamak. | Gereksinim tabanlı | Pozitif | N3 için Türkçe bir aday | N3 adı hala 'English Only'. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-93 | FR-12 | Alternatif adlarının Türkçe alfabe sırasıyla sıralandığını doğrulamak. | EP | Pozitif | Ölçek, Ozan, Çapa, Cohere, Dense, ırmak, İnce, BM25, bge, Qdrant, Rerank | Sıra: bge, BM25, Cohere, Çapa, Dense, ırmak, İnce, Ozan, Ölçek, Qdrant, Rerank. | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-UT-94 | BR-14, FR-24 | BR-14 deneme uygunluğu karar tablosu ve FR-24 proje durumu koşulu. | Karar tablosu | Negatif | N3 ve N7 api, N6 boş veya api, N4 yerel; N3, N6 veya N7 yerel; N4 api (Qdrant); desteklenmeyen api sınıfı; durum TASLAK ve GEÇERSİZ. OpenRouter seçeneği de denenir (Y-32). | Yalnızca N3 ve N7 api, N6 boş veya api, N4 yerel ve durum GEÇERLİ veya KOD_ÜRETİLDİ iken uygun; yerel N4 için bellek içi FAISS bilgisi. Yerel modelde ilk neden GELISTIRME 15.3'teki mesaj; her ihlal ayrı neden. | pytest: 10 testten 10 geçti | yok | Pass |
| TC-UT-95 | FR-25 | FR-25 doküman sınırları. | BVA | Negatif | 5 ve 6 dosya; toplam 10.485.760 ve 10.485.761 bayt; xlsx, pdf ve uzantısız dosya; 0 dosya | 5 dosya ve 10.485.760 bayt kabul; 6 dosya, 10.485.761 bayt, yükleyicinin okumadığı biçim ve 0 dosya için FR-25 hatası, dosya adı mesajda. | pytest: 1 testten 1 geçti | yok | Pass |
| TC-UT-96 | BR-15 | BR-15 oturum ömrü, eşzamanlı oturum ve proje başına oturum sınırı. | BVA | Negatif | Son işlemden 29 dk 59 sn ve 30 dk 00 sn sonra; 3 ve 4. oturum; aynı projede ikinci oturum | 29:59'da oturum durur, 30:00'da kapanır ve anahtarlar ile hat bellekten silinir. 4. oturum 'Deneme alanı şu anda dolu...' ile reddedilir. Aynı projede yeni oturum eskisini kapatır. | pytest: 1 testten 1 geçti | yok | Pass |
| TC-UT-97 | FR-27, FR-28, BR-14 | Parçalama ve retriever türleri (benzerlik, MMR, BM25, hybrid) ile kurulum adımları. | EP | Pozitif | chunk_size 100, chunk_overlap 10, top_k 3; dört retriever türü; Cohere reranker. OpenRouter seçeneği de denenir (Y-32). | Adımlar sırasıyla dosyalar okunuyor, parçalanıyor, vektöre çevriliyor, hazır. En fazla top_k kaynak döner. Token parçalayıcı en fazla 100 token üretir. | pytest: 6 testten 6 geçti | yok | Pass |
| TC-UT-98 | FR-28, FR-25 | Kaynak alıntısının 300 karakter sınırı ve dosya biçimlerinin bellekten okunması. | BVA | Pozitif | 600 karakterlik parçalar; html, docx ve txt dosyaları | Alıntılar en fazla 300 karakter; html etiketsiz, docx ve txt metni okunur. | pytest: 1 testten 1 geçti | yok | Pass |
| TC-UT-99 | FR-14 | torch gerektiren şemada üretilen Dockerfile ve README'nin torch'u CPU kaynağından kurması. | Hata tahmini | Negatif | Türkçe – Tamamen Yerel şablonu (sentence-transformers) ve İngilizce – Bulut API şablonu (torch yok) | Yerel şablonda pip satırlarında --extra-index-url https://download.pytorch.org/whl/cpu var, bulut şablonunda yok. | pytest: 1 testten 1 geçti | yok | Pass |
<!-- /uret -->

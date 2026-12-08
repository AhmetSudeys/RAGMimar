# Entegrasyon Test Raporu

<table class="kunye">
<tr><td>Ders</td><td>Yazılım Doğrulama ve Geçerleme</td></tr>
<tr><td>Proje</td><td>RAGMimar</td></tr>
<tr><td>Hazırlayanlar</td><td>Ahmet Sudeys Soylu, Hakan İslam Özdoğan</td></tr>
<tr><td>Sürüm</td><td>v1.1, uygulama kodu cc44918</td></tr>
<tr><td>Tarih</td><td>8 Aralık 2026</td></tr>
</table>

## 1. Amaç ve kapsam

Entegrasyon testleri modüllerin birlikte doğru çalıştığını doğrular. Bir istek, backend'in parçalarından gerçek bir PostgreSQL veritabanına kadar yol alır:
- FastAPI yönlendiricisi,
- belirteç ya da JWT bağımlılığı,
- servis katmanı,
- kural motoru,
- SQLAlchemy.

Testler SRS 4.2'deki bütün uç noktaları, durum kodlarını ve hata gövdelerini dener.

Bu rapor 36 entegrasyon test case'inin v1.0 ve v1.1 sonuçlarını, her testin doğruladığı veri akışını ve kapsamı anlatır. Kapsam birim ve entegrasyon testleri birlikte çalıştırılarak ölçülür; ayrıntısı Birim Test Raporu'nun 7. bölümündedir.

## 2. Test ortamı

| Öğe | Değer |
|---|---|
| Veritabanı | PostgreSQL 16.16, Docker Compose'un `db` servisi; testler ayrı `ragmimar_test` veritabanını kullanır |
| Şema | Test oturumu başında Alembic göçleri uygulanır; uygulamayla aynı şema |
| Yalıtım | Her testten önce bütün tablolar `TRUNCATE ... RESTART IDENTITY CASCADE` ile boşaltılır; testler birbirinin verisini görmez |
| İstemci | FastAPI TestClient, httpx 0.29.0 |
| Zaman | Saklama süresi ve kilit testleri sabitlenebilen saat fikstürüyle çalışır; gerçek 30 gün beklenmez |
| Deneme Alanı | `DENEME_SAGLAYICI=sahte` ile deterministik sahte embedding ve LLM; gerçek sağlayıcıya istek gitmez |
| Yönetici | Testlerin kendi açtığı geçici hesaplar; gerçek parola repoya yazılmaz |
| CI | GitHub Actions'ta PostgreSQL 16 servis konteyneriyle aynı testler |

TC-IT-30, yani yeniden başlatma sonrası kalıcılık testi, ayrıca Docker Compose ile çalışan bütün sisteme karşı çalışır: api ve db konteynerlerini yeniden başlatır.

## 3. Test tasarımı

<!-- uret:entegrasyon_teknik -->
| Teknik | Test case sayısı |
|---|---|
| Gereksinim tabanlı | 16 |
| EP | 7 |
| BVA | 6 |
| Durum geçişi | 4 |
| Hata tahmini | 2 |
| Karar tablosu | 1 |
| Toplam | 36 |

Pozitif test 17, negatif test 19.
<!-- /uret -->

Testler 15 dosyada toplanır. En yoğunları:
- `test_schema.py`: 13 test; şema kaydı, bulgular ve alternatifler.
- `test_deneme_api.py`: 8 test.
- `test_seed.py`: 7 test.
- `test_projects.py` ve `test_models.py`: 6'şar test.

## 4. Sonuç özeti

<!-- uret:entegrasyon_ozet -->
| Ölçüt | v1.0 | v1.1 |
|---|---|---|
| Test case: Pass | 30 | 36 |
| Test case: Fail | 0 | 0 |
| Test case: Blocked | 0 | 0 |
| Test case: Not Run | 0 | 0 |
| Test case: toplam | 30 | 36 |
| pytest çalıştırması: Pass | 70 | 79 |
| pytest çalıştırması: Fail | 0 | 0 |
| pytest çalıştırması: Not Run | 0 | 0 |
<!-- /uret -->

v1.1'de 6 entegrasyon test case'i eklendi: TC-IT-31 ile TC-IT-36, CR-01 Deneme Alanı. Bunlar uçtan uca oturumu, uygunluğu, dosya ve anahtar doğrulamasını, oturum sınırlarını ve anahtar gizliliğini dener.

İki sürümde de başarısız entegrasyon testi yoktur. v1.1'in ilk aday çalıştırmasında TC-IT-30 başarısız olmuş ve BUG-08'i ortaya çıkarmıştı. Bu sonuç bölüm 5'te anlatılıyor.

## 5. Entegrasyon testlerinin bulduğu hata

**BUG-08, TC-IT-30.** TC-IT-30 api ve db konteynerlerini birlikte yeniden başlatır. Bir çalıştırmada iki konteynerin IP adresleri yer değiştirdi. nginx api adını yalnızca açılışta çözdüğü için eski adrese gitmeye devam etti ve bütün istekler 502 döndü.

- Hata kesin olarak yeniden üretildi: `05_Dynamic_Testing/kanit/bug08_yeniden_uretim.txt`.
- Düzeltme: nginx adı her istekte Docker DNS'inden yeniden çözüyor (PR #38).
- Retest: TC-IT-30 Pass.

v1.0'daki çalıştırmada aynı test geçmişti, çünkü api aynı adresi geri almıştı. Tek bir başarılı çalıştırmanın her koşulu kanıtlamadığını bu örnek gösteriyor.

## 6. Hata yayılımı ve standart gövde

Entegrasyon testleri hataların katmanlar arasında doğru biçime dönüştüğünü de doğrular:

| Durum | Test | Beklenen |
|---|---|---|
| Geçersiz ya da değiştirilmiş belirteç | TC-IT-03 | 404 NOT_FOUND, proje bilgisi sızmaz |
| Kod üretimi ön koşulu yok | TC-IT-17 | 409 GENERATION_BLOCKED, engel listesi |
| İçe aktarma kural ihlali | TC-IT-15 | 422 VALIDATION_ERROR, bütün ihlaller tek yanıtta; 1 MiB üstü 413 |
| Yönetici kilidi | TC-IT-22 | 423 ACCOUNT_LOCKED, kalan dakika |
| Bütün 4xx ve 5xx | TC-IT-29 | `error_code`, `message` ve `details` alanları; yığın izi ve SQL yok |
| Deneme Alanı sınırları | TC-IT-34, TC-IT-36 | Eksik anahtar ve dosya sınırında 422, dördüncü oturumda 503 |

## 7. Araç çıktısı

v1.1 çalıştırması, `05_Dynamic_Testing/sonuclar/v1.1/birim_entegrasyon_cikti.txt`:

```
========== 352 passed, 34 deselected, 1 warning in 119.30s (0:01:59) ==========
```

Bu sayının 79'u entegrasyon testidir. JUnit XML: `05_Dynamic_Testing/sonuclar/v1.0/birim_entegrasyon.xml` ve `05_Dynamic_Testing/sonuclar/v1.1/birim_entegrasyon.xml`.

## 8. Değerlendirme

- 36 entegrasyon test case'inin hepsi v1.1'de Pass; v1.0'daki 30 test case'in hepsi de Pass idi.
- Testler uygulamanın kullandığı PostgreSQL sürümüyle ve aynı göçlerle çalıştığı için şema, kısıt ve sorgu hataları canlıya çıkmadan görülebildi. Örneğin `test_models.py`'deki benzersizlik ve yalnızca ekleme kuralları.
- Deneme Alanı otomatik testleri, tekrarlanabilir olmaları için sahte sağlayıcıyla çalışır. Gerçek sağlayıcı çağrılarının kurulumu birim testlerinde taklit edilen istemcilerle denendi. Deneme Alanı ayrıca gerçek sağlayıcılarla elle denendi: Hakan İslam Özdoğan'ın bilgisayarında kendi API anahtarlarıyla doküman yüklendi, sistem kuruldu ve sohbet ekranında sorulara kaynak gösteren cevaplar alındı.

## Ek A. Entegrasyon test listesi

Tanımlar test_cases.yaml'dan, sonuçlar yurutme_kaydi.yaml'dan alınmıştır. "Doğrulanan akış" sütunu testin dosyasına göre hangi modüllerin ve tabloların birlikte denendiğini gösterir.

<!-- uret:entegrasyon_liste -->
| Test ID | Gereksinim | Amaç | Teknik | Tür | Test verisi | Beklenen sonuç | Doğrulanan akış | Gerçek sonuç v1.1 | v1.0 | v1.1 |
|---|---|---|---|---|---|---|---|---|---|---|
| TC-IT-01 | FR-05, NFR-12, FR-23 | Geçerli künyeyle proje oluşturma. | Gereksinim tabanlı | Pozitif | Test_Data/kunye_ornekleri.json içindeki ilk geçerli künye | 201; belirteç 43 karakter; durum TASLAK; şema sürüm 1, bütün düğümler null, parametreler 512, 50, 5 (Y-18); kalan gün 30; tabloda yalnızca token_hash var, belirtecin kendisi yok. | routers/projects, services/kunye, belirteç bağımlılığı ve projects tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-02 | FR-05, NFR-08 | Geçersiz künyede 422 ve alan bazlı hata; proje oluşmaz. | EP | Negatif | 49 karakterlik açıklama; doc_count 0; ikisi birlikte | 422 VALIDATION_ERROR; details içinde description alanı ve en az 50 karakter, doc_count alanı ve 1-1.000.000 aralığı; iki hatalı alanda iki ayrı detay; tabloda satır yok. | routers/projects, services/kunye, belirteç bağımlılığı ve projects tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-03 | FR-04, FR-06 | Belirteç doğrulaması. Bir karakteri değişmiş belirteç 404 alır, proje verisi sızmaz; proje listeleyen uç nokta yok. | Hata tahmini | Negatif | Geçerli belirteç; son karakteri değiştirilmiş belirteç; sonuna boşluk eklenmiş belirteç; rastgele 43 karakter | Geçerli belirteç 200. Diğerleri 404 NOT_FOUND, gövdede proje adı veya başka alan yok. GET /api/projects proje listesi döndürmez (404 veya 405). | routers/projects, services/kunye, belirteç bağımlılığı ve projects tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-04 | FR-06, FR-11 | Künye güncellemesinin doğrulamayı yeniden çalıştırdığını ve silmenin ilişkili kayıtları kaldırdığını doğrulamak. | Gereksinim tabanlı | Pozitif | Künye güncelleme: doc_count 60.000. V = 60.000 x ceil(10.000/512) = 1.200.000 | Güncelleme 200. Bulgularda N4 için BR-02 Kritik, durum KOD_ÜRETİLDİ'den GEÇERSİZ'e geçer (T8). DELETE başarılı; sonraki GET 404; projeye ait schema_versions, findings ve generated_artifacts satırları silinmiş. | routers/projects, services/kunye, belirteç bağımlılığı ve projects tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-05 | FR-09, FR-08, FR-13 | Bileşen seçiminin yeni şema sürümü olarak kaydedilmesi ve seçim kuralları. | Gereksinim tabanlı | Pozitif | N3 için bir embedding; N3 düğümüne N4 türünde bileşen; dolu N3'ü null yapma; dolu N6'yı null yapma | Katalog yanıtında yalnızca N3 türünde aktif bileşenler. N3 seçimi sürüm 2'yi oluşturur ve GET schema bileşeni döndürür. Yanlış tür ve zorunlu düğümü boşaltma 422, sürüm oluşmaz. N6 kaldırma kabul edilir. | routers/schema, services/rules, alternatives, findings tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-06 | FR-10, BR-04, BR-06, NFR-08 | Geçersiz parametrenin kaydedilmediğini ve alan bazlı 422 döndüğünü doğrulamak. | BVA | Negatif | chunk_size 2049; chunk_overlap 300 (chunk_size 512); top_k 51 | Her istek 422 VALIDATION_ERROR; details içinde field, rule (BR-04 veya BR-06) ve allowed (100-2048 gibi). Sürüm sayısı değişmez. | routers/schema, services/rules, alternatives, findings tablosu | pytest: 3 testten 3 geçti | Pass | Pass |
| TC-IT-07 | FR-11, FR-08 | Şema kaydı sonrası bulguların ve durumun API üzerinden güncellendiğini, T1-T4 geçişlerini doğrulamak. | Durum geçişi | Negatif | Sıra: zorunlu düğümleri uyumlu doldur (T1), N3'e yalnızca en destekli model (T3), N3'e tr destekli model (T4) | Durum sırasıyla GEÇERLİ, GEÇERSİZ, GEÇERLİ. GEÇERSİZ adımında N3 için BR-01 Kritik ve 6 alan dolu. Son adımda Kritik yok. | routers/schema, services/rules, alternatives, findings tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-08 | FR-12 | Uyumlu alternatifler uç noktası ve listeden seçimle Kritiğin kalkması. | Gereksinim tabanlı | Pozitif | Seed kataloğu | Liste en fazla 5 aktif N3 bileşeni, alfabetik, hepsi tr destekli. Seçimden sonra N3 Kritik yok. Kritiği olmayan düğüm için 200, has_critical false ve boş liste (Y-25); bilinmeyen düğüm 404. | routers/schema, services/rules, alternatives, findings tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-09 | FR-13, FR-11 | Sürüm geçmişi ve geri yükleme. Geri yükleme yeni sürüm oluşturur, geçmiş silinmez; eksik düğümlü sürüm TASLAK yapar (T9). | Durum geçişi | Pozitif | Sürüm 3 ve sürüm 1 | Liste numara, tarih ve kaynakla 5 sürüm. Sürüm 3 geri yükleme sürüm 6'yı sürüm 3'ün düğümleri ve parametreleriyle, kaynak geri yükleme olarak oluşturur; 1-5 duruyor. Sürüm 1 geri yükleme sürüm 7'yi oluşturur, durum TASLAK. | services/versions, schema_versions tablosu ve geri yükleme | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-10 | FR-19, FR-11, BR-01, BR-03 | Hazır şablon listesi ve uygulanması. | Gereksinim tabanlı | Pozitif | Türkçe – Tamamen Yerel ve İngilizce – Bulut API | En az 3 şablon ve kullanılabilirlik bilgisi. Birinci proje: 7 düğüm ve 3 parametre dolu, yeni sürüm kaynağı şablon, durum GEÇERLİ. İkinci proje: şablon uygulanır, BR-01 ve BR-03 Kritik listelenir, durum GEÇERSİZ. | routers/presets, kural motoru, presets ve schema_versions tabloları | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-11 | FR-19, FR-18 | Pasif bileşen içeren şablonun kullanılamaz gösterilip uygulanamadığını doğrulamak. | Gereksinim tabanlı | Negatif | Minimum – Hızlı Başlangıç şablonu; N1 Metin ve Markdown Yükleyici (TextLoader) pasif | Şablon 'Kullanılamaz' ve unavailable_nodes [N1]; Türkçe – Tamamen Yerel kullanılabilir. Uygulama isteği 422 ile reddedilir, ayrıntıda N1; şema ve sürüm sayısı değişmez. Olmayan şablon 404. | routers/presets, kural motoru, presets ve schema_versions tabloları | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-12 | FR-20, BR-12 | findings yanıtındaki depolama tahmininin değerleri ve değişince yeniden hesaplanması. | Gereksinim tabanlı | Pozitif | 1024 boyutlu embedding, ardından 3072 boyutlu embedding; ardından N3 boş | Önce 0,76 GB, V 200.000, boyut 1024. Sonra 2,29 GB, boyut 3072. N3 boşken hesaplanamadı bilgisi. | routers/schema, services/rules, alternatives, findings tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-13 | FR-21 | JSON dışa aktarma dosya adı ve içeriği. | Gereksinim tabanlı | Pozitif | Mevzuat Asistanı | Content-Disposition dosya adı mevzuat-asistani_v3.json. format_version 1, künye alanları, düğüm başına bileşen kimliği ve adı, parametreler var; belirteç, zaman damgası ve sürüm geçmişi yok. last_modified_at değişmez (Y-08). | routers/projects içe ve dışa aktarma, services/json_io, projects ve schema_versions | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-14 | FR-22, FR-21, BR-13, FR-11 | İçe aktarma ile yeni proje ve dışa, içe, tekrar dışa aktarmada bayt bazında aynı dosya. | Gereksinim tabanlı | Pozitif | Test_Data/json_ice_aktarma/gecerli.json | Yeni proje ve yeni belirteç; şema sürüm 1 dosyadaki şema, kaynak içe aktarma; bulgular hesaplanmış. A ve B bayt bazında aynı. | routers/projects içe ve dışa aktarma, services/json_io, projects ve schema_versions | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-15 | BR-13, FR-22, NFR-08 | Hatalı içe aktarma dosyalarında proje oluşmadığını ve bütün hataların tek 422'de listelendiğini doğrulamak. | EP | Negatif | bozuk.json, format_v2.json, bilinmeyen_bilesen.json, UTF-8 olmayan dosya, künye ve parametre hatası birlikte olan dosya, boş dosya | Her dosya 422 VALIDATION_ERROR. bozuk.json mesajı "Dosya geçerli bir RAGMimar şeması değil" ve yer bilgisi; bilinmeyen_bilesen.json için details içinde node N3 ve bileşen kimliği; çok hatalı dosyada bütün hatalar tek yanıtta. Hiç proje oluşmaz. | routers/projects içe ve dışa aktarma, services/json_io, projects ve schema_versions | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-16 | BR-13, FR-22 | İçe aktarma dosya boyutu sınırı. | BVA | Negatif | Geçerli JSON, boşlukla tam 1.048.576 bayta ve 1.048.577 bayta tamamlanmış | 1.048.576 bayt kabul, proje oluşur. 1.048.577 bayt 413 FILE_TOO_LARGE (Y-12), proje oluşmaz. | routers/projects içe ve dışa aktarma, services/json_io, projects ve schema_versions | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-17 | FR-14, BR-07 | Kod üretim uç noktası. TASLAK ve GEÇERSİZ projede 409; GEÇERLİ ve KOD_ÜRETİLDİ projede üretim (T5, T6). | Durum geçişi | Negatif | Seed kataloğu | TASLAK ve GEÇERSİZ 409 GENERATION_BLOCKED, details içinde eksik düğümler veya Kritik bulgular, durum değişmez. GEÇERLİ proje KOD_ÜRETİLDİ olur, generated_artifacts satırı oluşur, last_modified_at güncellenir. İkinci üretim de başarılı, sürüm başına tek güncel üretim. | routers/codegen, codegen/generator ve generated_artifacts tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-18 | FR-15, FR-11 | Dosya ağacı ve içerik uç noktaları; üretimden sonra şema değişince güncel değil bilgisi (T7). | Durum geçişi | Pozitif | top_k 5'ten 6'ya | İlk yanıtta 8 dosyalık ağaç ve güncel bilgisi, dosya içeriği döner. Değişiklikten sonra güncel değil bilgisi, durum GEÇERLİ. | routers/codegen, codegen/generator ve generated_artifacts tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-19 | FR-16, FR-14 | ZIP adı ve içeriği. | Gereksinim tabanlı | Pozitif | Hukuk Asistanı | Dosya adı hukuk-asistani_v4.zip. ZIP kökünde README.md, requirements.txt, config.yaml, .env.example, Dockerfile ve rag/ altında 3 dosya, toplam 8 (Y-15). İçerikler files uç noktasındakilerle aynı. last_modified_at değişmez. | routers/codegen, codegen/generator ve generated_artifacts tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-20 | FR-14, FR-18 | Seçili bileşeni pasif yapılmış projede üretimin yine yapıldığını ve Bilgi bulgusu görüldüğünü doğrulamak (UC-03 2a). | Gereksinim tabanlı | Pozitif | Seed kataloğu | Bulgularda N5 için FR-18 Bilgi. Üretim başarılı, durum KOD_ÜRETİLDİ. | routers/codegen, codegen/generator ve generated_artifacts tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-21 | FR-01, NFR-06 | Yönetici girişi. Doğru bilgiyle 60 dakikalık JWT; hatalı bilgide alanı belli etmeyen 401. | EP | Pozitif | Doğru e-posta ve parola; doğru e-posta ve yanlış parola; kayıtlı olmayan e-posta | Doğru bilgi 200 ve JWT; exp - iat = 3600 sn, HS256. Diğer ikisi 401 UNAUTHORIZED ve iki yanıtın message alanı aynı. | routers/admin, services/auth ve admins tablosu: giriş, JWT, kilitleme, parola | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-22 | FR-02, BR-09 | Hesap kilitleme. 4. hatada kilit yok, 5. hata doğrudan 423 (Y-13); kilitte doğru parola reddedilir; 15. dakikada açılır; başarılı giriş sayacı sıfırlar. | BVA | Negatif | Yanlış parola 4 ve 5 kez; kilitten 14 dk 59 sn ve 15 dk 00 sn sonra doğru parola; 3 hata, başarılı giriş, 4 hata | 4. deneme 401. 5. deneme 423 ACCOUNT_LOCKED ve kalan 15 dakika. 14 dk 59 sn'de doğru parola 423. 15 dk 00 sn'de 200. 3 hata ve başarılı girişten sonraki 4 hata kilitlemez. | routers/admin, services/auth ve admins tablosu: giriş, JWT, kilitleme, parola | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-23 | FR-03, BR-11 | Parola değiştirme. Kural ihlalinde 422 ve ihlal edilen kurallar; mevcut parola yanlışsa ret; başarıda yeni parolayla giriş. | EP | Negatif | Yeni parola admin123; yanlış mevcut parola; geçerli yeni parola | admin123 için 422 ve büyük harf kuralı details içinde, parola değişmez. Yanlış mevcut parola 4xx, parola değişmez. Geçerli değişiklik sonrası eski parola 401, yeni parola 200. | routers/admin, services/auth ve admins tablosu: giriş, JWT, kilitleme, parola | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-24 | FR-17, FR-09 | Katalog ekleme, görüntüleme ve güncelleme; yeni bileşenin kullanıcı listesinde görünmesi. | Gereksinim tabanlı | Pozitif | Yeni N3 bileşeni: languages [en, multi, tr], dimension 768, max_token 512, deployment yerel, geçerli pip paketi | Kayıt 201 ve status aktif. JWT'siz listede görünür. Güncelleme kalıcı. | routers/catalog, yönetici JWT bağımlılığı ve catalog_items tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-25 | FR-18, FR-17 | Katalog doğrulaması ve silme davranışı (Y-16, Y-19). | Karar tablosu | Negatif | Boş dil listeli kayıt; sürümsüz pip paketli kayıt; üç bileşen için DELETE | Geçersiz kayıtlar 422, dil listesi için en az 1 eleman mesajı. Şemada ve şablonda kullanılan bileşenler pasif yapılır, kullanılmayan kalıcı silinir; yanıt hangisinin olduğunu söyler. Pasifler JWT'siz listede yok, include_inactive ile var. Projede FR-18 Bilgi bulgusu. | routers/catalog, yönetici JWT bağımlılığı ve catalog_items tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-26 | FR-04, FR-17 | Katalog yazma uç noktalarının geçerli JWT olmadan 401 döndüğünü ve kataloğun değişmediğini doğrulamak. | EP | Negatif | Başlıksız istek; süresi dolmuş JWT (saat fikstürüyle 61. dakika); yanlış anahtarla imzalanmış JWT | Bütün istekler 401 UNAUTHORIZED. Katalog değişmez. | routers/catalog, yönetici JWT bağımlılığı ve catalog_items tablosu | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-27 | FR-23, BR-10 | Saklama süresi sınırları API'de; görüntülemenin süreyi uzatmaması (Y-08); temizlik komutunun ilişkili kayıtları silmesi (Y-20). | BVA | Negatif | Son değişiklikten 10 gün, 29 g 23 sa 59 dk ve 30 g 00 sa 00 dk sonra | 10. günde kalan 20 gün ve görüntüleme, dışa aktarma, önizleme, indirme last_modified_at'i değiştirmez. 29 g 23 sa 59 dk'da 200. 30. günde 404 NOT_FOUND. Temizlikten sonra projeye ait projects, schema_versions, findings, generated_artifacts satırları yok; süresi dolmamış diğer proje duruyor. | services/retention, cli cleanup ve son değişiklik zamanı | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-28 | FR-23 | Son değişiklik zamanını güncelleyen işlemlerin süreyi yenilediğini doğrulamak (Y-08). | Gereksinim tabanlı | Pozitif | Künye güncelleme, şema kaydı, şablon uygulama, sürüm geri yükleme, kod üretimi | Her işlemden sonra kalan gün 30. | services/retention, cli cleanup ve son değişiklik zamanı | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-29 | NFR-08 | Standart hata gövdesi. 401, 404, 409, 413, 422, 423 yanıtları aynı JSON şemasına uyar; veritabanı yokken 503. | Gereksinim tabanlı | Negatif | Her hata koduna yol açan birer istek; veritabanı kapalıyken GET /api/health ve GET /api/p/{belirteç} | Her gövdede error_code, message, details var; error_code GELISTIRME.md 6.4 tablosundaki değer. Veritabanı kapalıyken 503 DB_UNAVAILABLE. | uygulama geneli hata yakalayıcıları ve standart hata gövdesi | pytest: 1 testten 1 geçti | Pass | Pass |
| TC-IT-30 | NFR-11 | API ve veritabanı konteynerleri yeniden başlatıldıktan sonra kayıtların korunduğunu doğrulamak. | Gereksinim tabanlı | Pozitif | 10 proje, toplam 30 şema sürümü, 1 yönetici, seed kataloğu | Önce ve sonra çıktıları aynı; kayıtların %100'ü erişilebilir; yönetici giriş yapabilir. | Docker Compose: api ve db yeniden başlatma, PostgreSQL birimi, nginx | 10 proje ve 30 şema sürümü yazıldı, api ve db yeniden başlatıldı; künye, sürümler, şema, katalog ve şablonlar önce ve sonra aynı, nginx üzerinden yönetici girişi 200 (BUG-08 düzeltmesi). | Pass | Pass |
| TC-IT-31 | FR-24, FR-25, FR-26, FR-27, FR-28 | Deneme oturumunun uçtan uca akışı. | Gereksinim tabanlı | Pozitif | notlar.txt, OPENAI_API_KEY | Uygunlukta gerekli anahtar OPENAI_API_KEY ve FAISS bilgisi; 202 ve 43 karakterlik oturum kimliği; HAZIR; cevap ve kaynaklar (dosya adı, en fazla 300 karakter); 1001 karakterlik soru 422; kapatma 204, sonra 404 'Oturum sona erdi, yeniden kurun'. | routers/deneme, services/deneme oturum yöneticisi ve deneme hattı, sahte sağlayıcı | pytest: 1 testten 1 geçti | yok | Pass |
| TC-IT-32 | FR-24 | GEÇERLİ veya KOD_ÜRETİLDİ olmayan projede deneme açılmaması. | EP | Negatif | Boş şemalı proje | 409 TRIAL_NOT_ALLOWED; uygunluk false ve ilk neden durumu belirtir. | routers/deneme, services/deneme oturum yöneticisi ve deneme hattı, sahte sağlayıcı | pytest: 1 testten 1 geçti | yok | Pass |
| TC-IT-33 | BR-14, FR-24 | Yerel model içeren şemada deneme reddi. | EP | Negatif | Yerel N3, N6, N7 | Uygunluk false, ilk neden 'Bu şema yerel model içerdiği için...'; oturum açma 422, kurallar BR-14. | routers/deneme, services/deneme oturum yöneticisi ve deneme hattı, sahte sağlayıcı | pytest: 1 testten 1 geçti | yok | Pass |
| TC-IT-34 | FR-25, FR-26 | Eksik anahtar ve dosya sınırı hatalarının 422 ile dönmesi. | BVA | Negatif | Boş anahtar; 7 dosya (biri pdf); 10.485.761 baytlık dosya; JSON olmayan anahtar alanı. OpenRouter seçeneği de denenir (Y-32). | Her durumda 422; eksik anahtarda alan anahtarlar.OPENAI_API_KEY; dosya hatalarında 5 dosya sınırı, pdf dosya adı ve 10.485.760 bayt mesajda. | routers/deneme, services/deneme oturum yöneticisi ve deneme hattı, sahte sağlayıcı | pytest: 2 testten 2 geçti | yok | Pass |
| TC-IT-35 | FR-27, NFR-13 | Sağlayıcı anahtarı reddettiğinde oturumun HATA durumuna geçmesi. | Hata tahmini | Negatif | gecersiz-sk-ozel-deger | Durum HATA ve mesaj 'API anahtarı geçersiz veya yetkisiz'; soru 409 TRIAL_NOT_READY; anahtar hiçbir yanıtta geçmez. | routers/deneme, services/deneme oturum yöneticisi ve deneme hattı, sahte sağlayıcı | pytest: 1 testten 1 geçti | yok | Pass |
| TC-IT-36 | BR-15 | Aynı anda 4. oturumun 503 ile reddedilmesi. | BVA | Negatif | 3 açık oturum | 4. oturum 503 TRIAL_FULL ve 'Deneme alanı şu anda dolu, birkaç dakika sonra tekrar deneyin'; aynı projede yeni oturum 202. | routers/deneme, services/deneme oturum yöneticisi ve deneme hattı, sahte sağlayıcı | pytest: 1 testten 1 geçti | yok | Pass |
<!-- /uret -->

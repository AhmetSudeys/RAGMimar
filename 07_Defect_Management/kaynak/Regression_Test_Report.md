# Regresyon Test Raporu

<table class="kunye">
<tr><td>Ders</td><td>Yazılım Doğrulama ve Geçerleme</td></tr>
<tr><td>Proje</td><td>RAGMimar</td></tr>
<tr><td>Hazırlayanlar</td><td>Ahmet Sudeys Soylu, Hakan İslam Özdoğan</td></tr>
<tr><td>Sürüm</td><td>v1.0 ile v1.1 karşılaştırması</td></tr>
<tr><td>Tarih</td><td>8 Aralık 2026</td></tr>
</table>

## 1. Amaç

Bu rapor v1.0'dan v1.1'e geçerken iki soruyu cevaplar:
- **Retest:** Düzeltilen her hata gerçekten düzeldi mi?
- **Regresyon:** Düzeltmeler ve CR-01 Deneme Alanı, önceden çalışan bir şeyi bozdu mu?

İkisi ayrı bölümlerde verilir.

| Sürüm | Commit | Kayıt |
|---|---|---|
| v1.0 | 4cd4133, etiket v1.0 | `05_Dynamic_Testing/sonuclar/v1.0/`, `elle_sonuclar_v1.0.yaml` |
| v1.1 | uygulama kodu cc44918, etiket v1.1 | `05_Dynamic_Testing/sonuclar/v1.1/`, `elle_sonuclar_v1.1.yaml` |

İki sürümün sonuçları `02_Test_Planning/kaynak/yurutme_kaydi.yaml` dosyasında ayrı satırlar olarak durur. Test_Cases.xlsx ve Traceability_Matrix.xlsx bu kayıttan üretilir. Ham çalışma notları `07_Defect_Management/kaynak/regresyon_kaydi.md` dosyasındadır.

## 2. v1.0'dan sonra giren değişiklikler

| PR | Değişiklik | Etkilenen yer |
|---|---|---|
| #30, #31 | CR-01 Deneme Alanı: backend ve arayüz | Yeni uç noktalar ve sayfa, şema editörü, nginx gövde sınırı |
| #32, #33 | BUG-06 ve BUG-05 düzeltmeleri | Kod üretici, README ve Dockerfile şablonları |
| #36, #38 | BUG-07 ve BUG-08 düzeltmeleri | nginx yapılandırması |
| #40 | İyileştirmeler: hata yönetimi (Y-31), araçlar, belgeler | errors.py, tools/ |
| #41, #42 | Arayüzün yeniden tasarımı ve kullanılabilirlik düzeltmeleri | Bütün arayüz sayfaları, üretilen README |
| #46 | Üretilen README'de kurulum anlatımı | README şablonu |
| #48, #49, #50 | OpenRouter seçeneği, katalog güncellemesi | Deneme Alanı, kod üretici, katalog verisi |
| #43, #52 | Karmaşıklık düzeltmeleri | Kod üretici, Deneme Alanı yönlendiricisi |
| #54 | BUG-09 düzeltmesi | API imajı |

## 3. Retest

Her hata için hatayı ilk gösteren test v1.1'de yeniden çalıştırıldı.

| Hata | Issue | Test | İlk sonuç | v1.1 | Kanıt |
|---|---|---|---|---|---|
| BUG-05 | #21 | TC-ST-20 | Fail, v1.0: yerel şablonda CUDA'lı torch, disk doldu | Pass | Üç şablon derlendi; yerel imajda torch 2.15.0+cpu, nvidia paketi 0. `docker_build_*_v1.1.txt` |
| BUG-06 | #24 | TC-SEC-05 ve TC-UT-68 | Hata geliştirme sırasında görüldü; birim testi düzeltmeden önce Fail | Pass | TC-SEC-05 güçlendirildi: 9 XSS yükünün hepsinde tek mermaid diyagramı çiziliyor |
| BUG-07 | #35 | TC-ST-09 | Fail, aday 7e4374b: 13 MiB istekte text/html 413 | Pass | `br13_nginx_govde_siniri_v1.1.txt` |
| BUG-08 | #37 | TC-IT-30 | Fail, aday 7311826: yeniden başlatma sonrası nginx 502 | Pass | `bug08_yeniden_uretim.txt`, `bug08_duzeltme_sonrasi.txt` |
| BUG-09 | #53 | TC-ST-23 | Fail, d3ad6f5: yeni konteynerde ilk kurulum 103 sn | Pass | Sıfırdan başlatılan konteynerde iki Deneme Alanı testi 9 sn'de geçti |

Beş hatanın hepsi retest'i geçti ve GitHub'da Closed durumunda. BUG-01 ile BUG-04 v1.0 yayımlanmadan önce düzeltilip kapatıldı. Onların testleri olan TC-ST-13 ve TC-ST-14 aşağıdaki regresyon seçiminde yer alıyor.

## 4. Regresyon

Seçim ölçütü: v1.0'da var olan ve değişikliklerden etkilenebilecek her alandan en az bir test.

<table class="t">
<thead><tr><th class="id">Test</th><th>Gereksinim</th><th>Neden seçildi</th><th>v1.0</th><th>v1.1</th></tr></thead>
<tbody>
<tr><td class="id">TC-IT-03</td><td>FR-04</td><td>Belirteçli yollara deneme uç noktaları eklendi; geçersiz belirteçte aynı 404 korunmalı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-SEC-01</td><td>FR-04, NFR-12</td><td>Belirteç tahmini ve değiştirilmiş belirteç yeni yollarda da 404 vermeli.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-SEC-02</td><td>NFR-12</td><td>Yeni uç noktalar ve nginx değişiklikleri belirteci loglara sızdırmamalı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-UT-54</td><td>NFR-12</td><td>nginx yapılandırması üç kez değişti; logdaki maskeleme korunmalı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-IT-05</td><td>FR-08, FR-09, FR-13</td><td>Şema editörü değişti; bileşen seçimi ve sürüm oluşturma bozulmamalı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-IT-07</td><td>FR-08, FR-11</td><td>Deneme uygunluğu doğrulamayı yeniden çalıştırıyor; bulgu ve durum hesabı aynı kalmalı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-ST-01</td><td>FR-05, FR-19, FR-06, FR-23</td><td>Yeni arayüzde şablonla proje açma ve bağlantıyla geri dönme.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-ST-02</td><td>FR-08, FR-11, FR-12</td><td>Yeni bileşen panelinde Kritik bulgu ve uyumlu alternatif.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-ST-03</td><td>FR-10, BR-04, BR-06</td><td>Parametre paneli yeniden düzenlendi; sınır ihlali kaydedilmemeli.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-UT-65</td><td>FR-14</td><td>Kod üretici birkaç kez değişti; tam 8 dosya üretilmeli.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-UT-66</td><td>FR-14</td><td>BUG-05 ve OpenRouter requirements listesini etkiliyor; sıralama ve tekrar kuralı korunmalı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-UT-67</td><td>FR-14, NFR-04</td><td>OpenRouter .env.example'a yeni değişken ekledi; değerler boş kalmalı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-UT-68</td><td>FR-14, FR-15</td><td>README şablonu dört kez değişti; tek mermaid bloğu kuralı korunmalı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-UT-70</td><td>NFR-03, FR-14</td><td>Üretilen components.py OpenRouter için değişti; 30 şemada kod derlenmeli.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-UT-72</td><td>NFR-05, FR-14</td><td>Yeni şablon değişkenleri belirlenimciliği bozmamalı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-IT-17</td><td>FR-14, BR-07</td><td>Kod üretimi ve 409 davranışı yeni hata kodlarından etkilenmemeli.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-IT-19</td><td>FR-16, FR-14</td><td>ZIP indirme ve dosya adı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-ST-05</td><td>FR-14, FR-15, FR-16</td><td>Yeni kod önizleme ekranından üretim, önizleme ve ZIP.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-ST-15</td><td>FR-14, FR-15, FR-16</td><td>Dosya ağacı ve kod alanı yeniden tasarlandı; renklendirme ve diyagram çizilmeli.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-ST-16</td><td>BR-07, FR-14</td><td>Kritik bulgu varken Kod Üret yeni arayüzde de devre dışı olmalı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-ST-17</td><td>FR-19</td><td>Şablon onayında Vazgeç'e basınca istek gitmemeli; şablon paneli taşındı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-ST-19</td><td>FR-17, FR-18, FR-03</td><td>Yönetici ekranları yeniden tasarlandı; doğrulama ve pasifleştirme mesajları görünmeli.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-ST-21</td><td>FR-05, FR-23</td><td>Proje bağlantısı penceresi ve Kopyala düğmesi.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-SEC-04</td><td>NFR-07</td><td>Yeni multipart uç noktası eklendi; SQL injection ve XSS yükleri 5xx'e ya da sızıntıya yol açmamalı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-SEC-09</td><td>NFR-07, NFR-08</td><td>Yeni 502 ve 503 hataları ile Y-31; hata yanıtlarında yığın izi ve SQL olmamalı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-IT-14</td><td>BR-13, FR-22</td><td>JSON içe aktarma; nginx gövde sınırı değişti.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-IT-15</td><td>BR-13, NFR-08</td><td>1 MiB sınırı uygulamada kalmalı, nginx 12m olsa da 413 FILE_TOO_LARGE dönmeli.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-ST-09</td><td>BR-13</td><td>nginx üzerinden içe aktarma; 1 MiB ile 13 MiB arası boyutlar.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-IT-29</td><td>NFR-08</td><td>Yeni hata kodları eklendi; 401-423 yanıtları aynı gövdeyi korumalı.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-ST-13</td><td>FR-07</td><td>Tanıtım ekranı yeniden tasarlandı; 7 aşama ve açıklama paneli çalışmalı. BUG-01'in testi.</td><td>Pass</td><td>Pass</td></tr>
<tr><td class="id">TC-ST-14</td><td>FR-08, FR-09</td><td>Şema editörü düğümleri ve rozetleri yeni tasarımda doğru görünmeli. BUG-01'in testi.</td><td>Pass</td><td>Pass</td></tr>
</tbody>
</table>

31 regresyon testinin hepsi iki sürümde de Pass. Bu testlerde regresyon görülmedi. v1.0 sütunu v1.0 etiketindeki çalıştırmadır. v1.1 sütunu son çalıştırmadır; uygulama kodu cc44918.

## 5. Tam paket karşılaştırması

Regresyon seçiminin yanında bütün paket iki sürümde çalıştırıldı.

| Durum | v1.0, 157 test case | v1.1, 172 test case |
|---|---|---|
| Pass | 155 | 172 |
| Fail | 1, TC-ST-20 | 0 |
| Blocked | 0 | 0 |
| Not Run | 1, TC-US-01 | 0 |

| Ölçü | v1.0 | v1.1 |
|---|---|---|
| Birim ve entegrasyon pytest çalıştırması | 311 geçti | 352 geçti |
| Sistem pytest çalıştırması | 21 geçti | 24 geçti |
| Kapsam, statement | %97,7 | %97,0 |
| Kapsam, branch | %91,1 | %91,0 |
| Karmaşıklığı 10 veya altında olan blok | 190/191 | 292/292 |
| Yük testi p95: şema kaydı, kod üretimi, indirme | 33, 52, 30 ms | 33, 64, 36 ms |

v1.1'de 15 yeni test case var: CR-01 için 14, BUG-05 için 1. Bunlar regresyon değil, yeni testtir ve hepsi Pass.

## 6. Yeni hatalar

v1.0'dan sonra yapılan testlerde üç yeni hata bulundu:

| Hata | Nasıl bulundu | Kök neden v1.0'da var mıydı | Durum |
|---|---|---|---|
| BUG-07 | BR-13 regresyonunda 13 MiB istek denenince | Evet, eşik 2 MB idi | Düzeltildi, retest Pass |
| BUG-08 | TC-IT-30 api ve db'yi yeniden başlatınca IP adresleri yer değiştirdi | Evet | Düzeltildi, retest Pass |
| BUG-09 | TC-ST-23 yeni başlatılan konteynerde | CR-01 ile geldi | Düzeltildi, retest Pass |

Üçü de ortama bağlı hatalardı ve birim testlerinde görünmüyordu. BUG-08 v1.0'daki çalıştırmada geçmişti, çünkü api aynı adresi geri almıştı. Tek bir başarılı çalıştırma her koşulu kanıtlamaz; hata, aynı testin farklı bir koşulda tekrar çalıştırılmasıyla ortaya çıktı.

## 7. Kalan riskler

- **Gerçek sağlayıcılar.** Deneme Alanı ve üretilen kodun dış sağlayıcılarla çalışması otomatik testlerde sahte sağlayıcıyla denendi. Gerçek OpenAI, Cohere, Anthropic ve OpenRouter yanıtlarının biçimi değişirse bu testler bunu yakalamaz.
- **Yerel modeller.** Yerel model içeren şablonun imajı derleniyor; ama Ollama ve HuggingFace modelleriyle uçtan uca soru cevap otomatik olarak denenmedi.
- **Kullanılabilirlik.** Oturumlar tanımlı profillerle simüle edilmiş katılımcılarla yapıldı; gerçek kullanıcılarla sonuçlar farklı olabilir.
- **Yük.** Yük testi 20 eşzamanlı kullanıcıyla yapıldı; daha yüksek yük ölçülmedi.
- **Bakım durumu.** `langchain-community` paketi bakımdan kalkıyor; sürümler sabit olduğu için şu an etkisi yok.

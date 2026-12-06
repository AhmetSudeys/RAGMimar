# Test verisi

Bu klasörde RAGMimar testlerinde kullanılan test verisi tanımları ve örnek dosyalar bulunur. Bütün veriler sentetiktir. Gerçek kişisel veri, gerçek parola veya gerçek API anahtarı yoktur.

## Veri setleri

| Dosya veya klasör | Amacı | Kullanan testler |
|---|---|---|
| `kunye_ornekleri.json` | FR-05 künye alanları için geçerli ve geçersiz örnekler. Geçersiz örneklerin her biri geçerli künyenin tek bir alanını bozar, böylece hata tek bir alana bağlanır. | TC-UT-59, TC-UT-60, TC-UT-61, TC-IT-01, TC-IT-02, TC-ST-21 |
| `guvenlik_yukleri.json` | NFR-07 için 20 yük: 11 SQL injection, 9 XSS. | TC-SEC-04, TC-SEC-05 |
| `json_ice_aktarma/gecerli.json` | FR-21 biçiminde geçerli dışa aktarma dosyası. Türkçe – Tamamen Yerel şablonunun bileşenleri, dil tr, gizlilik yüksek. | TC-IT-14, TC-ST-08, UAT-04 |
| `json_ice_aktarma/bozuk.json` | JSON sözdizimi bozuk dosya. N4 düğümünden sonrası kesik, nesne kapanmıyor. Beklenen mesaj "Dosya geçerli bir RAGMimar şeması değil" ve hatanın satırı. | TC-UT-64, TC-IT-15, TC-ST-09, UAT-04 |
| `json_ice_aktarma/format_v2.json` | `format_version` değeri 2 olan, diğer her şeyi geçerli dosya. | TC-UT-64, TC-IT-15 |
| `json_ice_aktarma/bilinmeyen_bilesen.json` | N3 bileşeni katalogda olmayan dosya (`component_id` 999). Beklenen hata N3 düğümünü ve bileşen kimliğini gösterir. | TC-UT-64, TC-IT-15, TC-ST-09, UAT-04 |
| `nfr03_sema_seti.md` | NFR-03, NFR-04 ve NFR-05 için 30 şemanın seçim kuralları. Şemalar dosya olarak saklanmaz, test bu kurallarla üretir. | TC-UT-70, TC-UT-71, TC-UT-72, TC-SEC-06 |

## Notlar

- **Bileşen kimlikleri:** `json_ice_aktarma` dosyalarındaki `component_id` değerleri, boş veritabanına `python -m app.cli seed` ile yüklenen kataloğun kimlikleridir (`app/seed/catalog.json` sırası, 1..28). Seed sırası deterministik olduğu için kimlikler her kurulumda aynı çıkar. `bilinmeyen_bilesen.json` içindeki N3 kimliği 999'dur; katalogda yoktur.
- **Dosya biçimi:** JSON dosyaları GELISTIRME.md Y-14'e göre yazılmıştır: sabit anahtar sırası, 2 boşluk girinti, Türkçe karakterler kaçışsız, UTF-8, sonda tek satır sonu. Alan adları (`project`, `schema`, `nodes`, `params`, `component_id`, `component_name`) bir öneridir. JSON dışa ve içe aktarma kodu (P09) farklı bir yapı seçerse bu dosyalar o yapıya göre güncellenir.
- **Uzunluk sınırındaki metinler:** `kunye_ornekleri.json` içinde `{"uretim": "a", "uzunluk": 50}` biçimindeki değerler test sırasında o uzunlukta metne çevrilir. Böylece dosya okunur kalır.
- **Güvenlik yükleri:** Yükler künyenin `name` alanına sığmazsa veya `description` alanı için 50 karakterden kısaysa test, yükün sonuna sabit bir dolgu metni ekler. Yükün kendisi değiştirilmez. Güvenlik testleri yalnızca ekibin kendi yerel ortamında veya kendi sunucusunda çalıştırılır.
- **1 MiB'yi aşan dosyalar repoya konmaz.** BR-13 sınır testinde (TC-IT-16) kullanılan 1.048.576 ve 1.048.577 baytlık dosyalar test sırasında geçerli JSON'un sonuna boşluk eklenerek bellekte veya geçici klasörde üretilir.
- **Yük testi verisi:** NFR-01 ve NFR-02 için 100 bileşen ve 100 proje yalnızca test ortamına yüklenir. Bileşenler `python -m app.cli seed --perf` komutuyla, projeler Locust senaryosunun başlangıç adımıyla oluşturulur. Bu veriler repoda saklanmaz.
- **Yönetici bilgisi:** Testlerde kullanılan yönetici e-postası ve parolası ortam değişkeninden okunur, repoya yazılmaz.

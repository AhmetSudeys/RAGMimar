# Statik Analiz Raporu

<table class="kunye">
<tr><td>Ders</td><td>Yazılım Doğrulama ve Geçerleme</td></tr>
<tr><td>Proje</td><td>RAGMimar</td></tr>
<tr><td>Hazırlayanlar</td><td>Ahmet Sudeys Soylu, Hakan İslam Özdoğan</td></tr>
<tr><td>Sürüm</td><td>v1.0 ve v1.1</td></tr>
<tr><td>Tarih</td><td>8 Aralık 2026</td></tr>
</table>

## 1. Amaç ve kapsam

Bu rapor RAGMimar'ın kaynak kodunu çalıştırmadan inceleyen araçların sonuçlarını, bulunan sorunları, düzeltmeleri ve düzeltme öncesi ile sonrası arasındaki farkı anlatır.

Ölçülen kod:
- Backend: `03_Application/src/backend/app`. Ruff ayrıca `03_Application/tests` klasörünü de tarar.
- Frontend: `03_Application/src/frontend/src`.
- Bağımlılıklar: Python `requirements.txt` ve npm `package-lock.json`.

Üç ölçüm aynı betik ve aynı ayarlarla yapıldı:

| Ölçüm | Kod | Ne zaman |
|---|---|---|
| v1.0 | v1.0 etiketi, 4cd4133 | 7 Aralık 2026 |
| p18-sonra | v1.0'daki bulgunun düzeltilmesinden sonra | 7 Aralık 2026 |
| v1.1 | v1.1 son kodu, 4023694; uygulama kodu cc44918 ile aynı | 8 Aralık 2026 |

Betik `tools/statik_analiz.sh`, ölçülecek commit'i ayrı bir çalışma ağacına çıkarıp araçları sabit ayarlarla çalıştırır. Ham çıktılar `04_Static_Verification/ham/<ölçüm>/` klasörlerinde, otomatik özetler `04_Static_Verification/kaynak/statik_ozet_<ölçüm>.md` dosyalarındadır.

## 2. Araçlar ve ayarlar

| Araç | Sürüm | Ne ölçer | Ayar |
|---|---|---|---|
| Ruff | 0.17.6 | Kod kokusu, hata kalıpları, import düzeni, güvenlik kuralları | `pyproject.toml`: E, F, I, B, UP, S, C90 kuralları, satır 120, karmaşıklık sınırı 10. Ek tarama: yalnızca uygulama kodunda bütün S ve C90 kuralları |
| Radon | 6.0.1 | Cyclomatic complexity, bakım yapılabilirlik endeksi, satır sayıları | `cc -s -a`, `mi -s`, `raw -s` |
| ESLint | 10.16.0 | Frontend kod kokuları | Repodaki `eslint.config.js` |
| jscpd | 4.0.5 | Kod tekrarı | `--min-tokens 50` |
| pip-audit | 2.9.0 | Python bağımlılıklarındaki bilinen açıklar | `requirements.txt` |
| npm audit | npm 11.20.0 | npm bağımlılıklarındaki bilinen açıklar | `package-lock.json` |
| gitleaks | 8.30.1 | Depoda ve üretilen kodda gizli değer | CI'daki `guvenlik.yml` |

Ruff ve Radon eşikleri ayrıca her push ve PR'da CI'da denetlenir: `tools/kalite_kontrol.py karmasiklik` fonksiyonların en az %95'inin karmaşıklığını 10 veya altında, Ruff bulgusunu 0 ister.

## 3. Ölçüm sonuçları

| Ölçüt | v1.0 | p18-sonra | v1.1 |
|---|---|---|---|
| LOC, backend app | 3000 | 3010 | 3904 |
| LLOC ve SLOC | 2052, 2039 | 2057, 2043 | 2715, 2652 |
| Yorum satırı | 52 | 52 | 70 |
| Fonksiyon ve metot sayısı | 191 | 193 | 258 |
| Ortalama cyclomatic complexity | 3,01 | 2,97 | 3,04 |
| En yüksek karmaşıklık | 18, `generate` | 10, `_yapi_hatalari` | 10, dört fonksiyon |
| Karmaşıklığı 10'u aşan fonksiyon | 1 | 0 | 0 |
| 10 veya altında olan oran | %99,5 | %100 | %100 |
| Bakım yapılabilirlik endeksi, dosya dağılımı | A 34 | A 34 | A 41 |
| Ortalama bakım yapılabilirlik endeksi | 72,9 | 72,9 | 71,2 |
| Ruff bulgusu, repo ayarları | 0 | 0 | 0 |
| Ruff ek güvenlik ve karmaşıklık taraması | 0 | 0 | 0 |
| ESLint bulgusu | 0 | 0 | 0 |
| Kod tekrarı, backend | %0,00 | %0,00 | %0,00 |
| Kod tekrarı, frontend | %0,34, 15 satır | %0,34, 15 satır | %0,29, 15 satır |
| Python bağımlılık açığı | 0 | 0 | 0, 93 paket |
| npm bağımlılık açığı | 0 | 0 | 0 |

Kod v1.0'dan v1.1'e yaklaşık %30 büyüdü: 904 satır, 67 fonksiyon. Büyümenin çoğu CR-01 Deneme Alanı'ndan geldi; `services/deneme/` klasörü v1.0'da yoktu. Buna rağmen ortalama karmaşıklık 3 civarında kaldı ve 10'u aşan fonksiyon yok.

Bakım yapılabilirlik endeksi en düşük dosya iki sürümde de `services/rules.py`, 33,8 ile. Endeks yine A bandında; dosya kural motorunun bütün kurallarını içerdiği için uzun. Her kural ayrı bir saf fonksiyondur ve birim testleriyle tek tek denenir.

## 4. Bulgular ve öncelikler

| No | Ölçüm | Araç | Yer | Bulgu | Öncelik | Karar |
|---|---|---|---|---|---|---|
| S-01 | v1.0 | Radon | `codegen/generator.py` `generate` | Karmaşıklık 18. Zorunlu düğüm denetimi, düğüm sözlükleri, paketler ve şablon bağlamı tek fonksiyonda | Yüksek: NFR-10 sınırını aşan tek fonksiyon; FR-14'ün çekirdeği | Düzeltildi |
| S-02 | v1.0 | jscpd | `RagAkisi.tsx` ve `editor/SemaAkisi.tsx` | İki akış diyagramında 15 satırlık tekrar | Düşük: tekrar oranı %0,34; iki diyagram farklı ekranlarda farklı davranır | Gerekçesiyle bırakıldı |
| S-03 | v1.0 | Radon | `services/json_io.py` `_yapi_hatalari` | Karmaşıklık 10, sınırda | Düşük: sınırı aşmıyor; her dal ayrı bir içe aktarma kuralı ve TC-IT-15 ile test ediliyor | Bırakıldı, izlendi |
| S-04 | v1.1 öncesi | Radon | `routers/deneme.py` `_anahtar_hatalari` | Karmaşıklık 15. OpenRouter seçeneği eklenince JSON çözümleme, seçenek bulma ve eksik anahtar listesi tek fonksiyonda | Orta: eşiği aşıyordu | Düzeltildi |
| S-05 | v1.1 öncesi | Radon | `codegen/generator.py` `_baglam` | Karmaşıklık 13. README için yerel model ve OpenRouter bağlamı eklenince yükseldi | Orta: eşiği aşıyordu | Düzeltildi |
| S-06 | v1.1 öncesi | Ruff | `tools/` betikleri | 18 bulgu: import sırası, uzun satırlar, gerekçesiz güvenlik kuralı ihlalleri; araç betikleri Ruff ayarının dışındaydı | Düşük: uygulama kodu değil, ama aynı kalite kurallarına girmeliydi | Düzeltildi |

S-04 ve S-05 CI eşiğini bozmuyordu, çünkü eşik %95'tir ve oran %99'un üstünde kaldı. Yine de v1.0'da ulaşılan %100'ü korumak için düzeltildiler.

## 5. Düzeltmeler

**S-01, p18-sonra.** `generate` iki yardımcıya bölündü:
- `_dugumleri_kur`: zorunlu düğümleri denetler, kayıtları şablon sözlüğüne çevirir, pip paketini ekler.
- `_baglam`: şablon değişkenlerini kurar.

`generate` yalnızca bu ikisini çağırıp 8 şablonu işler. Davranış değişmedi:
- Birim ve entegrasyon testleri 311/311 geçti.
- 30 şemadan üretilen bütün dosyaların SHA-256 özeti v1.0 ile aynı kaldı.

**S-04, PR #52.** `_anahtar_hatalari`'nın içinden iki yardımcı çıkarıldı:
- `_anahtar_sozlugu`: gelen JSON'u ad ve değer sözlüğüne çevirir.
- `_eksikler`: boş anahtar adlarını listeler.

**S-05, PR #43 ve PR #52.** `_baglam`'dan iki yardımcı ayrıldı:
- `_yerel_modeller`: README'deki yerel model bölümü için bağlam.
- `_openrouter`: OpenRouter bağlamı.

**S-06, PR #40.** `tools/ruff.toml` eklendi; kurallar backend ile aynı. Bulgular tek tek düzeltildi. Yalnızca kendi ürettiğimiz XML dosyalarını okuyan iki satıra ve sabit komut çalıştıran betiklere gerekçeli istisna yazıldı. CI artık `tools/` klasörünü de tarıyor.

Düzeltmelerden sonra davranışın değişmediği birim testleriyle doğrulandı: PR #52 sonrasında 273/273. Kod üretici çıktılarının aynı kaldığı TC-UT-72 ve TC-UT-70 ile ayrıca kontrol edildi.

## 6. Önce ve sonra

| Ölçüt | Önce | Sonra | Aynı araç ve ayar |
|---|---|---|---|
| `generate` karmaşıklığı | 18, v1.0 | 2, p18-sonra | Radon `cc -s -a` |
| `_anahtar_hatalari` karmaşıklığı | 15, PR #52 öncesi | 10, v1.1 | Radon `cc -s -a` |
| `_baglam` karmaşıklığı | 13, PR #52 öncesi | 10, v1.1 | Radon `cc -s -a` |
| 10'u aşan fonksiyon | 1, v1.0 | 0, v1.1 | Radon |
| `tools/` Ruff bulgusu | 18 | 0 | Ruff 0.17.6 |
| Ruff bulgusu, uygulama ve testler | 0 | 0 | Ruff 0.17.6 |
| Bağımlılık açığı | 0 | 0 | pip-audit 2.9.0, npm audit |

v1.1 öncesi değerler PR #52 açıklamasında ve `tools/kalite_kontrol.py karmasiklik` çıktısında kayıtlıdır; tablodaki sonrası değerleri `ham/v1.1/radon_cc.json` dosyasından alındı.

## 7. Güvenlik bulguları

- **Ruff güvenlik kuralları:** Ruff'ın S kuralları, Bandit'in karşılığı olarak, iki ölçümde de uygulama kodunda 0 bulgu verdi.
- **Gerekçeli istisnalar:** Uygulama kodunda beş satırda kural istisnası var, her birinin gerekçesi satırda yazılı:

| Yer | Kural | Gerekçe |
|---|---|---|
| `codegen/generator.py:33` | S701, Jinja2 autoescape kapalı | Şablonlar HTML değil Python, YAML ve Markdown üretir; HTML kaçışı üretilen kodu bozar. Üretilen dosyalar tarayıcıda HTML olarak gösterilmez. |
| `main.py:65` | BLE001, geniş istisna | Zamanlayıcı iş parçacığı beklenmeyen bir hatayla ölmemeli; hata loglanır. |
| `routers/deneme.py:123` | B008, varsayılan değerde çağrı | FastAPI'nin `File(...)` tanımlama biçimi. |
| `services/deneme/oturumlar.py:94` | BLE001 | Sağlayıcı hatasının mesajı anahtar içerebileceği için yalnızca hata türü loglanır (NFR-13). |
| `services/deneme/saglayicilar.py:195` | BLE001 | Sağlayıcı kütüphanelerinin hata türleri çok çeşitli; hepsi kullanıcıya tek bir anlaşılır mesaja çevrilir. |

  Ayrıca Alembic göç dosyalarında satır uzunluğu kuralı uygulanmaz, çünkü bu dosyalar otomatik üretilir.
- **Bağımlılıklar:** pip-audit 93 Python paketinde, npm audit bütün npm paketlerinde bilinen bir açık bulmadı.
- **Gizli değer:** gitleaks depo geçmişinde ve 30 şemadan üretilen pakette gizli değer bulmadı (TC-SEC-06).

## 8. Değerlendirme

- Ölçülen bütün ölçütler hedefin içinde: Ruff 0, ESLint 0, karmaşıklığı 10'u aşan fonksiyon 0, bakım yapılabilirlik bütün dosyalarda A, kod tekrarı %0,3'ün altında, bilinen bağımlılık açığı 0.
- En değerli bulgular kod büyürken ortaya çıkan karmaşıklık artışlarıydı: S-01, S-04, S-05. Eşik CI'da denetlendiği ve ölçüm her sürümde aynı betikle tekrarlandığı için bu artışlar fark edildi ve küçük kaldı.
- Statik analiz çalışma zamanı hatalarını göstermez: BUG-05, BUG-07, BUG-08 ve BUG-09 ortamla ilgiliydi ve testlerle bulundu.

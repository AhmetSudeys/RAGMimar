# Statik analiz bulguları: v1.0

RAGMimar

Hazırlayanlar: Ahmet Sudeys Soylu, Hakan İslam Özdoğan

Sürüm: v1.0, 7 Aralık 2026

Ölçüm `sh tools/statik_analiz.sh v1.0` ile yapıldı; özet `statik_ozet_v1.0.md`, ham çıktılar `../ham/v1.0/` altındadır. Düzeltmeden sonra aynı betik ve aynı ayarlarla `sh tools/statik_analiz.sh HEAD p18-sonra` çalıştırıldı (`statik_ozet_p18-sonra.md`).

## Bulgular

| No | Araç | Dosya ve satır | Açıklama | Öncelik ve gerekçe | Karar |
|---|---|---|---|---|---|
| S-01 | Radon cc | `03_Application/src/backend/app/codegen/generator.py:71` `generate` | Karmaşıklık 18, rank C. Zorunlu düğüm denetimi, düğüm sözlüklerinin kurulması, paket ekleme ve şablon bağlamı tek fonksiyonda. | Yüksek: NFR-10'daki 10 sınırını aşan tek fonksiyon. Kod üretici FR-14'ün çekirdeği; okunması ve test edilmesi zor. | Düzeltildi |
| S-02 | jscpd | `src/frontend/src/components/RagAkisi.tsx:14-37` ve `editor/SemaAkisi.tsx:30-56` | İki React Flow diyagramında düğüm ve kenar tanımında 2 tekrar, toplam 15 satır (frontend'in %0,34'ü). | Düşük: tekrar oranı çok düşük; iki diyagram farklı ekranlarda farklı davranıyor (tanıtım ve editör), ortaklaştırmak bileşenleri birbirine bağlar. | Gerekçesiyle bırakıldı |
| S-03 | Radon cc | `services/json_io.py` `_yapi_hatalari` | Karmaşıklık 10, sınırda. İçe aktarma dosyasının alanlarını tek tek denetliyor. | Düşük: sınırı aşmıyor; her dal ayrı bir içe aktarma kuralı ve TC-IT-15 ile test ediliyor. | Bırakıldı, v1.1 ölçümünde izlenecek |

Diğer araçlar bulgu vermedi: Ruff 0 (repo ayarları ve ek S ile C90 taraması), ESLint 0, pip-audit 0, npm audit 0, bakım yapılabilirlik endeksinde bütün dosyalar A.

## S-01 düzeltmesi

Commit: "generate sadeleştirildi: düğüm kurma ve şablon bağlamı ayrı fonksiyonlara alındı". `generate` iki yardımcıya bölündü:

- `_dugumleri_kur`: zorunlu düğümleri denetler, her kaydı şablonların kullandığı sözlüğe çevirir ve pip paketini ekler.
- `_baglam`: dolu düğümler, ortam değişkenleri, arama türü, akış listeleri ve requirements gibi şablon değişkenlerini kurar.
- `generate`: yalnızca bu ikisini çağırıp 8 şablonu işler.

Davranış değişmedi: birim ve entegrasyon testleri 311/311 geçti; NFR-03'teki 30 şemadan üretilen bütün dosyaların SHA-256 özeti v1.0 ile aynı (`f755d621b2d6...`).

## Önce ve sonra

| Ölçüt | v1.0 (önce) | p18-sonra |
|---|---|---|
| `generate` karmaşıklığı | 18 (C) | 2 (A) |
| Yeni yardımcılar | yok | `_baglam` 9 (B), `_dugumleri_kur` 6 (B) |
| En yüksek karmaşıklık | 18 | 10 |
| Karmaşıklığı 10'u aşan fonksiyon | 1 | 0 |
| 10 veya altında olan fonksiyon oranı | %99,5 (190/191) | %100 (193/193) |
| Ortalama karmaşıklık | 3,01 | 2,97 |
| LOC, LLOC | 3000, 2052 | 3010, 2057 |
| Ruff, ESLint, pip-audit, npm audit | 0, 0, 0, 0 | 0, 0, 0, 0 |
| Kod tekrarı backend, frontend | %0,00, %0,34 | %0,00, %0,34 |

Ayarlar: radon 6.0.1 `cc -s -a`, Ruff 0.17.6 `pyproject.toml` ayarları, jscpd 4.0.5 `--min-tokens 50`, pip-audit 2.9.0, ESLint repo ayarları.

# Statik analiz özeti: p18-sonra

RAGMimar

Sürüm: p18-sonra (2baea79), tarih: 2026-12-07T10:18:00Z

Kapsam: Ruff `03_Application/src/backend` ve `tests`; Radon ve jscpd backend `app`; ESLint ve jscpd frontend `src`. Ham çıktılar `04_Static_Verification/ham/p18-sonra/` altındadır.

| Ölçüt | Değer |
|---|---|
| LOC, LLOC, SLOC, yorum satırı (backend app) | 3010, 2057, 2043, 52 |
| Fonksiyon ve metot sayısı | 193 |
| Ortalama karmaşıklık (radon cc) | 2.97 |
| En yüksek karmaşıklık | 10 (services/json_io.py::_yapi_hatalari) |
| Karmaşıklığı 10'u aşan fonksiyon | 0 (%100.0'i 10 veya altında) |
| Bakım yapılabilirlik endeksi dağılımı (radon mi, dosya) | A 34, B 0, C 0 |
| Ruff bulgu sayısı (repo ayarları) | 0 |
| Ruff güvenlik (S) ve karmaşıklık (C90) ek taraması | 0 (yok) |
| ESLint bulgu sayısı | 0 |
| Kod tekrarı, backend (jscpd) | %0.00 (0 tekrar, 0/3499 satır) |
| Kod tekrarı, frontend (jscpd) | %0.34 (2 tekrar, 15/4455 satır) |
| Bağımlılık açığı, Python (pip-audit) | 0 |
| Bağımlılık açığı, npm (npm audit) | toplam 0 (kritik 0, yüksek 0, orta 0, düşük 0) |

## En karmaşık 5 fonksiyon

| Dosya | Fonksiyon | Karmaşıklık |
|---|---|---|
| services/json_io.py | _yapi_hatalari | 10 |
| codegen/generator.py | _baglam | 9 |
| services/json_io.py | parse_import | 9 |
| services/kunye.py | _formatlar | 9 |
| routers/schema.py | alternatifler | 8 |

## En sık kurallar

Ruff: bulgu yok

ESLint: bulgu yok

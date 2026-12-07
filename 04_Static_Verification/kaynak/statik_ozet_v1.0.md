# Statik analiz özeti: v1.0

RAGMimar

Sürüm: v1.0 (4cd4133), tarih: 2026-12-07T10:12:43Z

Kapsam: Ruff `03_Application/src/backend` ve `tests`; Radon ve jscpd backend `app`; ESLint ve jscpd frontend `src`. Ham çıktılar `04_Static_Verification/ham/v1.0/` altındadır.

| Ölçüt | Değer |
|---|---|
| LOC, LLOC, SLOC, yorum satırı (backend app) | 3000, 2052, 2039, 52 |
| Fonksiyon ve metot sayısı | 191 |
| Ortalama karmaşıklık (radon cc) | 3.01 |
| En yüksek karmaşıklık | 18 (codegen/generator.py::generate) |
| Karmaşıklığı 10'u aşan fonksiyon | 1 (%99.5'i 10 veya altında) |
| Bakım yapılabilirlik endeksi dağılımı (radon mi, dosya) | A 34, B 0, C 0 |
| Ruff bulgu sayısı (repo ayarları) | 0 |
| Ruff güvenlik (S) ve karmaşıklık (C90) ek taraması | 0 (yok) |
| ESLint bulgu sayısı | 0 |
| Kod tekrarı, backend (jscpd) | %0.00 (0 tekrar, 0/3489 satır) |
| Kod tekrarı, frontend (jscpd) | %0.34 (2 tekrar, 15/4455 satır) |
| Bağımlılık açığı, Python (pip-audit) | 0 |
| Bağımlılık açığı, npm (npm audit) | toplam 0 (kritik 0, yüksek 0, orta 0, düşük 0) |

## Karmaşıklığı 10'u aşan fonksiyonlar

| Dosya | Fonksiyon | Satır | Karmaşıklık |
|---|---|---|---|
| codegen/generator.py | generate | 71 | 18 |

## En karmaşık 5 fonksiyon

| Dosya | Fonksiyon | Karmaşıklık |
|---|---|---|
| codegen/generator.py | generate | 18 |
| services/json_io.py | _yapi_hatalari | 10 |
| services/json_io.py | parse_import | 9 |
| services/kunye.py | _formatlar | 9 |
| routers/schema.py | alternatifler | 8 |

## En sık kurallar

Ruff: bulgu yok

ESLint: bulgu yok

# Statik analiz özeti: v1.1

RAGMimar

Sürüm: v1.1 (4023694), tarih: 2026-12-08T14:38:46Z

Kapsam: Ruff `03_Application/src/backend` ve `tests`; Radon ve jscpd backend `app`; ESLint ve jscpd frontend `src`. Ham çıktılar `04_Static_Verification/ham/v1.1/` altındadır.

| Ölçüt | Değer |
|---|---|
| LOC, LLOC, SLOC, yorum satırı (backend app) | 3904, 2715, 2652, 70 |
| Fonksiyon ve metot sayısı | 258 |
| Ortalama karmaşıklık (radon cc) | 3.04 |
| En yüksek karmaşıklık | 10 (codegen/generator.py::_baglam) |
| Karmaşıklığı 10'u aşan fonksiyon | 0 (%100.0'i 10 veya altında) |
| Bakım yapılabilirlik endeksi dağılımı (radon mi, dosya) | A 41, B 0, C 0 |
| Ruff bulgu sayısı (repo ayarları) | 0 |
| Ruff güvenlik (S) ve karmaşıklık (C90) ek taraması | 0 (yok) |
| ESLint bulgu sayısı | 0 |
| Kod tekrarı, backend (jscpd) | %0.00 (0 tekrar, 0/4505 satır) |
| Kod tekrarı, frontend (jscpd) | %0.29 (2 tekrar, 15/5214 satır) |
| Bağımlılık açığı, Python (pip-audit) | 0 |
| Bağımlılık açığı, npm (npm audit) | toplam 0 (kritik 0, yüksek 0, orta 0, düşük 0) |

## En karmaşık 5 fonksiyon

| Dosya | Fonksiyon | Karmaşıklık |
|---|---|---|
| codegen/generator.py | _baglam | 10 |
| routers/deneme.py | _anahtar_hatalari | 10 |
| services/json_io.py | _yapi_hatalari | 10 |
| services/deneme/uygunluk.py | evaluate | 10 |
| services/json_io.py | parse_import | 9 |

## En sık kurallar

Ruff: bulgu yok

ESLint: bulgu yok

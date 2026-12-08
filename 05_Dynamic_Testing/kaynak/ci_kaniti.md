# CI çalışmaları kaydı

Bu dosya Unit_Test_Report'taki CI bölümünün ham kaydıdır. Veriler `gh run list` ve `gh run view` çıktılarından alındı, 8 Aralık 2026.

## İş akışları

| Dosya | Tetikleyici | İşler |
|---|---|---|
| `.github/workflows/backend.yml` | main ve `ci/**` dallarına push, PR, elle | Ruff, Radon, kalite eşikleri; birim ve entegrasyon testleri, kapsam ölçümü ve eşik kontrolü (PostgreSQL 16 servisiyle) |
| `.github/workflows/frontend.yml` | main ve `ci/**` dallarına push, PR | npm ci, ESLint, TypeScript tip kontrolü, derleme |
| `.github/workflows/guvenlik.yml` | main ve `ci/**` dallarına push, PR, elle | gitleaks ile depo taraması; 30 şemadan üretilen paketlerin gitleaks taraması |
| `.github/workflows/deploy.yml` | main'e push, elle | Kodu Oracle sunucusuna gönderip Docker Compose ile kurar, sağlık kontrolü yapar |
| `.github/workflows/performans.yml` | elle | Sunucuda NFR-01 ve NFR-02 yük testi, sonuçları artifact olarak yükler |

## Başarılı çalışma

| Alan | Değer |
|---|---|
| Çalışma | backend, https://github.com/AhmetSudeys/RAGMimar/actions/runs/48075962082 |
| Tarih | 8 Aralık 2026, 13:58 UTC |
| Tetikleyen | main'e push, commit cc44918 (PR #54 birleştirmesi) |
| Sonuç | success; "Statik analiz (Ruff, Radon)" ve "Birim ve entegrasyon testleri" işleri geçti |
| Çıktıdan | `351 passed, 35 deselected`; `TOTAL 2243 67 478 37 96%`; `Kapsam: statement %97.0 (hedef 80.0), branch %91.0 (hedef 70.0)`; `Radon: 292 blok, 0 tanesi 10 üstü, uygun oran %100.0`; `Ruff: 0 bulgu` |

## Başarısız çalışma

| Alan | Değer |
|---|---|
| Çalışma | backend, https://github.com/AhmetSudeys/RAGMimar/actions/runs/48066579419 |
| Tarih | 8 Aralık 2026, 13:06 UTC |
| Tetikleyen | `ci/kontrollu-basarisizlik` dalına push, commit 78acb7d |
| Tür | Kontrollü başarısızlık, açıkça etiketlendi |
| Sonuç | failure; "Birim ve entegrasyon testleri" işi kırmızı, "Statik analiz" işi yeşil |
| Çıktıdan | `FAILED tests/unit/test_kontrollu_basarisizlik.py::test_kontrollu_basarisizlik_binlik_ayirici - AssertionError: assert '1.000.000' == '1,000,000'`; `1 failed, 351 passed, 35 deselected` |

Dalda bilerek yanlış beklenen değer taşıyan tek bir birim testi var. `format_int(1_000_000)` doğru olarak `1.000.000` döner (Y-30); test `1,000,000` bekler. Testin docstring'i ve commit mesajı bunun kontrollü bir başarısızlık olduğunu yazar. Dal main'e birleştirilmedi. CI hatayı yakaladı, çalışmayı kırmızıya çevirdi ve hangi testin, hangi satırda, hangi değerle başarısız olduğunu gösterdi.

## Doğal başarısızlıklar

| Çalışma | Tarih | Neden | Nasıl çözüldü |
|---|---|---|---|
| deploy, https://github.com/AhmetSudeys/RAGMimar/actions/runs/47703551363 | 6 Aralık 2026, 21:23 UTC, commit 4cd4133 | Sunucu SSH anahtarı reddetti: `Permission denied (publickey,...)`. Kod sunucuya gönderilemedi. | Sunucudaki SSH anahtar ayarı düzeltildi; sonraki deploy çalışmalarının hepsi geçti. |
| backend ve guvenlik, PR #42 | 7 Aralık 2026, 19:19 UTC | GitHub Actions iş başlatmadı, sonuç `startup_failure`; aynı saatte elle tetiklenen iş de kuyrukta kaldı. Kodla ilgili değildi. | Yaklaşık 20 dakika sonra Actions kendiliğinden düzeldi; aynı commit'lerin sonraki çalışmaları geçti. |

## Sayılar

`gh run list` ile son çalışmalar: backend iş akışı 94 başarılı, 1 başarısız (kontrollü), 1 startup_failure; deploy iş akışı 22 başarılı, 1 başarısız.

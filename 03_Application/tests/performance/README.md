# Yük testleri (NFR-01, NFR-02)

Ölçüm sunucuda yapılır. Betik canlı UAT veritabanına dokunmaz: aynı imaj ve kaynak sınırlarıyla ayrı bir `ragmimar_perf` yığını açar (127.0.0.1:8021), kataloğu `seed --perf` ile 100 bileşene tamamlar, `tools/perf_hazirla.py` ile 100 GEÇERLİ proje açar, Locust'ı konteynerde çalıştırır ve sonunda yığını veritabanıyla birlikte siler.

```sh
# Sunucuda, repo kopyasının kökünde
COMMIT=<commit> sh tools/perf_calistir.sh 1m   # deneme
COMMIT=<commit> sh tools/perf_calistir.sh      # asıl ölçüm, 5 dakika
```

| Test | Senaryo | Eşik |
|---|---|---|
| TC-PT-01 (NFR-01) | `SemaKaydiKullanicisi`: 20 kullanıcı, 5 dk, 1 sn düşünme, PUT schema | p95 500 ms ve hata oranı %1 altı |
| TC-PT-02 (NFR-02) | `KodUretimKullanicisi`: aynı yük, generate ve download | iki uç noktada p95 2 sn |

Sonuçlar `05_Dynamic_Testing/performans/<nfr>_<tarih>/` altına yazılır: `sonuc.txt` (GEÇTİ veya KALDI), Locust CSV ve HTML çıktıları, `ortam.txt` ve ölçüm boyunca 15 sn'de bir alınan `sunucu_yuku.txt`. Belirteç dosyası `belirtecler.json` repoya girmez.

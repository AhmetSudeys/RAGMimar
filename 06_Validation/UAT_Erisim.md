# UAT erişim bilgisi

RAGMimar

Hazırlayanlar: Ahmet Sudeys Soylu, Hakan İslam Özdoğan

Sürüm: v1.1, 8 Aralık 2026

## Adres

https://assume-occasions-designing-clark.trycloudflare.com

Arayüz ve API aynı adresten sunulur. Sağlık kontrolü: `/api/health`.

Deneme Alanı için kendi API anahtarınızı girin, anahtar kaydedilmez.

## Uygulama sürümü

| Bilgi | Değer |
|---|---|
| Sürüm | v1.1 (`git describe --tags`: v1.1-10-gf86b7e7) |
| Commit | f86b7e7 |
| Kurulum tarihi | 8 Aralık 2026 |

## Sunucu ortamı

| Bilgi | Değer |
|---|---|
| İşletim sistemi | Oracle Linux Server 9.8 |
| Mimari | aarch64 (ARM64) |
| İşlemci | 2 çekirdek |
| Bellek | 10 GB, ayrıca 4 GB swap |
| Docker | 29.9.1, Docker Compose v5.6.0 |
| RAGMimar sınırları | db 1 GB, api 2 GB, web 256 MB, tunnel 128 MB (`03_Application/SUNUCU.md`) |

Sunucu başka projelerle paylaşılır. Erişim hesapsız cloudflared tüneliyle sağlanır.

## Adres değişirse

Adres yalnızca tünel konteyneri yeniden oluşturulursa değişir, örneğin sunucu yeniden başlatıldığında. Yeni adres sunucuda şu komutla bulunur ve bu dosya güncellenir:

```sh
cd ~/ragmimar/03_Application
sudo docker compose -p ragmimar -f docker-compose.yml -f docker-compose.sunucu.yml logs tunnel | grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' | tail -1
```

## Yönetici hesabı

Yönetici ekranlarını (katalog yönetimi, parola değiştirme) test etmek için gereken hesap bilgisini değerlendirici grup bizden ister. Hesap bilgisi bu dosyada ve repoda yer almaz.

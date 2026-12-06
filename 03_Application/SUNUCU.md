# Sunucu kurulumu

RAGMimar, Oracle Linux 9 ARM64 sunucuda Docker Compose ile çalışır (GELISTIRME.md bölüm 14).

- Klasör: `~/ragmimar`. Proje adı `ragmimar`; arayüz `127.0.0.1:8020`, dışarıya `tunnel` konteynerindeki hesapsız cloudflared tüneliyle açılır.
- Sunucuda başka projeler de çalışır; RAGMimar konteynerlerinin bellek ve işlemci sınırları `docker-compose.sunucu.yml` dosyasındadır. Diğer projelerin konteynerlerine dokunulmaz.
- `.env` yalnızca sunucudadır; ilk kurulumda `tools/sunucu_kur.sh` rastgele parolalarla oluşturur.

## Otomatik kurulum

`main`'e her birleştirmede `.github/workflows/deploy.yml` kodu SSH ile sunucuya gönderir ve `tools/sunucu_kur.sh` betiğini çalıştırır. Gereken repo secret'ları:

| Secret | Değer |
|---|---|
| `SUNUCU_SSH_ANAHTARI` | Yalnızca bu iş için açılmış SSH özel anahtarı |
| `SUNUCU_ADRESI` | `kullanici@ip` |

Elle çalıştırma: GitHub'da Actions, deploy, Run workflow.

## Sık kullanılan komutlar (sunucuda)

```sh
cd ~/ragmimar/03_Application
DC="sudo docker compose -p ragmimar -f docker-compose.yml -f docker-compose.sunucu.yml"
$DC ps
$DC logs tunnel | grep trycloudflare | tail -1                 # güncel genel adres
$DC exec api python -m app.cli create-admin --email yonetici@ornek.com
```

Hızlı tünel adresi tünel konteyneri her yeniden başladığında değişir; güncel adres deploy çıktısının son satırındadır.

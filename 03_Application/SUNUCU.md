# Sunucu kurulumu

RAGMimar, Oracle Linux 9 ARM64 sunucuda Docker Compose ile çalışır (GELISTIRME.md bölüm 14).

- Klasör: `~/ragmimar`. Proje adı `ragmimar`; arayüz `127.0.0.1:8020`, dışarıya `tunnel` konteynerindeki hesapsız cloudflared tüneliyle açılır.
- Tünel `web` (nginx) servisine bağlıdır. nginx hem arayüzü sunar hem `/api` isteklerini `api` servisine yönlendirir; tek trycloudflare adresi uygulamanın tamamını sunar.
- Sunucuda başka projeler de çalışır. Onların konteynerlerine, ağlarına ve volume'lerine dokunulmaz.
- `.env` yalnızca sunucudadır; ilk kurulumda `tools/sunucu_kur.sh` rastgele parolalarla oluşturur.
- **Vercel kullanılmaz.** Arayüz de sunucudaki nginx'ten sunulur.

Aşağıdaki komutlar sunucuda bu iki satırdan sonra çalıştırılır:

```sh
cd ~/ragmimar/03_Application
DC="sudo docker compose -p ragmimar -f docker-compose.yml -f docker-compose.sunucu.yml"
```

## Kurulum

İlk kurulum da güncelleme gibi deploy iş akışıyla yapılır. Gereken repo secret'ları:

| Secret | Değer |
|---|---|
| `SUNUCU_SSH_ANAHTARI` | Yalnızca bu iş için açılmış SSH özel anahtarı |
| `SUNUCU_ADRESI` | `kullanici@ip` |

Anahtarın açık kısmı sunucuda `~/.ssh/authorized_keys` dosyasına eklenir. İş akışı kodu `~/ragmimar` altına gönderir ve `sh ~/ragmimar/tools/sunucu_kur.sh` çalıştırır. Betik `.env` yoksa oluşturur, `db`, `api` ve `web`'i derleyip başlatır, tünel yoksa başlatır ve sağlık kontrolünü 60 saniye boyunca dener. Sağlık kontrolü geçmezse deploy başarısız olur.

Kurulumdan sonra yönetici hesabı bir kez açılır. Parola komut sırasında sorulur, hiçbir yere yazılmaz:

```sh
$DC exec api python -m app.cli create-admin --email <e-posta>
```

## Güncelleme

`main`'e her birleştirmede `.github/workflows/deploy.yml` otomatik çalışır. Elle çalıştırmak için:

```sh
gh workflow run deploy.yml -R AhmetSudeys/RAGMimar --ref main
gh run watch
```

Güncelleme yalnızca `db`, `api` ve `web`'i yeniden oluşturur. Tünel `--no-recreate` ile korunur, böylece genel adres değişmez. Bu yüzden `docker-compose.sunucu.yml` içinde `tunnel` için yapılan değişiklikler tünel elle yeniden oluşturulana kadar uygulanmaz.

## Tünel adresini bulma

```sh
$DC logs tunnel | grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' | tail -1
```

Adres yalnızca tünel konteyneri yeniden oluşturulursa değişir: sunucu yeniden başlatılması, `down` veya `up --force-recreate tunnel`. Değişirse yeni adres bu komutla bulunur ve yalnızca `06_Validation/UAT_Erisim.md` güncellenir. Deploy çıktısının son satırında da güncel adres yazar.

## Yedek alma

```sh
$DC exec -T db pg_dump -U ragmimar ragmimar > yedek_$(date +%F).sql
```

## Geri yükleme

Geri yükleme mevcut tabloların üstüne yazar. Önce `api` durdurulur, şema temizlenir, yedek yüklenir:

```sh
$DC stop api
$DC exec -T db psql -U ragmimar -d ragmimar -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
$DC exec -T db psql -U ragmimar -d ragmimar < yedek_2026-12-07.sql
$DC start api
```

## Logları izleme

```sh
$DC logs -f api
$DC logs --tail 100 web
```

Her servisin logu en fazla 3 dosya x 10 MB tutulur, disk dolmaz.

## Kaynak kullanımı

```sh
sudo docker stats --no-stream
free -h
```

## Kaynak sınırları

| Servis | Bellek | İşlemci |
|---|---|---|
| db | 1 GB | 0,5 |
| api | 2 GB | 1,0 |
| web | 256 MB | 0,25 |
| tunnel | 128 MB | 0,25 |
| Toplam | yaklaşık 3,4 GB | 2,0 |

Gerekçe: Sunucuda 10 GB RAM ve 2 çekirdek var. 7 Aralık 2026'da `free -h` ile 7,7 GB kullanılabilir bellek ölçüldü. Diğer projelerin konteynerleri toplam yaklaşık 0,5 GB kullanıyordu, RAGMimar boşta yaklaşık 140 MB kullanıyordu. Sınırların toplamı 3,4 GB olduğu için RAGMimar en yüksek yükte bile diğer projelere 4 GB'tan fazla bellek bırakır, değerleri düşürmeye gerek görülmedi. İşlemci sınırları üst sınırdır; boştaki çekirdeği diğer projeler kullanmaya devam eder.

## Kaldırma

```sh
$DC down        # konteynerler ve ağ silinir, veritabanı volume'ü kalır
```

**Uyarı:** `$DC down -v` veritabanı volume'ünü de siler. Bütün projeler, şemalar ve katalog geri dönmez şekilde gider. Önce yedek alın.

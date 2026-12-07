#!/usr/bin/env sh
# Sunucuda çalışır: ~/ragmimar/03_Application içindeki koddan RAGMimar'ı ayağa kaldırır (GELISTIRME.md bölüm 14).
# İlk çalıştırmada .env dosyasını rastgele parolalarla oluşturur; .env sunucudan çıkmaz ve repoya girmez.
set -eu
cd "$HOME/ragmimar/03_Application"
if [ ! -f .env ]; then
  umask 077
  {
    echo "POSTGRES_USER=ragmimar"
    echo "POSTGRES_PASSWORD=$(openssl rand -hex 24)"
    echo "POSTGRES_DB=ragmimar"
    echo "JWT_SECRET=$(openssl rand -base64 48 | tr -d '\n=+/')"
    echo "WEB_PORT=8020"
    echo "CLEANUP_HOUR=3"
    echo "LOG_LEVEL=INFO"
  } > .env
  echo ".env oluşturuldu"
fi
DC="sudo docker compose -p ragmimar -f docker-compose.yml -f docker-compose.sunucu.yml"
# Tünel yeniden oluşturulursa genel adres değişir; deploy tünele dokunmaz, yalnızca yoksa başlatır.
$DC up -d --build --no-deps db api web
$DC up -d --no-recreate tunnel
sudo docker image prune -f > /dev/null
# Hızlı tünel adresi her yeniden başlatmada değişir; son adres loglardan okunur.
for _ in $(seq 1 30); do
  ADRES=$($DC logs tunnel 2>/dev/null | grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' | tail -1 || true)
  [ -n "$ADRES" ] && break
  sleep 2
done
# api yeniden oluşturulduktan sonra birkaç saniye 502 döner; 60 sn bekler, yine yoksa deploy başarısız olur.
SAGLIK=""
for _ in $(seq 1 30); do
  curl -fsS http://127.0.0.1:8020/api/health > /dev/null 2>&1 && SAGLIK=tamam && break
  sleep 2
done
[ -n "$SAGLIK" ] || { echo "Sağlık kontrolü: BAŞARISIZ"; $DC ps; exit 1; }
echo "Sağlık kontrolü: tamam"
echo "Adres: ${ADRES:-henüz yok, '$DC logs tunnel' ile bakın}"

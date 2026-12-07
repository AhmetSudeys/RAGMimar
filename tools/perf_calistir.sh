#!/usr/bin/env sh
# NFR-01 ve NFR-02 ölçümü (TC-PT-01, TC-PT-02). Sunucuda, repo kökünde (~/ragmimar) çalıştırılır.
#
# Canlı UAT veritabanına 100 sentetik bileşen ve 100 proje eklememek için ölçüm ayrı bir yığında yapılır:
# aynı imajlar ve aynı kaynak sınırlarıyla "ragmimar_perf" projesi 127.0.0.1:8021'de açılır, ölçümden sonra
# veritabanıyla birlikte silinir. Locust da sunucuda konteynerde çalışır; tünel gecikmesi ölçüme girmez.
#
# Kullanım: sh tools/perf_calistir.sh [sure]      örnek: sh tools/perf_calistir.sh 1m (deneme), varsayılan 5m
# Çıktılar: 05_Dynamic_Testing/performans/<nfr>_<tarih>/ (Locust CSV ve HTML, sonuç, sunucu yükü)
set -eu
umask 022
SURE=${1:-5m}
KOK=$(cd "$(dirname "$0")/.." && pwd)
UYG="$KOK/03_Application"
PORT=8021
DC="sudo docker compose -p ragmimar_perf -f $UYG/docker-compose.yml -f $UYG/docker-compose.sunucu.yml"
LOCUST_IMAJI=locustio/locust:2.48.0
TARIH=$(date +%F_%H%M)
VERI="$UYG/tests/performance/belirtecler.json"

ENV_DOSYASI=$(mktemp)
# Çıkışta ölçüm yığını veritabanıyla birlikte silinir; canlı "ragmimar" projesine dokunulmaz.
trap '$DC down -v --remove-orphans > /dev/null 2>&1 || true; rm -f "$ENV_DOSYASI" "$VERI"' EXIT
umask 077
{
  echo "POSTGRES_USER=ragmimar"
  echo "POSTGRES_PASSWORD=$(openssl rand -hex 24)"
  echo "POSTGRES_DB=ragmimar"
  echo "JWT_SECRET=$(openssl rand -base64 48 | tr -d '\n=+/')"
  echo "WEB_PORT=$PORT"
} > "$ENV_DOSYASI"
umask 022
DC="$DC --env-file $ENV_DOSYASI"

echo "Ölçüm yığını başlatılıyor (127.0.0.1:$PORT)"
$DC up -d --build db api web
for _ in $(seq 1 60); do curl -fsS "http://127.0.0.1:$PORT/api/health" > /dev/null 2>&1 && break; sleep 2; done
$DC exec -T api python -m app.cli seed --perf
sudo docker run --rm --network host --user "$(id -u):$(id -g)" -v "$KOK:/repo" -w /repo --entrypoint python "$LOCUST_IMAJI" \
  tools/perf_hazirla.py "http://127.0.0.1:$PORT" 03_Application/tests/performance/belirtecler.json

SONUC=0
for OLCUM in nfr01:SemaKaydiKullanicisi nfr02:KodUretimKullanicisi; do
  NFR=${OLCUM%%:*}; SINIF=${OLCUM#*:}
  KLASOR="$KOK/05_Dynamic_Testing/performans/${NFR}_${TARIH}"
  mkdir -p "$KLASOR"
  { echo "Tarih: $(date -u +%FT%TZ)"; echo "Commit: ${COMMIT:-bilinmiyor}"
    echo "Kullanıcı: 20, süre: $SURE, düşünme süresi: 1 sn"; uname -m; nproc; free -h; echo "uptime: $(uptime)"
  } > "$KLASOR/ortam.txt"
  # Ölçüm boyunca 15 sn'de bir sunucu yükü kaydedilir.
  ( while :; do echo "== $(date -u +%T) $(uptime)"; sudo docker stats --no-stream \
      --format '{{.Name}} {{.CPUPerc}} {{.MemUsage}}'; sleep 15; done ) > "$KLASOR/sunucu_yuku.txt" 2>&1 &
  IZLEYICI=$!
  set +e
  sudo docker run --rm --network host --user "$(id -u):$(id -g)" -v "$KOK:/repo" -w /repo/03_Application/tests/performance \
    -e PERF_BELIRTECLER=/repo/03_Application/tests/performance/belirtecler.json "$LOCUST_IMAJI" \
    -f locustfile.py "$SINIF" --headless -u 20 -r 20 -t "$SURE" --only-summary \
    --csv "/repo/05_Dynamic_Testing/performans/${NFR}_${TARIH}/locust" \
    --html "/repo/05_Dynamic_Testing/performans/${NFR}_${TARIH}/locust.html" > "$KLASOR/locust_cikti.txt" 2>&1
  KOD=$?
  set -e
  kill "$IZLEYICI"
  grep -E '^(PUT|POST|GET) /api|^Hata oranı|^Sonuç' "$KLASOR/locust_cikti.txt" | tee "$KLASOR/sonuc.txt"
  [ "$KOD" -eq 0 ] || SONUC=1
done
exit "$SONUC"

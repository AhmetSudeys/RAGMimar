#!/usr/bin/env sh
# TC-ST-20, AC-08.2: 3 hazır şablondan üretilen paketlerde docker build çalıştırır.
# Kullanım: sh tools/uretilen_kod_docker_dogrula.sh [yerel|bulut|minimum]   (PYTHON ortam değişkeniyle yorumlayıcı verilebilir)
REPO="$(cd "$(dirname "$0")/.." && { pwd -W 2>/dev/null || pwd; })"  # Git Bash: pwd -W Windows yolu verir
export MSYS_NO_PATHCONV=1
PYTHON="${PYTHON:-python}"
TMP="$REPO/05_Dynamic_Testing/kanit/_uretilen_tmp"; rm -rf "$TMP"
KANIT="$REPO/05_Dynamic_Testing/kanit"
mkdir -p "$KANIT"
"$PYTHON" "$REPO/tools/uretilen_kod_docker_hazirla.py" "$TMP" "$1" || exit 1
SONUC=0
for DIZIN in "$TMP"/*/; do
  [ -d "$DIZIN" ] || { echo "Uretilen klasor yok: $TMP"; exit 1; }
  AD="$(basename "$DIZIN")"
  docker build -t "ragmimar-uretilen-$AD" "$DIZIN" > "$KANIT/docker_build_$AD.txt" 2>&1
  KOD=$?
  echo "Cikis kodu: $KOD" >> "$KANIT/docker_build_$AD.txt"
  echo "$AD: docker build cikis kodu $KOD"
  [ "$KOD" -eq 0 ] || SONUC=1
done
rm -rf "$TMP"
exit $SONUC

#!/usr/bin/env sh
# NFR-11 kalıcılık testi (TC-IT-30). Önce: cd 03_Application && docker compose up -d --build
# Yönetici parolası sorulur, hiçbir dosyaya yazılmaz.
set -e
printf "Yönetici e-postası: "; read -r RAGMIMAR_YONETICI_EPOSTA
printf "Yönetici parolası: "; stty -echo; read -r RAGMIMAR_YONETICI_PAROLA; stty echo; echo
export RAGMIMAR_YONETICI_EPOSTA RAGMIMAR_YONETICI_PAROLA
cd "$(dirname "$0")/../03_Application"
python -m pytest tests/integration/test_kalicilik.py -m slow -v

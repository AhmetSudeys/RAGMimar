#!/usr/bin/env sh
# Katalog paketlerini python:3.11-slim içinde kurup sınıf yollarını doğrular.
# Sonuç: 02_Test_Planning/Test_Data/paket_dogrulama_sonucu.txt
set -e
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
# Git Bash yol dönüşümünü kapatır, Linux ve macOS'ta etkisizdir
export MSYS_NO_PATHCONV=1
docker run --rm -v "$REPO:/repo" -v ragmimar-pip-cache:/root/.cache/pip \
  python:3.11-slim python /repo/tools/paket_dogrula/dogrula.py

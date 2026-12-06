# Katalog paketlerini python:3.11-slim içinde kurup sınıf yollarını doğrular.
# Sonuç: 02_Test_Planning/Test_Data/paket_dogrulama_sonucu.txt
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
docker run --rm -v "${repo}:/repo" -v ragmimar-pip-cache:/root/.cache/pip `
  python:3.11-slim python /repo/tools/paket_dogrula/dogrula.py
exit $LASTEXITCODE

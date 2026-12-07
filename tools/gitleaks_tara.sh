#!/usr/bin/env sh
# NFR-04, TC-SEC-06: 30 şemadan üretilen paketleri gitleaks ile tarar, 0 bulgu bekler.
# CI'daki guvenlik.yml ile aynı adımlar; çıktı kanıt olarak 05_Dynamic_Testing/guvenlik/ altına yazılır.
# Kullanım (repo kökünde): sh tools/gitleaks_tara.sh    Gerekenler: python (backend bağımlılıkları), gitleaks
set -eu
cd "$(dirname "$0")/.."
CIKTI=05_Dynamic_Testing/guvenlik
mkdir -p "$CIKTI"
PYTHON=${PYTHON:-python}
"$PYTHON" tools/uretilen_paketleri_yaz.py
{
  echo "Tarih: $(date -u +%FT%TZ)"
  echo "Commit: $(git rev-parse --short HEAD)"
  echo "gitleaks: $(gitleaks version)"
  echo "Paket sayısı: $(find 05_Dynamic_Testing/uretilen_paketler -mindepth 1 -maxdepth 1 -type d | wc -l)"
} > "$CIKTI/gitleaks_uretilen_kod.txt"
if gitleaks detect --no-git --source 05_Dynamic_Testing/uretilen_paketler --redact \
     --report-path "$CIKTI/gitleaks_uretilen_kod.json" >> "$CIKTI/gitleaks_uretilen_kod.txt" 2>&1; then
  echo "Sonuç: 0 bulgu, GEÇTİ" | tee -a "$CIKTI/gitleaks_uretilen_kod.txt"
else
  echo "Sonuç: bulgu var, KALDI ($CIKTI/gitleaks_uretilen_kod.json)" | tee -a "$CIKTI/gitleaks_uretilen_kod.txt"
  exit 1
fi

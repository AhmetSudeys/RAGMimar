#!/usr/bin/env sh
# Statik analiz (NFR-10, GELISTIRME.md bölüm 12). Verilen sürümü git worktree ile ayrı klasöre çıkarır ve araçları
# sabit ayarlarla çalıştırır; ham çıktılar 04_Static_Verification/ham/<etiket>/ altına, özet
# 04_Static_Verification/kaynak/statik_ozet_<etiket>.md dosyasına yazılır. v1.0 ve v1.1 aynı betikle ölçülür.
#
# Kullanım (repo kökünde, Git Bash veya Linux):
#   sh tools/statik_analiz.sh v1.0              etiketi ölçer
#   sh tools/statik_analiz.sh HEAD p18-sonra    bir commit'i verilen adla ölçer
# Gerekenler: python (requirements-dev.txt ve pip-audit==2.9.0), node ve npm. PYTHON değişkeniyle yorumlayıcı seçilir.
set -eu
REF=$1
ETIKET=${2:-$1}
KOK=$(cd "$(dirname "$0")/.." && pwd)
PYTHON=${PYTHON:-python}
HAM="$KOK/04_Static_Verification/ham/$ETIKET"
AGAC="$KOK/../RAGMimar-statik-$ETIKET"

git -C "$KOK" worktree remove --force "$AGAC" 2>/dev/null || true
git -C "$KOK" worktree add --detach "$AGAC" "$REF" > /dev/null
trap 'git -C "$KOK" worktree remove --force "$AGAC" 2>/dev/null || true' EXIT
rm -rf "$HAM" && mkdir -p "$HAM"
BE="$AGAC/03_Application/src/backend"
FE="$AGAC/03_Application/src/frontend"
echo "Sürüm: $ETIKET ($(git -C "$AGAC" rev-parse --short HEAD)), tarih: $(date -u +%FT%TZ)" > "$HAM/bilgi.txt"

echo "Ruff"
(cd "$AGAC/03_Application" && "$PYTHON" -m ruff --version > "$HAM/ruff_surum.txt"
 "$PYTHON" -m ruff check src/backend tests --output-format=json > "$HAM/ruff.json" || true
 "$PYTHON" -m ruff check src/backend tests --statistics > "$HAM/ruff_istatistik.txt" || true
 # Repo ayarlarına ek olarak bütün güvenlik (S) kuralları ve karmaşıklık sınırı 10, yalnızca uygulama kodunda.
 "$PYTHON" -m ruff check src/backend/app --select S,C90 --statistics > "$HAM/ruff_guvenlik_karmasiklik.txt" || true)

echo "Radon"
"$PYTHON" -m radon cc "$BE/app" -s -a -j > "$HAM/radon_cc.json"
"$PYTHON" -m radon cc "$BE/app" -s -a > "$HAM/radon_cc.txt"
"$PYTHON" -m radon mi "$BE/app" -s -j > "$HAM/radon_mi.json"
"$PYTHON" -m radon raw "$BE/app" -s -j > "$HAM/radon_raw.json"

echo "ESLint ve npm audit (npm ci)"
(cd "$FE" && npm ci --no-audit --no-fund --loglevel=error > /dev/null
 npx eslint . -f json -o "$HAM/eslint.json" || true
 npm audit --json > "$HAM/npm_audit.json" || true)

echo "jscpd"
npx --yes jscpd@4.0.5 --silent --min-tokens 50 --reporters json --output "$HAM/jscpd_backend" "$BE/app" > /dev/null || true
npx --yes jscpd@4.0.5 --silent --min-tokens 50 --reporters json --output "$HAM/jscpd_frontend" "$FE/src" > /dev/null || true

echo "pip-audit"
"$PYTHON" -m pip_audit -r "$BE/requirements.txt" -f json -o "$HAM/pip_audit.json" > /dev/null 2>&1 || true

"$PYTHON" "$KOK/tools/statik_ozet.py" "$ETIKET"

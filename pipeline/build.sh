#!/usr/bin/env bash
# Rebuilds data3.json and geo.json from the public MoJ/REGA data and the district gazetteer.
# Usage: bash pipeline/build.sh <output-folder>
set -euo pipefail
OUT="${1:-preview}"
HERE="$(cd "$(dirname "$0")" && pwd)"
TMP="$(mktemp -d)"
git clone --depth 1 https://github.com/civillizard/Saudi-Real-Estate-Data.git "$TMP/data"
git clone --depth 1 https://github.com/homaily/Saudi-Arabia-Regions-Cities-and-Districts.git "$TMP/gz/sa"
mkdir -p "$TMP/work" "$TMP/site"
cp "$HERE"/*.py "$TMP/work/"
cd "$TMP"
python work/load.py
python work/rega.py
GZ="$TMP/gz/sa/" python work/agg2.py
python work/dtrend.py
python work/ov.py
cd - >/dev/null
mkdir -p "$OUT"
cp "$TMP/site/data3.json" "$TMP/site/geo.json" "$TMP/site/dtrend.json" "$TMP/site/ov.json" "$OUT/"
( cd "$TMP/data" && git rev-parse HEAD ) > "$OUT/source-version.txt"
ls "$TMP/data/moj/sales" "$TMP/data/rega/quarterlies/sales" "$TMP/data/rega/quarterlies/rental" > "$OUT/source-files.txt"
echo "Built into $OUT"

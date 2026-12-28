#!/usr/bin/env bash
# Build a clean self-contained arXiv/Zenodo LaTeX source bundle (main.tex + main.bbl + references.bib).
set -euo pipefail
cd "$(dirname "$0")"

OUT="${1:-/dev/shm/arxiv_zero_multiplier_log8.tar.gz}"
WORK="$(mktemp -d /dev/shm/arxiv-pkg.XXXXXXXX)"
trap 'rm -rf "$WORK"' EXIT

# Verify 0 unmatched numbers first (fail-closed)
python3 verify_log8_paper_numbers.py

# Find tectonic (either on PATH or cached in /nix/store)
TEC="$(command -v tectonic 2>/dev/null || ls /nix/store/*tectonic-wrapped*/bin/tectonic 2>/dev/null | head -n 1 || true)"
[[ -x "$TEC" ]] || { echo "ERROR: tectonic not found" >&2; exit 2; }

cp main.tex references.bib "$WORK/"
(cd "$WORK" && "$TEC" --keep-intermediates main.tex)
test -f "$WORK/main.pdf" && test -f "$WORK/main.bbl"

tar -C "$WORK" -czf "$OUT" main.tex references.bib main.bbl
echo "Built arXiv source bundle: $OUT ($(du -h "$OUT" | awk '{print $1}'))"
echo "Compiled PDF size:         $(du -h "$WORK/main.pdf" | awk '{print $1}')"

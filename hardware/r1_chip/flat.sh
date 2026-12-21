#!/usr/bin/env bash
# Verify the tied GDS with the same rule groups in flat traversal.
set -euo pipefail
export SKY=$(realpath "$1")
python=$(realpath -s "$2")
cd "$3"
sed -e 's/^MODE = "deep"/MODE = "flat"/' -e 's/^FEOL = False/FEOL = True/' "$SKY/drc/sky130hd_drc.py" >flat.py
grep -Fq 'MODE = "flat"' flat.py
grep -q '^FEOL = True' flat.py
"$python" "$SKY/klayout_drc.py" --deck flat.py --in-gds preview.gds --report-file flat.lyrdb >flat.log 2>&1
tail -6 flat.log
grep -F 'Total violations: 0' flat.log

#!/usr/bin/env bash
# Local post-route fill, stream merge and layout comparison in a fresh directory.
set -euo pipefail
src=$(realpath "$(dirname "$0")")
export SKY=$(realpath "$1") ORIGINAL=$(realpath "$2")
python=$(realpath -s "$3")
mkdir "$4"; cd "$4"
openroad -no_init -exit "$src/finish.tcl" >finish.log 2>&1
klayout -b -r "$src/preview.py" >merge.log 2>&1
cat "$SKY/cdl/sky130hd.cdl" chip.cdl >complete.cdl
"$python" "$SKY/klayout_lvs.py" --deck "$SKY/lvs/sky130hd_lvs.py" --in-gds preview.gds --cdl-file complete.cdl --top-cell tt_um_r1_dot --report-file full.lvsdb >compare.log 2>&1
tail -1 compare.log
grep -Fq 'Netlists match.' compare.log
"$python" "$SKY/klayout_drc.py" --deck "$SKY/drc/sky130hd_drc.py" --in-gds preview.gds --report-file drc.lyrdb >klayout.log 2>&1
grep -F 'Total violations: 0' klayout.log
sed 's/^FEOL = False/FEOL = True/' "$SKY/drc/sky130hd_drc.py" >full.py
grep -q '^FEOL = True' full.py
"$python" "$SKY/klayout_drc.py" --deck full.py --in-gds preview.gds --report-file full.lyrdb >full.log 2>&1
tail -6 full.log
grep -F 'Total violations: 0' full.log

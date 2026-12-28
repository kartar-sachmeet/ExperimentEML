set -euo pipefail
s=/repo/hardware/r2_tile
yosys -p 'read_liberty -ignore_miss_func -ignore_miss_dir /p/cells.lib; write_verilog -noattr cells.v' > models.log
for mode in "$@"; do
 cd /work/$mode
 export TOP=r2_cluster_v2
 width=-8
 phases="0 1"
 if [[ $mode == c2 ]]; then width=-16; fi
 if [[ $mode == scalar ]]; then export TOP=r2_scalar; width=1; phases=0; fi
 cp /work/cells.v .
 python3 "$s/lut.py"
 for phase in $phases; do
   cp "/work/$mode-$phase.txt" real.txt
   /work/replay "$width" | tee sim-$phase.log
   openroad -no_init -threads 1 -exit "$s/power.tcl" > power-$phase.log
   sha256sum normalized.vcd > vcd-$phase.sha
   rm normalized.vcd
   echo "$mode $phase done"
 done
done

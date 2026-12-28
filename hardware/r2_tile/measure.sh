set -euo pipefail
s=/repo/hardware/r2_tile
yosys -p 'read_liberty -ignore_miss_func -ignore_miss_dir /p/cells.lib; write_verilog -noattr cells.v' > models.log

for mode in "$@"; do
 cd /work/$mode
 export TOP=r2_tile
 width=8
 [[ ${mode:0:1} == 2 ]] && width=16
 if [[ $mode == vector ]]; then export TOP=r2_vector; width=0; fi
 cp /work/cells.v .
 python3 "$s/lut.py"
 cp "/work/${mode:0:1}-real.txt" real.txt
 /work/replay "$width" | tee sim.log
 openroad -no_init -threads 1 -exit "$s/power.tcl" > power.log
 echo "$mode done"
done

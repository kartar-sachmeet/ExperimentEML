set -euo pipefail
cd /work; yosys -p 'read_liberty -ignore_miss_func -ignore_miss_dir /p/cells.lib; write_verilog -noattr /work/cells.v' >/dev/null
printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > loads
one(){ n=$1; vw=$2; d=/work/rt_$n; mkdir -p $d; cd $d
 iverilog -g2012 -DDUT=$n -DVW=$vw -o rtl /work/src/tiles.sv /work/src/tb.sv; vvp rtl | grep FINAL_HASH > rtl.hash
 [[ "$(<rtl.hash)" == "$(</work/vec/$n.hash)" ]] && echo "$n RTL matches model" || { echo "$n MODEL MISMATCH"; return 1; }
 yosys -p "read_liberty -lib /p/cells.lib
read_verilog -sv -DMAP_ICG /work/src/tiles.sv
hierarchy -check -top $n
proc; flatten; opt; memory; opt; check -assert
select -assert-none t:\$mul t:\$macc
synth -top $n -noabc
dfflibmap -liberty /p/cells.lib
abc -liberty /p/cells.lib -constr /work/loads -D 5000
clean; flatten; clean
hilomap -hicell LOGIC1_X1 Z -locell LOGIC0_X1 Z
stat -liberty /p/cells.lib
write_verilog -noattr mapped.v" > map.log 2>&1
 a=$(grep 'Chip area for' map.log | tail -1 | grep -o '[0-9.]*$')
 die=$(python3 -c "import math;print(int(math.ceil(($a/0.44)**0.5/4)*4+12))")
 python3 -c 'import re;print(re.sub(r"^  (wire|output|input) signed ",r"  \1 ",open("mapped.v").read(),flags=re.M))' > structural.v
 echo "$n mapped area $a"
 export TOP=$n DIE_UM=$die PERIOD_NS=5.0
 STAGE=pnr openroad -no_init -threads 2 -exit /repo/hardware/r3_complex_pe/pnr.tcl > pnr.log 2>&1
}
for g in "t_base 32|t_base29 32|t_bin2 32" "t_bin8 32|s_base 128|s_bin8 128"; do IFS='|'; for v in $g; do IFS=' '; set -- $v; one $1 $2 & done; wait; IFS=' '; done
bash /work/src/power.sh

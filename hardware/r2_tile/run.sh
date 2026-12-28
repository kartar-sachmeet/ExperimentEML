set -euo pipefail
echo '8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1  /p/cells.lib' | sha256sum -c -
cp /repo/hardware/r2_tile/{exp,log}.hex /work/
if [[ $1 == verify ]]; then exec bash /repo/hardware/r2_tile/verify.sh; fi
if [[ $1 == verify_nll ]]; then
  iverilog -g2012 -s attention_tb -Pattention_tb.NLL=1 -o nll_tb /repo/hardware/r2_tile/{tile,vector,v2_tb}.sv
  exec vvp nll_tb
fi
if [[ $1 == verify_v2 ]]; then exec bash /repo/hardware/r2_tile/verify_v2.sh; fi
if [[ $1 == measure_v2 ]]; then shift; exec bash /repo/hardware/r2_tile/measure_v2.sh "$@"; fi
if [[ $1 == measure ]]; then shift; exec bash /repo/hardware/r2_tile/measure.sh "$@"; fi
s=/repo/hardware/r2_tile
printf 'set_driving_cell BUF_X1\nset_load 5.0\n' > /work/loads
for mode in "$@"; do
 mkdir -p /work/$mode
 cd /work/$mode
 export TOP=r2_tile
 guard='select -assert-none t:$mul t:$macc;'
 opts="-set FORMAT ${mode:0:1} -set GATED ${mode:1:1}"
 files="/repo/hardware/r1_local/pe.sv $s/tile.sv"
 if [[ $mode == c[012] ]]; then
    export TOP=r2_cluster_v2
    cp /work/{exp,log}.hex .
    opts="-set FORMAT ${mode:1:1}"
    files="$files $s/vector.sv $s/cluster.sv"
    [[ $mode == c0 ]] || guard=""
 elif [[ $mode == scalar ]]; then
    export TOP=r2_scalar
    cp /work/{exp,log}.hex .
    opts=""
    files="$s/vector.sv"
 elif [[ $mode == vector ]]; then
    export TOP=r2_vector
    cp /work/{exp,log}.hex .
    opts=""
    files="$s/vector.sv"
 elif [[ ${mode:0:1} != 0 ]]; then guard=""; fi
 yosys -p "
 read_liberty -lib /p/cells.lib
 read_verilog -sv -DMAP_ICG $files
 chparam $opts $TOP
 hierarchy -check -top $TOP
 proc; opt; check -assert
 $guard
 synth -noabc
 dfflibmap -liberty /p/cells.lib
 abc -liberty /p/cells.lib -constr /work/loads -D 1000
 clean
 stat -liberty /p/cells.lib
 write_verilog -noattr mapped.v" > map.log
 python3 -c 'import re;print(re.sub(r"^  (wire|output|input) signed ",r"  \1 ",open("mapped.v").read(),flags=re.M))' > structural.v
 rm -f gates.v
 openroad -no_init -threads 1 -exit "$s/power.tcl" > export.log
 echo "$mode exported"
done

set -euo pipefail
s=/repo/hardware/r2_tile
for mode in 0 1 2; do
 for gated in 0 1; do
  iverilog -g2012 -s tile_tb -Ptile_tb.FORMAT="$mode" -Ptile_tb.GATED="$gated" -o tb \
    /repo/hardware/r1_local/pe.sv "$s/tile.sv" "$s/tb.sv" 2> compile.log
  for trace in real uniform; do vvp tb "+path=$mode-$trace.txt"; done
 done
done
iverilog -g2012 -s vector_tb -o tb "$s/vector.sv" "$s/tb.sv"
for trace in real uniform; do vvp tb "+path=v-$trace.txt"; done
iverilog -g2012 -s depth_tb -o tb /repo/hardware/r1_local/pe.sv "$s/tile.sv" "$s/depth_tb.sv" 2> compile.log
vvp tb
iverilog -g2012 -s cluster_tb -o tb /repo/hardware/r1_local/pe.sv "$s"/{tile,vector,cluster,cluster_tb}.sv 2> compile.log
vvp tb

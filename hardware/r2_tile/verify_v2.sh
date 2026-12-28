set -euo pipefail
s=/repo/hardware/r2_tile
for mode in 0 1 2; do
  iverilog -g2012 -s pipeline_tb -Ppipeline_tb.FORMAT="$mode" -o tb2 \
    /repo/hardware/r1_local/pe.sv "$s"/{tile,vector,cluster,v2_tb}.sv 2>compile2.log
  vvp tb2 "+path=c$mode-1.txt"
done
iverilog -g2012 -s scalar_tb -o tb2 "$s"/{vector,v2_tb}.sv
vvp tb2
for bench in attention_tb blocked_tb; do
  iverilog -g2012 -s "$bench" -o tb2 /repo/hardware/r1_local/pe.sv \
    "$s"/{tile,vector,cluster,v2_tb}.sv 2>compile2.log
  vvp tb2
done

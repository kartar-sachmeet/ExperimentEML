"""Direct32 row rescaling against signed Python integers under backpressure."""
from pathlib import Path
import random
import shutil
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(not shutil.which("iverilog") or not shutil.which("vvp"),
                    reason="Icarus required")
def test_row_drain(tmp_path):
    rng = random.Random(513)
    words, expected = [], []
    limit = (1 << 63) - 1
    for k in range(-30, 33):
        for lane in range(32):
            values = [0, 1, -1, limit, -limit, 1 << max(0, -k - 1),
                      -(1 << max(0, -k - 1)), limit >> max(0, k)]
            n = values[lane] if lane < len(values) else rng.randint(-limit, limit)
            words.append(f"{32-k:02x}{n % (1 << 64):016x}")
            v = abs(n) << k if k >= 0 else (abs(n) + (1 << (-k-1))) >> -k
            y = min(v, limit) * (-1 if n < 0 else 1)
            expected.append(f"{int(v > limit)}{y % (1 << 64):016x}")
    for name, rows in (("input", words), ("gold", expected)):
        (tmp_path / name).write_text("\n".join(rows) + "\n")
    tb = tmp_path / "tb.sv"
    tb.write_text("""
module tb;
 bit clk, rst, available, out_ready;
 always #5 clk = !clk;
 wire out_valid, scale_fault;
 wire [63:0] out_data;
 reg [69:0] result[0:31], words[0:2015];
 reg [64:0] gold[0:2015];
 r1_row_drain dut(.*);
 integer i, j, got, t;
 initial begin
   $readmemh("input",words);
   $readmemh("gold",gold);
   for(i=0;i<63;i=i+1) begin
     for(j=0;j<32;j=j+1) result[j]=words[i*32+j];
     rst=1; available=0; out_ready=0;
     @(negedge clk);
     rst=0; available=1;
     // Flush a full, stalled pipeline, then restart without stale data.
     repeat(5) @(negedge clk);
     if(out_valid!==1) $fatal(1,"no first output");
     rst=1;
     @(negedge clk);
     if(out_valid!==0 || scale_fault!==0) $fatal(1,"reset");
     rst=0; got=0;
     for(t=0;t<85;t=t+1) begin
       out_ready=(i==0 || (t+i)%5>1);
       if(out_valid !== (t>=4 && got<32)) $fatal(1,"valid %d %d",i,t);
       if(out_valid) begin
         if({scale_fault,out_data}!==gold[i*32+got]) $fatal(1,"data %d %d",i,got);
         if(out_ready) got=got+1;
       end
       @(negedge clk);
     end
     if(got!=32) $fatal(1,"missing rows");
   end
   $finish;
 end
endmodule
""")
    subprocess.run(["iverilog", "-g2012", "-DR1_DIRECT32", "-s", "tb", "-o", "sim",
                    ROOT / "hardware/qwen_fixed/qf_pe.v", ROOT / "hardware/qwen_hbm/hbm_bank.sv",
                    tb], cwd=tmp_path, check=True)
    subprocess.run(["vvp", "sim"], cwd=tmp_path, check=True, timeout=30)

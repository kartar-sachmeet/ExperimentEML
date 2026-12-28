"""Exhaust each mapped combinational Liberty model in Icarus."""

import re
import subprocess
from pathlib import Path

cells = Path("cells.v").read_text()
used = set(re.findall(r"^ (\w+_X\d+) ", Path("gates.v").read_text(), re.MULTILINE))
used.remove("DFF_X1")
used.discard(
    "CLKGATE_X1"
)  # latch replayed in C++, independent of the Liberty logic models
with open("truth.sv", "w") as f:
    print("module tb; reg [5:0] x; integer i;", file=f)
    for name in sorted(used):
        body = cells.split("module " + name + "(")[1].split("endmodule")[0]
        inputs = sorted(re.findall(r"input (\w+);", body))
        (out,) = re.findall(r"output (\w+);", body)
        assert len(inputs) <= 6
        ports = [f".{pin}(x[{i}])" for i, pin in enumerate(inputs)]
        print(
            f"wire y{name}; {name} u{name}({','.join(ports)}, .{out}(y{name}));", file=f
        )
    print("initial begin for(i=0;i<64;i=i+1) begin x=i; #1;", file=f)
    for name in sorted(used):
        print(f'$display("{name} %d %b",i,y{name});', file=f)
    print("end end endmodule", file=f)
subprocess.run(
    ["iverilog", "-g2012", "-s", "tb", "-o", "truth", "truth.sv", "cells.v"], check=True
)
with open("truth.txt", "w") as f:
    subprocess.run(["vvp", "truth"], stdout=f, check=True)

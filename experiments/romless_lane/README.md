# Table-free real EML lane

This experiment replaces the real lane's two indexed function tables with degree-11 polynomials. Each pipeline accepts one reduced argument per clock and evaluates its polynomial using Horner's rule with fixed Q34 coefficients. Range reduction, exceptional values, subtraction, and output rounding use the companion chip's original RTL.

From the repository root, supply a scratch directory and a companion chip checkout with generated lane headers and tables. The reference simulation needs those tables. The polynomial lane has no function ROM.

```sh
python experiments/romless_lane/run.py /path/to/eml-chip /tmp/romless-lane \
    --verilator /path/to/verilator --yosys /path/to/yosys
```

On chip revision `d7238aa`, Verilator 5.046 streamed 70,048 input pairs through both lanes. These included the argon log and exponential ranges, near cancellation, a wide exponent sweep, zero, infinities and NaNs. Both lanes returned one result per clock after 30 clocks. They produced identical words on 68,735 pairs. Against double precision, the maximum absolute error divided by max(1, |exp(a)|, |ln(b)|) was 1.17077e-7 for each. This metric stays meaningful when the two terms nearly cancel. It does not bound relative error in a near-zero difference.

| Xilinx 7-series synthesis, one lane | Original | Table-free |
|---|---:|---:|
| 18-Kbit block RAMs | 6 | 0 |
| DSP48E1 multipliers | 13 | 127 |
| LUT1–LUT6 cells | 3,718 | 4,618 |

Yosys 0.62 mapped both lanes out of context. FPGA logic LUTs implement Boolean logic and are counted separately from the function ROMs. The experiment has no routed clock or hardware timing measurement.

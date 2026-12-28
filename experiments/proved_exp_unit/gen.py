"""Untrusted generator: writes the RTL tables and the same tables as Lean literals.

Nothing here is trusted: Lean checks the netlist against its own tables and
checks those tables against Real.exp. Usage: python3 gen.py OUTDIR
"""
import sys
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 60


def table(n, step, frac):
    """round(2^frac * exp(-i*step)) for i < n."""
    return [int((Decimal(2) ** frac * (-Decimal(i) * step).exp()).to_integral_value()) for i in range(n)]


def rom(name, w, values):
    rows = "\n".join(f"    8'd{i}: y = {w}'d{v};" for i, v in enumerate(values))
    return (f"module {name}(input wire [7:0] x, output reg [{w-1}:0] y);\n  always @* case (x)\n{rows}\n"
            f"  endcase\nendmodule\n")


def lean(name, values):
    return f"def {name} : List Nat := {values}\n"


def tree(v):
    """Same table as a `Tr` indexed low bit first."""
    if len(v) == 1:
        return f"(.v {v[0]})"
    return f"(.n {tree(v[0::2])} {tree(v[1::2])})"


def lean_tree(name, values):
    return f"def {name} : Tr := {tree(values)}\n"


out = Path(sys.argv[1])
t8 = table(256, 1 / Decimal(32), 8)
hi = table(256, 1 / Decimal(16), 18)
lo = table(256, 1 / Decimal(4096), 18)
(out / "exp8.v").write_text(rom("exp8", 9, t8))
(out / "exp16.v").write_text(rom("rom_hi", 19, hi) + rom("rom_lo", 19, lo) + """\
// x is U4.12, y is U1.16: y ~ 2^16 * exp(-x/2^12). Two tables, one multiply, one rounding.
module exp16(input wire [15:0] x, output wire [16:0] y);
  wire [18:0] h, l;
  rom_hi uh(.x(x[15:8]), .y(h));
  rom_lo ul(.x(x[7:0]), .y(l));
  wire [37:0] p = h * l + 38'd524288;
  assign y = p[36:20];
endmodule
""")
(out / "Tables.lean").write_text("import Aig\nnamespace ExpUnit\n" + lean("t8", t8) + lean("tHi", hi) + lean("tLo", lo)
                                  + lean_tree("tHiT", hi) + lean_tree("tLoT", lo) + "end ExpUnit\n")

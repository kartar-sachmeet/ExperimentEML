"""Simulate and synthesise the hardware eml gate (``hardware/eml_gate.py``).

Needs ``amaranth`` and ``yowasp-yosys`` (not in the project venv):

    uv venv hwenv && uv pip install --python hwenv/bin/python amaranth yowasp-yosys
    PYTHONPATH=. hwenv/bin/python experiments/hw_eml_gate.py

For each width it (1) runs the cycle-accurate simulation on random inputs and
reports the worst error against ``exp(a) - ln(b)`` and the cycle count, and
(2) synthesises the design with yosys to two-input gates (``abc -g``) and
reports gates, flip-flops and the table ROM, the area of one ``eml`` gate.
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
import tempfile
from pathlib import Path

from amaranth.back import rtlil
from amaranth.sim import Simulator

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from hardware.eml_gate import (ComplexEmlGate, EmlGate, complex_reference,  # noqa: E402
                               reference)

CONFIGS = [(16, 10), (24, 16), (32, 22)]


def simulate(W, F, trials=60, seed=1):
    dut = EmlGate(W, F)
    rng = random.Random(seed)
    amax = (W - F - 3) * math.log(2)
    cases = [(rng.uniform(-amax, amax), math.exp(rng.uniform(-(F - 2) * 0.6, (W - F - 3) * 0.6)))
             for _ in range(trials)]
    results = []

    async def bench(ctx):
        for a, b in cases:
            ctx.set(dut.a, round(a * (1 << F)))
            ctx.set(dut.b, round(b * (1 << F)))
            ctx.set(dut.start, 1)
            await ctx.tick()
            ctx.set(dut.start, 0)
            cycles = 1
            while not ctx.get(dut.done):
                await ctx.tick()
                cycles += 1
            # compare at the inputs the gate actually receives (rounded to F bits)
            qa, qb = round(a * (1 << F)) / (1 << F), round(b * (1 << F)) / (1 << F)
            results.append((qa, qb, ctx.get(dut.out) / (1 << F), cycles))
            await ctx.tick()

    sim = Simulator(dut)
    sim.add_clock(1e-8)
    sim.add_testbench(bench)
    sim.run()
    errs = [abs(o - reference(a, b)) / max(1.0, abs(reference(a, b))) for a, b, o, _ in results]
    return {"max_rel_err": max(errs), "ulp": 2.0 ** -F, "max_err_ulps": max(errs) * 2 ** F,
            "cycles_max": max(c for *_, c in results),
            "cycles_mean": sum(c for *_, c in results) / len(results)}


def simulate_complex(W, F, trials=60, seed=2):
    """Random complex inputs, plus points on the negative real axis of b
    (the branch cut: principal arg = pi)."""
    dut = ComplexEmlGate(W, F)
    rng = random.Random(seed)
    s = 1 << F
    amax = (W - F - 4) * math.log(2)
    cases = []
    for t in range(trials):
        a = complex(rng.uniform(-amax, amax / 2), rng.uniform(-20, 20))
        r, th = math.exp(rng.uniform(-3, 3)), rng.uniform(-math.pi, math.pi)
        b = complex(-r, 0.0) if t % 10 == 0 else complex(r * math.cos(th), r * math.sin(th))
        cases.append((a, b))
    results = []

    async def bench(ctx):
        for a, b in cases:
            vals = [round(v * s) for v in (a.real, a.imag, b.real, b.imag)]
            for sig, v in zip((dut.ar, dut.ai, dut.br, dut.bi), vals):
                ctx.set(sig, v)
            ctx.set(dut.start, 1)
            await ctx.tick()
            ctx.set(dut.start, 0)
            cycles = 1
            while not ctx.get(dut.done):
                await ctx.tick()
                cycles += 1
            qa, qb = complex(vals[0] / s, vals[1] / s), complex(vals[2] / s, vals[3] / s)
            if qb.imag == 0:
                qb = complex(qb.real, 0.0)          # principal branch: arg(-r + 0i) = +pi
            got = complex(ctx.get(dut.out_re) / s, ctx.get(dut.out_im) / s)
            results.append((complex_reference(qa, qb), got, cycles))
            await ctx.tick()

    sim = Simulator(dut)
    sim.add_clock(1e-8)
    sim.add_testbench(bench)
    sim.run()
    errs = [max(abs(g.real - r.real), abs(g.imag - r.imag)) / max(1.0, abs(r))
            for r, g, _ in results]
    return {"max_err_ulps": max(errs) * s, "cycles_max": max(c for *_, c in results),
            "cycles_mean": sum(c for *_, c in results) / len(results)}


def synthesise(W, F, cls=EmlGate):
    from yowasp_yosys import run_yosys
    # the WebAssembly yosys only sees the current directory: use relative paths
    with tempfile.TemporaryDirectory(prefix="yosys-", dir=".") as td:
        td = Path(td).name
        il = Path(td) / "eml.il"
        dut = cls(W, F)
        ports = ([dut.a, dut.b, dut.start, dut.done, dut.out] if cls is EmlGate else
                 [dut.ar, dut.ai, dut.br, dut.bi, dut.start, dut.done, dut.out_re, dut.out_im])
        il.write_text(rtlil.convert(dut, name="eml_gate", ports=ports))
        log = Path(td) / "yosys.log"
        run_yosys(["-q", "-l", str(log), "-p",
                   f"read_rtlil {il}; synth -flatten -top eml_gate; "
                   "abc -g AND,NAND,OR,NOR,XOR,XNOR,ANDNOT,ORNOT,MUX; opt_clean; stat"])
        text = log.read_text()
    cells = {m[2]: int(m[1]) for m in re.finditer(r"^\s+(\d+)\s+\$_(\w+)_", text, re.M)}
    if not cells:
        cells = {m[1]: int(m[2]) for m in re.finditer(r"\$_(\w+)_\s+(\d+)", text)}
    ffs = sum(v for c, v in cells.items() if "DFF" in c or "SDFF" in c or c.startswith("DFF"))
    gates = sum(v for c, v in cells.items() if c not in () and "DFF" not in c)
    return {"cells": cells, "logic_gates": gates, "flip_flops": ffs}


def main():
    out = []
    for W, F in CONFIGS:
        s = simulate(W, F)
        g = synthesise(W, F)
        rec = {"W": W, "F": F, **s, **g}
        out.append(rec)
        print(f"real    W={W:2} F={F:2}: {g['logic_gates']:6} two-input gates + {g['flip_flops']:4} "
              f"flip-flops; {s['cycles_mean']:.0f} cycles mean ({s['cycles_max']} max); "
              f"max err {s['max_err_ulps']:.1f} ulp", flush=True)
        sc = simulate_complex(W, F)
        gc = synthesise(W, F, ComplexEmlGate)
        out.append({"W": W, "F": F, "complex": True, **sc, **gc})
        print(f"complex W={W:2} F={F:2}: {gc['logic_gates']:6} two-input gates + {gc['flip_flops']:4} "
              f"flip-flops; {sc['cycles_mean']:.0f} cycles mean ({sc['cycles_max']} max); "
              f"max err {sc['max_err_ulps']:.1f} ulp", flush=True)
    Path(__file__).with_name("hw_eml_gate_summary.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()

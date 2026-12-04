"""Measure the real fixed-point reversible EML oracle on basis states.

Run with the project Python, without a quantum SDK:

    .venv/bin/python experiments/quantum_eml_gate.py

For every (W, F, G) the oracle is built at three workspace levels
(``build_eml(reuse=0/1/2)``: fresh temporaries / recycled clean temporaries /
also uncomputed comparison temporaries) and the logical X/CNOT/Toffoli counts
and allocated qubits are reported.  Accuracy is measured by **bit-sliced**
simulation (``run_sliced``: every sample in one pass over the gates) against
**Arb** reference values: the exact ``eml(a, b) = exp(a) - log(b)`` at the
decoded inputs, evaluated as a ball by ``eml.circuit.Circuit``.  Each error is
therefore a certified interval; the reported maximum is its upper bound.

At W = 10 the sweep is exhaustive over the supported input grid (every
representable ``a`` with ``exp(a)`` in range, every positive ``b``), so its
maximum is a uniform error bound for that format.  At W = 16 and 24 inputs are
random plus edge cases, and the maximum is a sample maximum.  Inputs preserved
and workspace returned to |0> are checked on every simulated sample; outputs
are checked bit-identical across the three workspace levels.  A basis-state
simulation measures neither quantum hardware performance nor a speedup.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from flint import arb, ctx                                       # noqa: E402

from eml.circuit import Circuit                                  # noqa: E402
from eml.tree import EML, var                                    # noqa: E402
from quantum.eml_reversible import (bennett, build_eml, decode, encode_inputs,  # noqa: E402
                                    from_columns, run_sliced, to_columns)

PREC = 128
SPEC = Circuit()
SPEC_ROOT = SPEC.from_tree(EML(var("x"), var("y")))             # eml(x, y): leaves 1, 2


def reference(ai: int, bi: int, F: int):
    """Arb ball of exp(a) - log(b) at a = ai/2^F, b = bi/2^F (exact dyadics)."""
    old, ctx.prec = ctx.prec, PREC
    try:
        a = arb(ai) * arb(2) ** (-F)
        b = arb(bi) * arb(2) ** (-F)
        vals, _ = SPEC.evaluate_ball(PREC, env={1: a, 2: b})
        return vals[SPEC_ROOT].real
    finally:
        ctx.prec = old


def grid(W: int, F: int):
    scale = 1 << F
    hi = (1 << (W - 1)) - 1
    a_lo, a_hi = -(1 << (W - 1)), math.floor(math.log(hi / scale) * scale)
    return a_lo, a_hi, 1, hi


def inputs(W, F, exhaustive: bool, samples: int, seed: int):
    a_lo, a_hi, b_lo, b_hi = grid(W, F)
    if exhaustive:
        return [(ai, bi) for ai in range(a_lo, a_hi + 1) for bi in range(b_lo, b_hi + 1)]
    edges = [(ai, bi) for ai in (a_lo, -(1 << F), 0, a_hi) for bi in (b_lo, 1 << F, b_hi)]
    rng = random.Random(seed)
    rand = [(rng.randint(a_lo, a_hi),
             max(b_lo, min(b_hi, round(math.exp(rng.uniform(0, math.log(b_hi)))))))
            for _ in range(samples)]
    return edges + rand


def simulate(W, F, G, reuse, pairs):
    r, a, b, out, (_, _, _, n) = build_eml(W, F, G, reuse)
    oracle, result = bennett(r, out)
    enc = [encode_inputs(ai / (1 << F), bi / (1 << F), W, F, G) for ai, bi in pairs]
    cols, cnt = to_columns(r.c.nq, [(a, [e[0] for e in enc]), (b, [e[1] for e in enc])])
    t0 = time.perf_counter()
    run_sliced(oracle, cols)
    seconds = time.perf_counter() - t0
    mask = (1 << cnt) - 1
    keep = set(a + b + result)
    if any(cols[q] & mask for q in range(r.c.nq) if q not in keep):
        raise AssertionError("workspace not returned to |0>")
    if from_columns(cols, a, cnt) != [e[0] for e in enc] or from_columns(cols, b, cnt) != [e[1] for e in enc]:
        raise AssertionError("oracle changed its inputs")
    counts = Counter(len(g) for g in oracle)
    res = from_columns(cols, result, cnt)
    return res, n, {"allocated_qubits": r.c.nq, "logical_gates": len(oracle), "x": counts[1],
                    "cnot": counts[2], "toffoli": counts[3], "simulate_s": round(seconds, 2)}


def errors(res, pairs, refs, F, G, n):
    """Certified error intervals in output ulps (2^-F)."""
    old, ctx.prec = ctx.prec, PREC
    try:
        out = []
        for bits, ref in zip(res, refs):
            if bits >> (n - 1) & 1:
                bits -= 1 << n
            got = arb(bits) * arb(2) ** (-(F + G))
            e = abs(got - ref) * arb(2) ** F
            out.append((float(e.mid()), float(e.upper())))
        return out
    finally:
        ctx.prec = old


def measure(W, F, G, pairs, refs, exhaustive, check_levels):
    levels = {}
    outputs = {}
    for lvl in (0, 1, 2):
        res, n, info = simulate(W, F, G, lvl, pairs if (lvl == 2 or check_levels) else pairs[:256])
        levels[lvl] = info
        outputs[lvl] = res
    m = min(len(o) for o in outputs.values())
    if not all(o[:m] == outputs[2][:m] for o in outputs.values()):
        raise AssertionError("workspace levels disagree")
    errs = errors(outputs[2], pairs, refs, F, G, n)
    ups = [u for _, u in errs]
    mids = [e for e, _ in errs]
    worst = max(range(len(errs)), key=lambda j: ups[j])
    ai, bi = pairs[worst]
    return {"width": W, "fraction_bits": F, "guard_bits": G, "register_width": n,
            "sweep": "exhaustive" if exhaustive else "random + edges", "samples": len(pairs),
            "levels_compared_on": len(pairs) if check_levels else 256,
            "workspace": {f"level_{k}": v for k, v in levels.items()},
            "inputs_preserved": True, "workspace_clean": True, "outputs_identical_across_levels": True,
            "max_error_output_ulp_upper": max(ups),
            "rms_error_output_ulp": math.sqrt(sum(e * e for e in mids) / len(mids)),
            "share_within_half_ulp": sum(u <= 0.5 for u in ups) / len(ups),
            "share_within_one_ulp": sum(u <= 1.0 for u in ups) / len(ups),
            "worst_sample": {"a": ai / (1 << F), "b": bi / (1 << F), "error_output_ulp": errs[worst][0]},
            "reference": "Arb ball of exp(a) - log(b) (eml.circuit), 128 bits"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=1 << 16, help="random samples at W = 16 and 24")
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("quantum_eml_gate_summary.json"))
    args = parser.parse_args()
    start = time.monotonic()
    rows = []
    plan = [(10, 5, (2, 3, 4, 5, 6, 8), True), (16, 10, (4, 6, 8, 10), False), (24, 16, (4, 6, 8, 10), False)]
    for W, F, guards, exhaustive in plan:
        pairs = inputs(W, F, exhaustive, args.samples, args.seed)
        t0 = time.perf_counter()
        refs = [reference(ai, bi, F) for ai, bi in pairs]
        ref_s = time.perf_counter() - t0
        print(f"W={W}, F={F}: {len(pairs):,} inputs ({'exhaustive' if exhaustive else 'random + edges'}), "
              f"Arb references in {ref_s:.1f} s", flush=True)
        for G in guards:
            row = measure(W, F, G, pairs, refs, exhaustive, check_levels=(W == 10))
            rows.append(row)
            w = row["workspace"]
            print(f"  G={G:2}: max {row['max_error_output_ulp_upper']:.3f} ulp (certified), "
                  f"rms {row['rms_error_output_ulp']:.3f}, ≤½ ulp {100 * row['share_within_half_ulp']:.2f}%  | "
                  f"qubits {w['level_0']['allocated_qubits']:,} → {w['level_1']['allocated_qubits']:,} → "
                  f"{w['level_2']['allocated_qubits']:,}, Toffolis {w['level_0']['toffoli']:,} / "
                  f"{w['level_2']['toffoli']:,}  ({w['level_2']['simulate_s']} s)", flush=True)
    report = {"kind": "basis_state_simulation", "seed": args.seed, "rows": rows,
              "notes": ["Real positive-log domain; finite-precision approximation.",
                        "Logical gate counts include compute, output copy and uncompute.",
                        "Workspace levels: 0 fresh temporaries, 1 recycled clean temporaries "
                        "(same gates), 2 also uncomputed comparison temporaries (more gates).",
                        "Errors are certified intervals against Arb references; at W = 10 the sweep "
                        "is exhaustive over the supported grid, so the maximum is a uniform bound.",
                        "No claim of quantum hardware performance or speedup."],
              "seconds": round(time.monotonic() - start, 1)}
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()

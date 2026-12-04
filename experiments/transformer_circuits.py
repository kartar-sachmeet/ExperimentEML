"""Transformer math as EML circuits: gate counts and a numerical check.

Builds GELU (tanh form), softmax, layer norm, single-head attention and a
whole pre-LN transformer block as single DAGs of ``eml`` gates
(``eml.transformer``), with activations and weights as inputs, compiles each
once into an ``eml.circuit.Circuit``, evaluates it at random inputs in Arb
ball arithmetic (50 digits; each output is a rigorous enclosure of the
circuit's exact value) against a plain float reference, and
reports the circuit size and the time on one hardware complex ``eml`` gate
(~153 cycles per gate at 32 bits, ``experiments/hw_eml_gate.py``).

    python experiments/transformer_circuits.py
"""
from __future__ import annotations

import json
import argparse
import os
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.setrecursionlimit(200_000)

from eml import transformer as T          # noqa: E402
from eml import vocab                    # noqa: E402
from eml.tree import var                 # noqa: E402
from eml.lean_verify import LEAN_PROJECT  # noqa: E402

CYCLES_PER_GATE = 153     # complex gate, 32 bits (hw_eml_gate_summary.json)


class Inputs:
    def __init__(self):
        self.n, self.env, self.vals = 0, {}, {}

    def new(self, value):
        leaf = T.inp(self.n)
        self.env[f"v{self.n}"] = mp.mpf(value)
        self.n += 1
        return leaf, value

    def vec(self, rng, n, lo=-1.0, hi=1.0):
        pairs = [self.new(rng.uniform(lo, hi)) for _ in range(n)]
        return [p[0] for p in pairs], [p[1] for p in pairs]

    def mat(self, rng, r, c, lo=-1.0, hi=1.0):
        rows = [self.vec(rng, c, lo, hi) for _ in range(r)]
        return [x[0] for x in rows], [x[1] for x in rows]


def flat(xs):
    return [v for row in xs for v in row] if xs and isinstance(xs[0], list) else xs


def run(name, build, trials=5, seed=0, add="real", arithmetic="compact", digits=50):
    """Compile the component once (its structure does not depend on the input
    values), then evaluate every trial in Arb ball arithmetic."""
    prec = int(digits * 3.33) + 20
    worst, worst_rad, compiled, sites_all = 0.0, 0.0, None, set()
    t_build = t_eval = 0.0
    used = 0
    for t in range(trials):
        rng = random.Random(f"{name}-{seed}-{t}")
        I = Inputs()
        t0 = time.perf_counter()
        roots, want = build(I, rng, T.Ops(add, arithmetic))
        roots, want = flat(roots), flat(want)
        if compiled is None:
            compiled = T.Compiled(roots)
            compiled.constants(prec)
        t_build += time.perf_counter() - t0
        if len(roots) != len(compiled.roots):
            raise AssertionError(f"{name}: structure changed between trials")
        t0 = time.perf_counter()
        balls, sites = compiled.evaluate(I.env, prec, target=10.0 ** (10 - digits))
        used = max(used, compiled.last_prec)
        t_eval += time.perf_counter() - t0
        sites_all.update(sites)
        for z, w in zip(balls, want):
            mid = complex(z.mid())
            worst = max(worst, abs(mid - w) / max(1.0, abs(w)))
            worst_rad = max(worst_rad, float(z.rad()) / max(1.0, abs(w)))
    if worst > 1e-10:
        raise AssertionError(f"{name} ({arithmetic}) error {worst} exceeds 1e-10")
    g = compiled.gates
    return {"component": name, "inputs": I.n, "outputs": len(roots), "gates": g,
            "addition": add, "arithmetic": arithmetic, "trials": trials,
            "max_rel_err_vs_float": worst,
            "certified_radius": worst_rad, "arb_bits_used": used,
            "input_cut_sites": len(sites_all),
            "input_cut_sites_safe": compiled.c.cut_sites_safe(compiled.roots, sorted(sites_all)),
            "constant_cut_sites": compiled.constant_cut_sites,
            "constants_branch_corrected": compiled.branch_corrected,
            "build_and_compile_s": round(t_build, 3), "eval_ms_per_trial": round(1e3 * t_eval / trials, 2),
            "cycles_on_one_gate": g * CYCLES_PER_GATE}


def lean_bindings(lake):
    """Bind the Python primitive DAGs to the kernel-checked total templates."""
    x, y = var("x"), var("y")
    ops = T.Ops()
    rows = [("add", ops.add(x, y), "Ladder.addTotalTree (.var 0) (.var 1)", "Ladder.addTotal_spec"),
            ("sub", ops.sub(x, y), "Ladder.subTotalTree (.var 0) (.var 1)", "Ladder.subTotal_spec"),
            ("mul", ops.mul(x, y), "Transformer.mulTotalTree (.var 0) (.var 1)", "Transformer.mulTotal_spec"),
            ("div", ops.div(x, y), "Transformer.divPositiveTotalTree (.var 0) (.var 1)", "Transformer.divPositiveTotal_spec"),
            ("sqrt", ops.sqrt(x), None, "Transformer.sqrtPositiveTotal_spec")]
    # Bind the half constant's exact Python syntax separately. The sqrt
    # contract is parametric in a defined tree with value 1/2.
    def expression(root):
        ids = vocab._postorder(vocab.from_tree(root), set())
        lines = []
        for u in ids:
            key = vocab.node(u)
            if key[0] == "l":
                rhs = ".one" if key[1] == "1" else f".var {['x', 'y', 'z'].index(key[1])}"
            else:
                rhs = f".eml t{key[1]} t{key[2]}"
            lines.append(f"let t{u} : Tree := {rhs};")
        return "\n".join(lines) + f"\nt{ids[-1]}"
    half = expression(T.const(1, 2))
    rows[-1] = ("sqrt", rows[-1][1],
                f"Transformer.sqrtPositiveTotalTree (.var 0) ({half})", rows[-1][3])
    ops._k = (y, var("z"))
    rows.append(("GELU", ops.gelu(x),
                 "Transformer.geluTotalTree (.var 0) (.var 1) (.var 2)",
                 "Transformer.geluTotal_spec"))
    rows.append(("half", T.const(1, 2), "Compact.divTree .one Compact.twoNineTree",
                 "Transformer.rationalHalf_spec"))
    lines = ["import EML.Transformer", "set_option maxRecDepth 100000", "open EML"]
    for name, root, template, theorem in rows:
        lines.append(f"example : ({expression(root)}) = ({template}) := by rfl")
        lines.append(f"#print axioms {theorem}")
    with tempfile.TemporaryDirectory(prefix="TransformerBind-", dir=LEAN_PROJECT) as td:
        path = Path(td) / "TransformerBind.lean"
        path.write_text("\n".join(lines) + "\n")
        result = subprocess.run([lake, "env", "lean", str(path)], cwd=LEAN_PROJECT,
                                capture_output=True, text=True, timeout=300)
    if result.returncode:
        raise RuntimeError("Lean bindings failed:\n" + result.stdout + result.stderr)
    return {"status": "verified", "primitives": [row[0] for row in rows],
            "axiom_audit": result.stdout.strip()}


def check_zero_block():
    """A degenerate block exercises zeros in all projections and activations."""
    inputs = Inputs()
    def vec(n, value=0):
        return [inputs.new(value)[0] for _ in range(n)]
    def mat(rows, cols):
        return [vec(cols) for _ in range(rows)]
    X = mat(2, 2)
    P = {k: vec(2, int(k.startswith("g"))) for k in ("g1", "b1", "g2", "b2")}
    P.update({k: mat(2, 2) for k in ("Wq", "Wk", "Wv", "Wo")})
    P.update(W1=mat(4, 2), W2=mat(2, 4))
    with mp.workdps(60):
        values = T.evaluate(flat(T.Ops().block(X, P)), inputs.env)
        worst = max(abs(v) for v in values)
    if worst > mp.mpf("1e-35"):
        raise AssertionError(f"zero block output {worst}")
    return {"status": "passed", "max_abs_error": float(worst), "precision_digits": 60,
            "inputs": inputs.n, "input_kind": "activation and weight input leaves"}


def build_gelu(I, rng, ops):
    (x,), (xv,) = I.vec(rng, 1, -4, 4)
    return [ops.gelu(x)], [T.ref_gelu(xv)]


def build_softmax(I, rng, ops, n=4):
    x, xv = I.vec(rng, n, -3, 3)
    return ops.softmax(x), T.ref_softmax(xv)


def build_layernorm(I, rng, ops, n=4):
    x, xv = I.vec(rng, n, -2, 2)
    g, gv = I.vec(rng, n, 0.5, 1.5)
    b, bv = I.vec(rng, n, -0.5, 0.5)
    return ops.layernorm(x, g, b), T.ref_layernorm(xv, gv, bv)


def build_attention(I, rng, ops, seq=3, d=2):
    X, Xv = I.mat(rng, seq, d)
    W = [I.mat(rng, d, d) for _ in range(4)]
    return (ops.attention(X, *[w[0] for w in W]),
            T.ref_attention(Xv, *[w[1] for w in W]))


def build_block(I, rng, ops, seq=2, d=2, dff=4):
    X, Xv = I.mat(rng, seq, d)
    P, Pv = {}, {}
    for k, shape, lo, hi in [("g1", (d,), 0.5, 1.5), ("b1", (d,), -0.3, 0.3),
                             ("Wq", (d, d), -1, 1), ("Wk", (d, d), -1, 1), ("Wv", (d, d), -1, 1),
                             ("Wo", (d, d), -1, 1), ("g2", (d,), 0.5, 1.5), ("b2", (d,), -0.3, 0.3),
                             ("W1", (dff, d), -1, 1), ("W2", (d, dff), -1, 1)]:
        P[k], Pv[k] = I.vec(rng, shape[0], lo, hi) if len(shape) == 1 else I.mat(rng, *shape, lo, hi)
    return ops.block(X, P), T.ref_block(Xv, Pv)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=5)
    parser.add_argument("--no-lean", action="store_true")
    parser.add_argument("--lake", default=os.path.expanduser("~/.elan/bin/lake"))
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("transformer_circuits_summary.json"))
    args = parser.parse_args()
    if args.trials < 1:
        parser.error("--trials must be positive")
    t0 = time.monotonic()
    print("Checking Python-to-Lean bindings...", flush=True)
    binding = {"status": "skipped"} if args.no_lean else lean_bindings(args.lake)
    print("Checking zero transformer block...", flush=True)
    boundary = check_zero_block()
    print(f"Zero block: {boundary}", flush=True)
    rows = []
    for name, build in [("GELU (tanh form)", build_gelu), ("softmax, n = 4", build_softmax),
                        ("layer norm, n = 4", build_layernorm),
                        ("attention, seq 3, d 2", build_attention),
                        ("transformer block, seq 2, d 2, d_ff 4", build_block)]:
        for arithmetic, add in (("compact", "real"), ("compact", "total"), ("total", "total")):
            r = run(name, build, trials=args.trials, add=add, arithmetic=arithmetic)
            rows.append(r)
            print(f"{name:40} arithmetic={arithmetic:7} add={add:5}  {r['gates']:6} gates  {r['inputs']:3} inputs  "
                  f"err {r['max_rel_err_vs_float']:.1e}  ball {r['certified_radius']:.0e}  "
                  f"cut {r['input_cut_sites']}{'' if r['input_cut_sites_safe'] else ' (principal, on axis)'}  "
                  f"eval {r['eval_ms_per_trial']} ms/trial", flush=True)
    out = args.out
    out.write_text(json.dumps({"rows": rows, "lean_binding": binding, "zero_block": boundary,
                              "evaluation_precision_digits": 50,
                              "evaluator": "eml.circuit.Circuit + Arb balls (python-flint); constants audited "
                                           "against eml.exact_eval branch-exact forms",
                              "formal_scope": "bound primitive contracts and GELU; full block numerically checked",
                              "cycle_estimate_scope": "gate-count estimate assuming representable intermediates; no fixed-point block simulation",
                              "seconds": round(time.monotonic() - t0, 1)},
                              indent=1) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

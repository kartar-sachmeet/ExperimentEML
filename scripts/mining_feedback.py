"""Frozen-source ablation on the existing Layer 2 benchmark. Run as a module."""

import json
import runpy
from dataclasses import asdict
from pathlib import Path

import mpmath as mp
import numpy as np

from eml import exact_eval
from eml import math_ir as ir
from eml.compiler_pipeline import compile_and_mine_suite
from eml.ir_mitm_decoder import Layer2GpuMitmDecoder
from eml.mined_kernels import mine_for_search
from experiments.run_step3_math_and_physics_decoder import MATH, PHYSICS, SEED, probes


def sources():
    fixtures = runpy.run_path(
        str(Path(__file__).resolve().parents[1] / "tests/test_compiler_pipeline.py")
    )
    # Exclude phase, log-sum-exp, sine and cosine, which are also benchmark targets.
    subset = [
        p
        for p in fixtures["profile_workload"]()
        if p[0] not in {"phase", "max", "sin", "cos"}
    ]
    x, y, z = map(ir.var, "xyz")
    terms = (
        [u + v for u in (x, y) for v in (x, y)]
        + [u * v for u in (x, y) for v in (x, y)]
        + [x / y, y / x, x * x * x, y * y * y]
    )
    synthetic = []
    for i, t in enumerate(terms):
        synthetic.extend(
            [(f"left_{i}", "left", t.eml(z)), (f"right_{i}", "right", z.eml(t))]
        )
    return {"fixtures": subset, "synthetic": synthetic}


def check(result, fn, points):
    # A third panel is never passed into the search or its acceptance loop.
    with mp.workdps(80):
        actual = np.array(
            [
                exact_eval.evaluate(result.dag, dict(zip("xyz", row, strict=True)))
                for row in zip(*points, strict=True)
            ],
            dtype=complex,
        )
    expected = fn(*points)
    error = float(
        np.max(np.abs(actual - expected) / np.maximum(np.abs(expected), 1e-300))
    )
    if not error <= 1e-9:
        raise ValueError("Independent evaluation failed")
    return error


def main():
    targets = MATH | PHYSICS
    banks = {"baseline": ()}
    manifest = {}
    for label, programs in sources().items():
        result = compile_and_mine_suite(programs, verified_rewrites=True)
        families = {n: d for n, d, _ in programs}
        banks[label] = mine_for_search(
            result["commonalities"],
            source_families=families,
            heldout_families=set(targets) | {"math", "physics"},
        )
        manifest[label] = {
            "sources": families,
            "kernels": [asdict(k) for k in banks[label]],
            "rewrite_audit": asdict(result["rewrite_audit"]),
        }
    rng = np.random.default_rng(SEED)
    train, held, blind = probes(rng, 5), probes(rng, 7), probes(rng, 13)
    runs = []
    for cost in (0, 1):
        for label, bank in banks.items():
            d = Layer2GpuMitmDecoder(
                *train, bank_max_cost=cost, backend="cpu_soa", kernels=bank
            )
            d.build_bank()
            records = {}
            for name, fn in targets.items():
                r = d.decode(fn(*train), fn(*held), *held)
                records[name] = {
                    "solved": r.solved,
                    "checked": r.candidates_checked,
                    "blind_error": check(r, fn, blind) if r.solved else None,
                    "kernel": bank.index(r.kernel) if r.kernel else None,
                    "dag": hex(r.dag_godel_id) if r.solved else None,
                    "gates": r.eml_dag_size,
                }
            runs.append(
                {
                    "cost": cost,
                    "source": label,
                    "left_bank": d.bank_size,
                    "lookup_rows": len(d.exprs),
                    "new_rows": len(d.kernel_rows),
                    "solved": sum(r["solved"] for r in records.values()),
                    "targets": records,
                }
            )
    print(
        json.dumps(
            {"seed": SEED, "backend": "cpu_soa", "manifest": manifest, "runs": runs},
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()

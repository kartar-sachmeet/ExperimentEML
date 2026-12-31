"""Post-Audit Quantitative Verification & Benchmark of FSQJP Typed Discovery Primitives.

Includes all Round-2 Claude audit checks:
  1. Full 1,289-law corpus (`corpus/laws.jsonl.gz`) with mandatory mpmath confirmation,
     mixed Sheet/Flat probes, AND congruence vs root-only classification (`CONGRUENT` vs
     `ROOT_OR_EXP_ONLY`).
  2. Held-out 3-term & 4-term shared-scale E-007 generalizations (closing Claude W3).
  3. Adversarial negative controls including Claude W1 (`K*x - log x = K*x`, K ~ 6e10).
  4. Certified adaptive path lifting (closing Claude W12 `x^32` aliasing & W14 pole crossing)
     + non-abelian commutator loop on `log(log x)` around 0 and 1.
  5. Round-trip property audit of every invertible primitive + measured throughput vs
     raw `eml/covering.py` `eval_covering_vec`.
"""
from __future__ import annotations

import cmath
import gzip
import json
import math
import time
from collections import Counter
from pathlib import Path

import numpy as np

from eml.covering import Lifted, _MULTI_SHEET_PROBES, eval_covering_vec, parse_prefix, wide_probes
from eml.discovery_primitives import (
    PRIMITIVE_SPECS,
    Sort,
    SubgoalStatus,
    TypedDag,
    eval_dag_path_certified,
    eval_dag_vec,
    invert_subgoal,
    lift_eml_tree_to_dag,
    verify_law_fsq_and_jet,
)
from eml.tree import EML

REPO_ROOT = Path(__file__).resolve().parents[2]
CORPUS_PATH = REPO_ROOT / "corpus" / "laws.jsonl.gz"
OUT_JSON = REPO_ROOT / "docs" / "research" / "BRANCH_FREE_DISCOVERY_PRIMITIVES.json"
TWO_PI_I = 2j * math.pi

E007_NAMES = frozenset({
    "law_63", "law_114", "law_115",
    "lawi_932", "lawi_960", "lawi_1156", "lawi_1172",
})


def _mixed_probes(n: int = 16, seed: int = 20261229) -> list[dict[str, Lifted]]:
    rng = np.random.default_rng(seed)
    out: list[dict[str, Lifted]] = []
    for k in range(n):
        x = complex(rng.uniform(-0.8, 0.8), rng.uniform(-6.0, 6.0))
        y = complex(rng.uniform(-0.8, 0.8), rng.uniform(-6.0, 6.0))
        z = complex(rng.uniform(-0.8, 0.8), rng.uniform(-6.0, 6.0))
        if k % 2 == 0:
            out.append({"x": Lifted.sheet(x), "y": Lifted.flat(y), "z": Lifted.sheet(z)})
        else:
            out.append({"x": Lifted.flat(x), "y": Lifted.sheet(y), "z": Lifted.flat(z)})
    return out


def run_corpus_audit(wide_n: int = 96) -> dict[str, object]:
    probes = list(_MULTI_SHEET_PROBES) + wide_probes(wide_n, seed=20261229) + _mixed_probes(16)
    total = 0
    proj_counts = Counter()
    jet_counts = Counter()
    safety_counts = Counter()
    by_label: dict[str, Counter] = {}
    e007_details: list[dict[str, object]] = []
    root_only_names: list[str] = []
    proj_failures: list[dict[str, object]] = []

    t0 = time.perf_counter()
    with gzip.open(CORPUS_PATH, "rt", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            total += 1
            name = str(rec.get("name", f"row_{total}"))
            label = str(rec.get("label", "unknown"))
            lhs = parse_prefix(rec["lhs"])
            rhs = parse_prefix(rec["rhs"])

            res = verify_law_fsq_and_jet(lhs, rhs, probes, use_scaled=True, mp_confirm_samples=2)
            proj_counts[res["proj_verdict"]] += 1
            jet_counts[res["jet_verdict"]] += 1
            safety_counts[res["rewrite_safety"]] += 1
            by_label.setdefault(label, Counter())[res["rewrite_safety"]] += 1

            if res["rewrite_safety"] == "ROOT_OR_EXP_ONLY":
                root_only_names.append(name)
            if res["proj_verdict"] != "PASS":
                proj_failures.append({"name": name, "label": label, **res})
            if name in E007_NAMES:
                e007_details.append({"name": name, "label": label, **res})

    elapsed = time.perf_counter() - t0
    return {
        "total_laws": total,
        "probes_per_law": len(probes),
        "includes_mixed_sheet_flat_probes": True,
        "elapsed_s": round(elapsed, 3),
        "proj_verdicts": dict(proj_counts),
        "jet_verdicts": dict(jet_counts),
        "rewrite_safety_counts": dict(safety_counts),
        "root_only_count": len(root_only_names),
        "root_only_sample": root_only_names[:20],
        "by_flat_label_rewrite_safety": {k: dict(v) for k, v in sorted(by_label.items())},
        "e007_details": e007_details,
        "proj_non_pass": proj_failures[:10],
    }


def run_heldout_nterm_and_neg_controls() -> dict[str, object]:
    probes = list(_MULTI_SHEET_PROBES) + wide_probes(40, seed=777) + _mixed_probes(8, seed=778)
    sheet_probes = [p for p in probes if all(v.is_sheet for v in p.values())]

    one, x, y, z, e = (parse_prefix(s) for s in ("1", "x", "y", "z", "E 1 1"))
    # Held-out 3-term shared-scale family (Claude W3)
    g3 = lambda a: EML(a, EML(EML(a, x), EML(EML(EML(a, y), EML(EML(EML(a, one), one), one)), one)))
    r_3term = verify_law_fsq_and_jet(g3(z), g3(one), sheet_probes, use_scaled=True)

    # Held-out 4-term shared-scale family
    g4 = lambda a: EML(
        a,
        EML(
            EML(a, x),
            EML(
                EML(EML(a, y), EML(EML(EML(a, z), EML(EML(EML(a, one), one), one)), one)),
                one,
            ),
        ),
    )
    r_4term = verify_law_fsq_and_jet(g4(parse_prefix("E 1 1")), g4(one), sheet_probes, use_scaled=True)

    # Adversarial negative controls (including Claude W1 near-miss K*x - log x = K*x!)
    a1 = EML(e, EML(EML(one, x), one))
    t_big = EML(e, EML(EML(one, EML(a1, one)), one))
    neg_cases = [
        ("W1_absorption_Kx_minus_logx", EML(t_big, x), EML(t_big, one), "FAIL"),
        ("false_exp_id", parse_prefix("E x 1"), parse_prefix("x"), "FAIL"),
        ("false_swap", parse_prefix("E x y"), parse_prefix("E y x"), "FAIL"),
        ("false_near_scale", parse_prefix("E E x 1 1"), parse_prefix("E x 1"), "FAIL"),
    ]
    neg_out = []
    neg_all_ok = True
    for name, lhs, rhs, exp in neg_cases:
        res = verify_law_fsq_and_jet(lhs, rhs, probes, use_scaled=True)
        ok = res["proj_verdict"] == exp
        neg_all_ok &= ok
        neg_out.append({
            "name": name,
            "proj_verdict": res["proj_verdict"],
            "jet_verdict": res["jet_verdict"],
            "expected": exp,
            "ok": ok,
        })

    return {
        "heldout_3term_w3_passed": r_3term["proj_verdict"] == "PASS" and r_3term["jet_verdict"] == "PASS",
        "heldout_4term_passed": r_4term["proj_verdict"] == "PASS" and r_4term["jet_verdict"] == "PASS",
        "negative_controls_all_rejected": neg_all_ok,
        "negative_controls": neg_out,
    }


def run_certified_path_and_nonabelian_tests() -> dict[str, object]:
    d = TypedDag()
    xf = d.var_f("x")
    # 1. W12: x^32 on coarse 33-point initial grid -> certified subdivision gives exact 32
    z = xf
    for _ in range(5):
        z = d.mul_f(z, z)
    n32 = d.log_f(z)
    p32 = eval_dag_path_certified(d, n32, lambda t: {"x": (cmath.exp(TWO_PI_I * t), Sort.FLAT)}, np.linspace(0, 1, 34))

    # 2. W14: path through x=0 MUST raise ZeroDivisionError
    pole_rejected = False
    try:
        eval_dag_path_certified(d, d.log_f(xf), lambda t: {"x": (complex(-1.0 + 2.0 * t), Sort.FLAT)}, np.linspace(0, 1, 10))
    except ZeroDivisionError:
        pole_rejected = True

    # 3. Non-abelian commutator loop around 0 and 1 for log(log(x))!
    # Start at x0 = 0.5 (strictly distance >= 0.5 from BOTH singularities 0 and 1!).
    # Loop A: CCW circle |x| = 0.5 around 0 (encloses 0 only).
    # Loop B: CCW circle |x - 1| = 0.5 around 1 (encloses 1 only, where log(x) = 0 on sheet 0).
    # Commutator A * B * A^{-1} * B^{-1} returns exact -2*pi*i (non-abelian pi_1(C\{0,1}) = F_2)!
    ll = d.log_f(d.log_f(xf))
    def comm_path(t: float) -> dict[str, tuple[complex, Sort]]:
        if t <= 0.25:
            u = t / 0.25
            x = 0.5 * cmath.exp(TWO_PI_I * u)
        elif t <= 0.50:
            u = (t - 0.25) / 0.25
            x = 1.0 - 0.5 * cmath.exp(TWO_PI_I * u)
        elif t <= 0.75:
            u = (t - 0.50) / 0.25
            x = 0.5 * cmath.exp(-TWO_PI_I * u)
        else:
            u = (t - 0.75) / 0.25
            x = 1.0 - 0.5 * cmath.exp(-TWO_PI_I * u)
        return {"x": (x, Sort.FLAT)}

    pcomm = eval_dag_path_certified(d, ll, comm_path, np.linspace(0.0, 1.0, 129))
    comm_is_nonabelian = abs(abs(pcomm.monodromy_delta) - 2.0 * math.pi) < 1e-10

    return {
        "w12_x32_certified_winding": round(p32.cut_site_windings[n32]),
        "w12_subdivisions_used": p32.subdivisions_used,
        "w14_pole_crossing_rejected": pole_rejected,
        "nonabelian_commutator_delta": str(pcomm.monodromy_delta),
        "nonabelian_commutator_is_2pi": comm_is_nonabelian,
        "all_passed": (round(p32.cut_site_windings[n32]) == 32 and pole_rejected and comm_is_nonabelian),
    }


def run_inversion_and_speed_benchmark() -> dict[str, object]:
    """Property-test every invertible op (computing exact count from passing tests!) + throughput vs baseline."""
    rng = np.random.default_rng(42)
    P = 32
    w1 = rng.uniform(-0.8, 0.8, P) + 1j * rng.uniform(-10.0, 10.0, P)
    w2 = rng.uniform(-0.8, 0.8, P) + 1j * rng.uniform(-10.0, 10.0, P)
    f1 = rng.uniform(0.3, 1.2, P) + 1j * rng.uniform(-0.8, 0.8, P)
    f2 = rng.uniform(0.3, 1.2, P) + 1j * rng.uniform(-0.8, 0.8, P)
    r1 = rng.uniform(0.4, 1.5, P) + 1j * rng.uniform(-0.6, 0.6, P)
    r2 = rng.uniform(0.4, 1.5, P) + 1j * rng.uniform(-0.6, 0.6, P)
    ones = np.ones(P, dtype=np.complex128)

    # Round-trip property check for unary & binary invertible ops
    exact_ops_verified: set[str] = set()
    family_ops_verified: set[str] = set()
    d = TypedDag()
    xs, ys = d.var_s("x"), d.var_s("y")
    xf, yf = d.var_f("a"), d.var_f("b")
    q1n = d.mul_sq(xs, d.promote_fq(xf))
    q2n = d.mul_sq(ys, d.promote_fq(yf))
    env_rt = {
        "x": (w1, Sort.SHEET), "y": (w2, Sort.SHEET),
        "a": (r1, Sort.FLAT), "b": (r2, Sort.FLAT),
    }

    unary_cases = [
        ("EXP", d.exp(xf), r1, ones, 0),
        ("LOG_S", d.log_s(xs), w1, ones, 0),
        ("INV_S", d.inv_s(xs), w1, ones, 0),
        ("NEG_S", d.neg_s(xs), w1, ones, 0),
        ("SQR_S", d.sqr_s(xs), w1, ones, 0),
        ("SQRT_S", d.sqrt_s(xs), w1, ones, 0),
        ("DECK", d.deck(xs, 3), w1, ones, 3),
        ("NEG_F", d.neg_f(xf), r1, ones, 0),
        ("INV_F", d.inv_f(xf), r1, ones, 0),
        ("PROMOTE_SQ", d.promote_sq(xs), w1, ones, 0),
        ("PROMOTE_FQ", d.promote_fq(xf), r1, ones, 0),
        ("NEG_Q", d.neg_q(q1n), w1, r1, 0),
        ("INV_Q", d.inv_q(q1n), w1, r1, 0),
        ("DECK_Q", d.deck_q(q1n, -2), w1, r1, -2),
        ("PROJ_S", d.proj_s(xs), w1, ones, 0),
        ("LOG_F", d.log_f(xf), r1, ones, 0),
        ("LOG1P_F", d.log1p_f(xf), r1, ones, 0),
        ("EXPM1_F", d.expm1_f(xf), r1, ones, 0),
    ]
    for op, nid, exp_w, exp_r, prm in unary_cases:
        ev = eval_dag_vec(d, nid, env_rt)
        inv = invert_subgoal(op, ev.w, ev.r, 0, param=prm)
        if inv.status == SubgoalStatus.EXACT:
            assert float(np.max(np.abs(inv.w - exp_w))) < 1e-10, op
            if PRIMITIVE_SPECS[op].arg_sorts[0] == Sort.SCALED:
                assert float(np.max(np.abs(inv.r - exp_r))) < 1e-10, op
            exact_ops_verified.add(op)
        elif inv.status == SubgoalStatus.FAMILY_2PI_I:
            assert float(np.max(np.abs(np.exp(inv.w) - np.exp(exp_w)))) < 1e-10, op
            family_ops_verified.add(op)

    binary_cases = [
        ("MUL_S", d.mul_s(xs, ys), (w1, ones), (w2, ones)),
        ("DIV_S", d.div_s(xs, ys), (w1, ones), (w2, ones)),
        ("POW_SF", d.pow_sf(xs, xf), (w1, ones), (r1, ones)),
        ("ADD_F", d.add_f(xf, yf), (r1, ones), (r2, ones)),
        ("SUB_F", d.sub_f(xf, yf), (r1, ones), (r2, ones)),
        ("MUL_F", d.mul_f(xf, yf), (r1, ones), (r2, ones)),
        ("DIV_F", d.div_f(xf, yf), (r1, ones), (r2, ones)),
        ("EML_FS", d.eml_fs(xf, ys), (r1, ones), (w2, ones)),
        ("MUL_SQ", d.mul_sq(xs, q2n), (w1, ones), (w2, r2)),
        ("DIV_SQ", d.div_sq(xs, q2n), (w1, ones), (w2, r2)),
        ("MUL_QQ", d.mul_qq(q1n, q2n), (w1, r1), (w2, r2)),
        ("DIV_QQ", d.div_qq(q1n, q2n), (w1, r1), (w2, r2)),
        ("ADD_SS_Q", d.add_ss_q(xs, ys), (w1, ones), (w2, ones)),
        ("SUB_SS_Q", d.sub_ss_q(xs, ys), (w1, ones), (w2, ones)),
        ("EML_FQ", d.eml_fq(xf, yf), (r1, ones), (r2, ones)),
    ]
    for op, nid, c0, c1 in binary_cases:
        ev = eval_dag_vec(d, nid, env_rt)
        for ci, (target, sib) in enumerate(((c0, c1), (c1, c0))):
            inv = invert_subgoal(op, ev.w, ev.r, ci, sib)
            if inv.status == SubgoalStatus.EXACT:
                assert float(np.max(np.abs(inv.w - target[0]))) < 1e-9, (op, ci)
                exact_ops_verified.add(op)
            elif inv.status == SubgoalStatus.FAMILY_2PI_I:
                assert float(np.max(np.abs(np.exp(inv.w) - np.exp(target[0])))) < 1e-9, (op, ci)
                family_ops_verified.add(op)

    # Throughput comparison: FSQJP vs existing `eval_covering_vec` on law_63 LHS over 16,384 probes
    law63_tree = parse_prefix("E y E E y x E E E y 1 1 1")
    dag_b, root_b = lift_eml_tree_to_dag(law63_tree, var_sorts={"x": Sort.SHEET, "y": Sort.SHEET}, use_scaled=True)
    N_PROBES = 16384
    wx = rng.uniform(-0.4, 0.4, N_PROBES) + 1j * rng.uniform(-10.0, 10.0, N_PROBES)
    wy = rng.uniform(-0.4, 0.4, N_PROBES) + 1j * rng.uniform(-10.0, 10.0, N_PROBES)
    env_fsq = {"x": (wx, Sort.SHEET), "y": (wy, Sort.SHEET)}
    env_cov = {"x": (wx, np.ones(N_PROBES, dtype=bool)), "y": (wy, np.ones(N_PROBES, dtype=bool))}

    # Warmup
    eval_dag_vec(dag_b, root_b, env_fsq, compute_jet=False)
    eval_dag_vec(dag_b, root_b, env_fsq, compute_jet=True, jet_vars=("x", "y"))
    eval_covering_vec(law63_tree, env_cov)

    reps = 20
    t0 = time.perf_counter()
    for _ in range(reps):
        eval_covering_vec(law63_tree, env_cov)
    t_cov = (time.perf_counter() - t0) / reps

    t0 = time.perf_counter()
    for _ in range(reps):
        eval_dag_vec(dag_b, root_b, env_fsq, compute_jet=False)
    t_fsq = (time.perf_counter() - t0) / reps

    t0 = time.perf_counter()
    for _ in range(reps):
        eval_dag_vec(dag_b, root_b, env_fsq, compute_jet=True, jet_vars=("x", "y"))
    t_jet = (time.perf_counter() - t0) / reps

    non_leaf = [s for s in PRIMITIVE_SPECS.values() if len(s.arg_sorts) > 0]
    return {
        "total_primitives": len(PRIMITIVE_SPECS),
        "non_leaf_primitives": len(non_leaf),
        "cut_free_non_leaf": sum(1 for s in non_leaf if s.cut_free),
        "cut_boundary_ops": [s.name for s in non_leaf if not s.cut_free],
        "verified_exact_invertible_ops": len(exact_ops_verified),
        "verified_family_invertible_ops": len(family_ops_verified - exact_ops_verified),
        "bench_expr": "law_63 LHS (E y E E y x E E E y 1 1 1)",
        "bench_dag_nodes": len(dag_b),
        "bench_probes": N_PROBES,
        "baseline_eval_covering_vec_ms": round(t_cov * 1000, 3),
        "fsq_val_only_ms": round(t_fsq * 1000, 3),
        "fsq_val_plus_2var_jet_ms": round(t_jet * 1000, 3),
        "speedup_vs_eval_covering_vec": round(t_cov / t_fsq, 2),
        "fsq_node_evals_per_sec": round((len(dag_b) * N_PROBES) / t_fsq),
    }


def main() -> int:
    corpus = run_corpus_audit(wide_n=96)
    heldout = run_heldout_nterm_and_neg_controls()
    paths = run_certified_path_and_nonabelian_tests()
    bench = run_inversion_and_speed_benchmark()

    report = {
        "corpus_audit": corpus,
        "heldout_and_negative_controls": heldout,
        "certified_path_and_nonabelian": paths,
        "inversion_and_speed_benchmark": bench,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "corpus_summary": {k: v for k, v in corpus.items() if k not in ("e007_details", "root_only_sample", "proj_non_pass")},
        "e007_proj_pass": sum(1 for r in corpus["e007_details"] if r["proj_verdict"] == "PASS"),
        "e007_total": len(corpus["e007_details"]),
        "heldout_and_neg": {k: v for k, v in heldout.items() if k != "negative_controls"},
        "paths": paths,
        "bench": bench,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

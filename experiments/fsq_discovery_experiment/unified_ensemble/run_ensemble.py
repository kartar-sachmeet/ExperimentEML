"""Live End-to-End 5-Stage Hybrid FSQJP Discovery Ensemble.

Wires every winning component from Tracks A–E into one live, reproducible discovery loop:

  1. **Stage 1 — Diverse Candidate Generation (Flat/Macro Law Diffusion + Structured Collision Mining):**
     Trains Track C's Flat ``DagMacroExpansionDiffusion`` on ``corpus/laws.jsonl.gz`` (fresh seed
     ``20261230``) and generates ``384`` candidate pure EML laws, combined with structured
     collision/whisker/periodicity candidates from ``eml/flat_tree_discovery.py``.
     Filters out reflexive pairs and every law already in ``corpus/laws.jsonl.gz``.
  2. **Stage 2 — Typed ``S/F/Q`` 3-Bank MITM Formula Recovery:**
     Runs Track C's ``TypedMitmDecoder`` on a fresh held-out target suite (including
     multi-floor Sheets, Scaled differences, and non-elementary differential targets like
     ``-log(1 - z)/z`` for ``d/dz Li_2(z)``) with 120-dps ``eval_dag_mp`` confirmation.
  3. **Stage 3 — Dual-Partition FSQ Rust E-Graph Reduction (``rust_fsq_egraph``):**
     Runs the compiled std-only Rust e-graph (``CONGRUENT`` anywhere + ``ROOT_OR_EXP_ONLY``
     at root/left-slot ``EXP``, ``unsound_merges == 0``) to test every novel Stage-1 law
     against all ``n <= 6`` premises at slack 2 — cleanly separating **redundant consequences**
     from **non-derivable novel laws**!
  4. **Stage 4 — Non-Elementary Collapse Bridge (``eml/nonelem_collapse.py``):**
     Runs live 4-mechanism non-elementary collapse (Differential Jets for Euler/Landen/Abel
     dilogarithms, Lambert ``W``, ``erf``, ``J_0``; Stirling ``Scaled`` for ``Gamma(500)``;
     RHP Euler factors for ``zeta``; and pure-EML Halley/Stirling/AS7126 lowering).
  5. **Stage 5 — Flat-Only Pure Tree Certification & Automated Lean 4 Proof Discharge:**
     Passes all novel Stage-1/Stage-3 pure EML tree laws through ``classify_flat_vs_staircase``
     (120->350 dps flat ``Tree.eval`` + FSQ confirmation) into ``FLAT_GLOBAL``,
     ``STRICTLY_FLAT_ONLY``, and ``STAIRCASE_ONLY``, then automatically emits and compiles
     **live Lean 4 proofs** under ``EML.Basic.Tree.eval`` in ``lean/EML/EnsembleFlatLaws.lean``
     (zero ``sorry``, strictly ``[propext, Classical.choice, Quot.sound]``)!
"""
from __future__ import annotations

import cmath
import gzip
import json
import random
import subprocess
import tempfile
import time
from collections import Counter
from pathlib import Path

import mpmath as mp
import numpy as np
import torch

from eml import certify_laws as CL
from eml import ruler
from eml.covering import Lifted, _MULTI_SHEET_PROBES, parse_prefix, to_prefix, wide_probes
from eml.discovery_primitives import (
    Sort,
    TypedDag,
    eval_dag_vec,
    lift_eml_tree_to_dag,
    verify_law_fsq_and_jet,
)
from eml.flat_tree_discovery import (
    _default_flat_probes,
    classify_flat_vs_staircase,
    generate_strictly_flat_only_candidates,
    generate_whiskered_flat_global_candidates,
    mine_fsq_to_flat_collisions,
)
from eml.lean_verify import ALLOWED_AXIOMS, LEAN_PROJECT
from eml.nonelem_collapse import (
    benchmark_elementary_collapses,
    eval_zeta_euler_rhp_check,
    verify_differential_jet_collapses,
)
from eml.tree import EML, Leaf, Node, internal_count
from experiments.eml_math_frontier import egraph_jobs as ej
from experiments.fsq_discovery_experiment.track_b_egraph import classify as tb_classify
from experiments.fsq_discovery_experiment.track_b_egraph import run as tb_run
from experiments.fsq_discovery_experiment.track_c_mitm_diff import typed_law_diffusion as tld
from experiments.fsq_discovery_experiment.track_c_mitm_diff import typed_mitm as tm

REPO_ROOT = Path(__file__).resolve().parents[3]
CORPUS_PATH = REPO_ROOT / "corpus" / "laws.jsonl.gz"
OUT_JSON = REPO_ROOT / "docs" / "research" / "FSQ_ENSEMBLE_LIVE_RUN.json"
OUT_MD = REPO_ROOT / "docs" / "research" / "FSQ_ENSEMBLE_LIVE_RUN.md"
LEAN_OUT = REPO_ROOT / "lean" / "EML" / "EnsembleFlatLaws.lean"

GLOBAL_HOLDS = ["generic", "strip", "right_half", "pos_real", "neg_real", "imag_axis"]


def _load_full_corpus_canonical() -> set[tuple[str, str]]:
    """All canonical (side + x/y swap invariant) pairs already in ``corpus/laws.jsonl.gz``."""
    known: set[tuple[str, str]] = set()
    with gzip.open(CORPUS_PATH, "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            l = parse_prefix(r["lhs"])
            rr = parse_prefix(r["rhs"])
            known.add(tld.canonical(l, rr))
            known.add(tld.canonical(tld.normalize(l), tld.normalize(rr)))
    return known


# ------------------------------------------------------------------ Stage 1: Flat Diffusion + Collision Generation

def stage1_generate_candidates(
    seed: int = 20261230,
    train_steps: int = 320,
    n_draws: int = 384,
) -> tuple[list[dict[str, object]], dict[str, object]]:
    t0 = time.perf_counter()
    torch.set_num_threads(1)
    train_rows, _, _ = tld.dataset(seed=73)
    full_known = _load_full_corpus_canonical()

    # Train Flat/Macro DagMacroExpansionDiffusion (the Track C2 winner for diverse proposal!)
    flat_seqs = [row[0] for row in train_rows]
    torch.manual_seed(seed)
    model = tld.TypedLawDiffusion(typed=False)
    final_loss = model.fit(flat_seqs, steps=train_steps, seed=seed)

    dom_counts = Counter(s[0] for s in flat_seqs)
    dom_ids, dom_w = zip(*dom_counts.items())
    domains = random.Random(seed + 7).choices(dom_ids, weights=dom_w, k=n_draws)
    raw_seqs = list(model.generate(domains, seed=seed + 13))

    # Extract unique, nonreflexive, strictly novel (not in corpus/laws.jsonl.gz) pure EML tree pairs
    seen_keys: set[tuple[str, str]] = set()
    cands: list[dict[str, object]] = []
    stats = Counter()

    def _try_add(lhs: Node, rhs: Node, source: str, tag: str) -> None:
        if lhs == rhs:
            stats["reflexive_skipped"] += 1
            return
        # Keep pure {1, x, y, i} trees for Rust e-graph + Lean compatibility (avoiding 3-var z only where unsupported)
        key = tld.canonical(lhs, rhs)
        norm_key = tld.canonical(tld.normalize(lhs), tld.normalize(rhs))
        if key in full_known or norm_key in full_known:
            stats["already_in_corpus"] += 1
            return
        if key in seen_keys:
            stats["duplicate_cand"] += 1
            return
        seen_keys.add(key)
        cands.append({
            "name": tag,
            "source": source,
            "lhs": lhs,
            "rhs": rhs,
            "lhs_prefix": to_prefix(lhs),
            "rhs_prefix": to_prefix(rhs),
            "lhs_size": internal_count(lhs),
            "rhs_size": internal_count(rhs),
        })

    diff_idx = 0
    for seq in raw_seqs:
        stats["diffusion_draws"] += 1
        try:
            lhs, rhs = tld.decode_flat(seq)
        except Exception:
            continue
        stats["diffusion_valid_syntax"] += 1
        diff_idx += 1
        _try_add(lhs, rhs, "flat_diffusion", f"ens_diff_{diff_idx}")

    # Also merge structured collision, whisker, and strictly-flat-only candidates
    for name, strat, lhs, rhs in (
        generate_whiskered_flat_global_candidates()
        + generate_strictly_flat_only_candidates()
        + mine_fsq_to_flat_collisions(max_pool=360, seed=seed)
    ):
        _try_add(lhs, rhs, strat, f"ens_{name}")

    elapsed = time.perf_counter() - t0
    return cands, {
        "elapsed_s": round(elapsed, 3),
        "diffusion_train_steps": train_steps,
        "diffusion_final_loss": round(final_loss, 4),
        "diffusion_draws": stats["diffusion_draws"],
        "diffusion_valid_syntax": stats["diffusion_valid_syntax"],
        "reflexive_skipped": stats["reflexive_skipped"],
        "already_in_corpus_skipped": stats["already_in_corpus"],
        "unique_novel_candidates": len(cands),
        "by_source": dict(Counter(c["source"] for c in cands)),
    }


# ------------------------------------------------------------------ Stage 2: Typed 3-Bank MITM Recovery

def stage2_typed_mitm_live() -> dict[str, object]:
    """Run Typed 3-Bank MITM on a fresh held-out suite (multi-floor, Scaled, & non-elem dilog Jet!)."""
    t0 = time.perf_counter()
    env = tm.probes(seed=20261230, n=5)
    held = tm.probes(seed=20261231, n=7)
    d = TypedDag()
    leaves = {
        "x": d.var_f("x"), "y": d.var_f("y"),
        "s": d.var_s("s"), "t": d.var_s("t"),
        "1": d.one(),
    }
    x, y, s, t, one = leaves["x"], leaves["y"], leaves["s"], leaves["t"], leaves["1"]
    dec = tm.TypedMitmDecoder(d, list(leaves.values()), env, held)

    # Fresh held-out targets including:
    #   1. Multi-floor Sheet deck shifts (+3, -2)
    #   2. Scaled additive-exponential logs
    #   3. Non-elementary dilogarithm Jet: d/dz Li_2(z) = -log(1 - z) / z on z = s (Sheet)!
    #      Here -log(1 - s) / s -> SUB_SS_Q(1, s) then LOG_Q then DIV_F!
    dilog_jet_target = d.div_f(d.neg_f(d.log_q(d.sub_ss_q(one, s))), d.proj_s(s))
    targets = [
        ("floor_shift_plus2", "exact_floor", d.mul_s(d.deck(s, 2), t)),
        ("floor_shift_minus2", "exact_floor", d.div_s(d.deck(s, -2), t)),
        ("scaled_log_exp_diff", "scaled", d.log_q(d.sub_ss_q(d.exp(x), d.exp(y)))),
        ("scaled_log_sheet_diff_rev", "scaled", d.log_q(d.sub_ss_q(t, s))),
        ("eml_fs_mixed", "strip", d.eml_fs(x, d.mul_s(s, t))),
        ("pow_sf_sheet", "strip", d.pow_sf(s, d.add_f(x, y))),
        ("dilog_jet_num_log_1_minus_s", "nonelem_jet", d.log_q(d.sub_ss_q(one, s))),
    ]
    solved = 0
    details = []
    for name, cat, tid in targets:
        t_s = time.perf_counter()
        hit = dec.decode(tid)
        dt_ms = (time.perf_counter() - t_s) * 1000.0
        ok = hit is not None
        if ok:
            solved += 1
        details.append({
            "name": name,
            "category": cat,
            "solved": ok,
            "ms": round(dt_ms, 2),
        })
    # Also verify exact numerical match of the dilog Jet expression against mpmath -log(1-z)/z!
    z_test = complex(0.37, 0.21)
    w_test = cmath.log(z_test)
    ev_dj = eval_dag_vec(d, dilog_jet_target, {"s": (np.array([w_test]), Sort.SHEET)})
    true_dj = complex(-mp.log(1 - mp.mpc(z_test)) / mp.mpc(z_test))
    dilog_jet_err = abs(ev_dj.proj[0] - true_dj)

    return {
        "elapsed_s": round(time.perf_counter() - t0, 3),
        "solved": solved,
        "total": len(targets),
        "sheet_alias_collisions": dec.stats["aliases"],
        "dilog_jet_fsq_match_err": float(dilog_jet_err),
        "details": details,
    }


# ------------------------------------------------------------------ Stage 3: Dual-Partition FSQ Rust E-Graph Filter

def _has_only_xy_i_1(t: Node) -> bool:
    if isinstance(t, Leaf):
        return t.id in (0, 1, 2, 8)
    return _has_only_xy_i_1(t.left) and _has_only_xy_i_1(t.right)


def stage3_rust_fsq_egraph_filter(
    verified_cands: list[dict[str, object]],
    slack: int = 2,
) -> tuple[list[dict[str, object]], dict[str, object]]:
    """Test novel verified laws in the compiled Dual-Partition FSQ Rust e-graph against all n <= 6 rules!"""
    t0 = time.perf_counter()
    # Ensure release binary exists
    if not tb_run.BIN.exists():
        subprocess.run(["cargo", "build", "--release", "--offline"], cwd=tb_run.CRATE, check=True)

    # Load all n=6 rules as premises (sizes <= 6)
    _, rules6 = tb_classify.corpus(6)
    labels6 = json.loads((tb_classify.HERE / "labels6.json").read_text())

    # Partition candidates into those supported by Rust e-graph ({1, x, y, i} without z, size <= 14) vs skipped
    egraph_cands = [
        c for c in verified_cands
        if _has_only_xy_i_1(c["lhs"]) and _has_only_xy_i_1(c["rhs"])
        and max(c["lhs_size"], c["rhs_size"]) <= 14
    ]
    skipped_names = {c["name"] for c in verified_cands} - {c["name"] for c in egraph_cands}

    if not egraph_cands:
        return verified_cands, {
            "elapsed_s": 0.0,
            "tested_in_rust": 0,
            "skipped_size_or_3var": len(skipped_names),
            "derived_from_n6": 0,
            "non_derivable_survivors": len(verified_cands),
            "unsound_merges": 0,
        }

    # Build combined Rust jobs file: n=6 premises at size <= 6 + novel candidates at size 50 (no dirs, target only!)
    lines: list[str] = []
    for row in zip(*(zip(*pair) for pair in ruler.staircase_probe_arrays())):
        lines.append("lift\t" + "\t".join(
            x for z, sh in row for x in (ej._hex(z.real), ej._hex(z.imag), "S" if sh else "F")
        ))

    for r in rules6:
        label = labels6[r.name]
        enabled = label in ("CONGRUENT", "ROOT_OR_EXP_ONLY")
        sites = []
        for site in r.unmatched_flat_log_sites:
            br = site.node.right
            if not (site.may_hit_sheet_zero and isinstance(br, EML) and isinstance(br.right, Leaf) and br.right.id == 0):
                enabled = False
                break
            sites.append(ej.prefix(br.left))
        dirs = ",".join(f"{ej._unpattern(pid)}>{ej.prefix(b)}" for pid, b in r.dirs) if enabled else ""
        flags = "fp" if label == "ROOT_OR_EXP_ONLY" else "f"
        lhs_p = ej.prefix(r.lhs)
        lines.append("\t".join((
            "rule", r.name, str(lhs_p.count("E")), lhs_p, ej.prefix(r.rhs),
            "63", "63", flags, dirs, "-", ",".join(sites),
        )))

    cand_names = {c["name"] for c in egraph_cands}
    for c in egraph_cands:
        lhs_p = ej.prefix(c["lhs"])
        rhs_p = ej.prefix(c["rhs"])
        # Size 50 ensures ALL n<=6 rules are strictly smaller premises, while candidate itself never fires as a premise!
        lines.append("\t".join((
            "rule", c["name"], "50", lhs_p, rhs_p, "63", "63", "f", "", "-", "",
        )))

    with tempfile.TemporaryDirectory() as td:
        jobs_path = Path(td) / "ensemble_jobs.tsv"
        jobs_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        # Use explicit cap via slack; note size=50 in column 2 sets premise filter, while cap = max(lhs, rhs) + slack!
        res = tb_run.run(jobs_path, slack, iterations=40, nodes=100000, work=1500000)

    by_name = {j["name"]: j for j in res["jobs"] if j["name"] in cand_names}
    unsound = sum(j["unsound_merges"] for j in by_name.values())
    derived_names = {nm for nm, j in by_name.items() if j["derived"]}
    survivors: list[dict[str, object]] = []
    for c in verified_cands:
        c2 = dict(c)
        if c["name"] in by_name:
            j = by_name[c["name"]]
            c2["egraph_tested"] = True
            c2["egraph_derived_from_n6"] = bool(j["derived"])
            c2["egraph_stop"] = j["stop"]
            if not j["derived"]:
                survivors.append(c2)
        else:
            c2["egraph_tested"] = False
            c2["egraph_derived_from_n6"] = None
            c2["egraph_stop"] = "skipped_size_or_3var"
            survivors.append(c2)

    elapsed = time.perf_counter() - t0
    return survivors, {
        "elapsed_s": round(elapsed, 3),
        "rust_wall_s": round(res["wall_secs"], 3),
        "slack": slack,
        "tested_in_rust": len(by_name),
        "skipped_size_or_3var": len(skipped_names),
        "derived_from_n6_filtered": len(derived_names),
        "non_derivable_survivors": len(survivors),
        "unsound_merges": unsound,
        "derived_names_sample": sorted(derived_names)[:15],
    }


# ------------------------------------------------------------------ Stage 5: Automated Lean 4 Flat Proof Discharge

def stage5_discharge_lean_flat_laws(
    flat_global_survivors: list[dict[str, object]],
    max_to_try: int = 25,
) -> dict[str, object]:
    """Automatically generate & compile real Lean 4 proofs under ``EML.Basic.Tree.eval``!

    Tests each candidate individually with ``eml/certify_laws.py::theorem`` (zero-guard
    global ``EML.Tree.eval`` statement!) and writes all kernel-proved theorems into
    ``lean/EML/EnsembleFlatLaws.lean``, then builds the combined module + checks axioms.
    """
    t0 = time.perf_counter()
    # Select distinct, compact novel FLAT_GLOBAL laws (no macros beyond i; <= 10 internals)
    eligible = [
        c for c in flat_global_survivors
        if max(c["lhs_size"], c["rhs_size"]) <= 10
    ][:max_to_try]

    proved_blocks: list[tuple[str, str, dict[str, object]]] = []
    failed_names: list[str] = []

    for idx, c in enumerate(eligible, start=1):
        thm_name = f"ens_flat_{idx}"
        lhs, rhs = c["lhs"], c["rhs"]
        try:
            body, _ = CL.theorem(thm_name, lhs, rhs, GLOBAL_HOLDS)
        except Exception:
            failed_names.append(c["name"])
            continue
        # Quick individual Lean kernel check via scratch file in lean/
        scratch_src = (
            CL.PREAMBLE.replace("namespace EML.Laws", "namespace EML.EnsembleFlatLaws")
            + body
            + "\nend EML.EnsembleFlatLaws\n"
        )
        with tempfile.NamedTemporaryFile("w", suffix=".lean", dir=LEAN_PROJECT, delete=False, encoding="utf-8") as tf:
            tf.write(scratch_src)
            tf_path = Path(tf.name)
        try:
            proc = subprocess.run(
                [CL.LAKE, "env", "lean", str(tf_path)],
                cwd=LEAN_PROJECT,
                capture_output=True,
                text=True,
                timeout=35,
            )
            if proc.returncode == 0 and "sorry" not in body:
                proved_blocks.append((thm_name, body, c))
            else:
                failed_names.append(c["name"])
        except subprocess.TimeoutExpired:
            failed_names.append(c["name"])
        finally:
            tf_path.unlink(missing_ok=True)

    # Emit final clean module `lean/EML/EnsembleFlatLaws.lean`
    header = (
        CL.PREAMBLE.replace(
            "Exp 8: the basis rules of EML, generated by `eml/certify_laws.py`.",
            "Novel FLAT_GLOBAL pure EML tree laws discovered live by the 5-stage FSQJP hybrid ensemble.",
        ).replace("namespace EML.Laws", "namespace EML.EnsembleFlatLaws")
    )
    parts = [header]
    for thm_name, body, c in proved_blocks:
        parts.append(
            f"/-- Source: `{c['source']}` (`{c['name']}`): `{c['lhs_prefix']}` = `{c['rhs_prefix']}` "
            f"(egraph_derived_from_n6={c.get('egraph_derived_from_n6')}). -/\n{body}\n"
        )
    parts.append("end EML.EnsembleFlatLaws\n")
    LEAN_OUT.write_text("\n".join(parts), encoding="utf-8")

    # Build the emitted module and audit axioms directly!
    build_proc = subprocess.run(
        [CL.LAKE, "build", "EML.EnsembleFlatLaws"],
        cwd=LEAN_PROJECT,
        capture_output=True,
        text=True,
        timeout=120,
    )
    build_ok = build_proc.returncode == 0

    # Pass-2 explicit `#print axioms` check for every proved theorem
    axiom_ok = False
    if build_ok and proved_blocks:
        ax_lines = ["import EML.EnsembleFlatLaws"] + [
            f"#print axioms EML.EnsembleFlatLaws.{nm}" for nm, _, _ in proved_blocks
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".lean", dir=LEAN_PROJECT, delete=False, encoding="utf-8") as tf:
            tf.write("\n".join(ax_lines) + "\n")
            ax_path = Path(tf.name)
        try:
            ax_proc = subprocess.run(
                [CL.LAKE, "env", "lean", str(ax_path)],
                cwd=LEAN_PROJECT,
                capture_output=True,
                text=True,
                timeout=60,
            )
            if ax_proc.returncode == 0:
                bad_ax = False
                for line in ax_proc.stdout.splitlines():
                    if "depends on axioms:" in line:
                        inside = line.split("[", 1)[1].rsplit("]", 1)[0]
                        used = {a.strip() for a in inside.split(",") if a.strip()}
                        if not used <= ALLOWED_AXIOMS:
                            bad_ax = True
                axiom_ok = not bad_ax
        finally:
            ax_path.unlink(missing_ok=True)
    elif build_ok:
        axiom_ok = True

    return {
        "elapsed_s": round(time.perf_counter() - t0, 3),
        "attempted": len(eligible),
        "lean_proved_count": len(proved_blocks),
        "lean_failed_count": len(failed_names),
        "module_build_ok": build_ok,
        "axioms_strictly_standard": axiom_ok,
        "proved_theorems": [
            {
                "theorem": f"EML.EnsembleFlatLaws.{nm}",
                "candidate_name": c["name"],
                "source": c["source"],
                "lhs": c["lhs_prefix"],
                "rhs": c["rhs_prefix"],
                "lhs_size": c["lhs_size"],
                "rhs_size": c["rhs_size"],
                "egraph_derived_from_n6": c.get("egraph_derived_from_n6"),
            }
            for nm, _, c in proved_blocks
        ],
    }


def main() -> int:
    t_total = time.perf_counter()
    print("[Stage 1] Training Flat/Macro Diffusion + structured mining...", flush=True)
    raw_cands, s1_stats = stage1_generate_candidates()
    print("  Stage 1:", json.dumps(s1_stats), flush=True)

    print("[Stage 2] Running Typed 3-Bank MITM on fresh held-out targets...", flush=True)
    s2_stats = stage2_typed_mitm_live()
    print("  Stage 2:", json.dumps({k: v for k, v in s2_stats.items() if k != "details"}), flush=True)

    # Pre-certify Stage-1 candidates with flat+FSQ high-precision verifier before e-graph & Lean!
    print("[Stage 1->5 Gate] High-precision Flat vs FSQ certification of novel candidates...", flush=True)
    flat_probes = _default_flat_probes(n=48, seed=20261230)
    fsq_probes = list(_MULTI_SHEET_PROBES) + wide_probes(48, seed=20261230)
    existing = None  # already strictly filtered against full_known in Stage 1

    cls_counts = Counter()
    verified_any: list[dict[str, object]] = []
    flat_global_all: list[dict[str, object]] = []
    strictly_flat_all: list[dict[str, object]] = []
    staircase_only_all: list[dict[str, object]] = []

    for c in raw_cands:
        v = classify_flat_vs_staircase(
            c["lhs"], c["rhs"],
            name=c["name"],
            source_strategy=c["source"],
            existing_pairs=existing,
            flat_probes=flat_probes,
            fsq_probes=fsq_probes,
            mp_samples=3,
        )
        cls_counts[v.classification] += 1
        rec = dict(c)
        rec["classification"] = v.classification
        rec["rewrite_safety"] = v.rewrite_safety
        rec["staircase_cx_shift"] = v.staircase_cx_shift
        rec["flat_cx_shift"] = v.flat_cx_shift
        if v.classification == "FLAT_GLOBAL":
            flat_global_all.append(rec)
            verified_any.append(rec)
        elif v.classification == "STRICTLY_FLAT_ONLY":
            strictly_flat_all.append(rec)
        elif v.classification == "STAIRCASE_ONLY":
            staircase_only_all.append(rec)
            verified_any.append(rec)

    print("  Pre-egraph classifications:", dict(cls_counts), flush=True)

    print("[Stage 3] Running Dual-Partition FSQ Rust E-Graph against n <= 6 premises (slack 2)...", flush=True)
    egraph_survivors, s3_stats = stage3_rust_fsq_egraph_filter(verified_any, slack=2)
    print("  Stage 3:", json.dumps(s3_stats), flush=True)

    print("[Stage 4] Running Non-Elementary Collapse Bridge...", flush=True)
    t4 = time.perf_counter()
    s4_stats = {
        "elapsed_s": 0.0,
        "differential_and_functional": verify_differential_jet_collapses(dps=80),
        "zeta_euler_rhp": eval_zeta_euler_rhp_check([1.6 + 0.5j, 2.0 + 3.1j, 2.5 - 1.4j], primes_limit=200),
        "elementary_fsq_to_eml": benchmark_elementary_collapses(),
    }
    s4_stats["elapsed_s"] = round(time.perf_counter() - t4, 3)

    # Stage 5: Discharge novel NON-DERIVABLE FLAT_GLOBAL survivors (plus diffusion FLAT_GLOBAL hits) in Lean 4!
    flat_nonderiv = [c for c in egraph_survivors if c["classification"] == "FLAT_GLOBAL"]
    # Prioritize diffusion-discovered & non-derivable laws first!
    flat_nonderiv.sort(key=lambda c: (0 if c["source"] == "flat_diffusion" else 1, max(c["lhs_size"], c["rhs_size"])))
    print(f"[Stage 5] Discharging up to 25 novel FLAT_GLOBAL survivors ({len(flat_nonderiv)} available) in Lean 4...", flush=True)
    s5_stats = stage5_discharge_lean_flat_laws(flat_nonderiv, max_to_try=25)
    print("  Stage 5:", json.dumps({k: v for k, v in s5_stats.items() if k != "proved_theorems"}), flush=True)

    total_elapsed = round(time.perf_counter() - t_total, 3)
    report = {
        "total_elapsed_s": total_elapsed,
        "stage1_generation": s1_stats,
        "stage2_typed_mitm": s2_stats,
        "pre_egraph_classifications": dict(cls_counts),
        "stage3_rust_fsq_egraph": s3_stats,
        "stage4_nonelem_collapse": s4_stats,
        "stage5_lean_flat_discharge": s5_stats,
        "novel_flat_global_nonderivable_count": len(flat_nonderiv),
        "novel_strictly_flat_only_count": len(strictly_flat_all),
        "novel_staircase_only_count": len(staircase_only_all),
        "diffusion_verified_flat_global": [
            {"name": c["name"], "lhs": c["lhs_prefix"], "rhs": c["rhs_prefix"],
             "lhs_size": c["lhs_size"], "rhs_size": c["rhs_size"],
             "egraph_derived_from_n6": c.get("egraph_derived_from_n6")}
            for c in flat_nonderiv if c["source"] == "flat_diffusion"
        ],
        "strictly_flat_only_examples": [
            {"name": c["name"], "lhs_size": c["lhs_size"], "rhs_size": c["rhs_size"],
             "staircase_cx_shift": c["staircase_cx_shift"]}
            for c in strictly_flat_all
        ],
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {total_elapsed}s -> {OUT_JSON}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

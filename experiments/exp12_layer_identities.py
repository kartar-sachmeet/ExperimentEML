"""Exp 12: Higher-Layer Compositional Identity Discovery, Mod-2πi Ledger & Dual Certification.

Instead of enumerating flat ``{eml, 1, x, y}`` trees (exponential blowup),
searches inside the Lean-grounded compositional macro layers
(Layer 1 Arith/Exp/Log -> Layer 2 Hyperbolic -> Layer 3 Trig -> Layer 4 Inverse)
by minimal canonical class equivalence, mines BOTH exact identities and
``mod 2πi`` congruences (``exp(lhs) = exp(rhs)``), compiles survivors down to
pure ``EML(a, b)`` trees, verifies via ``laws.judge`` + ``novelty`` + ``ruler``
+ 108-digit Arb interval enclosures, and analyzes structural commonalities
across all identities found ``mod 2πi``.

    .venv/bin/python experiments/exp12_layer_identities.py
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import layer_discovery as LDi  # noqa: E402

HERE = Path(__file__).resolve().parent


def main():
    t0 = time.time()
    print("=== Stage A: Mining Higher-Layer Identities & Mod-2πi Congruences (Layers 1..4) ===", flush=True)
    mined = LDi.mine_layer_identities(
        max_layer=4,
        univariate_ops=3,
        bivariate_ops=2,
        include_bivariate=True,
        max_terms_per_step=250,
        compile_limit=70,
        max_raw_eml_nodes=12_000,
    )
    t_mine = round(time.time() - t0, 2)
    print(
        f"Mined in {t_mine}s | explored={mined['terms_explored']:,} macro terms | "
        f"classes={mined['distinct_classes']:,} | exact_raw={mined['raw_candidates']:,} | "
        f"mod2pi_raw={mined['raw_mod2pi_candidates']:,} | "
        f"compiled={len(mined['compiled'])} + mod2pi={len(mined['compiled_mod2pi'])}",
        flush=True,
    )

    print("\n=== Stage B: EML Compilation + Judge + Novelty + Ruler Independence + 108-digit Arb ===", flush=True)
    t1 = time.time()
    verified = LDi.verify_layer_identities(
        mined["compiled"],
        compiled_mod2pi=mined["compiled_mod2pi"],
        check_ruler=True,
    )
    t_verify = round(time.time() - t1, 2)
    ids = verified["identities"]
    m2p_ids = verified["mod2pi_identities"]
    comm = verified["mod2pi_commonalities"]

    by_layer = Counter(r["layer"] for r in ids)
    by_label = Counter(r["eml_label"] for r in ids)
    max_raw = max((r["lhs_tree_size"] + r["rhs_tree_size"] for r in ids), default=0)
    max_comp = max((r["compression_ratio"] for r in ids), default=0.0)

    print(
        f"Verified in {t_verify}s | checked={verified['compiled_checked']} | "
        f"judge_rej={verified['rejected_judge']} | mod2pi_filt={verified['filtered_mod2pi']} | "
        f"derived_n6={verified['derived_n6']} | VERIFIED={verified['verified_count']} | "
        f"Arb_108d={verified['arb_108d_passed']}/{verified['verified_count']} | "
        f"MOD2PI_TOTAL={len(m2p_ids)}",
        flush=True,
    )
    print(f"By layer: {dict(sorted(by_layer.items()))} | By EML domain label: {dict(by_label)}", flush=True)
    print(f"Max EML tree span: {max_raw:,} gates | Max compression ratio: {max_comp:.1f}x\n", flush=True)

    for r in ids:
        arb = r["arb_108d"]
        m2p_tag = f" mod2πi(k={r['mod2pi_k_set']})" if r["eml_mod2pi"] else ""
        print(
            f"  [L{r['layer']}] ({r['macro_ops']} ops -> {r['lhs_tree_size']}+{r['rhs_tree_size']} raw EML, "
            f"{r['compression_ratio']}x) [{r['eml_label']}{m2p_tag}] arb={arb['passed']} "
            f"(zero_enc={arb['arb_zero_enclosures']}/{arb['points_checked']}, err={arb['max_rel_err']:.1e}) "
            f": {r['lhs_formula']} = {r['rhs_formula']}",
            flush=True,
        )

    print("\n=== Stage C: Identities Modulo 2πi & Structural Commonalities ===", flush=True)
    print(
        f"Mod-2πi total={comm['count']} | K-sites={comm['k_site_counts']} | "
        f"unwinding={comm['unwinding_kind_counts']} | tiers={comm['novelty_tier_counts']} | "
        f"k_spectrum={comm['winding_spectrum']}",
        flush=True,
    )
    print(f"Shared invariant: {comm.get('shared_invariant', '')}", flush=True)
    for cl in comm.get("clusters", []):
        print(
            f"  Cluster (n={cl['count']}, kind={cl['unwinding_kind']}, tier={cl['novelty_tier']}, "
            f"sites={cl['unwinding_sites']}, exact_sector={cl['has_exact_equality_sector']}, "
            f"layers={cl['layers']}, k={cl['observed_k_values']}):",
            flush=True,
        )
        for ex in cl["examples"]:
            print(f"    - {ex['formula']} (k={ex['k_set']}, exact={ex['exact_strata']})", flush=True)

    print("\nAll Mod-2πi Records:", flush=True)
    for m in m2p_ids:
        earb = m["exp_arb_108d"]
        print(
            f"  [L{m['layer']} | {m['status']}] k={m['k_set']} shifted={m['shifted_strata']} "
            f"kind={m['unwinding_kind']} exp_arb={earb['passed']} "
            f"({earb['arb_zero_enclosures']}/{earb['points_checked']}): "
            f"{m['lhs_formula']} == {m['rhs_formula']} (mod 2πi)",
            flush=True,
        )

    out = {
        "mining": {
            "terms_explored": mined["terms_explored"],
            "distinct_classes": mined["distinct_classes"],
            "raw_candidates": mined["raw_candidates"],
            "raw_mod2pi_candidates": mined["raw_mod2pi_candidates"],
            "compiled_count": len(mined["compiled"]),
            "compiled_mod2pi_count": len(mined["compiled_mod2pi"]),
            "seconds": t_mine,
        },
        "verification": {
            "compiled_checked": verified["compiled_checked"],
            "rejected_judge": verified["rejected_judge"],
            "filtered_mod2pi": verified["filtered_mod2pi"],
            "derived_n6": verified["derived_n6"],
            "verified_count": verified["verified_count"],
            "arb_108d_passed": verified["arb_108d_passed"],
            "by_layer": {f"L{k}": v for k, v in sorted(by_layer.items())},
            "by_eml_label": dict(by_label),
            "max_raw_eml_nodes": max_raw,
            "max_compression_ratio": max_comp,
            "seconds": t_verify,
        },
        "identities": ids,
        "mod2pi_identities": m2p_ids,
        "mod2pi_commonalities": comm,
        "total_seconds": round(time.time() - t0, 2),
    }
    out_path = HERE / "exp12_layer_identities_summary.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")
    print(f"\nwrote {out_path} ({out['total_seconds']}s)", flush=True)


if __name__ == "__main__":
    main()

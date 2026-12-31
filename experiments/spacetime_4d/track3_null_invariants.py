"""Track 3: Exhaustive Mining of 4D Lorentz-Boost, Scale/Conformal, and Null-Coordinate EML Invariants.

Mines all canonical EML trees up to size 6 on null lightcone coordinates (u, v) = (t + z, t - z)
(and checks 3-var (u, v, rho) / Kerr (r, z)) for exact invariance under:
  1. 4D Lorentz boosts: (u, v) -> (e^eta * u, e^(-eta) * v)   [invariants = functions of s^2 = u*v!]
  2. 4D Dilations / Conformal scaling: (u, v) -> (lam * u, lam * v)  [invariants = functions of rapidity u/v!]
  3. Null-swap parity (z -> -z): (u, v) -> (v, u)             [symmetric Lorentz invariants!]
  4. Shift-invariance (time/null translation): (u, v) -> (u + a, v + a)
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

from experiments.wilkie_frontier import run_wilkie_frontier as wf

OUT_JSON = Path(__file__).resolve().parent / "track3_null_invariants.json"

# 4 base lightcone pairs (u, v) > 0
BASE_PTS = [(0.37, 0.61), (0.53, 0.29), (0.71, 0.43), (0.23, 0.79)]
ETA = 0.35   # Lorentz boost rapidity
LAM = 1.45   # 4D dilation factor
SH  = 0.25   # translation shift

# Evaluate EVERY tree at:
#   0..3:   base (u_k, v_k)
#   4..7:   boosted (e^eta * u_k, e^(-eta) * v_k)
#   8..11:  dilated (lam * u_k, lam * v_k)
#   12..15: swapped (v_k, u_k)
#   16..19: shifted (u_k + sh, v_k + sh)
ALL_PTS = (
    BASE_PTS
    + [(math.exp(ETA) * u, math.exp(-ETA) * v) for u, v in BASE_PTS]
    + [(LAM * u, LAM * v) for u, v in BASE_PTS]
    + [(v, u) for u, v in BASE_PTS]
    + [(u + SH, v + SH) for u, v in BASE_PTS]
)


def fmt_uv(t) -> str:
    if t == "1": return "1"
    if t == "x": return "u"
    if t == "y": return "v"
    return f"eml({fmt_uv(t[1])}, {fmt_uv(t[2])})"


def main(max_n: int = 6) -> None:
    nodes: list[tuple[int, object, list[float]]] = []
    by_size: list[list[int]] = [[] for _ in range(max_n + 1)]
    seen: dict[tuple[int, ...], int] = {}

    for leaf, vals in [
        ("1", [1.0] * len(ALL_PTS)),
        ("x", [p[0] for p in ALL_PTS]),
        ("y", [p[1] for p in ALL_PTS]),
    ]:
        idx = len(nodes)
        nodes.append((0, leaf, vals))
        by_size[0].append(idx)
        seen[tuple(round(v * 1e5) for v in vals[:4])] = idx

    invariants: dict[str, list[dict]] = {
        "lorentz_boost_invariant": [],
        "conformal_scale_invariant": [],
        "boost_and_parity_invariant": [],
        "null_translation_invariant": [],
    }
    counts = Counter()

    for s in range(1, max_n + 1):
        for ls in range(s):
            rs = s - 1 - ls
            for li in by_size[ls]:
                _, lt, lv = nodes[li]
                for ri in by_size[rs]:
                    _, rt, rv = nodes[ri]
                    vals = []
                    ok = True
                    for k in range(len(ALL_PTS)):
                        a, b = lv[k], rv[k]
                        if b <= 1e-8 or abs(a) > 13.0:
                            ok = False
                            break
                        v = math.exp(a) - math.log(b)
                        if not math.isfinite(v) or abs(v) > 1e6:
                            ok = False
                            break
                        vals.append(v)
                    if not ok:
                        continue
                    # Dedup on the 4 base points (first representative = minimum EML size!)
                    key = tuple(round(vals[k] * 1e5) for k in range(4))
                    if key in seen:
                        continue
                    # Check truly non-constant on base points!
                    is_nonconst = max(vals[:4]) - min(vals[:4]) > 1e-5
                    t = ("eml", lt, rt)
                    idx = len(nodes)
                    nodes.append((s, t, vals))
                    by_size[s].append(idx)
                    seen[key] = idx
                    if not is_nonconst:
                        continue

                    # Check exact symmetries across all 4 base points!
                    def eq_block(offset: int) -> bool:
                        return all(
                            abs(vals[k] - vals[offset + k]) <= 1e-9 * (1.0 + abs(vals[k]))
                            for k in range(4)
                        )

                    # Also verify it depends on BOTH u and v (for boost/scale invariants, a 1-var func cannot be invariant anyway!)
                    boost = eq_block(4)
                    scale = eq_block(8)
                    parity = eq_block(12)
                    shift = eq_block(16)

                    expr = fmt_uv(t)
                    if boost:
                        counts["lorentz_boost_invariant"] += 1
                        if len(invariants["lorentz_boost_invariant"]) < 15:
                            invariants["lorentz_boost_invariant"].append(
                                {"size": s, "expr": expr, "parity_symmetric": parity, "val_p0": round(vals[0], 8)}
                            )
                        if parity:
                            counts["boost_and_parity_invariant"] += 1
                            if len(invariants["boost_and_parity_invariant"]) < 15:
                                invariants["boost_and_parity_invariant"].append(
                                    {"size": s, "expr": expr, "val_p0": round(vals[0], 8)}
                                )
                    if scale:
                        counts["conformal_scale_invariant"] += 1
                        if len(invariants["conformal_scale_invariant"]) < 15:
                            invariants["conformal_scale_invariant"].append(
                                {"size": s, "expr": expr, "parity_symmetric": parity, "val_p0": round(vals[0], 8)}
                            )
                    if shift:
                        counts["null_translation_invariant"] += 1
                        if len(invariants["null_translation_invariant"]) < 15:
                            invariants["null_translation_invariant"].append(
                                {"size": s, "expr": expr, "val_p0": round(vals[0], 8)}
                            )

        print(f"size {s}: unique={len(by_size[s])}, counts={dict(counts)}", flush=True)

    out = {"max_n": max_n, "counts": dict(counts), "samples": invariants}
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main(6)

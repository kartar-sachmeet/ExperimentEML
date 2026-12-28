"""Bridge between ``eml/ruler.py`` and the Rust e-graph.

``write_jobs`` builds the rules with ``ruler.rule_from_record`` (so scopes,
directions and Lean bindings are Python's own) and writes them with the
probe points in the text format ``rust_egraph/src/main.rs`` reads.
``python_loo`` runs the same leave-one-out jobs through ``ruler.derivable``.
"""
from __future__ import annotations

import json
import struct
import subprocess
import time
from pathlib import Path

from eml import ruler
from eml.lawlib import N_MAIN, STRATA, Points
from eml.tree import Leaf, Node, internal_count

ROOT = Path(__file__).resolve().parents[2]
CRATE = Path(__file__).resolve().parent / "rust_egraph"
BINARY = CRATE / "target" / "release" / "eml_egraph"


def prefix(t: Node) -> str:
    return str(t.id) if isinstance(t, Leaf) else "E" + prefix(t.left) + prefix(t.right)


def _mask(strata) -> int:
    return sum(1 << STRATA.index(s) for s in strata)


def _hex(v: float) -> str:
    return struct.pack(">d", v).hex()


def _unpattern(pid: int) -> str:
    k = ruler._PAT_NODES[pid]
    if k[0] == "e":
        return "E" + _unpattern(k[1]) + _unpattern(k[2])
    return str(k[1]) if k[0] == "v" else {"1": "0", "i": "8"}[k[1]]


def load_rules(path: Path, unwinding: bool = False, tier: str = "empirical"):
    recs = json.loads(Path(path).read_text())
    return recs, [ruler.rule_from_record(r, unwinding=unwinding, tier=tier) for r in recs]


def write_jobs(recs, rules, out: Path) -> None:
    pts = Points.default()
    cols = pts.cols(STRATA)
    lines = [f"per\t{N_MAIN}"]
    for c in cols:
        zs = (pts.x[c], pts.y[c], pts.z[c])
        lines.append("pt\t" + "\t".join(_hex(p) for z in zs for p in (z.real, z.imag)))
    for rec, r in zip(recs, rules):
        flags = "f" * r.free + "u" * r.unwinding + "s" * (r.tier == "sound")
        dirs = ",".join(f"{_unpattern(pid)}>{prefix(b)}" for pid, b in r.dirs)
        lean = "-"
        if r.lean_regions is not None:
            lean = ";".join([f"{v + 1}:{'+'.join(sorted(c))}" for v, c in sorted(r.lean_regions.items()) if c]
                            + ["j" + "".join(str(v + 1) for v in g) for g in r.lean_joint])
        lines.append("\t".join(map(str, ("rule", r.name, rec["size"], prefix(r.lhs), prefix(r.rhs),
                                         _mask(r.profile), _mask(r.scope), flags, dirs, lean))))
    out.write_text("\n".join(lines) + "\n")


def build() -> Path:
    subprocess.run(["cargo", "build", "--release", "--offline", "--quiet"], cwd=CRATE, check=True)
    return BINARY


def run_rust(jobs: Path, mode: str, **opts) -> dict:
    cmd = [str(BINARY), str(jobs), mode] + [str(x) for k, v in opts.items() for x in (f"--{k}", v)]
    return json.loads(subprocess.run(cmd, check=True, stdout=subprocess.PIPE, text=True).stdout)


def python_loo(rules, which, budget: ruler.Budget) -> list[dict]:
    """``ruler.derivable`` for each rule in ``which`` from all the others,
    in the same record shape as the Rust jobs."""
    pts, out = Points.default(), []
    for i in which:
        r = rules[i]
        t0 = time.perf_counter()
        ok, st = ruler.derivable(r.lhs, r.rhs, r.profile, [q for j, q in enumerate(rules) if j != i],
                                 budget, pts)
        out.append({"name": r.name, "derived": ok, "stop": st.stop, "iterations": st.iterations,
                    "applied": st.applied, "applied_lean": st.applied_lean, "work": st.work,
                    "blocked_size": st.blocked_size, "blocked_guard": st.blocked_guard,
                    "blocked_numeric": st.blocked_numeric, "secs": time.perf_counter() - t0})
    return out


PARITY_FIELDS = ("name", "derived", "stop", "iterations", "applied", "applied_lean", "work",
                 "blocked_size", "blocked_guard", "blocked_numeric")

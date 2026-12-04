"""Exact minimum sizes for the small one-variable quantities in Fungrim.

``dictionary_circuits.py`` gives upper bounds (gadget circuits).  For every
one-variable expression in a Fungrim equality whose value is defined at the
eight complex ``WIDE_PROBES``, this looks the function up in the exhaustive
one-variable library (``eml.funclib``, through ``--lib`` internals):

* found at size ``s``: no tree with fewer than ``s`` internals computes it
  on the complex probes, and the library tree with ``s`` does (a circuit
  never needs more gates than the minimal tree);
* not found and no ambiguous row matches: every tree computing it globally
  has more than ``--lib`` internals.

Caveat: the library matches the function on complex probes (``|Im| ≤ 4.6``),
so a tree valid only on a smaller domain (the reals, a strip) can be
smaller than the reported minimum; the bound is for the complex function.

    python experiments/dictionary_minimal.py --fungrim <clone> [--lib 9]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import mpmath as mp
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.setrecursionlimit(200_000)

from eml import crossref, dictionary as D, funclib            # noqa: E402
from eml.tree import pretty                                    # noqa: E402

HERE = Path(__file__).parent


def signature(expr, var):
    out = []
    with mp.workdps(30):
        for z in funclib.WIDE_PROBES:
            try:
                v = D.value(expr, {var: mp.mpc(z.real, z.imag)})
            except Exception:
                return None
            if mp.isinf(v) or mp.isnan(v) or abs(v) > 1e9:
                return None
            out.append(complex(v))
    return np.array(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fungrim", type=Path, required=True)
    ap.add_argument("--lib", type=int, default=9)
    ap.add_argument("--summary", default=str(HERE / "dictionary_circuits_summary.json"))
    ap.add_argument("--out", default=str(HERE / "dictionary_minimal_summary.json"))
    args = ap.parse_args()
    circ = {r["id"]: r for r in json.loads(Path(args.summary).read_text())["entries_detail"]}
    topics = sorted(p.stem for p in (args.fungrim / "pygrim" / "formulas").glob("*.py")
                    if p.stem != "__init__")
    entries = [e for e in crossref.load(args.fungrim, topics)
               if e["formula"][0] == "Equal" and len(e.get("variables", [])) == 1]
    lib = funclib.FuncLibrary.build(args.lib, verbose=True)
    print(f"library: {len(lib):,} functions through {args.lib} internals", flush=True)
    rows = []
    for e in entries:
        v = e["variables"][0]
        sigs = [signature(s, v) for s in e["formula"][1:]]
        sig = next((s for s in sigs if s is not None), None)
        if sig is None:
            continue
        i = lib.find(sig)
        j = lib.find_ambiguous(sig)
        c = circ.get(e["id"], {})
        rec = {"id": e["id"], "topic": e["topic"], "formula": c.get("formula"),
               "circuit_dag": c.get("dag"), "circuit_grade": c.get("grade")}
        if i is not None:
            rec.update(min_tree=int(lib.internals[i]), min_eml=pretty(lib.tree(i)))
        elif j is not None:
            rec.update(min_tree=f"<= {int(lib.internals[j])} (ambiguous branch row)")
        else:
            rec.update(min_tree=f"> {args.lib}")
        rows.append(rec)
    exact = [r for r in rows if isinstance(r["min_tree"], int)]
    better = [r for r in exact if r["circuit_dag"] is not None and r["min_tree"] < r["circuit_dag"]]
    print(f"\n{len(rows)} one-variable entries defined on the complex probes; "
          f"{len(exact)} have an exact minimum <= {args.lib}; the gadget circuit is beaten "
          f"by a smaller exhaustive tree in {len(better)}")
    for r in sorted(exact, key=lambda r: (r["min_tree"], r["id"])):
        print(f"  min {r['min_tree']:2}  circuit {str(r['circuit_dag']):>4}  {r['id']} "
              f"{r['topic']:12} {str(r['formula'])[:55]:55}  {r['min_eml']}")
    big = [r for r in rows if not isinstance(r["min_tree"], int)]
    print(f"\n{len(big)} entries need more than {args.lib} internals as a tree "
          f"(or rest on an ambiguous row)")
    Path(args.out).write_text(json.dumps({"lib": args.lib, "library_size": len(lib),
                                          "rows": rows}, indent=1) + "\n")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()

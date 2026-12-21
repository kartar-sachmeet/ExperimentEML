"""Extract and verify a sector catalogue across all n <= 6 rules.

Runs ``eml.sectors.extract_rule_domain`` over ``laws/rules_n6_xy.json`` and
``laws/rules_n6_xi.json``. For every rule whose domain reduces to exact
``ArgSector`` intervals, verifies the extracted sector against 80-digit
branch-exact evaluation (``eml.exact_eval``) across a phase grid.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml.canonical import deserialize              # noqa: E402
from eml.exact_eval import Ambiguous, evaluate     # noqa: E402
from eml.sectors import extract_rule_domain, strip_common_context  # noqa: E402
from eml.tree import pretty                        # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def verify_sectors(lhs, rhs, target, sectors):
    """Verify sectors against 80-digit exact evaluation using ``Arg(target(x))/pi``."""
    counts = {"agree": 0, "disagree": 0, "unchecked": 0}
    with mp.workdps(80):
        for k in range(-11, 13):
            phase = mp.mpf(k) / 12
            val = mp.mpf("-1.3") if k == 12 else mp.mpf("1.3") * mp.exp(mp.j * mp.pi * phase)
            try:
                uval = evaluate(target, {"x": val})
                if uval == 0:
                    counts["unchecked"] += 1
                    continue
                u_phase = mp.arg(uval) / mp.pi
                predicted = any(s.contains(u_phase) for s in sectors)
                diff = abs(evaluate(lhs, {"x": val}) - evaluate(rhs, {"x": val}))
            except Ambiguous:
                counts["unchecked"] += 1
                continue
            counts["agree" if (diff < mp.mpf("1e-60")) == predicted else "disagree"] += 1
    return counts


def process_rulebook(path: Path) -> dict:
    from eml import rulebook
    rules = rulebook.live(path)
    counts = Counter()
    certified = []
    for r in rules:
        lhs = deserialize(bytes.fromhex(r["lhs_hex"]))
        rhs = deserialize(bytes.fromhex(r["rhs_hex"]))
        dom = extract_rule_domain(lhs, rhs)
        kind = dom.kind if dom is not None else "other"
        counts[kind] += 1
        if dom is not None and dom.sectors:
            l_in, r_in, ctx_path = strip_common_context(lhs, rhs)
            checks = verify_sectors(l_in if ctx_path else lhs, r_in if ctx_path else rhs,
                                    dom.target, dom.sectors)
            certified.append({
                "name": r["name"],
                "lhs": pretty(lhs),
                "rhs": pretty(rhs),
                "kind": dom.kind,
                "alpha_over_pi": str(dom.alpha)[:24] if dom.alpha is not None else None,
                "beta_over_pi": str(dom.beta)[:24] if dom.beta is not None else None,
                "sectors": [
                    {
                        "lower": str(s.lower)[:24],
                        "upper": str(s.upper)[:24],
                        "lower_closed": s.lower_closed,
                        "upper_closed": s.upper_closed,
                    }
                    for s in dom.sectors
                ],
                "checks": checks,
                "note": dom.note,
            })
    return {"file": path.name, "total_rules": len(rules), "counts": dict(counts), "certified_sectors": certified}


def main():
    reports = [process_rulebook(ROOT / "laws" / name) for name in ("rules_n6_xy.json", "rules_n6_xi.json")]
    out = {"rulebooks": reports}
    out_path = HERE / "exp8_sector_catalogue_summary.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")
    for rep in reports:
        disagrees = sum(c["checks"]["disagree"] for c in rep["certified_sectors"])
        print(f"{rep['file']}: {rep['total_rules']} rules -> {rep['counts']} | "
              f"certified_sectors={len(rep['certified_sectors'])}, disagrees={disagrees}")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()

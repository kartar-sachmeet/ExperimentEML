"""Gate 1: the inverse solver must rediscover a KNOWN construction
(x_minus_1 = eml(ln(x), e), tree depth 4) before any unknown target is trusted.
"""
from __future__ import annotations

from pathlib import Path

from eml.inverse_search import (
    Solver, build_atoms, build_oracle, raw_sig_of_callable, verify_construction,
)
from eml.registry import Registry
from eml.tree import depth as tree_depth, pretty

DB = Path(__file__).parent.parent / "registry.db"


def main() -> None:
    with Registry(DB) as reg:
        atoms, oracle = build_atoms(reg), build_oracle(reg)
    s = Solver(atoms, oracle)
    target = raw_sig_of_callable(lambda e: e["x"] - 1)
    found, depth, rt, mb = s.iterative_deepening(target, max_depth=6)
    print("Gate 1 — known target x_minus_1 (x - 1)")
    print(f"  atoms={len(atoms)}  oracle={len(oracle)}")
    if found is None:
        print("  RESULT: NOT FOUND <= depth 6 — solver is UNTRUSTWORTHY, fix before Gate 2")
        raise SystemExit(1)
    ok, err = verify_construction(found.tree, target)
    print(f"  found at tree depth {depth}: {pretty(found.tree)}")
    print(f"  verified={ok} (max err {err:.2e}); runtime {rt:.2f}s; peak {mb:.0f}MB")
    print(f"  stats={s.stats}")
    assert depth == 4, f"expected minimal depth 4, got {depth}"
    assert ok, "construction failed verification"
    print("  GATE 1 PASS")


if __name__ == "__main__":
    main()

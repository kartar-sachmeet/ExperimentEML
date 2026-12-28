"""Independent verification tests for Item 8 (Wilkie finite counter-models)."""
from __future__ import annotations

import json
from pathlib import Path

from experiments.wilkie_countermodels.find_countermodels import (
    parse_rule_trees,
    verify_model_independently,
)

ROOT = Path(__file__).resolve().parents[1]


def test_law12_and_law13_k3_countermodels_verify_independently():
    rules = json.loads((ROOT / "laws/rules_n6_xy.json").read_text())
    parsed = {r["name"]: parse_rule_trees(r) for r in rules}
    data = json.loads((ROOT / "docs/research/WILKIE_FINITE_COUNTERMODELS.json").read_text())
    by_rule = {r["rule"]: r for r in data["results"]}

    smaller_all = [(r["name"], *parsed[r["name"]]) for r in rules if r["size"] < 5]
    smaller_ung = [(r["name"], *parsed[r["name"]]) for r in rules if r["size"] < 5 and r["label"] == "global"]
    assert len(smaller_all) == 7 and len(smaller_ung) == 5

    for name in ("law_12", "law_13"):
        cm = by_rule[name]["vs_all_smaller_unconditional"]
        assert cm["status"] == "COUNTERMODEL_FOUND" and cm["k"] == 3
        lhs, rhs = parsed[name]
        ok_all, msg_all = verify_model_independently(cm["table"], smaller_all, lhs, rhs, tuple(cm["witness"]))
        ok_ung, msg_ung = verify_model_independently(cm["table"], smaller_ung, lhs, rhs, tuple(cm["witness"]))
        assert ok_all, msg_all
        assert ok_ung, msg_ung

"""Tests for eml.layer_discovery (higher-layer mining, mod-2πi tracker & Arb certification)."""
from __future__ import annotations

from eml import layer_discovery as LDi
from eml.tree import EML


def test_macro_compilation_and_dag_compression():
    x = LDi.mk("x")
    pyth = LDi.mk("add", LDi.mk("sq", LDi.mk("sin", x)), LDi.mk("sq", LDi.mk("cos", x)))
    node = LDi.compile_to_eml(pyth)
    assert isinstance(node, EML)
    dag_n, raw_n = LDi.eml_tree_stats(node)
    assert raw_n is not None and raw_n > 500
    assert dag_n < raw_n


def test_mine_and_verify_higher_layer_and_mod2pi_commonalities():
    mined = LDi.mine_layer_identities(
        max_layer=3,
        univariate_ops=2,
        bivariate_ops=1,
        include_bivariate=True,
        max_terms_per_step=120,
        compile_limit=24,
        max_raw_eml_nodes=6_000,
    )
    assert mined["raw_candidates"] >= 8
    assert len(mined["compiled"]) >= 6

    res = LDi.verify_layer_identities(
        mined["compiled"][:12],
        compiled_mod2pi=mined["compiled_mod2pi"][:8],
        check_ruler=False,
    )
    assert res["verified_count"] >= 4
    assert res["arb_108d_passed"] >= 4

    # Check real Arb ball enclosures pass cleanly
    first_arb = res["identities"][0]["arb_108d"]
    assert first_arb["passed"] is True
    assert first_arb["arb_zero_enclosures"] >= 1

    # Check mod 2πi tracking and commonality summary
    assert len(res["mod2pi_identities"]) >= 2
    comm = res["mod2pi_commonalities"]
    assert comm["count"] == len(res["mod2pi_identities"])
    assert len(comm["clusters"]) >= 1
    assert "shared_invariant" in comm

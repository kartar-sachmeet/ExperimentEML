"""Unit and integration tests for all 4 stages of ``eml.discovery_pipeline``."""
from __future__ import annotations

import os
from pathlib import Path
import shutil

import numpy as np
import pytest

from eml import corpus as CO, decoder as D, discovery_pipeline as DP
from eml.tree import EML, Leaf


def test_stage1_self_improve_and_macro():
    A = CO.AllTrees.build(4)
    RI = D.RowIndex(A)
    good = np.nonzero((A.cls >= 0) & (A.size >= 1) & (A.size <= 3))[0][:90]
    pool = np.nonzero((A.cls >= 0) & (A.size == 4))[0][:25]
    model, res = DP.self_improve_residual(
        A, RI, tr_rows=good[:65], va_rows=good[65:78], te_rows=good[78:], pool_rows=pool,
        d=32, layers=2, heads=2, round0_steps=60, retrain_steps=30, rounds=1,
        batch=32, budget=40, pool_budget=40, log=lambda *a: None,
    )
    assert len(res["rounds"]) >= 1
    assert res["rounds"][0]["val_same_size"]["solved"] >= 0.0
    # Verify m_ln / m_exp / m_inv macros at 100-digit Arb
    x = Leaf(1)
    assert DP.verify_arb_100digits(DP.m_exp(DP.m_ln(x)), x, ["generic"])["arb_passed"]
    assert DP.verify_arb_100digits(DP.m_ln(DP.m_exp(x)), x, ["strip"])["arb_passed"]
    assert DP.verify_arb_100digits(DP.m_inv(DP.m_inv(x)), x, ["generic"])["arb_passed"]


def test_verify_arb_100digits_rejects_ball_failures_and_unsafe_cuts(monkeypatch):
    x = Leaf(1)
    # 1. Forced ball evaluation failure must NOT pass as Arb evidence
    def _boom(*args, **kwargs):
        raise RuntimeError("forced ball failure")

    monkeypatch.setattr(DP.Circuit, "evaluate_ball", _boom)
    res_fail = DP.verify_arb_100digits(x, x, ["generic"])
    assert res_fail["points_checked"] >= 2
    assert res_fail["arb_zero_enclosures"] == 0
    assert len(res_fail["arb_errors"]) >= 1
    assert res_fail["arb_passed"] is False

    # 2. Unsafe cut site that jumps across flip=True must NOT pass as Arb evidence
    monkeypatch.undo()
    orig_eval = DP.Circuit.evaluate_ball

    def _unsafe_cut(self, prec, env=None, known=None, flip=False, only=None):
        vals, _ = orig_eval(self, prec, env=env, known=known, flip=flip, only=only)
        if flip:
            vals = list(vals)
            vals[0] = vals[0] + 1
        return vals, [0]

    monkeypatch.setattr(DP.Circuit, "evaluate_ball", _unsafe_cut)
    monkeypatch.setattr(DP.Circuit, "cut_sites_safe", lambda self, root, sites: False)
    res_cut = DP.verify_arb_100digits(x, x, ["generic"])
    assert res_cut["arb_cut_unsafe"] >= 1
    assert res_cut["arb_passed"] is False


def test_stage2_3_triage_blocks_useless_mod2pi_keeps_independent():
    basis = DP.load_n6_basis()
    pts = DP.Points.default()
    x, y = Leaf(1), Leaf(2)
    lhs_red = EML(DP.m_ln(x), DP.m_exp(DP.m_ln(y)))
    rhs_red = EML(DP.m_ln(x), y)
    props = [(lhs_red, rhs_red, "redundant")] + DP.propose_from_macro_rewrites(CO.AllTrees.build(3))
    tri = DP.triage_conjectures(props, basis, pts=pts)
    assert tri["filtered_useless_mod2pi"] >= 1
    assert tri["independent_count"] >= 1
    for s in tri["survivors"]:
        assert s["unwinding_kind"] != "redundant_global"


@pytest.mark.skipif(not shutil.which(DP.DEFAULT_LAKE), reason="Lean/lake not installed")
def test_stage4_arb_and_real_lean_kernel_certification():
    basis = DP.load_n6_basis()
    props = DP.propose_from_macro_rewrites(CO.AllTrees.build(3))
    tri = DP.triage_conjectures(props, basis)
    assert tri["independent_count"] >= 1
    cert = DP.certify_survivors(tri["survivors"], lake=DP.DEFAULT_LAKE, max_lean_checks=5)
    assert all(c["arb"]["arb_passed"] for c in cert)
    # Also verify a tree equality directly in the Lean 4.19.0 kernel
    from eml.identities import EXP_X_MINUS_1, LN_X
    from eml import lean_verify
    pr1 = lean_verify.verify(EXP_X_MINUS_1, "exp(x)-1", domain="all_complex", lake=DP.DEFAULT_LAKE)
    pr2 = lean_verify.verify(LN_X, "ln(x)", domain="off_cut", lake=DP.DEFAULT_LAKE)
    assert pr1.verified and pr2.verified

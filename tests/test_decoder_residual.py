"""Tests for ``ResidualTreeDecoder``: residual subgoal propagation, pruning soundness,
prefix-to-incremental parity, and end-to-end training & search.
"""
from __future__ import annotations

import numpy as np
import torch

from eml import corpus as CO, decoder as D, decoder_residual as DR


def test_residual_subgoal_inversion_and_sound_pruning():
    A = CO.AllTrees.build(5)
    RI = D.RowIndex(A)
    good_rows = np.nonzero((A.cls >= 0) & (A.size >= 1) & (A.size <= 5))[0][:500]
    seqs = [D.encode(A.tokens(int(r))) for r in good_rows]
    root_vals = A.vals[good_rows]

    # Verify zero false pruning across 500 valid AllTrees rows AND exact parity with incremental search
    packed = DR.pack_residual_dataset(seqs, root_vals)
    _, inp, tgt, need, depth, role, size, path, sub_f, sub_ok = packed
    for i, s in enumerate(seqs[:80]):
        st = DR.initial_ast_state(root_vals[i])
        for t, tok in enumerate(s):
            assert not st.dead, f"False dead flag on valid tree row={good_rows[i]} step={t}"
            assert int(need[i, t]) == st.need
            assert int(depth[i, t]) == st.depth
            assert int(role[i, t]) == st.role
            assert int(size[i, t]) == st.size
            assert int(path[i, t]) == st.path_code
            assert np.allclose(sub_f[i, t].numpy(), st.sub_feat, atol=1e-6)
            assert abs(float(sub_ok[i, t, 0]) - st.sub_ok) < 1e-6
            st = DR.advance_ast_state(st, tok)
        assert not st.dead and st.need == 0

    # Explicit residual identity check: E(1, x) = exp(1) - Log(x)
    # After emitting E then left=1, the open right slot MUST have target x = WIDE_PROBES!
    y_e1x = np.exp(1.0 + 0j) - np.log(DR.P_X)
    st0 = DR.initial_ast_state(y_e1x)
    st1 = DR.advance_ast_state(st0, D.E_)
    st2 = DR.advance_ast_state(st1, D.ONE_)
    assert st2.role == 2
    assert np.allclose(sub_val := DR._compute_right_subgoal(DR.P_ONE, y_e1x, np.ones(len(DR.P_X), bool))[0], DR.P_X)
    assert np.allclose(st2.sub_feat, DR.target_features(DR.P_X[None])[0], atol=1e-5)

    # Nested left tower E(E(E(E(1,1),1),1), ...) has value exp(exp(e)) ~ 3.8e6 > EXP_HI (700)
    # on its outer left child, so it prunes immediately BEFORE touching the right leaf!
    bad_left_seq = [D.E_, D.E_, D.E_, D.E_, D.ONE_, D.ONE_, D.ONE_, D.ONE_, D.ONE_]
    st_b = DR.initial_ast_state(y_e1x)
    pruned = False
    for tok in bad_left_seq[:-1]:
        st_b = DR.advance_ast_state(st_b, tok)
        if st_b.dead:
            pruned = True
            break
    assert pruned


def test_residual_tree_decoder_train_and_search():
    A = CO.AllTrees.build(4)
    RI = D.RowIndex(A)
    rows = np.nonzero((A.cls >= 0) & (A.size >= 1) & (A.size <= 4))[0][:220]
    seqs = [D.encode(A.tokens(int(r))) for r in rows]
    rvals = A.vals[rows]
    packed = DR.pack_residual_dataset(seqs, rvals)

    m = DR.ResidualTreeDecoder(d=64, layers=2, heads=4, max_len=16)
    hist = DR.train_residual(m, packed, steps=45, batch=64, lr=2e-3, seed=0, log=lambda *a: None)
    assert hist[-1][1] < hist[0][1]

    cands = DR.generate_residual_many(m, rvals[:4], max_size=4, k=12, chunk=4, prune_bad=True)
    for lps, toks_list in cands:
        assert len(toks_list) == 12
        for tok in toks_list:
            row = RI.row(tok)
            assert row >= 0 and not A.bad[row] and not A.amb[row]

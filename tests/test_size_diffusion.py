"""Unit & integration tests for ``eml/size_diffusion.py``."""
from __future__ import annotations

import numpy as np
import torch

from eml import corpus as CO, decoder as D, rankers as R, size_diffusion as SD, tree_diffusion as TD


def test_partial_tree_parsing_and_zero_false_prunes():
    A = CO.AllTrees.build(4)
    good_rows = np.nonzero(A.cls >= 0)[0]
    rng = np.random.default_rng(7)
    for r in good_rows[:40]:
        seq = tuple(D.encode(A.tokens(int(r))))
        rv = A.vals[int(r)]
        assert not SD.check_partial_tree_dead(seq)
        pf = SD.parse_partial_tree(seq, rv, use_exec=True)
        assert not pf["dead"]
        assert pf["hole_indices"] == []
        for _ in range(3):
            pt, htgts = SD.sample_corrupted_partial_tree(seq, rng, order_mode="mixed")
            assert not SD.check_partial_tree_dead(pt)
            pp = SD.parse_partial_tree(pt, rv, use_exec=True)
            assert not pp["dead"]
            assert set(pp["hole_indices"]) == set(htgts.keys())


def test_size_agent_and_rope_mdlm_smoke():
    A = CO.AllTrees.build(4)
    rows = np.nonzero((A.cls >= 0) & (A.size >= 1))[0][:60]
    seqs = [D.encode(A.tokens(int(r))) for r in rows]
    vals = A.vals[rows]
    feats = R.target_features(vals)
    sizes = A.size[rows]

    sz_m = SD.ContinuousSizeAgent(d=32, heads=2, layers=1)
    SD.train_size_agent(sz_m, feats, sizes, steps=10, batch=16, lr=1e-3, seed=1)
    agent = SD.BidirectionalDecompSizeAgent(sz_m, A, rows, bank_max_size=2)
    mu, sig = agent.predict(vals[:4])
    assert mu.shape == (4,) and sig.shape == (4,)
    assert np.all(np.isfinite(mu)) and np.all(sig > 0)

    x0, act, _ = TD.pack_diffusion(seqs, max_size=4)
    rope = SD.RoPEMaskedDiffusion(d=32, layers=1, heads=2)
    SD.train_rope_diffusion(rope, feats, x0, act, steps=5, batch=16, lr=1e-3, seed=1, log=lambda *a: None)
    sw = [{1: 0.25, 2: 0.25, 3: 0.25, 4: 0.25} for _ in range(2)]
    cands = SD.sample_rope_diffusion(rope, feats[:2], sw, n_samples=6, diff_steps=3, batch_samples=12)
    assert len(cands) == 2 and len(cands[0][1]) >= 1


def test_tree_expansion_diffusion_train_and_samplers():
    A = CO.AllTrees.build(4)
    rows = np.nonzero((A.cls >= 0) & (A.size >= 1))[0][:40]
    seqs = [D.encode(A.tokens(int(r))) for r in rows]
    vals = A.vals[rows]

    packed = SD.prebuild_tree_expansion_dataset(seqs, vals, use_exec=True, samples_per_tree=2, seed=0)
    m = SD.TreeExpansionDiffusion(d=32, layers=1, heads=2, use_exec=True)
    SD.train_tree_expansion_diffusion(m, packed, steps=5, batch=16, lr=1e-3, seed=0, log=lambda *a: None)

    c_mc = SD.sample_tree_expansion_mc(m, vals[:2], max_size=4, n_samples=5, batch_draws=12, prune_bad=True)
    c_bf = SD.generate_tree_expansion_bestfirst(m, vals[:2], max_size=4, k=5, hole_policy="min_entropy", length_norm=1.0, prune_bad=True)
    assert len(c_mc) == 2 and len(c_bf) == 2
    for _, toks_list in c_bf:
        assert len(toks_list) == 5
        for tk in toks_list:
            assert SD.HOLE_TOK not in tk
            assert not SD.check_partial_tree_dead(tk)

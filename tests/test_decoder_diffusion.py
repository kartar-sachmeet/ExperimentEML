"""Unit & integration tests for ``GrammarTDecoder`` and ``TreeDiffusion``."""
from __future__ import annotations

import numpy as np
import torch

from eml import corpus as CO, decoder as D, decoder_improved as DI, rankers as R, tree_diffusion as TD


def _tiny_dataset(max_size: int = 4):
    A = CO.AllTrees.build(max_size)
    RI = D.RowIndex(A)
    rows = np.nonzero((A.cls >= 0) & (A.size >= 1) & (A.size <= max_size))[0][:240]
    seqs = [D.encode(A.tokens(r)) for r in rows]
    feats = R.target_features(A.vals[rows])
    return A, RI, feats, seqs


def test_prefix_structural_coords_and_grammar_tdecoder():
    # E(1, E(x, 1)) -> tokens: E, 1, E, x, 1
    inp = torch.tensor([[D.BOS, D.E_, D.ONE_, D.E_, D.X_]], dtype=torch.long)
    need, depth, role, size = DI.prefix_structural_coords(inp)
    # t=0 (before E): root -> need=1, depth=0, role=0, size=0
    # t=1 (after E):  left -> need=2, depth=1, role=1, size=1
    # t=2 (after 1):  right-> need=1, depth=1, role=2, size=1
    # t=3 (after E):  left -> need=2, depth=2, role=1, size=2
    # t=4 (after x):  right-> need=1, depth=2, role=2, size=2
    assert need[0].tolist() == [1, 2, 1, 2, 1]
    assert depth[0].tolist() == [0, 1, 1, 2, 2]
    assert role[0].tolist() == [0, 1, 2, 1, 2]
    assert size[0].tolist() == [0, 1, 1, 2, 2]

    A, RI, feats, seqs = _tiny_dataset(4)
    m = DI.GrammarTDecoder(d=64, layers=2, heads=4, max_len=16)
    hist = D.train(m, feats, seqs, steps=40, batch=64, lr=2e-3, seed=0, log=lambda *a: None)
    assert hist[-1][1] < hist[0][1]

    # Check best-first generate_many and sample_many produce 100% valid ASTs
    gen = D.generate_many(m, feats[:3], max_size=4, k=12, chunk=3)
    for lps, toks_list in gen:
        assert len(toks_list) == 12
        for tok in toks_list:
            row = RI.row(tok)
            assert row >= 0 and len(tok) % 2 == 1

    samp = D.sample_many(m, feats[:2], max_size=4, n_samples=10, temp=1.0, batch_samples=32)
    for _, toks_list in samp:
        assert len(toks_list) == 10
        for tok in toks_list:
            assert RI.row(tok) >= 0


def test_tree_diffusion_training_repair_and_sampling():
    A, RI, feats, seqs = _tiny_dataset(4)
    m = TD.TreeDiffusion(d=64, layers=2, heads=4, max_size=6)
    hist = TD.train_diffusion(m, feats, seqs, steps=50, batch=64, lr=2e-3, seed=0, log=lambda *a: None)
    assert hist[-1][1] < hist[0][1]

    # Grammar projection repair always maps noisy logits to a valid prefix tree of exact size n
    rng = np.random.default_rng(7)
    for sz in (1, 2, 3, 4, 5):
        raw = rng.integers(0, 3, size=2 * sz + 1)
        lps = rng.normal(size=(2 * sz + 1, 3))
        toks, _ = TD.repair_to_valid_tree(raw, lps, sz)
        assert CO.valid_prefix([D.TOKS[t] for t in toks]) == 0
        assert sum(1 for t in toks if t == D.E_) == sz

    # Reverse sampling with cosine schedule + optional local refine_steps
    res = TD.sample_diffusion(m, feats[:3], max_size=4, n_samples=12, diff_steps=6, refine_steps=2)
    for lps, toks_list in res:
        assert len(toks_list) == 12
        assert np.all(np.diff(lps) <= 1e-9)  # sorted descending by log-score
        for tok in toks_list:
            assert RI.row(tok) >= 0

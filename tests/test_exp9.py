"""Exp 9: corpus strings, the all-trees enumeration, ranking metric, decoder search."""
import unittest

import numpy as np

from eml.corpus import AllTrees, count_trees, from_hex, from_tokens, to_tokens, valid_prefix
from eml.funclib import FuncLibrary
from eml.rankers import expected_rank, target_features

try:
    import torch  # noqa: F401
    HAVE_TORCH = True
except ImportError:                       # pragma: no cover
    HAVE_TORCH = False


class CorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.A = AllTrees.build(5)

    def test_round_trip_and_counter(self):
        for r in (0, 1, 7, 123, 2000, len(self.A) - 1):
            toks = self.A.tokens(r)
            self.assertEqual(to_tokens(from_tokens(toks)), toks)
            self.assertEqual(valid_prefix(toks), 0)
            self.assertEqual(len(toks), 2 * int(self.A.size[r]) + 1)
        self.assertEqual(valid_prefix(["E", "x"]), 1)
        self.assertEqual(from_hex("ff0001"), ["E", "1", "x"])

    def test_counts_match_catalan_and_funclib(self):
        for n in range(6):
            self.assertEqual(self.A.n_of_size(n), count_trees(n))
        F = FuncLibrary.build(5)
        for n in range(6):
            self.assertEqual(int((self.A.class_min == n).sum()), int(((F.internals == n) & ~F.amb).sum()))


class MetricTests(unittest.TestCase):
    def test_expected_rank_ties(self):
        s = np.array([3.0, 2.0, 2.0, 2.0, 1.0])
        hit = np.array([False, True, False, False, True])
        # one candidate above, then a tie block of 3 with 1 hit: 1 + (3 + 1) / 2
        self.assertEqual(expected_rank(s, hit), 1 + 2.0)
        self.assertEqual(expected_rank(-np.arange(5.0), np.array([True] + [False] * 4)), 1.0)

    def test_features_finite(self):
        f = target_features(np.array([[1 + 2j] * 8, [0j] * 8]))
        self.assertEqual(f.shape, (2, 32))
        self.assertTrue(np.isfinite(f).all())


@unittest.skipUnless(HAVE_TORCH, "torch not installed")
class DecoderTests(unittest.TestCase):
    def test_row_index_and_complete_search(self):
        from eml import decoder as D
        A = AllTrees.build(4)
        RI = D.RowIndex(A)
        for r in range(len(A)):
            self.assertEqual(RI.row(D.encode(A.tokens(r))), r)
        # best-first search with any model is complete: a size-2 target is
        # found within the 22 trees of size <= 2
        model = D.Decoder(d=16).eval()
        r = A.offsets[2] + 5
        c = int(A.cls[r])
        self.assertGreaterEqual(c, 0)
        checked, toks, _ = D.search(model, target_features(A.vals[[r]])[0],
                                    lambda p: A.cls[RI.row(p)] == c, max_size=2, budget=22)
        self.assertIsNotNone(toks)
        self.assertLessEqual(checked, 22)

    def test_transformer_generate_matches_search_and_tree_vectors(self):
        from eml import decoder as D
        from eml.rankers import TreeEncoder, tree_vectors
        A = AllTrees.build(4)
        RI = D.RowIndex(A)
        torch.manual_seed(0)
        model = D.TDecoder(d=16, layers=2, heads=2).eval()
        r = A.offsets[3] + 17
        c = int(A.cls[r])
        f = target_features(A.vals[[r]])
        (lp, toks), = D.generate_many(model, f, 3, 200)
        rows = [RI.row(t) for t in toks]
        self.assertEqual(len(set(rows)), len(rows))          # no tree generated twice
        hits = [i for i, x in enumerate(rows) if A.cls[x] == c]
        checked, found, _ = D.search(model, f[0], lambda p: A.cls[RI.row(p)] == c, 3, 200)
        self.assertEqual(checked, hits[0] + 1 if hits else 200)
        enc = TreeEncoder(16)
        with torch.no_grad():
            H = enc(A, 4)
        self.assertTrue(torch.allclose(tree_vectors(enc, [D.encode(A.tokens(x)) for x in rows[:20]]),
                                       H[rows[:20]], atol=1e-5))

    def test_transformer_kv_cache_matches_full_run_and_best_first(self):
        from eml import decoder as D
        A = AllTrees.build(4)
        torch.manual_seed(1)
        model = D.TDecoder(d=32, layers=2, heads=4).eval()
        f = target_features(A.vals[[A.offsets[3] + 5, A.offsets[3] + 9]])
        # 1. Compare step-by-step step_kv against full run on a batch
        seqs = [D.encode(A.tokens(A.offsets[3] + 5)), D.encode(A.tokens(A.offsets[2] + 3))]
        inp, _ = D.pack(seqs)
        with torch.no_grad():
            c, _ = model.start(torch.as_tensor(f))
            full_logits = model.run(c, inp)
            ks, vs = [], []
            for t in range(inp.shape[1]):
                pk = torch.stack(ks, 2) if ks else None
                pv = torch.stack(vs, 2) if vs else None
                step_logits, nk, nv = model.step_kv(c, inp[:, t], t, pk, pv)
                self.assertTrue(torch.allclose(step_logits, full_logits[:, t], atol=1e-5))
                ks.append(nk)
                vs.append(nv)
        # 2. Compare KV-cached _best_first vs uncached _best_first
        out_kv, out_no = [], []
        part_kv = [([], []) for _ in range(len(f))]
        part_no = [([], []) for _ in range(len(f))]
        D._best_first(model, f, 4, lambda t, lp, p: (part_kv[t][0].append(lp), part_kv[t][1].append(p), len(part_kv[t][1]) >= 50)[-1], 64, use_kv=True)
        D._best_first(model, f, 4, lambda t, lp, p: (part_no[t][0].append(lp), part_no[t][1].append(p), len(part_no[t][1]) >= 50)[-1], 64, use_kv=False)
        for (l1, t1), (l2, t2) in zip(part_kv, part_no):
            self.assertEqual(t1, t2)
            np.testing.assert_allclose(l1, l2, atol=1e-4)

    def test_sample_many_valid_unique_and_exact_logp(self):
        from eml import decoder as D
        A = AllTrees.build(4)
        torch.manual_seed(2)
        f = target_features(A.vals[[A.offsets[3] + 11]])
        for model in (D.TDecoder(d=32, layers=2, heads=4).eval(), D.Decoder(d=16, layers=1).eval()):
            (lps, toks), = D.sample_many(model, f, max_size=5, n_samples=20, temp=1.1, top_p=0.95, seed=7)
            self.assertGreater(len(toks), 0)
            self.assertEqual(len(set(toks)), len(toks))
            for lp, tok in zip(lps, toks):
                str_toks = [D.TOKS[v] for v in tok]
                self.assertEqual(valid_prefix(str_toks), 0)
                self.assertLessEqual(sum(1 for v in tok if v == D.E_), 5)
                # Verify constrained logp matches batch forward pass
                inp, tgt = D.pack([list(tok)])
                with torch.no_grad():
                    logits = model(torch.as_tensor(f), inp).float()
                    size = 0
                    want_lp = 0.0
                    for pos, target_tok in enumerate(tok):
                        row = logits[0, pos].clone()
                        if size >= 5:
                            row[D.E_] = -float("inf")
                        want_lp += float(torch.log_softmax(row, -1)[target_tok])
                        if target_tok == D.E_:
                            size += 1
                self.assertAlmostEqual(float(lp), want_lp, places=4)

    def test_min_size_enforced_in_best_first_and_sampling(self):
        from eml import decoder as D
        A = AllTrees.build(4)
        torch.manual_seed(4)
        f = target_features(A.vals[[A.offsets[3] + 7]])
        model = D.TDecoder(d=16, layers=2, heads=2).eval()
        (_, t_bf), = D.generate_many(model, f, max_size=5, k=25, min_size=4)
        (_, t_sp), = D.sample_many(model, f, max_size=5, n_samples=25, min_size=4, seed=5)
        (_, t_us), = D.sample_many(model, f, max_size=6, n_samples=40, min_size=3, seed=6, uniform_size=True)
        for toks in (t_bf, t_sp):
            self.assertGreater(len(toks), 0)
            for t in toks:
                self.assertEqual(valid_prefix([D.TOKS[v] for v in t]), 0)
                sz = sum(1 for v in t if v == D.E_)
                self.assertGreaterEqual(sz, 4)
                self.assertLessEqual(sz, 5)
        us_sizes = {sum(1 for v in t if v == D.E_) for t in t_us}
        self.assertTrue(us_sizes <= {3, 4, 5, 6})
        self.assertGreater(len(us_sizes), 1)

    def test_partial_tree_guidance_and_identity_grammar(self):
        from eml import decoder as D
        from eml.rankers import Ranker, TreeEncoder, partial_tree_vectors, tree_vectors
        A = AllTrees.build(4)
        torch.manual_seed(8)
        enc = TreeEncoder(16, width=32)
        ranker = Ranker(enc, 16).eval()
        # Complete trees match tree_vectors exactly.
        seqs = [D.encode(A.tokens(A.offsets[3] + k)) for k in range(5)]
        self.assertTrue(torch.allclose(partial_tree_vectors(enc, seqs), tree_vectors(enc, seqs), atol=1e-5))
        # Guided _best_first returns valid unique trees.
        f = target_features(A.vals[[A.offsets[3] + 5]])
        model = D.TDecoder(d=16, layers=2, heads=2).eval()
        (_, toks), = D.generate_many(model, f, max_size=4, k=20, ranker=ranker, ranker_alpha=0.5)
        self.assertEqual(len(toks), 20)
        self.assertEqual(len(set(toks)), 20)
        # Multi-token identity grammar (E, 1, x, y, =) produces two valid trees around '='.
        id_toks = ("E", "1", "x", "y", "=")
        id_model = D.make_model("transformer", 16, 2, heads=2, out_vocab=len(id_toks), in_vocab=len(id_toks) + 1).eval()
        (_, id_seqs), = D.sample_identities(id_model, f[:1], id_toks, max_size=4, n_samples=15, min_lhs=2, eq_mode=True)
        self.assertGreater(len(id_seqs), 0)
        eq_idx = id_toks.index("=")
        for seq in id_seqs:
            self.assertEqual(seq.count(eq_idx), 1)
            pos = seq.index(eq_idx)
            lhs_str = [id_toks[i] for i in seq[:pos]]
            rhs_str = [id_toks[i] for i in seq[pos + 1:]]
            self.assertEqual(valid_prefix(lhs_str), 0)
            self.assertEqual(valid_prefix(rhs_str), 0)
            self.assertGreaterEqual(lhs_str.count("E"), 2)
            self.assertLessEqual(lhs_str.count("E"), 4)
            self.assertLessEqual(rhs_str.count("E"), 4)

    def test_ranker_sampled_negatives_training(self):
        from eml import rankers as R
        A = AllTrees.build(4)
        torch.manual_seed(3)
        ranker = R.Ranker(R.TreeEncoder(16, width=32), 16)
        classes = np.nonzero(A.class_min <= 4)[0][:40]
        hist = R.train(ranker, A, classes, 4, steps=12, batch=16, negatives=64, log=lambda *a: None)
        self.assertEqual(len(hist), 2)
        self.assertLess(hist[-1][1], hist[0][1])


if __name__ == "__main__":
    unittest.main()

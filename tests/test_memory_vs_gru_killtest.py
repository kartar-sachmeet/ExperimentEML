"""Unit and ledger regression tests for the $0 Memory-vs-GRU Kill-Test.

Covers:
  1. Step 1 Zero-Training Algebraic Gate (6.5 falsification witness, -1.5x instability,
     exact (8.0, 4.0) write, bit-exact (3.0, 8.0) ignore, exact reflection norm preservation,
     zero-key safety, overlapping-key interference proportional to k^T j).
  2. Step 2 Paired Scope-Inversion & Forced Collision Dataset invariants:
     exact value swap with unchanged scope, exact balance (key, winning value, last_mention_accepted),
     strictly disjoint train/eval held-out order patterns, Exact Dictionary Oracle = 100%,
     and zero oracle leakage into learned inputs.
  3. Model shapes, parameter/state-byte matching across Track A & Track B, STE/hard-eval
     gate behavior of Hard-Bypass GDN, and exact parallel-vs-sequential parity of
     A_5 M_reset = Spin(3) x {0, 1} scan.
  4. Saved JSON & Markdown ledger consistency (runs when ledger exists).
"""
from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

import numpy as np
import torch

from experiments.memory_vs_gru_killtest.algebraic_gate import (
    hard_bypass_gdn_step,
    old_unfactorized_r2_gdr_step,
    run_step1_algebraic_gate,
)
from experiments.memory_vs_gru_killtest.dataset import (
    A5_ELEMS,
    A5_TRANS,
    K2_EVAL_INTERLEAVINGS,
    K2_TRAIN_INTERLEAVINGS,
    N_NEUTRAL,
    REGIME_K2,
    REGIME_K12,
    REGIMES,
    _k12_rank_signature,
    extract_k2_interleaving_pattern,
    flip_token_values,
    k12_pattern_bucket,
    oracle_predict_batch,
    sample_a5_batch,
    sample_paired_dataset,
)
from experiments.memory_vs_gru_killtest.models import (
    A5GRUModel,
    A5SoftGDNModel,
    A5SpinorResetModel,
    FactorizedGDN,
    build_step2_model,
    count_params,
)

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "docs" / "research" / "MEMORY_VS_GRU_KILLTEST.json"
MD_PATH = ROOT / "docs" / "research" / "MEMORY_VS_GRU_KILLTEST.md"


class TestStep1AlgebraicGate(unittest.TestCase):
    def test_step1_full_gate_passes_exact(self) -> None:
        res = run_step1_algebraic_gate()
        self.assertTrue(res["pass"])

        # Carbon's OLD unfactorized rule falsification witness (6.5 != 8.0) and -1.5x blowup
        old_w = res["old_unfactorized_falsification"]["write_gamma05_beta1_betaw1"]
        self.assertEqual(old_w["S_prime_e1"], 6.5)
        self.assertEqual(old_w["S_prime_e2"], 4.0)
        self.assertTrue(old_w["falsified_as_6_5"])

        old_u = res["old_unfactorized_falsification"]["instability_gamma05_beta2_betaw0"]
        self.assertEqual(old_u["S_prime_e1"], -4.5)
        self.assertEqual(old_u["amplification_factor"], -1.5)
        self.assertTrue(old_u["confirmed_minus_1_5x"])

        # Factorized Hard-Bypass GDN exact write, ignore, reflection, zero-key, overlap
        hb = res["hard_bypass_gdn"]
        self.assertEqual(hb["write_g1_gamma05_eta1"]["S_prime_e1"], 8.0)
        self.assertEqual(hb["write_g1_gamma05_eta1"]["S_prime_e2"], 4.0)
        self.assertTrue(hb["write_g1_gamma05_eta1"]["exact_pass"])

        self.assertEqual(hb["ignore_g0"]["case_normal"], [3.0, 8.0])
        self.assertEqual(hb["ignore_g0"]["case_adversarial"], [3.0, 8.0])
        self.assertTrue(hb["ignore_g0"]["bit_exact_pass"])

        self.assertTrue(hb["reflection_g1_gamma1_eta2_v0"]["norm_preserved_pass"])
        self.assertAlmostEqual(
            hb["reflection_g1_gamma1_eta2_v0"]["norm_after_swap_refl"],
            hb["reflection_g1_gamma1_eta2_v0"]["norm_initial"],
            places=12,
        )

        self.assertTrue(hb["zero_key_diagnostic"]["pass"])
        self.assertTrue(hb["zero_key_diagnostic"]["finite"])

        ov = hb["overlapping_key_diagnostic"]
        self.assertTrue(ov["formula_match_pass"])
        self.assertAlmostEqual(ov["k_dot_j"], 1.0 / math.sqrt(2.0), places=10)
        self.assertAlmostEqual(
            ov["observed_interference_on_j"],
            ov["expected_eta_delta_k_dot_j"],
            places=10,
        )

    def test_old_vs_new_direct_tensor_witness(self) -> None:
        S = torch.zeros((16, 16), dtype=torch.float64)
        S[0, 0] = 3.0
        S[0, 1] = 8.0
        e1 = torch.zeros(16, dtype=torch.float64)
        e1[0] = 1.0
        e2 = torch.zeros(16, dtype=torch.float64)
        e2[1] = 1.0
        v = torch.zeros(16, dtype=torch.float64)
        v[0] = 8.0

        S_old = old_unfactorized_r2_gdr_step(S, e1, v, gamma=0.5, beta=1.0, beta_w=1.0)
        self.assertEqual(float((S_old @ e1)[0]), 6.5)

        S_new = hard_bypass_gdn_step(S, e1, v, g=1.0, gamma=0.5, eta=1.0)
        self.assertEqual(float((S_new @ e1)[0]), 8.0)
        self.assertEqual(float((S_new @ e2)[0]), 4.0)

        S_ign = hard_bypass_gdn_step(S, e1, v, g=0.0, gamma=0.25, eta=1.0)
        self.assertTrue(torch.equal(S_ign, S))


class TestStep2DatasetInvariants(unittest.TestCase):
    def test_balance_pair_swap_no_leak_and_disjoint_orders(self) -> None:
        # K2 train/eval interleavings must be strictly disjoint
        self.assertEqual(len(set(K2_TRAIN_INTERLEAVINGS) & set(K2_EVAL_INTERLEAVINGS)), 0)
        self.assertEqual(len(K2_TRAIN_INTERLEAVINGS) + len(K2_EVAL_INTERLEAVINGS), 20)

        rng = np.random.default_rng(1234)
        for regime in REGIMES:
            for split in ["train", "eval"]:
                for seq_len in [32, 256]:
                    n_pairs = 96  # divisible by K*4 for both K=2 and K=12
                    x, y, meta = sample_paired_dataset(regime, n_pairs, seq_len, split=split, rng=rng)
                    self.assertEqual(tuple(x.shape), (2 * n_pairs, seq_len))
                    self.assertEqual(tuple(y.shape), (2 * n_pairs,))

                    # Exact Dictionary Oracle must achieve 100.0%
                    oracle_preds = oracle_predict_batch(x, regime.k_active)
                    self.assertTrue(torch.equal(oracle_preds, y))

                    # Exact value swap with unchanged scope/key/query
                    arr = x.numpy()
                    for i in range(n_pairs):
                        s0, s1 = arr[2 * i], arr[2 * i + 1]
                        self.assertTrue(np.array_equal(flip_token_values(s0, regime.k_active), s1))
                        self.assertEqual(int(s0[-1]), int(s1[-1]))  # identical query
                        self.assertEqual(int(y[2 * i]) + int(y[2 * i + 1]), 1)  # opposite winning values

                    # Exact balance of winning value, last_mention_accepted, and queried key
                    self.assertAlmostEqual(float(y.float().mean().item()), 0.5, places=6)
                    self.assertAlmostEqual(float(meta["last_mention_accepted"].mean()), 0.5, places=6)
                    k_counts = np.bincount(meta["k_q"], minlength=regime.k_active)
                    self.assertEqual(int(k_counts.min()), int(k_counts.max()))

                    # Verify last_mention_accepted holds over the ENTIRE sequence 0..seq_len-1
                    q_off = 4 * regime.k_active + N_NEUTRAL
                    for idx in range(len(arr)):
                        seq = arr[idx]
                        k_q = int(seq[-1]) - q_off
                        last_was_acc = None
                        for tok in seq[:-1]:
                            t = int(tok)
                            if t < 2 * regime.k_active and (t // 2) == k_q:
                                last_was_acc = True
                            elif 2 * regime.k_active <= t < 4 * regime.k_active and ((t - 2 * regime.k_active) // 2) == k_q:
                                last_was_acc = False
                        self.assertEqual(last_was_acc, bool(meta["last_mention_accepted"][idx]))

                    # Held-out order patterns strictly disjoint between train and eval
                    if regime.k_active == 2:
                        pats = {extract_k2_interleaving_pattern(arr[i], 2) for i in range(len(arr))}
                        allowed = set(K2_TRAIN_INTERLEAVINGS if split == "train" else K2_EVAL_INTERLEAVINGS)
                        self.assertTrue(pats.issubset(allowed))
                    else:
                        buckets = {k12_pattern_bucket(_k12_rank_signature(arr[i], 12)) for i in range(len(arr))}
                        if split == "train":
                            self.assertNotIn(4, buckets)
                        else:
                            self.assertEqual(buckets, {4})

    def test_a5_group_and_reset_table(self) -> None:
        self.assertEqual(len(A5_ELEMS), 60)
        self.assertEqual(A5_TRANS.shape, (3, 60))
        # Reset token (2) maps every state back to identity (0)
        self.assertTrue(np.all(A5_TRANS[2] == 0))
        # Generators a (order 3) and b (order 5) do not commute
        ab = A5_TRANS[0, A5_TRANS[1, 0]]
        ba = A5_TRANS[1, A5_TRANS[0, 0]]
        self.assertNotEqual(int(ab), int(ba))
        # Verify order 5 of generator b on identity
        s = 0
        for _ in range(5):
            s = int(A5_TRANS[1, s])
        self.assertEqual(s, 0)


class TestModelsAndParity(unittest.TestCase):
    def test_step2_shapes_budgets_and_hard_bypass_gate(self) -> None:
        for regime in REGIMES:
            x = torch.randint(0, regime.vocab_size, (4, 32))
            for track in ["track_a_equal_param", "track_b_equal_state"]:
                for arm in ["hard_bypass_gdn", "soft_gdn", "deltaproduct_2", "gru", "b5"]:
                    m = build_step2_model(regime, track, arm)
                    logits = m(x)
                    self.assertEqual(tuple(logits.shape), (4, 2))
                    self.assertTrue(torch.isfinite(logits).all())
                    if track == "track_a_equal_param":
                        self.assertLess(count_params(m), 50_000)
                    else:
                        self.assertEqual(m.state_bytes_bf16, regime.state_bytes_bf16)

            # Verify Hard-Bypass GDN eval gate is strictly binary {0, 1} and STE carries grad in train
            hb = build_step2_model(regime, "track_a_equal_param", "hard_bypass_gdn")
            assert isinstance(hb, FactorizedGDN) and hb.w_g is not None
            hb.eval()
            _, _, _, _, _, g_eval = hb._compute_gates_and_kvq(hb.emb(x))
            assert g_eval is not None
            uniq = set(g_eval.unique().tolist())
            self.assertTrue(uniq.issubset({0.0, 1.0}))

            hb.train()
            loss = hb(x).sum()
            loss.backward()
            self.assertIsNotNone(hb.w_g.weight.grad)
            self.assertGreater(float(hb.w_g.weight.grad.abs().sum().item()), 0.0)

    def test_a5_m_reset_parallel_matches_sequential_and_unit_norm(self) -> None:
        torch.manual_seed(7)
        m = A5SpinorResetModel()
        m.eval()
        rng = np.random.default_rng(7)
        x, y = sample_a5_batch(4, 64, rng, p_reset=0.1)
        e = m.emb(x)
        par = m.extract_features(e)
        seq = m.extract_features_sequential(e)
        self.assertLess(float((par - seq).abs().max().item()), 1e-5)

        # Also check all 3 A5 arms produce [B, T, 60] finite logits at matched params (~11K)
        for cls in [A5SpinorResetModel, A5GRUModel, A5SoftGDNModel]:
            am = cls()
            out = am(x)
            self.assertEqual(tuple(out.shape), (4, 64, 60))
            self.assertTrue(torch.isfinite(out).all())
            p = count_params(am)
            self.assertGreater(p, 9_000)
            self.assertLess(p, 14_000)


class TestSavedKilltestLedger(unittest.TestCase):
    def test_saved_json_and_md_ledger(self) -> None:
        if not JSON_PATH.exists():
            self.skipTest(f"Ledger {JSON_PATH} not yet generated")
        self.assertTrue(MD_PATH.exists(), f"Missing report {MD_PATH}")

        data = json.loads(JSON_PATH.read_text())
        self.assertEqual(data["experiment"], "memory_vs_gru_killtest")
        self.assertEqual(data["spend_usd"], 0.0)
        self.assertEqual(data["config"]["seeds"], [101, 202, 303])
        self.assertEqual(data["config"]["T_train"], 32)
        self.assertEqual(data["config"]["T_evals"], [32, 256, 512])
        self.assertEqual(data["config"]["N_pairs_eval"], 1024)

        # Step 1 passed 100%
        self.assertTrue(data["step1_algebraic_gate"]["pass"])
        self.assertEqual(
            data["step1_algebraic_gate"]["old_unfactorized_falsification"]["write_gamma05_beta1_betaw1"]["S_prime_e1"],
            6.5,
        )

        # All 42 Step 2 learned runs + 9 Bonus A5 runs present
        self.assertEqual(len(data["step2_runs"]), 14 * 3)
        self.assertEqual(len(data["bonus_a5_runs"]), 3 * 3)

        # Exact Dictionary Oracle must be 100.0% across all regimes, seeds, lengths
        for rname, ora in data["step2_oracles"].items():
            for s in ["101", "202", "303"]:
                for tk in ["T32", "T256", "T512"]:
                    self.assertEqual(ora["per_seed"][s][tk]["joint_exact_pct"], 100.0, f"{rname} {s} {tk}")

        # Verify Track B exact state byte parity for every learned arm
        for regime in REGIMES:
            t_b = data["step2_summary"][regime.name]["track_b_equal_state"]
            for arm in ["hard_bypass_gdn", "soft_gdn", "deltaproduct_2", "gru", "b5"]:
                self.assertEqual(t_b[arm]["state_bytes_bf16"], regime.state_bytes_bf16)

        # Verify verdict string matches gate boolean
        g = data["gates"]
        expected_verdict = "ADVANCE_TO_STEP3" if g["overall_pass"] else "STOP_HARD_BYPASS_ADVANCEMENT"
        self.assertEqual(g["verdict"], expected_verdict)


if __name__ == "__main__":
    unittest.main()

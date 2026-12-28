"""Local $0 verification tests for the GPU gap-resolution harness and frozen v2 splits.

Verifies before any paid GPU run:
  1. manifest_v2.json SHA-256 integrity + 0% 13-word-gram overlap across all splits.
  2. Left-padded batched Log8-center8 (`first_tok_idx` fix) exact logit parity vs batch=1.
  3. Strictly causal BOS-safe Center8K1Block and Center8MuCalBlock (future token perturbation
     causes bit-exact 0.0 change in all earlier positions, including t=0 under Center8K1Block).
  4. Non-zero LoRA weight update for BF16+LoRA (CE) control in BOTH run_gaps_gpu.py and
     eval_7b_log4.py (guarantees BF16+LoRA control is never a zero-gradient no-op).
  5. End-to-end run_gaps_gpu.py --smoke --device cpu execution.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
import torch

from experiments.log8_7b_heldout import corpus, eval_7b, run_gaps_gpu as rg, tiny
from experiments.r2_log4 import eval_7b_log4 as m4


def _ngrams(text: str, n: int = 13):
    toks = text.split()
    return {tuple(toks[i : i + n]) for i in range(max(0, len(toks) - n + 1))}


def test_manifest_v2_integrity_and_disjointness() -> None:
    manifest, fresh_v2, gsm_300, diag_25 = rg.load_v2_splits()
    assert len(fresh_v2) == 96
    assert len(gsm_300) == 300
    assert len(diag_25) == 25
    assert manifest["zero_13gram_overlap_checks"]["fresh_v2_vs_calibration_v1"] == 0
    assert manifest["zero_13gram_overlap_checks"]["fresh_v2_vs_heldout_v1"] == 0
    assert manifest["zero_13gram_overlap_checks"]["fresh_v2_vs_gsm8k_300_v2"] == 0

    _, held_v1, cal_v1 = corpus.verify()
    s_v2 = set().union(*(_ngrams(d["text"]) for d in fresh_v2))
    s_cal = set().union(*(_ngrams(d["text"]) for d in cal_v1))
    s_held = set().union(*(_ngrams(d["text"]) for d in held_v1))
    s_gsm = set().union(*(_ngrams(g["question"]) for g in gsm_300))
    assert not (s_v2 & s_cal)
    assert not (s_v2 & s_held)
    assert not (s_v2 & s_gsm)
    assert not (s_gsm & s_cal)
    assert not (s_gsm & s_held)


def test_left_padded_batched_center8_matches_batch1() -> None:
    model = tiny.model("qwen2", seed=3).eval()
    seq_a = torch.tensor([[1, 5, 9, 13, 17, 21, 25, 29]])
    seq_b = torch.tensor([[1, 7, 11, 15, 19]])
    pad_id = 0
    # Left-pad seq_b to length 8
    padded = torch.tensor([
        [1, 5, 9, 13, 17, 21, 25, 29],
        [pad_id, pad_id, pad_id, 1, 7, 11, 15, 19],
    ])
    attn_mask = torch.tensor([
        [1, 1, 1, 1, 1, 1, 1, 1],
        [0, 0, 0, 1, 1, 1, 1, 1],
    ])
    pos_ids = attn_mask.long().cumsum(-1) - 1
    pos_ids.masked_fill_(attn_mask == 0, 1)

    state = {"first_tok_idx": None}
    with torch.no_grad(), rg.working_quant_hooks(model, "log8_center8", first_tok_state=state, fp32_attn=True):
        state["first_tok_idx"] = torch.tensor([0])
        out_a = model(input_ids=seq_a, use_cache=False).logits[0]
        out_b = model(input_ids=seq_b, use_cache=False).logits[0]

        state["first_tok_idx"] = attn_mask.argmax(dim=1)
        out_batch = model(
            input_ids=padded, attention_mask=attn_mask, position_ids=pos_ids, use_cache=False
        ).logits

    max_diff_a = float((out_batch[0] - out_a).abs().max())
    max_diff_b = float((out_batch[1, 3:] - out_b).abs().max())
    assert max_diff_a < 1e-5, f"row 0 mismatch: {max_diff_a}"
    assert max_diff_b < 1e-5, f"left-padded row 1 mismatch: {max_diff_b}"


def test_bos_safe_blocks_are_strictly_causal() -> None:
    model = tiny.model("qwen2", seed=4).eval()
    runner = eval_7b.Runner(model, "cpu", "cpp")
    ids_a = torch.tensor([[1, 5, 9, 3, 7, 11, 15, 19]])
    # Perturb token 1 (test t=0 causality under Center8K1Block!)
    ids_b = ids_a.clone()
    ids_b[0, 1] = 27
    # Perturb token 5 (test t<=4 causality under both blocks!)
    ids_c = ids_a.clone()
    ids_c[0, 5] = 28

    with runner.dots_context() as dots:
        b1 = rg.Center8K1Block(dots, "center8", runner.cache)
        la = b1.forward(model, ids_a)
        lb = b1.forward(model, ids_b)
        lc = b1.forward(model, ids_c)
        assert torch.equal(la[:, :1], lb[:, :1]), "Center8K1Block leaked token 1 into t=0!"
        assert torch.equal(la[:, :5], lc[:, :5]), "Center8K1Block leaked token 5 into t<=4!"

        mu_cal = rg.estimate_post_rope_key_means(model, [ids_a])
        b2 = rg.Center8MuCalBlock(dots, "center8", runner.cache, mu_cal)
        ma = b2.forward(model, ids_a)
        mc = b2.forward(model, ids_c)
        assert torch.equal(ma[:, :5], mc[:, :5]), "Center8MuCalBlock leaked token 5 into t<=4!"


def test_bf16_lora_controls_produce_nonzero_updates() -> None:
    # 1. run_gaps_gpu.py BF16+LoRA (CE) control
    model1 = tiny.model("qwen2", seed=5).float()
    tok = tiny.Tokenizer()
    cal_ids = torch.tensor([[1, 5, 9, 13, 17, 21, 25, 29], [1, 3, 7, 11, 15, 19, 23, 27]])
    meta = rg.train_lora_arm(
        model1, cal_ids, quant_enabled=False, kd=0.0, ce=1.0,
        steps=2, lr=1e-3, rank=4, lora_alpha=8.0, batch_size=2, grad_accum=1, seed=0,
    )
    assert meta["lora_delta_frobenius_norm"] > 0.0

    # 2. eval_7b_log4.py QAT_BF16_control (matched 0.5*KL + 0.5*CE)
    model2 = tiny.model("qwen2", seed=6).float()
    nlls, delta_norm = m4.run_lora_qat_arm(
        model2, [cal_ids[:1], cal_ids[1:]], [cal_ids[:1]], arm="BF16", steps=2, rank=4, lr=1e-3
    )
    assert len(nlls) == 1 and delta_norm > 0.0


def test_run_gaps_gpu_smoke_cpu(tmp_path: Path) -> None:
    out_p = tmp_path / "smoke_gaps.json"
    rc = rg.main(["--smoke", "--models", "qwen2.5-7b", "--device", "cpu", "--output", str(out_p)])
    assert rc == 0
    data = json.loads(out_p.read_text())
    assert data["grade"] == "SMOKE_SYNTHETIC"
    m = data["models"]["qwen2.5-7b"]
    assert "bos_safe_center8" in m
    assert "cal_nll_alpha_selector" in m
    assert "doc_losses_fresh_v2" in m and "BF16" in m["doc_losses_fresh_v2"]
    s0 = m["lora_control_fresh_v2"]["per_seed"]["seed_0"]["train_meta"]
    # Matched smoothing preconditioning on Qwen CE pair (fixes Codex BLOCKER 1)
    assert s0["BF16_LoRA_CE"]["smooth_alpha"] == s0["Log8_LoRA_CE"]["smooth_alpha"] == 0.5
    assert s0["BF16_LoRA_CE"]["lora_delta_frobenius_norm"] > 0.0
    assert s0["Log8_LoRA_CE"]["lora_delta_frobenius_norm"] > 0.0
    assert s0["Log8_LoRA_KL"]["lora_delta_frobenius_norm"] > 0.0
    # Seed-averaged paired CI + per-domain breakdown present (fixes Codex BLOCKER 2)
    sm = m["lora_control_fresh_v2"]["seed_mean_paired"]["Log8_LoRA_CE_minus_BF16_LoRA_CE"]
    assert "ci95" in sm and len(sm["ci95"]) == 2 and "domains" in sm

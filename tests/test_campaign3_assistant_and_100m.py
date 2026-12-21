"""Verification suite for Campaign-III 100M-token EML-LM scaling, dense LR sweep, and Assistant SFT."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import torch

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from experiments.eml_lm_scaling.assistant_and_100m_campaign import (
    ASSISTANT_TAG,
    FastBitExactShiftAdamW,
    audit_logmup_hardware_envelope,
    build_100m_token_corpus_npz,
    evaluate_and_dump_assistant_outputs,
    finetune_eml_assistant_sft,
    generate_assistant_episodes,
    load_corpus_npz,
    make_masked_sft_tensors,
    pretrain_with_checkpoints,
    run_dense_lr_calibration,
)
from experiments.eml_lm_scaling.models import LogMuP_PureEML_LM_ShiftAdamW, Shape
from experiments.eml_lm_scaling.optimizer import HardwareOptimizerEmulation
import runpod_b3_scaling_campaign as b3


def test_assistant_episodes_disjoint_and_masked_only_on_assistant_bytes() -> None:
    data = generate_assistant_episodes(n_train=64, n_val=16, seed=20261214)
    train_prompts = {x["prompt"] for x in data["train"] if x["category"] != "architecture_qa"}
    val_prompts = {x["prompt"] for x in data["val"] if x["category"] != "architecture_qa"}
    eval_prompts = {x["prompt"] for x in data["heldout_eval"] if x["category"] != "architecture_qa"}

    assert train_prompts.isdisjoint(val_prompts)
    assert train_prompts.isdisjoint(eval_prompts)
    assert val_prompts.isdisjoint(eval_prompts)

    xs, ys = make_masked_sft_tensors(data["train"][:8], seq_len=192)
    assert xs.shape == (8, 192)
    assert ys.shape == (8, 192)
    a_marker = ASSISTANT_TAG.encode("utf-8")
    for idx in range(8):
        raw = data["train"][idx]["formatted"].encode("utf-8")[:193]
        ans_start = raw.find(a_marker) + len(a_marker)
        # Every target position before ans_start-1 MUST be masked (-100)
        assert torch.all(ys[idx, : ans_start - 1] == -100)
        # Assistant response bytes MUST be unmasked (>= 0)
        assert int((ys[idx, ans_start - 1 :] != -100).sum().item()) >= 10


def test_fast_shift_adamw_bit_exact_with_hardware_emulation() -> None:
    torch.manual_seed(101)
    p_ref = torch.nn.Parameter(torch.randn(128, dtype=torch.float32))
    p_fast = torch.nn.Parameter(p_ref.detach().clone())

    opt_ref = HardwareOptimizerEmulation([p_ref], lr=2.0**-7)
    opt_fast = FastBitExactShiftAdamW([p_fast], lr=2.0**-7)

    for step in range(1, 10):
        g = torch.randn(128, dtype=torch.float32)
        g[0] = 0.0
        p_ref.grad = g.clone()
        p_fast.grad = g.clone()
        opt_ref.step()
        opt_fast.step()
        assert torch.equal(p_ref.view(torch.int32), p_fast.view(torch.int32)), f"Mismatch at step {step}"


def test_end_to_end_dense_lr_sweep_pretrain_sft_and_assistant_output(tmp_path: Path) -> None:
    npz_path = tmp_path / "mini_corpus.npz"
    info = build_100m_token_corpus_npz(
        npz_path,
        context=32,
        min_train_tokens=8192,
        offline_only=True,
        math_docs=32,
    )
    assert info["train_unique_tokens"] >= 8192
    corpus = load_corpus_npz(npz_path)
    shape = Shape(16, 32, 1, 2)

    cal = run_dense_lr_calibration(
        corpus,
        shape,
        calibration_tokens=256,
        batch=2,
        val_tokens=128,
        lr_grid=(2.0**-11, 2.0**-9),
    )
    assert cal["best_lr"] in (2.0**-11, 2.0**-9)

    model, rows, ckpt = pretrain_with_checkpoints(
        corpus,
        shape,
        "LogMuP_PureEML_LM_ShiftAdamW",
        (128, 256),
        seed=7,
        stream_seed=73,
        batch=2,
        val_tokens=128,
        device="cpu",
        checkpoint_dir=tmp_path / "ckpts",
    )
    assert len(rows) == 2
    assert ckpt.exists()

    sft_data = generate_assistant_episodes(n_train=32, n_val=8, seed=7)
    sft_res = finetune_eml_assistant_sft(
        model,
        shape,
        "LogMuP_PureEML_LM_ShiftAdamW",
        sft_data,
        sft_steps=20,
        batch_size=4,
        seq_len=128,
        seed=7,
        device="cpu",
        checkpoint_out=tmp_path / "ckpts" / "sft.pt",
    )
    assert sft_res["sft_context_bytes"] == max(
        len(row["formatted"].encode()) - 1 for split in ("train", "val") for row in sft_data[split]
    )
    assert sft_res["sft_val_nll_after_nats"] < sft_res["sft_val_nll_before_nats"]

    out_rep = evaluate_and_dump_assistant_outputs(
        model,
        "LogMuP_PureEML_LM_ShiftAdamW",
        shape,
        sft_data["heldout_eval"][:4],
        output_dir=tmp_path / "assistant_out",
        context_window=128,
    )
    assert Path(out_rep["json_path"]).exists()
    assert Path(out_rep["markdown_path"]).exists()
    assert out_rep["hardware_envelope_audit"]["multiplications_in_eml_form"] == 0
    assert out_rep["hardware_envelope_audit"]["non_saturating_q8_24_verified"] is True


def test_campaign3_100m_runpod_plan_within_budget() -> None:
    pods = b3.campaign3_100m_tokens_assistant_plan()
    assert len(pods) == 4
    total_planned = sum(p.planned_cost_usd for p in pods)
    assert total_planned <= 8.00
    cmds = [p.remote_command() for p in pods]
    assert any("--run-assistant-sft" in c and "100663296" in c for c in cmds)
    assert any("--run-lr-sweep" in c and "StandardTransformerLM" in c for c in cmds)

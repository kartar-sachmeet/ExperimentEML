"""Local CPU checks for the held-out 7B/8B Log8 harness (no download, no GPU).

Everything here runs on tiny synthetic Qwen2/Llama GQA decoders or on the frozen
corpus files. None of these numbers is evidence about a real model.
"""
import inspect
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import torch

pytest.importorskip("transformers")

from experiments.log8_7b_heldout import (backend, corpus, eval_7b, gate, qat_log8,
                                         selective_k2 as sel, tiny)
from experiments.eml_lm_scaling import r1_full_block_log8 as s

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "experiments/log8_7b_heldout"


@pytest.fixture(scope="module")
def cpp():
    return s.q.kernel()


@pytest.fixture(scope="module", params=["qwen2", "llama"])
def family(request):
    return request.param


def ids_for(n=2, t=12, seed=0):
    g = torch.Generator().manual_seed(seed)
    ids = torch.randint(2, tiny.TINY["vocab_size"], (n, t), generator=g)
    ids[:, 0] = tiny.TINY["bos_token_id"]
    return ids


# ------------------------------------------------------------- bit-exact ports

def test_torch_dots_match_cpp_kernel(cpp):
    td = backend.TorchDots(elements=1 << 14)
    g = torch.Generator().manual_seed(1)
    for m, n, k in [(1, 1, 1), (3, 5, 31), (17, 9, 100), (4, 3, 4097), (6, 70, 257)]:
        x = torch.randint(0, 256, (m, k), generator=g, dtype=torch.uint8)
        w = torch.randint(0, 256, (n, k), generator=g, dtype=torch.uint8)
        x[:, ::5], w[:, ::7] = 0, 128  # zero and negative-zero codes
        for mode in ("Log8", "INT8"):
            assert torch.equal(cpp(x, w, mode), td(x, w, mode)), (m, n, k, mode)
        assert torch.equal(cpp(x, s.q.pack_weights(w, "Log8"), "Log8"),
                           td(x, backend.pack_weights(w, "Log8"), "Log8"))
    # Modulo-2^32 accumulator: 200,000 peak-by-peak terms of 16384 wrap.
    x = torch.ones(2, 200_000, dtype=torch.uint8)
    x[1, ::2] = 129
    assert torch.equal(cpp(x, x, "Log8"), td(x, x, "Log8"))
    assert td(x, x, "Log8")[0, 0].item() == backend.wrap32(torch.tensor(200_000 * 16384)).item()


def test_torch_encoder_matches_cpp():
    enc, te = s.encoder(2), backend.TorchEncoder()
    edges = [0, 1, -1, 2, 3] + [sg * ((1 << p) + d) for p in range(1, 62)
                                for d in (-1, 0, 1) for sg in (1, -1)]
    g = torch.Generator().manual_seed(2)
    rand = torch.randint(-2**62, 2**62, (50_000,), generator=g) >> torch.randint(
        0, 62, (50_000,), generator=g)
    x = torch.cat([torch.tensor(edges), rand]).contiguous()
    assert torch.equal(enc.encode(x), te.encode(x))


def test_host_cache_entries_equal_block_cache(cpp):
    model = tiny.model("qwen2")
    ids = ids_for()
    plain, host = {}, backend.HostWeightCache("cpu")
    for cache in (plain, host):
        for mode in ("center8", "INT8-full"):
            s.Block(cpp, mode, cache).forward(model, ids[:, :-1])
    assert set(plain) == set(dict.keys(host))
    for key, (w, sw, pw) in plain.items():
        hw, hsw, hpw = host[key]
        assert torch.equal(w.codes, hw.codes) and torch.equal(sw, hsw) and torch.equal(pw, hpw)
    host.drop("INT8")
    assert all(k[-1] == "Log8" for k in dict.keys(host))


# ------------------------------------------------------------- five modes

@torch.inference_mode()
def test_tiny_gqa_all_five_modes(family, cpp):
    model = tiny.model(family)
    cfg = model.config
    assert cfg.num_key_value_heads < cfg.num_attention_heads  # grouped-query attention
    assert cfg.hidden_act == "silu" and "RMSNorm" in type(model.model.norm).__name__
    assert hasattr(model.model, "rotary_emb")
    ids = ids_for(2, 12, seed=3)
    ref = eval_7b.Runner(model, "cpu", "cpp")
    dev = eval_7b.Runner(model, "cpu", "torch")
    bf16 = ref.bf16(ids)
    gold = [r["pred"] for r in bf16]
    pairs = cfg.num_hidden_layers * cfg.num_key_value_heads
    out = {}
    for name in ("INT8-full", "center8", "center8-k2", "center8-k2@10", "center8-k2@8",
                 "selective-k2:0.5", "selective-k2:0", "selective-k2:1"):
        spec = eval_7b.parse(name)
        heads = None
        if spec["kind"] == "selective":
            heads, n = sel.select([dict(layer=l, kv_head=h, key_rel_residual=float(l * 7 + h))
                                   for l in range(cfg.num_hidden_layers)
                                   for h in range(cfg.num_key_value_heads)], spec["fraction"])
            assert n == round(spec["fraction"] * pairs)
        rows, logits = ref.block(spec, ids, gold, heads)
        _, logits_t = dev.block(spec, ids, gold, heads)
        assert torch.equal(logits, logits_t), name  # torch port == C++ reference
        assert torch.isfinite(logits).all() and logits.shape == (2, 11, cfg.vocab_size)
        assert all(0 <= r["agree"] <= 11 and math.isfinite(r["loss"]) for r in rows)
        out[name] = logits
    assert torch.equal(out["selective-k2:1"], out["center8-k2"])
    assert torch.equal(out["selective-k2:0"], out["center8"])
    assert not torch.equal(out["selective-k2:0.5"], out["center8"])
    assert not torch.equal(out["center8-k2@8"], out["center8-k2"])


@torch.inference_mode()
def test_bf16_reference_is_fp32_compute(family):
    model = tiny.model(family)
    ids = ids_for(2, 10, seed=4)
    rows = eval_7b.Runner(model, "cpu", "cpp").bf16(ids)
    ref = model.float()(input_ids=ids[:, :-1], use_cache=False).logits
    model.to(torch.bfloat16)
    loss = torch.nn.functional.cross_entropy(ref.flatten(0, 1), ids[:, 1:].flatten(), reduction="none")
    got = torch.tensor([r["loss"] for r in rows], dtype=torch.float64)
    torch.testing.assert_close(got, loss.view(2, -1).sum(1).double(), rtol=1e-4, atol=1e-3)


def test_causal_and_selftest():
    model = tiny.model("llama")
    ids = ids_for(1, 10, seed=5)
    r = eval_7b.Runner(model, "cpu", "torch")
    spec = eval_7b.parse("selective-k2:0.5")
    heads = {0: [1], 1: [0]}
    _, full = r.block(spec, ids, None, heads)
    _, part = r.block(spec, ids[:, :7], None, heads)
    assert torch.equal(full[:, :6], part)  # no look-ahead through k2 or centering
    assert all(eval_7b.selftest("cpu").values())


def test_streaming_list_keeps_class_on_slice():
    cls = type("S", (backend.StreamingList,), dict(target=torch.device("cpu"),
                                                   home=torch.device("cpu")))
    layers = cls([torch.nn.Linear(2, 2) for _ in range(3)])
    assert type(layers[:2]) is cls and len(list(layers[:2])) == 2


def test_parse_modes():
    assert eval_7b.parse("center8+k2")["block"] == "center8-k2"
    assert eval_7b.parse("center8-k2@20")["name"] == "center8-k2"
    assert eval_7b.parse("selective-k2:0.250@10")["name"] == "selective-k2:0.25@10"
    for bad in ("INT8-full@10", "center8@21", "selective-k2:1.5", "k2"):
        with pytest.raises(ValueError):
            eval_7b.parse(bad)


# ------------------------------------------------------------- energy

def _estimate_at_passes():
    src = inspect.getsource(sel.se.estimate)
    old = 'passes = 2 if mode in ("k2", "center8+k2") else 1'
    assert src.count(old) == 1
    src = src.replace(old, "passes = _passes").replace(
        "def estimate(measured, mode, cfg=Config()):", "def estimate_p(measured, mode, cfg, _passes):")
    ns = dict(vars(sel.se))
    exec(src, ns)
    return ns["estimate_p"]


def test_r2_fractional_k2_energy_and_crossover():
    rep = sel.energy_report()
    b4 = rep["batches"]["4"]
    assert round(sel.r2_energy(0), 4) == 17.3382 and round(sel.r2_energy(1), 4) == 18.0703
    assert round(b4["int8_mJ"], 4) == 17.9175 and round(b4["bf16_mJ"], 4) == 33.1306
    assert sel.r2_energy(0) < b4["int8_mJ"] < sel.r2_energy(1)
    f = b4["crossover_int8"]
    assert round(f, 6) == 0.791344 and b4["beats_both_below"] == f
    assert sel.r2_energy(f) == pytest.approx(b4["int8_mJ"], rel=1e-12)
    assert b4["max_pairs_beating_both"] == 44  # 44/56 < f < 45/56
    assert 44 / 56 < f < 45 / 56 and b4["crossover_bf16"] > 1
    assert rep["batches"]["1"]["beats_both_below"] > 1  # B=1: k2 everywhere still wins
    # Exactness: re-evaluate the unchanged model at fractional passes directly.
    est = _estimate_at_passes()
    measured, cfg = sel._measured(), sel.se.Config()
    assert est(measured, "center8+k2", cfg, 1)["pJ_token"] == pytest.approx(
        sel.se.estimate(measured, "center8", cfg)["pJ_token"], rel=1e-15)
    for frac in (0.125, 0.25, 0.5, f):
        assert est(measured, "center8+k2", cfg, 1 + frac)["pJ_token"] / 1e9 == pytest.approx(
            sel.r2_energy(frac), rel=1e-12)


# ------------------------------------------------------------- statistics

def synthetic_docs(domains, n=6, seed=0, modes=("BF16", "A", "B")):
    rng = np.random.default_rng(seed)
    docs = []
    for d in domains:
        for i in range(n):
            base = rng.normal(400, 30)
            docs.append(dict(domain=d, tokens=128, scores={
                m: dict(loss=base + j * rng.normal(1.0, 0.5), agree=int(128 - 5 * j),
                        correct=int(rng.integers(30, 60))) for j, m in enumerate(modes)}))
    return docs


def test_summarize_reproduces_existing_bootstrap():
    docs = synthetic_docs(("wiki", "python"))
    old = s.summarize(docs, ("BF16", "A", "B"))
    new, _ = gate.summarize(docs, ("BF16", "A", "B"), ("wiki", "python"), draws=s.q.study.DRAWS)
    for mode in ("BF16", "A", "B"):
        for k in gate.KEYS:
            assert new[mode][k] == old[mode][k]
            assert new[mode]["ci95"][k] == old[mode]["ci95"][k]
        if mode != "BF16":
            assert new[mode]["minus_BF16"] == old[mode]["minus_BF16"]


def test_holm_step_down_and_family_size():
    rng = np.random.default_rng(0)
    deltas = {"good": rng.normal(0.0, 0.003, 20000), "edge": rng.normal(0.016, 0.0018, 20000),
              "bad": rng.normal(0.03, 0.003, 20000)}
    rows = gate.holm(deltas, ["good", "edge", "bad", "missing"])
    assert rows["good"]["pass"] and not rows["bad"]["pass"] and not rows["missing"]["pass"]
    assert rows["missing"]["run"] is False and rows["good"]["rank"] == 0
    # 'edge' passes unadjusted but not at its Holm level once m counts the unrun config.
    assert rows["edge"]["upper95"] < 0.02 <= rows["edge"]["holm_upper"]
    assert not rows["edge"]["pass"]
    assert gate.holm({"edge": deltas["edge"]}, ["edge"])["edge"]["pass"]
    with pytest.raises(ValueError):
        gate.decide([dict(plan=dict(grade="SMOKE_SYNTHETIC"))])
    assert len([h for m in gate.PRIMARY_MODELS for h in gate.model_family(m)]) == 12


# ------------------------------------------------------------- corpus

def test_frozen_corpus_is_disjoint_and_pinned():
    manifest, held, cal = corpus.verify()
    assert len(held) == 96 and len(cal) == 128
    assert {d: sum(x["domain"] == d for x in held) for d in corpus.HELDOUT} == corpus.HELDOUT
    assert len(corpus.scoring_subset(cal)) == 32
    sel_wiki = set(manifest["selection"]["wiki"])
    test_keys = {d["key"] for d in held if d["source"] == "wikitext-test"}
    assert test_keys and not test_keys & sel_wiki
    assert all(int(k) > max(map(int, sel_wiki)) for k in test_keys)
    assert not {d["title"] for d in held if d["domain"] == "code"} & set(manifest["selection"]["code"])
    assert all(not d["title"].startswith("eml/") for d in held + cal if d["domain"] == "code")
    for d in held:  # every document gives a full 128-target opening
        assert d["chars"] >= corpus.MIN_CHARS
    with pytest.raises(ValueError):
        corpus.verify("0" * 64)
    script = (PKG / "run_7b_gpu.sh").read_text()
    protocol = (ROOT / eval_7b.PROTOCOL).read_text()
    assert corpus.MANIFEST_SHA256 in script and corpus.MANIFEST_SHA256 in protocol
    assert manifest["files"]["heldout_v1.jsonl"] in protocol


def test_openings_shape():
    docs, ids = corpus.openings(tiny.Tokenizer(), tiny.documents(1), 24)
    assert ids.shape == (3, 25) and all(d["tokens"] == 24 for d in docs)
    with pytest.raises(ValueError):
        corpus.openings(tiny.Tokenizer(), [dict(id="x", domain="wiki", text="short")], 24)


# ------------------------------------------------------------- end to end

def test_eval_smoke_end_to_end(tmp_path):
    out = tmp_path / "smoke.json"
    assert eval_7b.main(["--smoke", "--device", "cpu", "--output", str(out),
                         "--modes", "BF16", "INT8-full", "center8", "center8-k2",
                         "selective-k2:0.5", "center8-k2@10"]) == 0
    result = json.loads(out.read_text())
    assert result["plan"]["grade"] == "SMOKE_SYNTHETIC"
    assert result["modes"] == ["BF16", "INT8-full", "center8", "center8-k2", "selective-k2:0.5",
                               "center8-k2@10"]
    assert result["selection"]["selections"]["0.5"]["pairs"] == 2
    assert result["summary"]["BF16"]["agreement"] == 1.0
    assert "SMOKE_SYNTHETIC" in out.with_suffix(".md").read_text()
    with pytest.raises(ValueError):
        gate.decide([result])
    # Resume: a second invocation reuses the progress file and gives identical scores.
    assert eval_7b.main(["--smoke", "--device", "cpu", "--output", str(out),
                         "--modes", *result["modes"]]) == 0
    again = json.loads(out.read_text())
    assert again["summary"] == result["summary"]
    # The budget guard fails closed with exit code 3 and keeps progress.
    guarded = tmp_path / "guard.json"
    assert eval_7b.main(["--smoke", "--device", "cpu", "--output", str(guarded),
                         "--budget-usd", "0", "--usd-per-hour", "1000"]) == 3
    assert guarded.with_name(guarded.name + ".progress.json").exists()


# ------------------------------------------------------------- QAT

@pytest.mark.parametrize("mode", ["kproj", "lora", "block"])
def test_qat_two_ste_steps(mode, tmp_path):
    model = tiny.model("qwen2").float()
    ids = qat_log8.windows(tiny.Tokenizer(), tiny.documents(2, seed=2)[:4], 32)
    with torch.no_grad():
        before = model(input_ids=ids).logits.clone()
    qat = qat_log8.Log8QAT(model, mode)
    x = torch.randn(3, 40)
    y = qat_log8.ste(x.requires_grad_())
    y.sum().backward()
    assert torch.equal(x.grad, torch.ones_like(x))  # straight-through gradient
    assert torch.equal(y.detach(), qat_log8.log8_dequant(x).float())
    if mode == "block":
        history, _ = qat_log8.train_blocks(model, qat, [ids], 2, 1e-4)
        first = [h for h in history if h.get("layer") == 0]
        assert first[-1]["after"] < first[0]["loss"]
    else:
        history, after = qat_log8.train_logits(model, qat, [ids], 2, 1e-4)
        assert after < history[0]["loss"]
    assert all(math.isfinite(h["grad_norm"]) and h["grad_norm"] > 0 for h in history if "grad_norm" in h)
    state = qat.merged_state()
    assert state and all(model.get_parameter(k).shape == v.shape for k, v in state.items())
    qat.remove()
    if mode == "lora":  # adapters removed, base weights untouched
        with torch.no_grad():
            assert torch.equal(model(input_ids=ids).logits, before)
    path = tmp_path / "ck.pt"
    torch.save(dict(meta=dict(model="tiny", revision="r"), state=state), path)
    fresh = tiny.model("qwen2")
    eval_7b.load_qat(fresh, path, dict(model="tiny", revision="r"))
    name = next(iter(state))
    assert torch.equal(fresh.get_parameter(name), state[name].to(torch.bfloat16))


def test_qat_windows_uses_underlying_tokenizer_past_128():
    from experiments.eml_lm_scaling.r1_q14_multi_model import OpeningTokenizer

    class RawTok:
        def encode(self, text, add_special_tokens=False, truncation=True, max_length=None):
            ids = list(range(10, 10 + len(text.split())))
            return ids[:max_length] if truncation and max_length is not None else ids

    tok = OpeningTokenizer(RawTok(), bos=1)
    docs = [dict(text=" ".join(f"w{i}" for i in range(400)))]
    assert len(tok.encode(docs[0]["text"])) == 129
    win = qat_log8.windows(tok, docs, seq_len=256)
    assert win.shape == (1, 257)
    assert int(win[0, 0]) == 1


@pytest.mark.parametrize("family", ["qwen2", "llama"])
def test_smooth_channels_exact_and_lora_cosine(family, tmp_path):
    model = tiny.model(family).float()
    ids = qat_log8.windows(tiny.Tokenizer(), tiny.documents(2, seed=2)[:4], 32)
    with torch.no_grad():
        before = model(input_ids=ids).logits.clone()
    touched = qat_log8.smooth_channels(model, [ids], alpha=0.5)
    assert any("input_layernorm.weight" in k for k in touched)
    assert any("post_attention_layernorm.weight" in k for k in touched)
    assert any("down_proj.weight" in k for k in touched)
    with torch.no_grad():
        after_smooth = model(input_ids=ids).logits.clone()
    # Diagonal channel smoothing is exact in FP32 (zero hardware ops).
    torch.testing.assert_close(after_smooth, before, rtol=1e-4, atol=1e-4)
    qat = qat_log8.Log8QAT(model, "lora", rank=4, alpha=8.0, extra_state_names=touched)
    history, after = qat_log8.train_logits(model, qat, [ids[:2], ids[2:]], 4, 5e-4,
                                           grad_accum=2, clip_grad=1.0, cosine=True)
    assert after < history[0]["loss"]
    state = qat.merged_state()
    assert set(touched).issubset(state.keys())
    qat.remove()
    path = tmp_path / "smooth_lora.pt"
    torch.save(dict(meta=dict(model="tiny", revision="r"), state=state), path)
    fresh = tiny.model(family)
    eval_7b.load_qat(fresh, path, dict(model="tiny", revision="r"))
    for k in touched:
        assert torch.equal(fresh.get_parameter(k), state[k].to(torch.bfloat16))


@pytest.mark.parametrize("family", ["qwen2", "llama"])
@pytest.mark.parametrize("granularity", ["subblock", "layer", "global"])
def test_tune_smooth_channels_exact_and_granularities(family, granularity, tmp_path):
    model = tiny.model(family).float()
    ids = qat_log8.windows(tiny.Tokenizer(), tiny.documents(2, seed=2)[:4], 32)
    with torch.no_grad():
        before = model(input_ids=ids).logits.clone()
    touched, report = qat_log8.tune_smooth_channels(
        model, [ids[:2], ids[2:]],
        alphas=(0.0, 0.25, 0.5, 0.75),
        granularity=granularity,
        max_tokens=48,
    )
    assert report["granularity"] == granularity
    assert report["total_blocks"] == len(model.model.layers) * len(qat_log8.SMOOTH_BLOCKS)
    assert report["sampled_tokens"] <= 48
    assert report["selected_mse"] <= report["baseline_mse"] + 1e-12
    if granularity == "layer":
        for lr in report["layers"]:
            assert len(set(lr["alphas"].values())) == 1
    elif granularity == "global":
        assert report["global_alpha"] in (0.0, 0.25, 0.5, 0.75)
        for lr in report["layers"]:
            assert all(v == report["global_alpha"] for v in lr["alphas"].values())
    with torch.no_grad():
        after = model(input_ids=ids).logits.clone()
    # Tuned diagonal channel smoothing remains exact in FP32 (zero hardware ops).
    torch.testing.assert_close(after, before, rtol=1e-4, atol=1e-4)
    qat = qat_log8.Log8QAT(model, "smooth", extra_state_names=touched)
    state = qat.merged_state()
    qat.remove()
    assert set(touched) == set(state.keys())
    path = tmp_path / f"tuned_{family}_{granularity}.pt"
    torch.save(dict(meta=dict(model="tiny", revision="r"), state=state), path)
    fresh = tiny.model(family)
    eval_7b.load_qat(fresh, path, dict(model="tiny", revision="r"))
    for k in touched:
        assert torch.equal(fresh.get_parameter(k), state[k].to(torch.bfloat16))


def test_tune_smooth_channels_heterogeneous_layers_beats_fixed():
    """Layer 0 has a severe activation outlier (needs alpha > 0); Layer 1 has
    clean activations with a weight-column outlier (alpha=0.5 hurts it, alpha=0.0
    wins). Calibration-only per-layer tuning must pick different alphas across
    layers and strictly beat both fixed alpha=0.0 and fixed alpha=0.5."""
    def make_heterogeneous():
        m = tiny.model("qwen2", seed=0).float()
        with torch.no_grad():
            # Layer 0 attn: 1e6 activation spike in channel 0 (flushes channels 1..63 under Log8)
            l0 = m.model.layers[0]
            l0.input_layernorm.weight[0] = 1e6
            for p in (l0.self_attn.q_proj, l0.self_attn.k_proj, l0.self_attn.v_proj):
                p.weight[:, 0] *= 1e-6
            # Layer 1 attn: modest activation spread (1000x, zero flush at alpha=0.0)
            # and exact +-1 weights on k/v_proj (which do not use channel 0) paired
            # with a large weight outlier on q_proj[0, 0] = 1e8. Fixed alpha=0.5
            # shrinks s[0] so X[:,0]/s[0] flushes channels 1..63 under Log8 (hurting
            # k/v_proj badly), and larger alphas distort the exact +-1 weights, so
            # identity alpha=0.0 strictly beats every alpha > 0.
            l1 = m.model.layers[1]
            l1.input_layernorm.weight.fill_(1.0)
            l1.input_layernorm.weight[0] = 1000.0
            for p in (l1.self_attn.q_proj, l1.self_attn.k_proj, l1.self_attn.v_proj):
                sgn = torch.where(p.weight >= 0, torch.ones_like(p.weight), -torch.ones_like(p.weight))
                p.weight.copy_(sgn)
                p.weight[:, 0] = 0.0
            l1.self_attn.q_proj.weight[0, 1:] = 0.0
            l1.self_attn.q_proj.weight[0, 0] = 1e8
        return m

    ids = qat_log8.windows(tiny.Tokenizer(), tiny.documents(2, seed=2)[:4], 32)
    m_tuned = make_heterogeneous()
    with torch.no_grad():
        fp32_before = m_tuned(input_ids=ids).logits.clone()
    touched, report = qat_log8.tune_smooth_channels(
        m_tuned, [ids],
        alphas=(0.0, 0.2, 0.35, 0.5, 0.65, 0.8),
        granularity="subblock",
        max_tokens=128,
    )
    with torch.no_grad():
        fp32_after = m_tuned(input_ids=ids).logits.clone()
    torch.testing.assert_close(fp32_after, fp32_before, rtol=1e-3, atol=1e-3)

    a_l0 = report["layers"][0]["alphas"]["attn"]
    a_l1 = report["layers"][1]["alphas"]["attn"]
    assert a_l0 > 0.0, f"expected layer 0 attn to smooth outlier, got {a_l0}"
    assert a_l1 == 0.0, f"expected layer 1 attn to skip smoothing (0.0), got {a_l1}"
    # Layer 1 attn stayed at alpha=0.0 -> its input_layernorm was never mutated
    assert "model.layers.1.input_layernorm.weight" not in touched

    # Compare selected calibration MSE vs fixed alpha=0.0 and fixed alpha=0.5 on attn boundaries
    mse_tuned = sum(r["selected_mse"]["attn"] for r in report["layers"])
    mse_fixed_0 = sum(r["grid_mse"]["attn"]["0.0"] for r in report["layers"])
    mse_fixed_05 = sum(r["grid_mse"]["attn"]["0.5"] for r in report["layers"])
    assert mse_tuned < mse_fixed_0 * 0.5
    assert mse_tuned < mse_fixed_05 * 0.5


def test_qat_cli_smooth_tune_smoke(tmp_path):
    out_smooth = tmp_path / "smooth_tuned.pt"
    assert qat_log8.main([
        "--smoke", "--device", "cpu", "--mode", "smooth",
        "--smooth-tune", "--smooth-grid", "0.0,0.3,0.5,0.7",
        "--smooth-granularity", "subblock", "--smooth-max-tokens", "64",
        "--output", str(out_smooth),
    ]) == 0
    meta = json.loads(out_smooth.with_suffix(".json").read_text())
    assert meta["train_split"] == "calibration"
    assert meta["smooth_alpha"] is None
    assert meta["smooth_tune"]["granularity"] == "subblock"
    assert meta["smooth_tune"]["alphas"] == [0.0, 0.3, 0.5, 0.7]
    assert meta["smooth_tune"]["selected_mse"] <= meta["smooth_tune"]["baseline_mse"] + 1e-12
    fresh = tiny.model("qwen2", seed=0)
    eval_7b.load_qat(fresh, out_smooth, dict(model="tiny", revision="tiny-qwen2-seed0"))

    out_lora = tmp_path / "smooth_tuned_lora.pt"
    assert qat_log8.main([
        "--smoke", "--device", "cpu", "--mode", "lora", "--steps", "2",
        "--smooth-tune", "--smooth-granularity", "layer",
        "--output", str(out_lora),
    ]) == 0
    meta_lora = json.loads(out_lora.with_suffix(".json").read_text())
    assert meta_lora["smooth_tune"]["granularity"] == "layer"
    assert meta_lora["final_loss"] >= 0.0

    with pytest.raises(SystemExit):
        qat_log8.main([
            "--smoke", "--device", "cpu", "--mode", "smooth",
            "--smooth-tune", "--smooth-alpha", "0.5",
            "--output", str(tmp_path / "bad.pt"),
        ])


# ------------------------------------------------------------- runner script

def test_run_script_dry_run_and_fail_closed():
    env = dict(os.environ, PYTHON=sys.executable, PYTHONPATH=str(ROOT))
    script = str(PKG / "run_7b_gpu.sh")
    dry = subprocess.run(["bash", script, "--dry-run", "--model", "llama3.1-8b", "--qat", "kproj"],
                         cwd=ROOT, env=env, capture_output=True, text=True, timeout=300)
    assert dry.returncode == 0, dry.stderr
    assert "DRY RUN" in dry.stdout and corpus.MANIFEST_SHA256 in dry.stdout
    assert "qat_log8" in dry.stdout and "--selftest" in dry.stdout
    bad = subprocess.run(["bash", script, "--qat", "nope", "--dry-run"], cwd=ROOT, env=env,
                         capture_output=True, text=True, timeout=60)
    assert bad.returncode == 2
    if shutil.which("nvidia-smi") is None:
        real = subprocess.run(["bash", script, "--allow-dirty", "--model", "qwen2.5-7b",
                               "--budget-guard", "40"], cwd=ROOT, env=env,
                              capture_output=True, text=True, timeout=300)
        assert real.returncode == 2 and "require a CUDA GPU" in real.stderr


def test_gate_decision_literal_and_extended():
    def fake(model, deltas):
        docs = []
        rng = np.random.default_rng(7)
        for dom in ("wiki", "code", "math"):
            for i in range(32):
                base = rng.normal(500, 20)
                scores = {"BF16": dict(loss=base, agree=128, correct=40)}
                for m, d in deltas.items():
                    scores[m] = dict(loss=base + 128 * (d + rng.normal(0, 0.002)), agree=120, correct=40)
                docs.append(dict(domain=dom, tokens=128, scores=scores))
        return dict(plan=dict(grade="HELDOUT_REAL", model=model, domains=["wiki", "code", "math"],
                              seed=gate.SEED, draws=2000), modes=["BF16", *deltas], documents=docs)
    qwen = fake("Qwen/Qwen2.5-7B", {"center8-k2": 0.03, "selective-k2:0.5": 0.0})
    llama = fake("meta-llama/Llama-3.1-8B", {"center8-k2": 0.05})
    d = gate.decide([qwen, llama])
    assert d["decision"] == "PASS" and d["passed"] == ["Qwen/Qwen2.5-7B|selective-k2:0.5"]
    assert d["literal_decision"] == "STOP" and d["m"] == 12
    assert "Literal reading" in gate.markdown(d)
    d = gate.decide([fake("Qwen/Qwen2.5-7B", {"center8-k2": 0.03})])
    assert d["decision"] == "STOP" and "Track 4 frozen" in d["trigger"]

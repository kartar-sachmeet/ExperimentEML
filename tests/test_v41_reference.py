import pytest
import torch
from torch.nn import functional as F

from experiments.eml_lm_scaling import v41_atomic
from experiments.eml_lm_scaling.v41_reference import (
    V41, init_params, run_sequence, sinkhorn_kernel_loop, sparse_attn_kernel_loop, tiny,
)
from experiments.eml_lm_scaling.v41_report import compare


@pytest.fixture(params=["dense", "signed_log"])
def model(request):
    args = tiny(swiglu_limit=0.5)
    return V41(args, init_params(args, 7), request.param)


def close(a, b):
    torch.testing.assert_close(a, b, rtol=0, atol=1e-10)


def test_moe_against_all_experts(model):
    p = "layers.0.ffn."
    w = model.P
    x = w["embed.weight"][:7]
    w[p + "gate.bias"][0] = 10
    scores = F.softplus(x @ w[p + "gate.weight"].T).sqrt()
    ids = (scores + w[p + "gate.bias"]).topk(2).indices
    weights = scores.gather(1, ids)
    weights = 1.5 * weights / (weights.sum(1, keepdim=True) + 1e-20)

    def expert(name):
        prefix = p + name + "."
        gate = (x @ w[prefix + "w1.weight"].T).clamp(max=0.5)
        up = (x @ w[prefix + "w3.weight"].T).clamp(-0.5, 0.5)
        return (F.silu(gate) * up) @ w[prefix + "w2.weight"].T

    all_rows = torch.stack([expert(f"experts.{i}") for i in range(8)], 1)
    routed = all_rows[torch.arange(len(x))[:, None], ids]
    expected = (routed * weights[..., None]).sum(1) + expert("shared_experts")
    close(model.moe(0, p, x), expected)
    assert torch.equal(model.trace["L0.experts"], ids)
    assert model.stats["expert_rows"] == 14
    assert model.stats["clamped"] > 0


def test_compression_and_candidates(model):
    x = model.P["embed.weight"][:9].unsqueeze(0)
    p = "layers.1.attn.compressor."
    kv = (x @ model.P[p + "wkv.weight"].T).view(1, 9, -1)
    score = x @ model.P[p + "wgate.weight"].T
    pooled = (kv[:, :8].unflatten(1, (4, 2)) *
              score[:, :8].unflatten(1, (4, 2)).softmax(2)).sum(2)
    expected = F.rms_norm(pooled, (16,), model.P[p + "norm.weight"], model.args.norm_eps)
    close(model.compressor(1, x[:, :5], 0), expected[:, :2])
    close(model.compressor(1, x[:, 5:6], 5), expected[:, 2:3])
    assert model.compressor(1, x[:, 6:7], 6) is None
    close(model.compressor(1, x[:, 7:8], 7), expected[:, 3:])
    model.forward(torch.arange(9)[None])
    trace = model.trace
    assert torch.equal(trace["L1.compress_idxs"], trace["L2.compress_idxs"])
    for t in range(9):
        for layer, ratio in [(1, 2), (3, 1), (4, 1)]:
            ids = trace[f"L{layer}.compress_idxs"][0, t]
            chosen = ids[ids >= 0] - 9
            count = (t + 1) // ratio
            assert len(chosen.unique()) == len(chosen) == min(3, count)
            assert ((chosen >= 0) & (chosen < count)).all()
            if layer == 4:
                mask = trace["L3.candidates"][0, t]
                assert mask[t] and mask.sum() <= 4 and mask[chosen].all()


def test_sink_and_masked_rows(model):
    x = model.P["embed.weight"]
    q = x[:3].reshape(1, 3, 2, 16)
    kv = x[3:6].reshape(1, 6, 16)
    ids = torch.tensor([[[0, -1, 3], [-1, -1, -1], [4, 2, 5]]])
    args = q, kv, x[6, :2], ids, 0.25
    result = model.sparse_attn(*args)
    close(result, sparse_attn_kernel_loop(*args))
    assert result[:, 1].count_nonzero() == 0


def test_hyper_connections(model):
    x = model.P["embed.weight"][:4].view(1, 1, 4, 32)
    names = ["layers.0.hc_attn_" + n for n in ("fn", "scale", "base")]
    fn, scale, base = [model.P[n] for n in names]
    mixes = (fn @ x.flatten()) / (x.square().mean() + model.args.norm_eps).sqrt()
    expected = sinkhorn_kernel_loop(mixes, scale, base, 4, 20, 1e-6)
    for got, ref in zip(model.hc_mixes(x, *names), expected, strict=True):
        close(got[0, 0], torch.tensor(ref, dtype=torch.float64))


def test_causal_single_token_prefill_and_draft_visibility(model):
    tokens = torch.arange(8)[None]
    logits, _, _ = run_sequence(model.args, model.P, model.ar.name, tokens, 1, draft=False)
    close(logits, model.forward(tokens)[0])
    model.reset()
    prompt, taps = model.forward(tokens[:, :7])
    model.forward_spec(prompt[:, -1].argmax(-1), taps)
    last, taps = model.forward(tokens[:, 7:], 7)
    ids = last[:, -1].argmax(-1)
    first = model.forward_spec(ids, taps, 7)[1]
    changed = torch.tensor([[ids.item(), 47, 9]])
    second = model.forward_spec(ids, taps, 7, changed)[1]
    assert (first[:, 0] - second[:, 0]).abs().max() > 1e-6


def test_full_trace():
    result = compare()
    assert result["exact_elements"] == dict(greedy_ids=26, experts=408, compress_idxs=292,
                                            candidates=202, draft_ids=64)
    assert max(result["max_abs_error"].values()) < 1e-10


def test_atomic_slices():
    results = v41_atomic.run_all()
    assert results["swiglu_expert"]["clamped_inputs"] == 2
    assert results["router"]["selected"] == [3, 0]
    for row in results.values():
        assert row["gates"] > 0 and row["max_radius"] < 1e-25
        assert row["max_abs_error"] < 1e-12

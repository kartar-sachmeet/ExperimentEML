"""DeepSeek-V4.1-Flash-1214 text path at toy scale, dense float64 and signed-log EML.

Transcribed by hand from ``inference/model.py`` and ``inference/kernel.py`` of
``deepseek-ai/DeepSeek-V4.1-Flash-1214`` at revision ``REVISION``. No upstream
code is imported or executed and no weights are read. Comments cite upstream
line numbers at that revision.

One control flow runs on two arithmetic backends:

* ``Dense``: ordinary float64 PyTorch arithmetic, written as close to upstream
  as the float64 setting allows (complex RoPE, ``F.softplus``, ``softmax``).
* ``SignedLog``: every product and quotient is ``sign * exp(log|a| +/- log|b|)``
  with the sign carried separately, every softmax is ``exp(s - lse(s))`` and
  every weighted sum with positive weights adds the log weight to ``log|v|``.
  ``sqrt``, ``rsqrt``, ``sigmoid``, ``softplus`` and ``silu`` are built from
  ``exp`` and ``log`` only. Additions, comparisons, ``relu``, clamps, top-k,
  masking and index gathers act on the sign and magnitude channels directly.

Out of scope (see docs/research/V41_DEEPSEEK_EML.md): fp8/fp4 quantization,
tensor parallelism, Engram n-gram tables, the vision encoder, sampling
temperature (``temperature = 0`` gives argmax), and anything training-only.
"""

from __future__ import annotations

import math
from collections import defaultdict
from contextlib import contextmanager
from dataclasses import dataclass, replace

import torch
from torch.nn import functional as F

REPO = "deepseek-ai/DeepSeek-V4.1-Flash-1214"
REVISION = "1589ebaad349c28fa53ee02584ff0b48c1728522"
SOURCE_URL = f"https://huggingface.co/{REPO}/resolve/{REVISION}/"
# SHA-256 of the files read at REVISION (fetched with curl, never executed).
SOURCES = {
    "config.json": "8be45ce0476004a3f529fd896115a4a2e800a129ad2d3ec05b16050f52e21879",
    "inference/config.json": "2e84f45cf1dac8c7fcbb200e96667d4b913275690668ed496f24c7747207a809",
    "inference/model.py": "e5decd76fe70fd56ef2f10124d245c6f64fb6a0003cc9068a1d3182a168b8d2d",
    "inference/kernel.py": "1236c3507019ed176f5dba5e04bcea58867cf654818c6cf138ed4845398c2455",
    "inference/generate.py": "6ebc1484a2d5506255d1111687b7f1c27a3ff8434319d074be4dc1ece3088a80",
    "inference/engram.py": "11f35ecbead8150c35aa002b3d180ef290b05a25afe883a11884f94d476d3897",
    "inference/README.md": "2834402823199ee24e9a42bdf36a0fc6daf94448f444cb062c042a057a798f1c",
    "README.md": "7bbd2351cfab0b658fa449b00d7a8c6b776484cf4dcd7cafc08924a972945263",
}
# Released text shapes from inference/config.json at REVISION, for comparison.
RELEASED = {
    "dim": 5120, "n_layers": 40, "n_mtp_layers": 3, "n_heads": 64, "head_dim": 512,
    "rope_head_dim": 64, "q_lora_rank": 1280, "o_groups": 8, "o_lora_rank": 1024,
    "window_size": 128, "n_routed_experts": 384, "n_shared_experts": 1,
    "n_activated_experts": 6, "moe_inter_dim": 2304, "score_func": "sqrtsoftplus",
    "route_scale": 1.5, "swiglu_limit": 10.0, "norm_eps": 1e-20, "index_n_heads": 32,
    "index_head_dim": 128, "index_topk": 512, "candidate_source_layer": 20,
    "candidate_topk_blocks": 2048, "candidate_block_size": 8, "hc_mult": 4,
    "hc_sinkhorn_iters": 20, "hc_eps": 1e-6, "kv_source_layers": [2, 8, 14, 20],
    "index_source_layers": [2, 8, 14, 20, 24, 28, 32, 36],
    "compress_ratio_counts": {"0": 5, "1": 20, "2": 18}, "compress_rope_theta": 160000,
    "original_seq_len": 65536, "rope_factor": 16, "dspark_block_size": 5,
    "dspark_target_layer_ids": [37, 38, 39], "dspark_n_routed_experts": 128,
    "dspark_n_activated_experts": 3, "dspark_markov_rank": 256,
    "engram_layer_ids": [1, 14], "vocab_size": 129280,
}


@dataclass(frozen=True)
class Args:
    """Upstream ``ModelArgs`` field names (model.py:45-149), toy shapes.

    The layer pattern keeps every structural role of the release: window-only
    layers, a ratio-2 KV and index source, a ratio-2 consumer that reuses both,
    a ratio-1 source that is also the candidate-block source, a ratio-1 index
    source that filters by those candidates, and a DSpark draft stage that reads
    the main model's attention inputs at two target layers.
    """

    vocab_size: int = 48
    dim: int = 32
    moe_inter_dim: int = 16
    n_layers: int = 6
    n_mtp_layers: int = 1
    n_heads: int = 4
    n_routed_experts: int = 8
    n_shared_experts: int = 1
    n_activated_experts: int = 2
    score_func: str = "sqrtsoftplus"
    gate_temp: float = 1.0
    norm_topk_prob: bool = True
    route_scale: float = 1.5
    swiglu_limit: float = 10.0
    q_lora_rank: int = 16
    head_dim: int = 16
    rope_head_dim: int = 4
    norm_eps: float = 1e-20
    o_groups: int = 2
    o_lora_rank: int = 8
    window_size: int = 4
    compress_ratios: tuple = (0, 2, 2, 1, 1, 0, 0)
    kv_source_layers: tuple = (1, 3)
    index_source_layers: tuple = (1, 3, 4)
    compress_rope_theta: float = 160000.0
    original_seq_len: int = 16
    rope_theta: float = 10000.0
    rope_factor: float = 4.0
    beta_fast: int = 32
    beta_slow: int = 1
    index_n_heads: int = 2
    index_head_dim: int = 8
    index_topk: int = 3
    candidate_source_layer: int = 3
    candidate_topk_blocks: int = 2
    candidate_block_size: int = 2
    hc_mult: int = 4
    hc_sinkhorn_iters: int = 20
    hc_eps: float = 1e-6
    max_seq_len: int = 64
    max_batch_size: int = 2
    temperature: float = 0.0
    dspark_block_size: int = 3
    dspark_noise_token_id: int = 47
    dspark_target_layer_ids: tuple = (4, 5)
    dspark_markov_rank: int = 8
    dspark_n_routed_experts: int = 4
    dspark_n_activated_experts: int = 2

    def moe_config(self, layer_id):
        # model.py:142-149
        if layer_id < self.n_layers:
            return self.n_routed_experts, self.n_activated_experts
        return (
            self.dspark_n_routed_experts or self.n_routed_experts,
            self.dspark_n_activated_experts or self.n_activated_experts,
        )

    def check(self):
        assert len(self.compress_ratios) == self.n_layers + self.n_mtp_layers
        assert self.n_heads % self.o_groups == 0 and self.rope_head_dim % 2 == 0
        assert self.rope_head_dim <= min(self.head_dim, self.index_head_dim)
        assert all(self.compress_ratios[i] for i in self.index_source_layers)
        assert set(self.kv_source_layers) <= set(self.index_source_layers)
        # Keeps the candidate filter from leaving fewer than index_topk finite
        # scores, as in the release (2048 * 8 >= 512); see Indexer notes.
        assert self.candidate_topk_blocks * self.candidate_block_size >= self.index_topk + (
            self.candidate_block_size - 1
        ) or self.candidate_source_layer < 0
        return self


# --------------------------------------------------------------------- arithmetic


class _Arith:
    def __init__(self):
        self.where = "other"
        self.terms = defaultdict(int)
        self.peak = defaultdict(lambda: -math.inf)  # max finite log|product|
        self.over = defaultdict(int)  # products with magnitude > 128 (Q8.24 limit)

    @contextmanager
    def section(self, name):
        prev, self.where = self.where, name
        try:
            yield
        finally:
            self.where = prev

    def relu(self, x):
        return x.clamp_min(0)

    def mean(self, x, dim):
        return self.mul(x.sum(dim, keepdim=True), 1.0 / x.shape[dim])


class Dense(_Arith):
    """Plain float64 arithmetic written like upstream."""

    name = "dense"

    def mul(self, a, b):
        return a * b

    def div(self, a, b):
        return a / b

    def linear(self, x, w):
        return F.linear(x, w)

    def bdot(self, a, b):
        return (a * b).sum(-1)

    def exp(self, x):
        return x.exp()

    def rsqrt(self, x):
        return torch.rsqrt(x)

    def sqrt(self, x):
        return x.sqrt()

    def softplus(self, x):
        return F.softplus(x)  # threshold 20, as model.py:819 calls it

    def sigmoid(self, x):
        return torch.sigmoid(x)

    def silu(self, x):
        return F.silu(x)

    def softmax(self, x, dim):
        return x.softmax(dim)

    def rotate(self, x, angles, inverse=False):
        # model.py:392-406, adjacent pairs as complex numbers.
        z = torch.view_as_complex(x.contiguous().unflatten(-1, (-1, 2)))
        f = torch.polar(torch.ones_like(angles), angles)
        f = f.conj() if inverse else f
        f = f.view(1, x.size(1), *([1] * (x.ndim - 3)), x.size(-1) // 2)
        return torch.view_as_real(z * f).flatten(-2)

    def pool(self, score, kv, dim):
        # Compressor softmax pooling, model.py:475 and :482.
        return (kv * score.softmax(dim=dim)).sum(dim=dim)

    def attend(self, scores, sink, values):
        # scores [b,s,h,k] (-inf masked), sink [h], values [b,s,k,d].
        full = torch.cat([scores, sink.expand(*scores.shape[:-1]).unsqueeze(-1)], -1)
        p = full.softmax(-1)[..., :-1]
        return torch.einsum("bshk,bskd->bshd", p, values)


class SignedLog(_Arith):
    """Products as sign * exp(log|a| + log|b|); only exp, log, add and sign logic."""

    name = "signed_log"

    def _terms(self, s, sign):
        n = s.numel()
        self.terms[self.where] += n
        finite = s[torch.isfinite(s)]
        if finite.numel():
            self.peak[self.where] = max(self.peak[self.where], float(finite.max()))
            self.over[self.where] += int((finite > math.log(128.0)).sum())
        m = s.exp()
        return torch.where(sign, -m, m)

    @staticmethod
    def _split(a):
        a = torch.as_tensor(a, dtype=torch.float64)
        return a.abs().log(), a.signbit()

    def mul(self, a, b):
        la, sa = self._split(a)
        lb, sb = self._split(b)
        return self._terms(la + lb, sa ^ sb)

    def div(self, a, b):
        la, sa = self._split(a)
        lb, sb = self._split(b)
        if not bool((lb > -math.inf).all()):
            raise ZeroDivisionError("signed-log division by zero")
        return self._terms(la - lb, sa ^ sb)

    def linear(self, x, w):
        return self.bdot(x.unsqueeze(-2), w)

    def bdot(self, a, b):
        return self.mul(a, b).sum(-1)

    def exp(self, x):
        return x.exp()

    def log(self, x):
        return x.log()

    def sqrt(self, x):
        return self.exp(self.mul(self.log(x), 0.5))

    def rsqrt(self, x):
        return self.exp(self.mul(self.log(x), -0.5))

    def softplus(self, x):
        # log(1 + exp(x)) = max(x, 0) + log(1 + exp(-|x|)), log1p preserves small tails.
        return x.clamp_min(0) + torch.log1p(self.exp(-x.abs()))

    def sigmoid(self, x):
        return self.exp(-self.softplus(-x))

    def silu(self, x):
        return self.mul(x, self.sigmoid(x))

    def lse(self, x, dim):
        m = x.amax(dim, keepdim=True)
        m = torch.where(torch.isfinite(m), m, torch.zeros_like(m))
        return m + self.log(self.exp(x - m).sum(dim, keepdim=True))

    def softmax(self, x, dim):
        return self.exp(x - self.lse(x, dim))

    def mix(self, logw, v, dim):
        # sum over dim of exp(logw) * v, with the weight already in log form.
        lv, sv = self._split(v)
        return self._terms(logw + lv, sv).sum(dim)

    def rotate(self, x, angles, inverse=False):
        c, s = angles.cos(), angles.sin()
        if inverse:
            s = -s
        shape = (1, x.size(1), *([1] * (x.ndim - 3)), x.size(-1) // 2)
        c, s = c.view(shape), s.view(shape)
        a, b = x[..., 0::2], x[..., 1::2]
        ra = self.mul(a, c) - self.mul(b, s)
        rb = self.mul(a, s) + self.mul(b, c)
        return torch.stack([ra, rb], -1).flatten(-2)

    def pool(self, score, kv, dim):
        return self.mix(score - self.lse(score, dim), kv, dim)

    def attend(self, scores, sink, values):
        full = torch.cat([scores, sink.expand(*scores.shape[:-1]).unsqueeze(-1)], -1)
        logp = scores - self.lse(full, -1)  # [b,s,h,k]
        return self.mix(logp.unsqueeze(-1), values.unsqueeze(2), 3)


BACKENDS = {"dense": Dense, "signed_log": SignedLog}


# ------------------------------------------------------------------- pure helpers


def rope_angles(dim, seqlen, original_seq_len, base, factor, beta_fast, beta_slow):
    """model.py:368-389 in float64, returned as angles rather than complex."""
    freqs = 1.0 / (base ** (torch.arange(0, dim, 2, dtype=torch.float64) / dim))
    if original_seq_len > 0:

        def corrected_dim(rotations):
            return dim * math.log(original_seq_len / (rotations * 2 * math.pi)) / (2 * math.log(base))

        low = max(math.floor(corrected_dim(beta_fast)), 0)
        high = min(math.ceil(corrected_dim(beta_slow)), dim - 1)
        ramp = ((torch.arange(dim // 2, dtype=torch.float64) - low) / max(high - low, 1e-3)).clamp(0, 1)
        smooth = 1 - ramp
        freqs = freqs / factor * (1 - smooth) + freqs * smooth
    return torch.outer(torch.arange(seqlen, dtype=torch.float64), freqs)


def window_topk_idxs(window_size, bsz, seqlen, start_pos):
    """model.py:409-426. Slots each query reads; -1 marks an empty slot."""
    if start_pos == 0:
        end = torch.arange(seqlen).unsqueeze(1)
        idxs = (end - window_size + 1).clamp(0) + torch.arange(min(seqlen, window_size))
        idxs = torch.where(idxs > end, -1, idxs)
    else:
        oldest = start_pos % window_size + 1
        idxs = torch.cat([torch.arange(oldest, window_size), torch.arange(oldest)])
        idxs = torch.where(idxs > start_pos, -1, idxs)
    return idxs.unsqueeze(0).expand(bsz, -1, -1)


def dspark_topk_idxs(window_size, bsz, block_size, start_pos):
    """model.py:1022-1031: every draft query sees the main window and the whole block."""
    assert start_pos > 0
    row = torch.cat([torch.arange(min(window_size, start_pos + 1)), window_size + torch.arange(block_size)])
    return row.view(1, 1, -1).expand(bsz, block_size, -1)


def topk_indices(scores, k):
    """Deterministic top-k: descending score, lowest index first on ties.

    Upstream calls ``torch.topk`` whose tie order is unspecified; the two agree
    whenever the k-th and (k+1)-th scores differ.
    """
    return torch.sort(scores, dim=-1, descending=True, stable=True).indices[..., :k]


def select_candidate_blocks(logits, compress_lens, topk_blocks, block_size):
    """model.py:584-611, level one of the two-level top-k."""
    width = logits.size(-1)
    scores = F.pad(logits, (0, -width % block_size), value=-math.inf)
    scores = scores.unflatten(-1, (-1, block_size)).amax(dim=-1)
    num_blocks = scores.size(-1)
    last = (compress_lens - 1) // block_size
    scores = scores.masked_fill(torch.arange(num_blocks) == last, math.inf)
    k = min(topk_blocks, num_blocks)
    top = topk_indices(scores, k)
    vals = scores.gather(-1, top)
    keep = torch.zeros_like(scores, dtype=torch.bool).scatter_(-1, top, vals > -math.inf)
    return keep.repeat_interleave(block_size, dim=-1)[..., :width]


def sinkhorn_kernel_loop(mixes, hc_scale, hc_base, hc, iters, eps):
    """Scalar transcription of hc_split_sinkhorn_kernel (kernel.py:406-462), one row."""
    m = mixes.tolist()
    s = hc_scale.tolist()
    base = hc_base.tolist()

    def sig(v):
        return 1 / (1 + math.exp(-v))

    pre = [sig(m[j] * s[0] + base[j]) + eps for j in range(hc)]
    post = [2 * sig(m[j + hc] * s[1] + base[j + hc]) for j in range(hc)]
    c = [[m[j * hc + k + 2 * hc] * s[2] + base[j * hc + k + 2 * hc] for k in range(hc)] for j in range(hc)]
    for j in range(hc):
        mx = max(c[j])
        e = [math.exp(v - mx) for v in c[j]]
        tot = sum(e)
        c[j] = [v / tot + eps for v in e]
    col = [sum(c[j][k] for j in range(hc)) for k in range(hc)]
    c = [[c[j][k] / (col[k] + eps) for k in range(hc)] for j in range(hc)]
    for _ in range(iters - 1):
        row = [sum(r) for r in c]
        c = [[c[j][k] / (row[j] + eps) for k in range(hc)] for j in range(hc)]
        col = [sum(c[j][k] for j in range(hc)) for k in range(hc)]
        c = [[c[j][k] / (col[k] + eps) for k in range(hc)] for j in range(hc)]
    return pre, post, c


def sparse_attn_kernel_loop(q, kv, sink, idxs, scale, block=2):
    """Scalar online-softmax transcription of sparse_attn_kernel (kernel.py:310-389).

    q [b,m,h,d], kv [b,n,d], sink [h], idxs [b,m,topk]. Uses the kernel's
    -1e30 running-max start, blockwise rescaling and final sink term.
    """
    b, m, h, d = q.shape
    out = torch.zeros(b, m, h, d, dtype=torch.float64)
    topk = idxs.shape[-1]
    for bi in range(b):
        for mi in range(m):
            for hi in range(h):
                mx, tot = -1e30, 0.0
                acc = torch.zeros(d, dtype=torch.float64)
                for start in range(0, topk, block):
                    ids = [int(idxs[bi, mi, t]) if t < topk else -1 for t in range(start, start + block)]
                    sc = [
                        float(q[bi, mi, hi] @ kv[bi, i]) * scale if i != -1 else -math.inf for i in ids
                    ]
                    prev = mx
                    mx = max([mx] + sc)
                    rescale = math.exp(prev - mx)
                    p = [math.exp(v - mx) for v in sc]
                    tot = tot * rescale + sum(p)
                    acc = acc * rescale
                    for pi, i in zip(p, ids):
                        if i != -1:
                            acc = acc + pi * kv[bi, i]
                if tot == 0:  # All slots masked. Avoid exp(sink + 1e30) in Python.
                    continue
                tot += math.exp(float(sink[hi]) - mx)
                out[bi, mi, hi] = acc / tot
    return out


# ----------------------------------------------------------------------- weights


def init_params(args: Args, seed: int):
    """Random float64 weights under upstream state-dict names (convert.py layout)."""
    g = torch.Generator().manual_seed(seed)
    P = {}

    def n(name, *shape, std=1.0, mean=0.0):
        P[name] = mean + std * torch.randn(*shape, generator=g, dtype=torch.float64)

    def lin(name, out_f, in_f, gain=1.0):
        n(name, out_f, in_f, std=gain / math.sqrt(in_f))

    A = args
    hc, d = A.hc_mult, A.dim
    mix = (2 + hc) * hc
    n("embed.weight", A.vocab_size, d)
    for i in range(A.n_layers + A.n_mtp_layers):
        p = f"layers.{i}." if i < A.n_layers else f"mtp.{i - A.n_layers}."
        n(p + "attn.attn_sink", A.n_heads)
        lin(p + "attn.wq_a.weight", A.q_lora_rank, d)
        n(p + "attn.q_norm.weight", A.q_lora_rank, std=0.1, mean=1.0)
        lin(p + "attn.wq_b.weight", A.n_heads * A.head_dim, A.q_lora_rank, gain=2.0)
        lin(p + "attn.wkv.weight", A.head_dim, d)
        n(p + "attn.kv_norm.weight", A.head_dim, std=0.1, mean=1.0)
        lin(p + "attn.wo_a.weight", A.o_groups * A.o_lora_rank, A.n_heads * A.head_dim // A.o_groups)
        lin(p + "attn.wo_b.weight", d, A.o_groups * A.o_lora_rank)
        backbone = i < A.n_layers
        if backbone and i in A.kv_source_layers:
            ratio = A.compress_ratios[i]
            n(p + "attn.compressor.norm.weight", A.head_dim, std=0.1, mean=1.0)
            lin(p + "attn.compressor.wkv.weight", A.head_dim, d)
            if ratio > 1:
                lin(p + "attn.compressor.wgate.weight", A.head_dim, d, gain=2.0)
        if backbone and i in A.index_source_layers:
            lin(p + "attn.indexer.wq_b.weight", A.index_n_heads * A.index_head_dim, A.q_lora_rank, gain=2.0)
            lin(p + "attn.indexer.weights_proj.weight", A.index_n_heads, d, gain=4.0)
            if i in A.kv_source_layers:
                lin(p + "attn.indexer.wk.weight", A.index_head_dim, A.head_dim, gain=2.0)
                n(p + "attn.indexer.k_norm.weight", A.index_head_dim, std=0.1, mean=1.0)
        experts, _ = A.moe_config(i)
        lin(p + "ffn.gate.weight", experts, d, gain=2.0)
        n(p + "ffn.gate.bias", experts, std=0.1)
        for e in [*range(experts), "shared"]:
            q = p + (f"ffn.experts.{e}." if e != "shared" else "ffn.shared_experts.")
            lin(q + "w1.weight", A.moe_inter_dim, d)
            lin(q + "w3.weight", A.moe_inter_dim, d)
            lin(q + "w2.weight", d, A.moe_inter_dim)
        n(p + "attn_norm.weight", d, std=0.1, mean=1.0)
        n(p + "ffn_norm.weight", d, std=0.1, mean=1.0)
        for part in ("attn", "ffn"):
            n(p + f"hc_{part}_fn", mix, hc * d, std=0.3 / math.sqrt(hc * d))
            n(p + f"hc_{part}_base", mix, std=0.5)
            n(p + f"hc_{part}_scale", 3, std=0.2, mean=1.0)
    n("norm.weight", d, std=0.1, mean=1.0)
    lin("head.weight", A.vocab_size, d)
    m = "mtp.0."
    lin(m + "main_proj.weight", d, d * len(A.dspark_target_layer_ids))
    n(m + "main_norm.weight", d, std=0.1, mean=1.0)
    last = f"mtp.{A.n_mtp_layers - 1}."
    n(last + "norm.weight", d, std=0.1, mean=1.0)
    n(last + "markov_head.embed.weight", A.vocab_size, A.dspark_markov_rank)
    lin(last + "markov_head.head.weight", A.vocab_size, A.dspark_markov_rank)
    lin(last + "confidence_head.proj.weight", 1, d + A.dspark_markov_rank)
    return P


# ------------------------------------------------------------------------- model


class V41:
    """Functional DeepSeek-V4.1 text model with upstream caches and shared runtime."""

    def __init__(self, args: Args, params, backend="dense"):
        self.args = args.check()
        self.P = params
        self.ar = BACKENDS[backend]() if isinstance(backend, str) else backend
        A = args
        self.angles = {}
        for i in range(A.n_layers + A.n_mtp_layers):
            if A.compress_ratios[i]:
                orig, theta = A.original_seq_len, A.compress_rope_theta
            else:  # model.py:686-688
                orig, theta = 0, A.rope_theta
            self.angles[i] = rope_angles(
                A.rope_head_dim, A.max_seq_len, orig, theta, A.rope_factor, A.beta_fast, A.beta_slow
            )
        self.reset()

    # ---- state
    def reset(self):
        A, B = self.args, self.args.max_batch_size
        z = lambda *s: torch.zeros(*s, dtype=torch.float64)  # noqa: E731
        self.window = {i: z(B, A.window_size, A.head_dim) for i in range(A.n_layers + A.n_mtp_layers)}
        self.ckv, self.kv_state, self.score_state, self.k_cache = {}, {}, {}, {}
        for i in A.kv_source_layers:
            r = A.compress_ratios[i]
            self.ckv[i] = z(B, A.max_seq_len // r, A.head_dim)
            self.k_cache[i] = z(B, A.max_seq_len // r, A.index_head_dim)
            if r > 1:
                self.kv_state[i] = z(B, r, A.head_dim)
                self.score_state[i] = torch.full((B, r, A.head_dim), -math.inf, dtype=torch.float64)
        # SharedAttentionRuntime (model.py:1169-1183), one per model instance here.
        self.shared = {"compress_kv": None, "index_k": None, "topk_idxs": None, "candidates": None}
        self.trace = {}
        self.stats = defaultdict(int)

    def rec(self, name, value):
        self.trace[name] = value.detach().clone()

    # ---- primitives
    def norm(self, x, name, eps=None):
        # RMSNorm, model.py:281-293
        ar = self.ar
        eps = self.args.norm_eps if eps is None else eps
        var = ar.mean(ar.mul(x, x), -1)
        return ar.mul(ar.mul(x, ar.rsqrt(var + eps)), self.P[name])

    def lin(self, x, name):
        return self.ar.linear(x, self.P[name])

    def rope_tail(self, x, angles, inverse=False):
        rd = self.args.rope_head_dim
        return torch.cat([x[..., :-rd], self.ar.rotate(x[..., -rd:], angles, inverse)], -1)

    def sparse_attn(self, q, kv, sink, idxs, scale):
        """kernel.py:392-403 semantics: gather, scale, softmax with a sink, zero rows."""
        ar = self.ar
        b = q.size(0)
        valid = idxs >= 0
        values = kv[torch.arange(b)[:, None, None], idxs.clamp_min(0)]  # [b,s,k,d]
        scores = ar.mul(ar.bdot(q.unsqueeze(3), values.unsqueeze(2)), scale)  # [b,s,h,k]
        scores = scores.masked_fill(~valid[:, :, None, :], -math.inf)
        self.stats["attended_pairs"] += int(valid.sum()) * q.size(2)
        return ar.attend(scores, sink, values)

    # ---- attention (model.py:614-791)
    def window_kv(self, i, p, x, angles, start_pos):
        b, s, _ = x.shape
        win = self.args.window_size
        kv = self.rope_tail(self.norm(self.lin(x, p + "wkv.weight"), p + "kv_norm.weight"), angles)
        cache = self.window[i]
        if start_pos == 0:
            if s <= win:
                cache[:b, :s] = kv
            else:
                cut = s % win
                tail = kv[:, -win:]
                cache[:b, cut:win], cache[:b, :cut] = tail[:, : win - cut], tail[:, win - cut :]
            window = kv
        else:
            cache[:b, start_pos % win] = kv[:, 0]
            window = cache[:b]
        return window, window_topk_idxs(win, b, s, start_pos)

    def compressor(self, i, x, start_pos):
        # model.py:429-485
        A, ar = self.args, self.ar
        p = f"layers.{i}.attn.compressor."
        ratio = A.compress_ratios[i]
        b, s, _ = x.shape
        if ratio == 1:
            return self.norm(self.lin(x, p + "wkv.weight"), p + "norm.weight")
        kv, score = self.lin(x, p + "wkv.weight"), self.lin(x, p + "wgate.weight")
        kv_state, score_state = self.kv_state[i], self.score_state[i]
        if start_pos == 0:
            should = s >= ratio
            rem = s % ratio
            cut = s - rem
            if rem:
                kv_state[:b, :rem], score_state[:b, :rem] = kv[:, cut:], score[:, cut:]
                kv, score = kv[:, :cut], score[:, :cut]
            kv = ar.pool(score.unflatten(1, (-1, ratio)), kv.unflatten(1, (-1, ratio)), 2)
        else:
            should = (start_pos + 1) % ratio == 0
            slot = start_pos % ratio
            kv_state[:b, slot], score_state[:b, slot] = kv[:, 0], score[:, 0]
            if should:
                kv = ar.pool(score_state[:b], kv_state[:b], 1).unsqueeze(1)
        if not should:
            return None
        return self.norm(kv, p + "norm.weight")

    def group_angles(self, i, s, start_pos):
        ratio = self.args.compress_ratios[i]
        if start_pos == 0:  # a latent stands for the first token of its group
            return self.angles[i][: s - s % ratio : ratio]
        return self.angles[i][start_pos + 1 - ratio].unsqueeze(0)

    def indexer(self, i, x, qr, latent, start_pos, offset):
        # model.py:488-581
        A, ar = self.args, self.ar
        p = f"layers.{i}.attn.indexer."
        b, s, _ = x.shape
        ratio, end = A.compress_ratios[i], start_pos + s
        owns = i in A.kv_source_layers
        if owns and latent is not None:
            k = self.norm(self.lin(latent, p + "wk.weight"), p + "k_norm.weight")
            k = self.rope_tail(k, self.group_angles(i, s, start_pos))
            self.k_cache[i][:b, start_pos // ratio : start_pos // ratio + k.size(1)] = k
        if owns:
            self.shared["index_k"] = self.k_cache[i]
        q = self.lin(qr, p + "wq_b.weight").unflatten(-1, (A.index_n_heads, A.index_head_dim))
        q = self.rope_tail(q, self.angles[i][start_pos:end])
        index_k = self.shared["index_k"][:b, : end // ratio]
        scale = A.index_head_dim**-0.5 * A.index_n_heads**-0.5
        weights = ar.mul(self.lin(x, p + "weights_proj.weight"), scale)
        score = ar.bdot(q.unsqueeze(3), index_k[:, None, None])  # [b,s,H,T]
        score = ar.mul(ar.relu(score), weights.unsqueeze(-1)).sum(2)
        if start_pos == 0:
            compress_lens = (torch.arange(1, s + 1) // ratio).unsqueeze(-1)
            score = score.masked_fill(torch.arange(s // ratio) >= compress_lens, -math.inf)
        else:
            compress_lens = end // ratio
        if i == A.candidate_source_layer:
            self.shared["candidates"] = select_candidate_blocks(
                score, compress_lens, A.candidate_topk_blocks, A.candidate_block_size
            )
            self.rec(f"L{i}.candidates", self.shared["candidates"])
        elif 0 <= A.candidate_source_layer < i:
            score = score.masked_fill(~self.shared["candidates"], -math.inf)
        self.rec(f"L{i}.index_score", score)
        k = min(A.index_topk, end // ratio)
        idxs = topk_indices(score, k).sort(dim=-1).values
        return torch.where(idxs < compress_lens, idxs + offset, -1)

    def compress_kv(self, i, x, qr, start_pos, offset):
        # model.py:723-764
        A = self.args
        b, s, _ = x.shape
        ratio = A.compress_ratios[i]
        compress_len = (start_pos + s) // ratio
        latent = None
        if i in A.kv_source_layers:
            with self.ar.section("compressor"):
                latent = self.compressor(i, x, start_pos)
            self.shared["compress_kv"] = self.ckv[i]
        if i in A.index_source_layers:
            if compress_len == 0:
                idxs = torch.empty(b, s, 0, dtype=torch.long)
            else:
                with self.ar.section("indexer"):
                    idxs = self.indexer(i, x, qr, latent, start_pos, offset)
            self.shared["topk_idxs"] = idxs
        idxs = self.shared["topk_idxs"]
        if latent is not None:
            latent = self.rope_tail(latent, self.group_angles(i, s, start_pos))
            self.ckv[i][:b, start_pos // ratio : start_pos // ratio + latent.size(1)] = latent
        return self.shared["compress_kv"][:b, :compress_len], idxs

    def out_proj(self, p, o):
        A, ar = self.args, self.ar
        b, s = o.shape[:2]
        o = o.reshape(b, s, A.o_groups, -1)
        wo_a = self.P[p + "wo_a.weight"].view(A.o_groups, A.o_lora_rank, -1)
        o = ar.bdot(o.unsqueeze(3), wo_a)  # einsum bsgd,grd->bsgr, model.py:789
        return self.lin(o.flatten(2), p + "wo_b.weight")

    def query(self, p, x, angles):
        A = self.args
        qr = self.norm(self.lin(x, p + "wq_a.weight"), p + "q_norm.weight")
        q = self.lin(qr, p + "wq_b.weight").unflatten(-1, (A.n_heads, A.head_dim))
        return qr, self.rope_tail(q, angles)

    def attention(self, i, x, start_pos):
        A = self.args
        p = f"layers.{i}.attn."
        b, s, _ = x.shape
        angles = self.angles[i][start_pos : start_pos + s]
        qr, q = self.query(p, x, angles)
        kv, idxs = self.window_kv(i, p, x, angles, start_pos)
        if A.compress_ratios[i]:
            ckv, cidx = self.compress_kv(i, x, qr, start_pos, kv.size(1))
            self.rec(f"L{i}.compress_idxs", cidx)
            kv, idxs = torch.cat([kv, ckv], 1), torch.cat([idxs, cidx], -1)
        o = self.sparse_attn(q, kv, self.P[p + "attn_sink"], idxs, A.head_dim**-0.5)
        o = self.rope_tail(o, angles, inverse=True)
        return self.out_proj(p, o)

    def dspark_attention(self, i, x, start_pos, main_x):
        # model.py:1034-1077
        A = self.args
        p = f"mtp.{i - A.n_layers}.attn."
        b, s, _ = main_x.shape
        win = A.window_size
        main_kv = self.norm(self.lin(main_x, p + "wkv.weight"), p + "kv_norm.weight")
        main_kv = self.rope_tail(main_kv, self.angles[i][start_pos : start_pos + s])
        cache = self.window[i]
        if start_pos == 0:  # prefill only seeds the ring with the main stream
            if s <= win:
                cache[:b, :s] = main_kv
            else:
                cut = s % win
                tail = main_kv[:, -win:]
                cache[:b, cut:win], cache[:b, :cut] = tail[:, : win - cut], tail[:, win - cut :]
            return x
        block = x.size(1)
        angles = self.angles[i][start_pos + s : start_pos + s + block]
        _, q = self.query(p, x, angles)
        kv = self.rope_tail(self.norm(self.lin(x, p + "wkv.weight"), p + "kv_norm.weight"), angles)
        idxs = dspark_topk_idxs(win, b, block, start_pos)
        cache[:b, start_pos % win] = main_kv[:, 0]
        kv = torch.cat([cache[:b], kv], 1)
        o = self.sparse_attn(q, kv, self.P[p + "attn_sink"], idxs, A.head_dim**-0.5)
        o = self.rope_tail(o, angles, inverse=True)
        return self.out_proj(p, o)

    # ---- MoE (model.py:794-906)
    def gate(self, p, x, layer_id):
        A, ar = self.args, self.ar
        _, k = A.moe_config(layer_id)
        scores = self.lin(x, p + "gate.weight")
        if A.gate_temp != 1.0:
            scores = ar.div(scores, A.gate_temp)
        if A.score_func == "softmax":
            scores = ar.softmax(scores, -1)
        elif A.score_func == "sigmoid":
            scores = ar.sigmoid(scores)
        else:
            scores = ar.sqrt(ar.softplus(scores))
        biased = scores + self.P[p + "gate.bias"]
        indices = topk_indices(biased, k)
        weights = scores.gather(1, indices)
        if A.norm_topk_prob and k > 1:
            weights = ar.div(weights, weights.sum(-1, keepdim=True) + 1e-20)
        weights = ar.mul(weights, A.route_scale)
        ranked = biased.sort(-1, descending=True).values
        if biased.size(-1) > k:
            margin = ranked[:, k - 1] - ranked[:, k]
        else:
            margin = torch.full_like(ranked[:, 0], math.inf)
        return weights, indices, margin

    def expert(self, q, x, weights=None):
        A, ar = self.args, self.ar
        gate, up = self.lin(x, q + "w1.weight"), self.lin(x, q + "w3.weight")
        if A.swiglu_limit > 0:
            L = A.swiglu_limit
            self.stats["clamped"] += int((up.abs() > L).sum() + (gate > L).sum())
            up = up.clamp(-L, L)
            gate = gate.clamp(max=L)
        h = ar.mul(ar.silu(gate), up)
        if weights is not None:
            h = ar.mul(weights, h)
        return self.lin(h, q + "w2.weight")

    def moe(self, i, p, x):
        shape = x.shape
        flat = x.reshape(-1, shape[-1])
        experts, _ = self.args.moe_config(i)
        with self.ar.section("router"):
            weights, indices, margin = self.gate(p, flat, i)
        self.rec(f"L{i}.route_weights", weights)
        self.rec(f"L{i}.experts", indices)
        self.rec(f"L{i}.route_margin", margin)
        y = torch.zeros_like(flat)
        with self.ar.section("experts"):
            for e in range(experts):
                idx, top = torch.where(indices == e)
                if len(idx) == 0:
                    continue
                self.stats["expert_rows"] += len(idx)
                y = y.index_add(0, idx, self.expert(p + f"experts.{e}.", flat[idx], weights[idx, top, None]))
            y = y + self.expert(p + "shared_experts.", flat)
        self.stats["shared_rows"] += flat.size(0)
        self.stats["dense_equivalent_rows"] += flat.size(0) * experts
        return y.view(shape)

    # ---- Hyper-Connections (model.py:950-968, kernel.py:406-474)
    def hc_mixes(self, x, fn, scale, base):
        A, ar = self.args, self.ar
        hc = A.hc_mult
        flat = x.flatten(2)
        rsqrt = ar.rsqrt(ar.mean(ar.mul(flat, flat), -1) + A.norm_eps)
        mixes = ar.mul(ar.linear(flat, self.P[fn]), rsqrt)
        s, b_ = self.P[scale], self.P[base]
        pre = ar.sigmoid(ar.mul(mixes[..., :hc], s[0]) + b_[:hc]) + A.hc_eps
        post = ar.mul(ar.sigmoid(ar.mul(mixes[..., hc : 2 * hc], s[1]) + b_[hc : 2 * hc]), 2.0)
        comb = (ar.mul(mixes[..., 2 * hc :], s[2]) + b_[2 * hc :]).unflatten(-1, (hc, hc))
        comb = ar.softmax(comb, -1) + A.hc_eps
        comb = ar.div(comb, comb.sum(-2, keepdim=True) + A.hc_eps)
        for _ in range(A.hc_sinkhorn_iters - 1):
            comb = ar.div(comb, comb.sum(-1, keepdim=True) + A.hc_eps)
            comb = ar.div(comb, comb.sum(-2, keepdim=True) + A.hc_eps)
        return pre, post, comb

    def hc_pre(self, x, pre_mix):
        return self.ar.mul(pre_mix.unsqueeze(-1), x).sum(2)

    def hc_post(self, x, residual, post, comb):
        ar = self.ar
        return ar.mul(post.unsqueeze(-1), x.unsqueeze(-2)) + ar.mul(
            comb.unsqueeze(-1), residual.unsqueeze(-2)
        ).sum(2)

    def block(self, i, x, start_pos, pre_mix, main_x=None):
        # model.py:970-996
        p = f"layers.{i}." if i < self.args.n_layers else f"mtp.{i - self.args.n_layers}."
        ar = self.ar
        residual = x
        with ar.section("hyper_connections"):
            a_pre, a_post, a_comb = self.hc_mixes(x, p + "hc_attn_fn", p + "hc_attn_scale", p + "hc_attn_base")
            h = self.norm(self.hc_pre(x, pre_mix), p + "attn_norm.weight")
        with ar.section("attention"):
            if main_x is None:
                h = self.attention(i, h, start_pos)
            else:
                h = self.dspark_attention(i, h, start_pos, main_x)
        self.rec(f"L{i}.attn_out", h)
        with ar.section("hyper_connections"):
            x = self.hc_post(h, residual, a_post, a_comb)
            residual = x
            f_pre, f_post, f_comb = self.hc_mixes(x, p + "hc_ffn_fn", p + "hc_ffn_scale", p + "hc_ffn_base")
            h = self.norm(self.hc_pre(x, a_pre), p + "ffn_norm.weight")
        h = self.moe(i, p + "ffn.", h)
        self.rec(f"L{i}.moe_out", h)
        with ar.section("hyper_connections"):
            x = self.hc_post(h, residual, f_post, f_comb)
        self.rec(f"L{i}.stream", x)
        return x, f_pre

    @staticmethod
    def identity_pre_mix(x, hc):
        pre = torch.zeros(*x.shape[:2], hc, dtype=torch.float64)
        pre[:, :, 0] = 1.0
        return pre

    # ---- full model (model.py:1244-1285)
    def encode(self, input_ids, start_pos=0):
        """Causal pre-head states and DSpark taps from the same LM backbone."""
        A, ar = self.args, self.ar
        b, s = input_ids.shape
        assert start_pos == 0 or s == 1, "upstream decodes one token at a time"
        assert start_pos + s <= A.max_seq_len and b <= A.max_batch_size
        h = self.P["embed.weight"][input_ids]
        h = h.unsqueeze(2).repeat(1, 1, A.hc_mult, 1)
        pre_mix = self.identity_pre_mix(h, A.hc_mult)
        mains = []
        for i in range(A.n_layers):
            if i in A.dspark_target_layer_ids:
                mains.append(ar.mean(h, 2).squeeze(2))
            h, pre_mix = self.block(i, h, start_pos, pre_mix)
        with ar.section("head"):
            h = self.hc_pre(h, pre_mix)
        return h, (torch.cat(mains, -1) if mains else None)

    def decode(self, states):
        """Position-wise vocabulary readout, retaining all positions for checks."""
        with self.ar.section("head"):
            return self.lin(self.norm(states, "norm.weight"), "head.weight")

    def forward(self, input_ids, start_pos=0):
        states, taps = self.encode(input_ids, start_pos)
        return self.decode(states), taps

    def forward_spec(self, input_ids, main_hidden, start_pos=0, draft_ids=None):
        """DSpark draft stage (model.py:1103-1159, 1277-1285), temperature 0.

        ``draft_ids`` overrides the block input ids (defaults to
        [input_id, noise, noise, ...]) for the within-block dependency probe.
        """
        A, ar = self.args, self.ar
        with ar.section("dspark"):
            main_x = self.norm(self.lin(main_hidden, "mtp.0.main_proj.weight"), "mtp.0.main_norm.weight")
            b = input_ids.size(0)
            if draft_ids is None:
                draft_ids = torch.full((b, A.dspark_block_size), A.dspark_noise_token_id)
                draft_ids[:, 0] = input_ids
            x = self.P["embed.weight"][draft_ids].unsqueeze(2).repeat(1, 1, A.hc_mult, 1)
            pre_mix = self.identity_pre_mix(x, A.hc_mult)
        for j in range(A.n_mtp_layers):
            i = A.n_layers + j
            if start_pos == 0:
                with ar.section("dspark"):
                    self.dspark_attention(i, x, start_pos, main_x)
                continue
            x, pre_mix = self.block(i, x, start_pos, pre_mix, main_x)
        if start_pos == 0:
            return None
        last = f"mtp.{A.n_mtp_layers - 1}."
        with ar.section("dspark"):
            h = self.hc_pre(x, pre_mix)
            logits = self.lin(self.norm(h, last + "norm.weight"), "head.weight")
            out = torch.empty(b, A.dspark_block_size + 1, dtype=torch.long)
            out[:, 0] = input_ids
            embeds, rows = [], []
            for t in range(A.dspark_block_size):
                e = self.P[last + "markov_head.embed.weight"][out[:, t]]
                rows.append(logits[:, t] + self.lin(e, last + "markov_head.head.weight"))
                embeds.append(e)
                out[:, t + 1] = rows[-1].argmax(-1)
            logits = torch.stack(rows, 1)
            confidence = self.lin(torch.cat([h, torch.stack(embeds, 1)], -1), last + "confidence_head.proj.weight")
        return out, logits, confidence.squeeze(-1)


# --------------------------------------------------------------------- drivers


def run_sequence(args, params, backend, tokens, prefill, draft=True):
    """Prefill ``tokens[:, :prefill]`` then decode one token at a time.

    Returns per-position main logits (teacher forcing on ``tokens``), and per
    decode step the DSpark draft ids, logits and confidence.
    """
    m = V41(args, params, backend)
    T = tokens.size(1)
    logits, hidden = m.forward(tokens[:, :prefill], 0)
    rows = [logits]
    drafts = []
    if draft:
        m.forward_spec(logits[:, -1].argmax(-1), hidden, 0)
    for pos in range(prefill, T):
        logits, hidden = m.forward(tokens[:, pos : pos + 1], pos)
        rows.append(logits)
        if draft:
            drafts.append(m.forward_spec(logits[:, -1].argmax(-1), hidden, pos))
    return torch.cat(rows, 1), drafts, m


def tiny(**changes):
    return replace(Args(), **changes).check()

"""Log8-aware quantization-aware training (straight-through estimator).

Goal: remove the second key byte. Fine-tune so that one-byte ``center8`` (exact
full block, evaluated by eval_7b as ``qat-center8``) passes the gate against the
*original* BF16 model.

Fake quantization uses the repository's float Log8 encoder
(``r1_q14_model.encode(x, "Log8")``: per-vector peak, 1/8-octave codes 1..127,
zero below 2^-16.75) and decodes the codes. Forward uses the decoded value;
backward passes the gradient straight through. It is applied to
  * every decoder projection weight, per output row,
  * every decoder projection input, per token vector,
  * post-RoPE queries, values, and keys after subtracting the first key of
    each sequence and head (center8), inside eager attention.
Norms, SwiGLU, softmax probabilities and residual rounding stay in float during
training; the exact integer block is applied only at evaluation. This is a
training surrogate, not the evaluation contract.

Modes
  smooth offline SmoothQuant-style diagonal channel smoothing only (0 grad steps)
  kproj  train only k_proj weight and bias (fast; reshapes the keys center8 sees)
  lora   rank-r adapters on q,k,v,o,gate,up,down, merged into BF16 weights on save
  block  block-wise reconstruction: train every parameter of one decoder layer at
         a time to match the BF16 layer output (MSE), then move on

Optional ``--smooth-alpha`` (e.g. 0.5) runs exact diagonal channel smoothing on
calibration activations before QAT and folds scales into LayerNorm / projection
weights (zero extra hardware ops; identical FP32 function before quantization).
Optional ``--smooth-tune`` sweeps a candidate grid of alphas (including ``0.0``
for no-op identity) strictly on calibration activations, per subblock, per
layer, or globally, selecting the minimum Log8 reconstruction MSE scale before
folding.

Loss for kproj/lora: KL(BF16 teacher || Log8 student) on next-token
distributions (+ optional CE). Data: the frozen calibration split only.
"""
import argparse
import json
import math
import sys
import time
import zlib
from contextlib import contextmanager
from pathlib import Path

import torch
from torch.nn import functional as F

from experiments.eml_lm_scaling import r1_full_block_log8 as s
from . import corpus

q = s.q
TARGETS = ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")
SMOOTH_BLOCKS = ("attn", "mlp", "down")
DEFAULT_SMOOTH_ALPHAS = (0.0, 0.2, 0.35, 0.5, 0.65, 0.8)


class _StopLayer0Capture(Exception):
    """Internal sentinel to stop forward pass once layers[0] inputs are captured."""


def log8_dequant(x):
    """Decode r1_q14_model.encode(x, 'Log8') per vector over the last dimension."""
    shape = x.shape
    codes, scale = q.encode(x.detach().reshape(-1, shape[-1]).float(), "Log8")
    mag = (codes & 127).float()
    val = torch.where(mag == 0, 0.0, scale * torch.exp2(-(mag - 1) / 8))
    return torch.where(codes >= 128, -val, val).reshape(shape)


def ste(x):
    return x + (log8_dequant(x).to(x.dtype) - x).detach()


def decoder_layers(model):
    return list(model.model.layers)


def _boundary_projs(layer, block):
    if block == "attn":
        return (layer.self_attn.q_proj, layer.self_attn.k_proj, layer.self_attn.v_proj)
    if block == "mlp":
        return (layer.mlp.gate_proj, layer.mlp.up_proj)
    if block == "down":
        return (layer.mlp.down_proj,)
    raise ValueError(f"unknown smoothing boundary: {block}")


def _calc_smooth_scale(act, w_list, alpha, eps=1e-5, scale_clamp=(1e-3, 1e3)):
    """Compute diagonal smoothing scale s_j for a boundary.

    ``alpha == 0.0`` (or ``None``) denotes the identity scale ``s = 1`` (no
    smoothing applied, matching ``--smooth-alpha 0.0``). For ``0 < alpha <= 1``,
    computes SmoothQuant's ``(act^alpha / w_max^(1 - alpha)).clamp(lo, hi)``.
    """
    if alpha is None:
        return torch.ones_like(act)
    a = float(alpha)
    if not (0.0 <= a <= 1.0):
        raise ValueError(f"alpha must be in [0, 1], got {alpha}")
    if a == 0.0:
        return torch.ones_like(act)
    lo, hi = scale_clamp
    w_max = torch.stack([w.detach().float().abs().amax(dim=0) for w in w_list]).amax(dim=0)
    s = (act.clamp_min(eps).pow(a) / w_max.clamp_min(eps).pow(1.0 - a)).clamp(lo, hi)
    return torch.where(act > 0, s, torch.ones_like(s))


@torch.no_grad()
def _apply_boundary_scale(layer, li, block, s_vec):
    """Fold diagonal scale ``s_vec`` into ``layer`` for ``block`` (exact in FP32)."""
    touched = []
    if block == "attn":
        projs = (layer.self_attn.q_proj, layer.self_attn.k_proj, layer.self_attn.v_proj)
        norm = layer.input_layernorm
        norm.weight.data.copy_((norm.weight.float() / s_vec).to(norm.weight.dtype))
        touched.append(f"model.layers.{li}.input_layernorm.weight")
        for p, name in zip(projs, ("q_proj", "k_proj", "v_proj")):
            p.weight.data.copy_((p.weight.float() * s_vec.unsqueeze(0)).to(p.weight.dtype))
            touched.append(f"model.layers.{li}.self_attn.{name}.weight")
    elif block == "mlp":
        mprojs = (layer.mlp.gate_proj, layer.mlp.up_proj)
        pnorm = layer.post_attention_layernorm
        pnorm.weight.data.copy_((pnorm.weight.float() / s_vec).to(pnorm.weight.dtype))
        touched.append(f"model.layers.{li}.post_attention_layernorm.weight")
        for p, name in zip(mprojs, ("gate_proj", "up_proj")):
            p.weight.data.copy_((p.weight.float() * s_vec.unsqueeze(0)).to(p.weight.dtype))
            touched.append(f"model.layers.{li}.mlp.{name}.weight")
    elif block == "down":
        up, down = layer.mlp.up_proj, layer.mlp.down_proj
        up.weight.data.copy_((up.weight.float() / s_vec.unsqueeze(1)).to(up.weight.dtype))
        touched.append(f"model.layers.{li}.mlp.up_proj.weight")
        if up.bias is not None:
            up.bias.data.copy_((up.bias.float() / s_vec).to(up.bias.dtype))
            touched.append(f"model.layers.{li}.mlp.up_proj.bias")
        down.weight.data.copy_((down.weight.float() * s_vec.unsqueeze(0)).to(down.weight.dtype))
        touched.append(f"model.layers.{li}.mlp.down_proj.weight")
    else:
        raise ValueError(f"unknown smoothing boundary: {block}")
    return touched


@torch.no_grad()
def smooth_channels(model, batches, alpha=0.5, eps=1e-5, scale_clamp=(1e-3, 1e3)):
    """Exact diagonal channel smoothing on calibration activations (zero HW ops).

    Migrates per-channel activation outlier scale into downstream projection
    columns (which Log8 quantizes per output row) via:
      1) input_layernorm.weight -> (q_proj, k_proj, v_proj) columns
      2) post_attention_layernorm.weight -> (gate_proj, up_proj) columns
      3) up_proj rows -> down_proj columns (exact for SwiGLU: silu(gate) * up)
    Returns the list of modified parameter names.
    """
    if alpha is None or float(alpha) == 0.0:
        return []
    a = float(alpha)
    if not (0.0 < a <= 1.0):
        raise ValueError(f"alpha must be in [0, 1], got {alpha}")

    layers = decoder_layers(model)
    max_in = {}
    handles = []

    def record(key):
        def hook(_mod, args):
            x = args[0].detach().float().abs()
            cur = x.reshape(-1, x.shape[-1]).amax(dim=0)
            prev = max_in.get(key)
            max_in[key] = cur if prev is None else torch.maximum(prev, cur)
        return hook

    for li, layer in enumerate(layers):
        handles.append(layer.self_attn.q_proj.register_forward_pre_hook(record((li, "attn"))))
        handles.append(layer.mlp.gate_proj.register_forward_pre_hook(record((li, "mlp"))))
        handles.append(layer.mlp.down_proj.register_forward_pre_hook(record((li, "down"))))
    try:
        for ids in batches:
            model(input_ids=ids, use_cache=False)
    finally:
        for h in handles:
            h.remove()

    touched = []
    for li, layer in enumerate(layers):
        for block in SMOOTH_BLOCKS:
            projs = _boundary_projs(layer, block)
            s_vec = _calc_smooth_scale(max_in[(li, block)], [p.weight for p in projs],
                                       a, eps=eps, scale_clamp=scale_clamp)
            touched.extend(_apply_boundary_scale(layer, li, block, s_vec))
    return list(dict.fromkeys(touched))


@torch.no_grad()
def smooth_final_head(model, batches, alpha=0.5, eps=1e-5, scale_clamp=(1e-3, 1e3)):
    """Exact diagonal channel smoothing on final RMSNorm -> lm_head (zero extra bytes, zero HW ops).

    Folds s_j = (act_max_j^alpha / w_max_j^(1-alpha)) into:
      - body.norm.weight /= s_j
      - lm_head.weight   *= s_j (along input channel dim)
    Strictly refuses to run if tie_word_embeddings is True or if lm_head shares storage
    with embed_tokens, or if final norm has an additive bias.
    """
    if alpha is None or float(alpha) == 0.0:
        return []
    a = float(alpha)
    if not (0.0 < a <= 1.0):
        raise ValueError(f"alpha must be in [0, 1], got {alpha}")

    emb = model.get_input_embeddings()
    head = model.get_output_embeddings()
    if head is None:
        raise ValueError("model has no output embeddings (lm_head)")
    if getattr(model.config, "tie_word_embeddings", False) or (
        emb is not None and head.weight.data_ptr() == emb.weight.data_ptr()
    ):
        raise ValueError(
            "Refusing to smooth final_norm -> lm_head: tie_word_embeddings is True "
            "or lm_head.weight shares storage with embed_tokens.weight!"
        )

    final_norm = model.model.norm
    if getattr(final_norm, "bias", None) is not None:
        raise ValueError("smooth_final_head requires bias-free RMSNorm (found bias on model.norm)")

    max_in = None

    def record_head(_mod, args):
        nonlocal max_in
        x = args[0].detach().float().abs()
        cur = x.reshape(-1, x.shape[-1]).amax(dim=0)
        max_in = cur if max_in is None else torch.maximum(max_in, cur)

    h = head.register_forward_pre_hook(record_head)
    try:
        for ids in batches:
            model(input_ids=ids, use_cache=False)
    finally:
        h.remove()

    if max_in is None:
        raise RuntimeError("smooth_final_head recorded no activations from calibration batches")

    s_vec = _calc_smooth_scale(max_in, [head.weight], a, eps=eps, scale_clamp=scale_clamp)
    final_norm.weight.data.copy_((final_norm.weight.float() / s_vec).to(final_norm.weight.dtype))
    head.weight.data.copy_((head.weight.float() * s_vec.unsqueeze(0)).to(head.weight.dtype))
    return ["model.norm.weight", "lm_head.weight"]


def _score_boundary_alphas(x_sample, act_max, projs, alphas, eps=1e-5, scale_clamp=(1e-3, 1e3)):
    """Mean relative Log8 projection MSE on calibration samples for each alpha."""
    x_f = x_sample.float()
    x_dtype = x_sample.dtype
    refs = []
    for p in projs:
        wf = p.weight.detach().float()
        y_ref = F.linear(x_f, wf)
        energy = float(y_ref.square().mean().clamp_min(1e-12))
        refs.append((wf, p.weight.dtype, y_ref, energy))
    w_list = [wf for wf, *_ in refs]

    def eval_alpha(a):
        if a == 0.0:
            xq = log8_dequant(x_f)
            total = 0.0
            for wf, w_dtype, y_ref, energy in refs:
                wq = log8_dequant(wf.to(w_dtype))
                total += float((F.linear(xq, wq) - y_ref).square().mean()) / energy
            return total / len(refs)
        s_vec = _calc_smooth_scale(act_max, w_list, a, eps=eps, scale_clamp=scale_clamp)
        xq = log8_dequant((x_f / s_vec).to(x_dtype))
        total = 0.0
        for wf, w_dtype, y_ref, energy in refs:
            wq = log8_dequant((wf * s_vec.unsqueeze(0)).to(w_dtype))
            total += float((F.linear(xq, wq) - y_ref).square().mean()) / energy
        return total / len(refs)

    scores = {a: eval_alpha(a) for a in alphas}
    baseline = scores[0.0] if 0.0 in scores else eval_alpha(0.0)
    return scores, baseline


def _pick_best_alpha(score_by_alpha, ordered_alphas):
    best_a = ordered_alphas[0]
    best_score = score_by_alpha[best_a]
    for a in ordered_alphas[1:]:
        sc = score_by_alpha[a]
        if sc < best_score - 1e-12:
            best_a, best_score = a, sc
    return best_a, best_score


@torch.no_grad()
def tune_smooth_channels(
    model,
    batches,
    alphas=DEFAULT_SMOOTH_ALPHAS,
    granularity="subblock",
    eps=1e-5,
    scale_clamp=(1e-3, 1e3),
    max_tokens=512,
):
    """Calibration-only alpha sweep for exact diagonal channel smoothing.

    Sweeps ``alphas`` strictly on ``batches`` (calibration split only) using a
    single O(1-layer-memory) layer-by-layer forward pass. For each decoder layer
    boundary (``attn``, ``mlp``, ``down``), computes exact calibration channel
    maxima across all tokens and evaluates Log8 reconstruction relative MSE on a
    deterministic evenly-strided sample of up to ``max_tokens`` calibration
    tokens.

    ``alpha == 0.0`` represents exact identity (no smoothing applied; weights
    left untouched). Ties break deterministically toward smaller ``alpha``.

    ``granularity`` controls sharing of the chosen alpha:
      * ``"subblock"``: independent alpha per ``(layer, block)`` boundary
      * ``"layer"``:    one alpha shared across ``(attn, mlp, down)`` per layer
      * ``"global"``:   one alpha shared across the whole model

    Returns ``(touched_param_names, report_dict)``.
    """
    if granularity not in ("subblock", "layer", "global"):
        raise ValueError(f"granularity must be subblock|layer|global, got {granularity}")
    if not batches:
        raise ValueError("batches must be non-empty")
    if max_tokens is not None and max_tokens <= 0:
        raise ValueError(f"max_tokens must be positive, got {max_tokens}")
    ordered_alphas = tuple(sorted(dict.fromkeys(float(a) for a in alphas)))
    if not ordered_alphas:
        raise ValueError("alphas must be non-empty")
    for a in ordered_alphas:
        if not (0.0 <= a <= 1.0):
            raise ValueError(f"alpha must be in [0, 1], got {a}")

    # Deterministic token indices strided across all calibration batches.
    batch_sizes = [int(b.numel()) for b in batches]
    total_tokens = sum(batch_sizes)
    if max_tokens is not None and total_tokens > max_tokens:
        keep = torch.unique(torch.linspace(0, total_tokens - 1, steps=max_tokens).round().long(),
                            sorted=True)
    else:
        keep = torch.arange(total_tokens, dtype=torch.long)
    local_idx = []
    offset = 0
    for n in batch_sizes:
        mask = (keep >= offset) & (keep < offset + n)
        local_idx.append(keep[mask] - offset)
        offset += n

    # Capture layers[0] inputs once without running all decoder layers.
    layers = decoder_layers(model)
    captured = []

    def cap_hook(_mod, args, kwargs):
        h = args[0] if args else kwargs["hidden_states"]
        captured.append((h.detach(), {k: v for k, v in kwargs.items() if k != "hidden_states"}))
        raise _StopLayer0Capture()

    handle = layers[0].register_forward_pre_hook(cap_hook, with_kwargs=True)
    try:
        for ids in batches:
            try:
                model(input_ids=ids, use_cache=False)
            except _StopLayer0Capture:
                pass
    finally:
        handle.remove()

    cur_h = [h for h, _ in captured]
    layer_kwargs = [kw for _, kw in captured]

    touched = []
    layer_reports = []
    saved_max_in = {} if granularity == "global" else None
    saved_scores = {} if granularity == "global" else None
    saved_baselines = {} if granularity == "global" else None

    for li, layer in enumerate(layers):
        max_in = {}
        samples = {b: [] for b in SMOOTH_BLOCKS}
        cur_bi = [0]

        def make_hook(block):
            def hook(_mod, args):
                x = args[0].detach()
                flat = x.reshape(-1, x.shape[-1])
                cur_max = flat.float().abs().amax(dim=0)
                prev = max_in.get(block)
                max_in[block] = cur_max if prev is None else torch.maximum(prev, cur_max)
                idx = local_idx[cur_bi[0]]
                if idx.numel() > 0:
                    samples[block].append(flat[idx.to(flat.device)])
            return hook

        handles = [
            layer.self_attn.q_proj.register_forward_pre_hook(make_hook("attn")),
            layer.mlp.gate_proj.register_forward_pre_hook(make_hook("mlp")),
            layer.mlp.down_proj.register_forward_pre_hook(make_hook("down")),
        ]
        next_h = []
        try:
            for bi, (h, kw) in enumerate(zip(cur_h, layer_kwargs)):
                cur_bi[0] = bi
                next_h.append(call_layer(layer, h, kw).detach())
        finally:
            for hdl in handles:
                hdl.remove()

        block_scores = {}
        block_baselines = {}
        for block in SMOOTH_BLOCKS:
            x_sample = torch.cat(samples[block], dim=0)
            projs = _boundary_projs(layer, block)
            sc, base = _score_boundary_alphas(x_sample, max_in[block], projs, ordered_alphas,
                                              eps=eps, scale_clamp=scale_clamp)
            block_scores[block] = sc
            block_baselines[block] = base
        del samples  # keep peak memory O(1 layer)

        if granularity == "subblock":
            chosen_a, chosen_mse = {}, {}
            for block in SMOOTH_BLOCKS:
                best_a, best_sc = _pick_best_alpha(block_scores[block], ordered_alphas)
                chosen_a[block] = best_a
                chosen_mse[block] = best_sc
                if best_a > 0.0:
                    projs = _boundary_projs(layer, block)
                    s_vec = _calc_smooth_scale(max_in[block], [p.weight for p in projs],
                                               best_a, eps=eps, scale_clamp=scale_clamp)
                    touched.extend(_apply_boundary_scale(layer, li, block, s_vec))
            layer_reports.append(dict(
                layer=li,
                alphas=chosen_a,
                baseline_mse=block_baselines,
                selected_mse=chosen_mse,
                grid_mse={b: {str(a): block_scores[b][a] for a in ordered_alphas}
                          for b in SMOOTH_BLOCKS},
            ))
        elif granularity == "layer":
            layer_avg = {a: sum(block_scores[b][a] for b in SMOOTH_BLOCKS) / len(SMOOTH_BLOCKS)
                         for a in ordered_alphas}
            best_a, _ = _pick_best_alpha(layer_avg, ordered_alphas)
            if best_a > 0.0:
                for block in SMOOTH_BLOCKS:
                    projs = _boundary_projs(layer, block)
                    s_vec = _calc_smooth_scale(max_in[block], [p.weight for p in projs],
                                               best_a, eps=eps, scale_clamp=scale_clamp)
                    touched.extend(_apply_boundary_scale(layer, li, block, s_vec))
            layer_reports.append(dict(
                layer=li,
                alphas={b: best_a for b in SMOOTH_BLOCKS},
                baseline_mse=block_baselines,
                selected_mse={b: block_scores[b][best_a] for b in SMOOTH_BLOCKS},
                grid_mse={b: {str(a): block_scores[b][a] for a in ordered_alphas}
                          for b in SMOOTH_BLOCKS},
            ))
        else:  # granularity == "global"
            for block in SMOOTH_BLOCKS:
                saved_max_in[(li, block)] = max_in[block]
            saved_scores[li] = block_scores
            saved_baselines[li] = block_baselines

        cur_h = next_h

    global_alpha = None
    if granularity == "global":
        n_blocks = len(layers) * len(SMOOTH_BLOCKS)
        global_avg = {
            a: sum(saved_scores[li][b][a] for li in range(len(layers)) for b in SMOOTH_BLOCKS) / n_blocks
            for a in ordered_alphas
        }
        global_alpha, _ = _pick_best_alpha(global_avg, ordered_alphas)
        for li, layer in enumerate(layers):
            if global_alpha > 0.0:
                for block in SMOOTH_BLOCKS:
                    projs = _boundary_projs(layer, block)
                    s_vec = _calc_smooth_scale(saved_max_in[(li, block)], [p.weight for p in projs],
                                               global_alpha, eps=eps, scale_clamp=scale_clamp)
                    touched.extend(_apply_boundary_scale(layer, li, block, s_vec))
            layer_reports.append(dict(
                layer=li,
                alphas={b: global_alpha for b in SMOOTH_BLOCKS},
                baseline_mse=saved_baselines[li],
                selected_mse={b: saved_scores[li][b][global_alpha] for b in SMOOTH_BLOCKS},
                grid_mse={b: {str(a): saved_scores[li][b][a] for a in ordered_alphas}
                          for b in SMOOTH_BLOCKS},
            ))

    all_chosen = [r["alphas"][b] for r in layer_reports for b in SMOOTH_BLOCKS]
    all_base = [r["baseline_mse"][b] for r in layer_reports for b in SMOOTH_BLOCKS]
    all_sel = [r["selected_mse"][b] for r in layer_reports for b in SMOOTH_BLOCKS]
    hist = {str(a): sum(1 for v in all_chosen if v == a) for a in ordered_alphas}
    mean_base = sum(all_base) / len(all_base)
    mean_sel = sum(all_sel) / len(all_sel)
    report = dict(
        granularity=granularity,
        alphas=list(ordered_alphas),
        max_tokens=max_tokens,
        total_tokens=total_tokens,
        sampled_tokens=int(keep.numel()),
        total_blocks=len(all_chosen),
        nonzero_blocks=sum(1 for v in all_chosen if v > 0.0),
        mean_alpha=sum(all_chosen) / len(all_chosen),
        alpha_histogram=hist,
        baseline_mse=mean_base,
        selected_mse=mean_sel,
        mse_ratio=mean_sel / mean_base if mean_base > 0.0 else 1.0,
        global_alpha=global_alpha,
        layers=layer_reports,
    )
    return list(dict.fromkeys(touched)), report


class Log8QAT:
    def __init__(self, model, mode="kproj", rank=8, alpha=16.0, extra_state_names=()):
        if mode not in ("smooth", "kproj", "lora", "block"):
            raise ValueError(mode)
        self.model, self.mode, self.rank, self.scale = model, mode, rank, alpha / rank
        self.extra_state_names = list(extra_state_names)
        self.enabled, self.adapters = True, True
        self.patched, self.lora, self.originals = [], {}, {}
        for p in model.parameters():
            p.requires_grad_(False)
        for li, layer in enumerate(decoder_layers(model)):
            for name, mod in layer.named_modules():
                if isinstance(mod, torch.nn.Linear):
                    full = f"model.layers.{li}.{name}"
                    self._wrap(full, mod)
        attn_module = sys.modules[type(decoder_layers(model)[0].self_attn).__module__]
        self.attn_module, self.eager = attn_module, attn_module.eager_attention_forward
        attn_module.eager_attention_forward = self._attention

    def _wrap(self, name, mod):
        leaf = name.rsplit(".", 1)[1]
        if self.mode == "kproj" and leaf == "k_proj":
            self.originals[name] = (mod.weight.detach().clone(),
                                    None if mod.bias is None else mod.bias.detach().clone())
            mod.weight.data = mod.weight.data.float()
            mod.weight.requires_grad_(True)
            if mod.bias is not None:
                mod.bias.data = mod.bias.data.float()
                mod.bias.requires_grad_(True)
        if self.mode == "lora" and leaf in TARGETS:
            g = torch.Generator().manual_seed(zlib.crc32(name.encode()))
            a = torch.randn(self.rank, mod.in_features, generator=g) / math.sqrt(mod.in_features)
            mod.lora_A = torch.nn.Parameter(a.to(mod.weight.device))
            mod.lora_B = torch.nn.Parameter(torch.zeros(mod.out_features, self.rank,
                                                        device=mod.weight.device))
            self.lora[name] = mod
        mod.forward = lambda x, m=mod: self._linear(m, x)
        self.patched.append(mod)

    def _linear(self, mod, x):
        w = mod.weight.float()
        if self.adapters and hasattr(mod, "lora_A"):
            w = w + self.scale * (mod.lora_B @ mod.lora_A)
        if self.enabled:
            w, x = ste(w), ste(x)
        bias = None if mod.bias is None else mod.bias.to(x.dtype)
        return F.linear(x, w.to(x.dtype), bias)

    def _attention(self, module, query, key, value, attention_mask, scaling, dropout=0.0, **kw):
        if self.enabled:
            key = key - key[:, :, :1, :]
            query, key, value = ste(query), ste(key), ste(value)
        return self.eager(module, query, key, value, attention_mask, scaling=scaling,
                          dropout=dropout, **kw)

    def parameters(self):
        if self.mode == "lora":
            return [p for m in self.lora.values() for p in (m.lora_A, m.lora_B)]
        return [p for p in self.model.parameters() if p.requires_grad]

    @contextmanager
    def teacher(self):
        """Original BF16 model: no fake quantization, no adapters, original k_proj."""
        enabled, adapters = self.enabled, self.adapters
        self.enabled = self.adapters = False
        swapped = []
        for name, (w, b) in self.originals.items():
            mod = self.model.get_submodule(name)
            swapped.append((mod, mod.weight.data, None if b is None else mod.bias.data))
            mod.weight.data = w.to(mod.weight.device)
            if b is not None:
                mod.bias.data = b.to(mod.bias.device)
        try:
            yield
        finally:
            for mod, w, b in swapped:
                mod.weight.data = w
                if b is not None:
                    mod.bias.data = b
            self.enabled, self.adapters = enabled, adapters

    def merged_state(self, dtype=torch.bfloat16):
        """Changed parameters, merged and cast to the storage dtype."""
        state = {}
        with torch.no_grad():
            for name in self.extra_state_names:
                state[name] = self.model.get_parameter(name).detach().to(dtype).cpu()
            if self.mode == "lora":
                for name, mod in self.lora.items():
                    w = mod.weight.float() + self.scale * (mod.lora_B @ mod.lora_A)
                    state[f"{name}.weight"] = w.to(dtype).cpu()
            elif self.mode == "kproj":
                for name in self.originals:
                    mod = self.model.get_submodule(name)
                    state[f"{name}.weight"] = mod.weight.to(dtype).cpu()
                    if mod.bias is not None:
                        state[f"{name}.bias"] = mod.bias.to(dtype).cpu()
            elif self.mode == "block":
                for name, p in self.model.named_parameters():
                    if name.startswith("model.layers."):
                        state[name] = p.detach().to(dtype).cpu()
        return state

    def remove(self):
        self.attn_module.eager_attention_forward = self.eager
        for mod in self.patched:
            del mod.forward
            for attr in ("lora_A", "lora_B"):
                if hasattr(mod, attr):
                    delattr(mod, attr)


def kd_loss(student, teacher, ids, kd=1.0, ce=0.0):
    loss = kd * F.kl_div(F.log_softmax(student, -1), F.log_softmax(teacher, -1),
                         log_target=True, reduction="batchmean") / student.size(1)
    if ce:
        loss = loss + ce * F.cross_entropy(student[:, :-1].flatten(0, 1), ids[:, 1:].flatten())
    return loss


def finite_grads(params):
    grads = [p.grad for p in params if p.grad is not None]
    return bool(grads) and all(torch.isfinite(g).all() for g in grads), \
        float(torch.sqrt(sum(g.float().square().sum() for g in grads))) if grads else 0.0


def train_logits(model, qat, batches, steps, lr, kd=1.0, ce=0.0, guard=None,
                 grad_accum=1, clip_grad=0.0, cosine=False):
    params = qat.parameters()
    opt = torch.optim.AdamW(params, lr=lr, weight_decay=0.0)
    sched = None
    if cosine and steps > 1:
        warmup = max(1, min(20, steps // 10))

        def lr_fn(step):
            if step < warmup:
                return float(step + 1) / float(warmup)
            prog = float(step - warmup) / float(max(1, steps - warmup))
            return 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * prog))

        sched = torch.optim.lr_scheduler.LambdaLR(opt, lr_fn)
    history = []

    def loss_on(ids):
        with torch.no_grad(), qat.teacher():
            t = model(input_ids=ids, use_cache=False).logits.float()
        return kd_loss(model(input_ids=ids, use_cache=False).logits.float(), t, ids, kd, ce)

    cursor = 0
    for step in range(steps):
        opt.zero_grad(set_to_none=True)
        step_loss = 0.0
        for _ in range(grad_accum):
            ids = batches[cursor % len(batches)]
            cursor += 1
            loss = loss_on(ids) / grad_accum
            loss.backward()
            step_loss += loss.item()
        ok, norm = finite_grads(params)
        if not ok:
            raise FloatingPointError(f"non-finite gradient at step {step}")
        if clip_grad > 0:
            torch.nn.utils.clip_grad_norm_(params, clip_grad)
        opt.step()
        if sched is not None:
            sched.step()
        history.append(dict(step=step, loss=step_loss, grad_norm=norm))
        if guard:
            guard(step + 1, steps)
    with torch.no_grad():
        after = float(loss_on(batches[(cursor - 1) % len(batches)]))
    return history, after


def train_blocks(model, qat, batches, steps, lr, guard=None):
    """Sequential block-wise reconstruction with Log8 fake quantization."""
    layers = decoder_layers(model)
    captured = []

    def hook(mod, args, kwargs):
        h = args[0] if args else kwargs["hidden_states"]
        captured.append((h.detach(), {k: v for k, v in kwargs.items() if k != "hidden_states"}))

    handle = layers[0].register_forward_pre_hook(hook, with_kwargs=True)
    with torch.no_grad(), qat.teacher():
        for ids in batches:
            model(input_ids=ids, use_cache=False)
    handle.remove()
    teacher_in = [h for h, _ in captured]
    kwargs = [k for _, k in captured]
    student_in = [h.clone() for h in teacher_in]
    history = []
    for li, layer in enumerate(layers):
        dtype = next(layer.parameters()).dtype
        with torch.no_grad(), qat.teacher():
            target = [call_layer(layer, h, k).float() for h, k in zip(teacher_in, kwargs)]
        layer.float()
        params = list(layer.parameters())
        for p in params:
            p.requires_grad_(True)
        opt = torch.optim.AdamW(params, lr=lr, weight_decay=0.0)

        def loss_on(b):
            out = call_layer(layer, student_in[b].float(), kwargs[b])
            return F.mse_loss(out, target[b]) / target[b].square().mean().clamp_min(1e-12)

        for step in range(steps):
            b = step % len(batches)
            loss = loss_on(b)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            ok, norm = finite_grads(params)
            if not ok:
                raise FloatingPointError(f"non-finite gradient layer {li} step {step}")
            opt.step()
            history.append(dict(layer=li, step=step, loss=loss.item(), grad_norm=norm))
        with torch.no_grad():
            after = float(loss_on((steps - 1) % len(batches)))
            history.append(dict(layer=li, after=after))
            student_in = [call_layer(layer, h.float(), k).to(dtype) for h, k in zip(student_in, kwargs)]
        for p in params:
            p.requires_grad_(False)
        layer.to(dtype)
        teacher_in = [t.to(dtype) for t in target]
        if guard:
            guard(li + 1, len(layers))
    return history, history[-1]["after"]


def call_layer(layer, h, kwargs):
    out = layer(h, **kwargs)
    return out[0] if isinstance(out, tuple) else out


def windows(tok, docs, seq_len):
    out = []
    raw = getattr(tok, "tokenizer", None)
    bos = getattr(tok, "bos_token_id", None)
    for d in docs:
        if raw is not None and isinstance(bos, int):
            ids = [bos] + raw.encode(
                d["text"], add_special_tokens=False, truncation=True, max_length=seq_len)
        else:
            ids = tok.encode(d["text"])[:seq_len + 1]
        if len(ids) == seq_len + 1:
            out.append(ids)
    if not out:
        raise ValueError("no calibration window long enough")
    return torch.tensor(out)


def main(argv=None):
    from . import eval_7b
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", default="qwen2.5-7b")
    p.add_argument("--revision")
    p.add_argument("--local-files-only", action="store_true")
    p.add_argument("--mode", choices=("smooth", "kproj", "lora", "block"), default="kproj")
    p.add_argument("--steps", type=int, default=200, help="per layer in block mode")
    p.add_argument("--lr", type=float, default=1e-4)
    p.add_argument("--rank", type=int, default=8)
    p.add_argument("--lora-alpha", type=float, default=16.0)
    p.add_argument("--batch", type=int, default=4)
    p.add_argument("--grad-accum", type=int, default=1)
    p.add_argument("--clip-grad", type=float, default=0.0)
    p.add_argument("--cosine", action="store_true")
    p.add_argument("--shuffle", action="store_true", help="shuffle calibration windows deterministically")
    p.add_argument("--smooth-alpha", type=float, default=0.0,
                   help="if > 0 (or mode=smooth without --smooth-tune), apply fixed offline channel smoothing first")
    p.add_argument("--smooth-tune", action="store_true",
                   help="tune per-layer/subblock smoothing alpha strictly on calibration data before QAT (or in mode=smooth)")
    p.add_argument("--smooth-grid", default=",".join(str(a) for a in DEFAULT_SMOOTH_ALPHAS),
                   help="comma-separated candidate alphas in [0,1] for --smooth-tune (0.0 = identity/no smoothing)")
    p.add_argument("--smooth-granularity", choices=("subblock", "layer", "global"), default="subblock",
                   help="alpha selection granularity for --smooth-tune")
    p.add_argument("--smooth-max-tokens", type=int, default=512,
                   help="max calibration tokens sampled per boundary during --smooth-tune")
    p.add_argument("--seq-len", type=int, default=256)
    p.add_argument("--kd", type=float, default=1.0)
    p.add_argument("--ce", type=float, default=0.0)
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--budget-usd", type=float)
    p.add_argument("--usd-per-hour", type=float)
    p.add_argument("--smoke", action="store_true")
    args = p.parse_args(argv)
    if args.smooth_tune and args.smooth_alpha > 0.0:
        p.error("--smooth-tune and --smooth-alpha cannot be combined")
    torch.backends.cuda.matmul.allow_tf32 = False
    if args.smoke:
        from . import tiny
        model, tok = tiny.model("qwen2", seed=0).float(), tiny.Tokenizer()
        info = dict(model="tiny", revision="tiny-qwen2-seed0")
        docs, manifest_sha, args.seq_len = tiny.documents(2, seed=2), "SMOKE", 32
    else:
        _, _, cal = corpus.verify()
        model, tok, info = eval_7b.load_model(args.model, args.revision, args.local_files_only)
        docs, manifest_sha = cal, corpus.MANIFEST_SHA256
    model.to(args.device)
    ids = windows(tok, docs, args.seq_len).to(args.device)
    if args.shuffle:
        perm = torch.randperm(len(ids), generator=torch.Generator().manual_seed(0))
        ids = ids[perm]
    batches = list(ids.split(args.batch))
    start = time.monotonic()

    def guard(done, total):
        if args.budget_usd is None or not args.usd_per_hour:
            return
        projected = (time.monotonic() - start) / done * total / 3600 * args.usd_per_hour
        if projected > args.budget_usd:
            raise eval_7b.BudgetExceeded(f"projected ${projected:.2f} > ${args.budget_usd:.2f}")

    smooth_alpha = args.smooth_alpha
    smooth_tune_report = None
    smoothed_names = []
    if args.smooth_tune:
        smooth_alpha = None
        grid = tuple(float(tok.strip()) for tok in args.smooth_grid.split(",") if tok.strip())
        smoothed_names, smooth_tune_report = tune_smooth_channels(
            model,
            batches,
            alphas=grid,
            granularity=args.smooth_granularity,
            max_tokens=args.smooth_max_tokens,
        )
    else:
        if args.mode == "smooth" and smooth_alpha <= 0.0:
            smooth_alpha = 0.5
        if smooth_alpha > 0.0:
            smoothed_names = smooth_channels(model, batches, alpha=smooth_alpha)

    qat = Log8QAT(model, args.mode, rank=args.rank, alpha=args.lora_alpha,
                  extra_state_names=smoothed_names)
    try:
        if args.mode == "smooth":
            history, after = [], 0.0
        elif args.mode == "block":
            history, after = train_blocks(model, qat, batches, args.steps, args.lr, guard)
        else:
            history, after = train_logits(model, qat, batches, args.steps, args.lr, args.kd,
                                          args.ce, guard, grad_accum=args.grad_accum,
                                          clip_grad=args.clip_grad, cosine=args.cosine)
    except eval_7b.BudgetExceeded as exc:
        print("BUDGET GUARD:", exc, file=sys.stderr)
        return 3
    meta = dict(model=info["model"], revision=info["revision"], checkpoint=info.get("checkpoint"),
                manifest_sha256=manifest_sha,
                train_split="calibration", mode=args.mode, steps=args.steps, lr=args.lr,
                rank=args.rank, lora_alpha=args.lora_alpha, batch=args.batch,
                grad_accum=args.grad_accum, clip_grad=args.clip_grad, cosine=args.cosine,
                shuffle=args.shuffle, smooth_alpha=smooth_alpha,
                smooth_tune=smooth_tune_report, seq_len=args.seq_len,
                kd=args.kd, ce=args.ce, windows=len(ids), seconds=time.monotonic() - start,
                final_loss=after, history=history,
                grade="SMOKE_SYNTHETIC" if args.smoke else "TRAINED_REAL")
    state = qat.merged_state()
    qat.remove()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    torch.save(dict(meta=meta, state=state), args.output)
    args.output.with_suffix(".json").write_text(json.dumps(meta, indent=2) + "\n")
    print("saved", args.output, len(state), "tensors, final loss", after)
    return 0


if __name__ == "__main__":
    sys.exit(main())

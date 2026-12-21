"""Matched byte LMs. EML uses four signed LSE projections over four input groups."""
from dataclasses import dataclass
import math

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.checkpoint import checkpoint


@dataclass(frozen=True)
class Shape:
    width: int
    hidden: int
    layers: int
    heads: int

    def __post_init__(self):
        if min(self.width, self.hidden, self.layers, self.heads) < 1 or self.width % 4 or self.hidden % 4 or self.width % self.heads:
            raise ValueError("width and hidden must admit four groups and equal attention heads")

    @property
    def total(self):
        d, h = self.width, self.hidden
        return 512*d + 256 + self.layers*(4*d*d + 2*d*h + 5*d + h)


TARGETS = (25000, 100000, 400000, 1600000, 6400000, 25000000, 100000000)


def ladder():
    shapes = []
    for target, layers in zip(TARGETS, (1, 2, 3, 4, 6, 8, 12)):
        candidates = []
        for d in range(8, 1536, 4):
            h = 4*round(((target-512*d-256)/layers - 4*d*d-5*d)/(4*(2*d+1)))
            if 2*d <= h <= 6*d:
                candidates.append(Shape(d, h, layers, math.gcd(d, 4)))
        shapes.append(min(candidates, key=lambda s: abs(s.total-target)))
    return shapes


def counts(model):
    total = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return dict(N_total=total, N_non_emb=total-model.embedding.weight.numel())


def tiled(fn, *args):
    if torch.is_grad_enabled() and sum(arg.numel() for arg in args) >= 4096:
        return checkpoint(fn, *args, use_reentrant=False)
    return fn(*args)


class Signed4(nn.Module):
    """Each output sees one quarter of inputs; interleave groups between projections."""
    def __init__(self, din, dout, *, use_flash_lse=True):
        super().__init__()
        self.din = din
        self.dout = dout
        self.use_flash_lse = use_flash_lse
        self.weights = nn.Parameter(torch.empty(4, 4, dout//4, din//4).normal_(std=0.35))
        self.bias = nn.Parameter(torch.zeros(dout))

    @staticmethod
    def project(x, w):
        x = x.unsqueeze(-2)
        def pair(a, b):
            return torch.logaddexp(torch.logsumexp(x+a, -1), torch.logsumexp(b-x, -1))
        return pair(w[0], w[1]) - pair(w[2], w[3])

    def flash(self, x):
        from .fast_lse_kernel import flash_signed4
        grouped = x.reshape(-1,4,x.shape[-1]//4)
        parts = [flash_signed4(grouped[:,g].contiguous(),*self.weights[:,g].unbind(0))
                 for g in range(4)]
        return torch.stack(parts,-1).reshape(*x.shape[:-1],-1)+self.bias

    def forward(self, x):
        if self.use_flash_lse and (x.is_cuda or self.din * self.dout >= 65536):
            return self.flash(x)
        grouped = x.reshape(-1, 4, x.shape[-1]//4)
        chunks = []
        for rows in grouped.split(256):
            pieces = [tiled(self.project, rows, weights) for weights in self.weights.split(64, dim=2)]
            chunks.append(torch.cat(pieces, -1).transpose(-1, -2).reshape(len(rows), -1))
        return torch.cat(chunks).reshape(*x.shape[:-1], -1) + self.bias


def eml_mix(q, k, v, bias):
    # q,k,v are log-domain features. Log-space normalized mixing avoids softmax times V.
    if q.is_cuda or k.shape[-2] >= 64:
        from .fast_lse_kernel import flash_tropical_content_score
        score = flash_tropical_content_score(q, k) + bias
    else:
        a = q.unsqueeze(-2) + k.unsqueeze(-3)
        b = q.unsqueeze(-2) - k.unsqueeze(-3)
        def symmetric(z):
            return torch.logaddexp(torch.logsumexp(z, -1), torch.logsumexp(-z, -1))
        score = symmetric(a) - symmetric(b) + bias
    return torch.logsumexp(score.unsqueeze(-1) + v.unsqueeze(-3), -2) - torch.logsumexp(score, -1, keepdim=True)


class Block(nn.Module):
    def __init__(self, shape, pure):
        super().__init__()
        d, h = shape.width, shape.hidden
        self.pure, self.heads = pure, shape.heads
        project = Signed4 if pure else nn.Linear
        self.q, self.k, self.v, self.o = (project(d, d) for _ in range(4))
        self.up, self.down = project(d, h), project(h, d)

    def norm(self, x):
        # Subtract a reference coordinate. No learned or multiplicative normalization.
        return x-x[..., :1] if self.pure else F.layer_norm(x, (x.shape[-1],))

    def forward(self, x, bias):
        b, t, d = x.shape
        z = self.norm(x)
        q,k,v = [layer(z).reshape(b,t,self.heads,-1).transpose(1,2) for layer in (self.q,self.k,self.v)]
        if self.pure:
            q_step = 64 if q.is_cuda else 16
            values = [tiled(eml_mix, q[:,:,i:i+q_step], k, v, bias[i:i+q_step]) for i in range(0,t,q_step)]
            out = torch.cat(values, 2)
        else:
            out = F.scaled_dot_product_attention(q,k,v,attn_mask=bias)
        x = x + self.o(out.transpose(1,2).reshape(b,t,d))
        z = self.up(self.norm(x))
        return x + self.down(F.softplus(z) if self.pure else F.gelu(z))


class StandardTransformerLM(nn.Module):
    pure = False

    def __init__(self, shape):
        super().__init__()
        self.embedding = nn.Embedding(256, shape.width)
        nn.init.normal_(self.embedding.weight, std=.2)
        self.blocks = nn.ModuleList(Block(shape,self.pure) for _ in range(shape.layers))
        self.output = (Signed4 if self.pure else nn.Linear)(shape.width,256)

    def forward(self, tokens):
        x = self.embedding(tokens)
        pos = torch.arange(tokens.size(1), device=tokens.device)
        lag = pos[:,None]-pos
        bias = -torch.log1p(lag.clamp_min(0).to(x.dtype)).masked_fill(lag<0,torch.inf)
        for block in self.blocks:
            x = block(x,bias)
        return self.output(x)


class PureEMLLM(StandardTransformerLM):
    pure = True


class PureEMLLM_ShiftAdamW(PureEMLLM):
    """Identical forward and initialization to the IEEE optimizer control."""


def eml_center(x):
    """Pure-EML shift-invariant symmetric centering: x - 2^-1 * (LSE(x) - LSE(-x))."""
    mid = 0.5 * (torch.logsumexp(x, dim=-1, keepdim=True) - torch.logsumexp(-x, dim=-1, keepdim=True))
    return x - mid


def eml_squash(x):
    """Pure-EML bounded odd activation in (-1, 1): 2 * exp(-softplus(-x)) - 1."""
    sig = torch.exp(-F.softplus(-x))
    return (sig + sig) - 1.0


class LogMuP_Sinh2(nn.Module):
    """Multiplier-free Pure-EML Sinh-Difference projection with continuous Log-Space MuP init.

    Hardware expansion (0 '*' multipliers, 0 Gate-0 poles, Q8.24 non-saturating on eml_fused_signed4_lane.v Mode 2):
      y_j = b_j + sum_k [exp(w+_{j,k} + xt_k) - exp(w+_{j,k} - xt_k)
                        - exp(w-_{j,k} + xt_k) + exp(w-_{j,k} - xt_k)]
    """
    def __init__(self, din, dout, *, res_branches=1, is_output=False):
        super().__init__()
        self.din = din
        self.dout = dout
        log_scale = -0.5 * math.log(max(1, din // 2)) - 0.5 * math.log(max(1, res_branches))
        if is_output:
            log_scale -= math.log(2.0)
        w = torch.empty(2, 2, dout // 2, din // 2)
        base = torch.empty_like(w[0]).normal_(mean=log_scale, std=0.15)
        delta = torch.empty_like(w[0]).normal_(mean=0.0, std=0.35)
        w[0].copy_(base + delta)
        w[1].copy_(base - delta)
        self.weights = nn.Parameter(w)
        self.bias = nn.Parameter(torch.zeros(dout))

    def forward(self, x):
        xt = eml_squash(x)
        g_in = xt.reshape(-1, 2, self.din // 2)
        sh_x = torch.exp(g_in) - torch.exp(-g_in)
        # Audited Q8.24 Mode-2 safe bound (r2_codex_audit_logmup.json): w <= 3.3 => |w +- xt| < 4.30685 => exp < 74.2 < 128
        w = self.weights.clamp(-10.0, 3.3)
        w_eff = torch.exp(w[0]) - torch.exp(w[1])
        out = torch.einsum("bgk,gok->bgo", sh_x, w_eff)
        return out.transpose(-1, -2).reshape(*x.shape[:-1], self.dout) + self.bias


def eml_sinh_attn(q, k, v, bias):
    """Legacy transformed attention for existing checkpoints. Not raw Q/K/V SDPA."""
    qt, kt, vt = eml_squash(q), eml_squash(k), eml_squash(v)
    sh_q = torch.exp(qt) - torch.exp(-qt)
    sh_k = torch.exp(kt) - torch.exp(-kt)
    sh_v = torch.exp(vt) - torch.exp(-vt)
    s_h = max(0, int(round(0.5 * math.log2(max(1, q.shape[-1])))))
    score = torch.matmul(sh_q, sh_k.transpose(-1, -2)) * (2.0 ** (-s_h)) + bias
    return torch.matmul(F.softmax(score, dim=-1), sh_v)


class LogMuPBlock(nn.Module):
    attend = staticmethod(eml_sinh_attn)

    def __init__(self, shape):
        super().__init__()
        d, h = shape.width, shape.hidden
        self.heads = shape.heads
        rb = 2 * shape.layers
        self.q, self.k, self.v = (LogMuP_Sinh2(d, d) for _ in range(3))
        self.o = LogMuP_Sinh2(d, d, res_branches=rb)
        self.up = LogMuP_Sinh2(d, h)
        self.down = LogMuP_Sinh2(h, d, res_branches=rb)

    def forward(self, x, bias):
        b, t, d = x.shape
        z = eml_center(x)
        q, k, v = [layer(z).reshape(b, t, self.heads, -1).transpose(1, 2) for layer in (self.q, self.k, self.v)]
        out = self.attend(q, k, v, bias)
        x = x + self.o(out.transpose(1, 2).reshape(b, t, d))
        z = self.up(eml_center(x))
        return x + self.down(F.softplus(z))


class LogMuP_PureEML_LM(nn.Module):
    """Continuous Log-Space MuP Pure-EML Language Model (exact Shape.total parity, 0 '*' in silicon)."""
    block_type = LogMuPBlock

    def __init__(self, shape):
        super().__init__()
        self.embedding = nn.Embedding(256, shape.width)
        nn.init.normal_(self.embedding.weight, std=0.5)
        self.blocks = nn.ModuleList(self.block_type(shape) for _ in range(shape.layers))
        self.output = LogMuP_Sinh2(shape.width, 256, is_output=True)

    # Experimental subclasses may leave alternating heads free of distance penalties.
    mixed_distance = False

    def attention_bias(self, bias):
        if not self.mixed_distance:
            return bias
        # Preserve the causal mask even on distance-neutral heads.
        neutral = torch.where(torch.isneginf(bias), bias, 0.)
        heads = torch.arange(self.blocks[0].heads, device=bias.device)
        return torch.where((heads % 2 == 0)[:, None, None], bias, neutral)

    def forward(self, tokens):
        x = self.embedding(tokens)
        pos = torch.arange(tokens.size(1), device=tokens.device)
        lag = pos[:, None] - pos
        bias = -torch.log1p(lag.clamp_min(0).to(x.dtype)).masked_fill(lag < 0, torch.inf)
        bias = self.attention_bias(bias)
        for blk in self.blocks:
            x = blk(x, bias)
        return self.output(eml_center(x))


class ExactAttentionBlock(LogMuPBlock):
    """Raw Q/K/V with true inverse square root scaling and additive bias.

    PyTorch training backend for the function lowered by
    eml.transformer.Ops.scaled_dot_product. No extra squash or sinh.
    """
    attend = staticmethod(F.scaled_dot_product_attention)


class LogMuP_ExactAttention_LM(LogMuP_PureEML_LM):
    """EML projections and centering with standard attention semantics."""
    block_type = ExactAttentionBlock

    def __init__(self, shape):
        super().__init__(shape)
        # Strict state loading must reject accidental cross-mode checkpoint reuse.
        self.register_buffer("raw_qkv_sdpa_v1", torch.tensor(True))


class LogMuP_PureEML_LM_ShiftAdamW(LogMuP_PureEML_LM):
    """Identical forward and initialization to LogMuP_PureEML_LM trained with B1 ShiftAdamW."""


class StandardTransformerLM_MuP(StandardTransformerLM):
    """MuP-stabilized dense Transformer control (zero-init readout + 1/sqrt(2L) residual projections)."""
    def __init__(self, shape):
        super().__init__(shape)
        res_scale = 1.0 / math.sqrt(2.0 * shape.layers)
        for blk in self.blocks:
            with torch.no_grad():
                blk.o.weight.mul_(res_scale)
                blk.down.weight.mul_(res_scale)
        nn.init.zeros_(self.output.weight)
        nn.init.zeros_(self.output.bias)


def compile_slice_to_pure_eml_dag(seed=0):
    """Lower an entire two-token one-block micro-model logit, using actual torch weights."""
    from experiments.run_exp1_continuous_eml_lm_v2 import EmlDag, VarPool
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(seed)
        model = PureEMLLM(Shape(8,16,1,2)).double()
    dag = EmlDag()
    var = VarPool(dag)
    def proj(x, layer, indices):
        result = []
        for idx in indices:
            group, row = idx%4, idx//4
            first = group*(len(x)//4)
            inputs = x[first:first+len(x)//4]
            mats = [[[var(a) for a in v]] for v in layer.weights[:,group,row].detach().tolist()]
            result.extend(dag.signed4(inputs, mats+[[var(layer.bias[idx].item())]]))
        return result
    def norm(x):
        return [dag.sub(a,x[0]) for a in x]
    def add(a,b):
        return list(map(dag.add,a,b))
    layer = model.blocks[0]
    ids = torch.tensor([[17,29]])
    x = [var.tensor(r) for r in model.embedding(ids)[0]]
    q,k,v = [[proj(norm(z),w,range(8)) for z in x] for w in (layer.q,layer.k,layer.v)]
    value = []
    for head in range(2):
        lo,hi = head*4,(head+1)*4
        scores = [dag.sub(dag.content(q[1][lo:hi],k[i][lo:hi]),dag.ln_pos(dag.integer(2-i))) for i in range(2)]
        value.extend(dag.sub(dag.lse([dag.add(s,v[i][j]) for i,s in enumerate(scores)]),dag.lse(scores))
                     for j in range(lo,hi))
    res = add(x[1],proj(value,layer.o,range(8)))
    h = [dag.softplus(z) for z in proj(norm(res),layer.up,range(16))]
    root = proj(add(res,proj(h,layer.down,range(8))),model.output,[13])
    vals, stats = dag.evaluate(np.array([var.values]),root)
    err = abs(vals.item()-model(ids)[0,1,13].item())
    if not err < 1e-11 or stats["gate0_pole_violations"]:
        raise ArithmeticError((err,stats))
    return dict(max_abs_error=err,**stats)


def compile_logmup_slice_to_pure_eml_dag(seed=0):
    """Lower a two-token one-block LogMuP_PureEML_LM micro-model logit strictly to atomic eml(a,b)=exp(a)-ln(b) gates."""
    from experiments.run_exp1_continuous_eml_lm_v2 import EmlDag, VarPool
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(seed)
        model = LogMuP_PureEML_LM(Shape(8, 16, 1, 2)).double()
    dag = EmlDag()
    var = VarPool(dag)
    one, zero = dag.one, dag.zero

    def half_k(u, k_shifts=1):
        out = u
        for _ in range(k_shifts):
            c = var(32.0)
            pos_u = dag.add(out, c)
            half_pos = dag.exp(dag.sub(dag.ln_pos(pos_u), dag.ln_two))
            half_c = dag.exp(dag.sub(dag.ln_pos(c), dag.ln_two))
            out = dag.sub(half_pos, half_c)
        return out

    def center(xs):
        lp = dag.lse(xs)
        lm = dag.lse([dag.neg(u) for u in xs])
        mid = half_k(dag.sub(lp, lm), 1)
        return [dag.sub(u, mid) for u in xs]

    def squash(u):
        sig = dag.exp(dag.neg(dag.softplus(dag.neg(u))))
        return dag.sub(dag.add(sig, sig), one)

    def sinh2_proj(xs, layer, indices):
        xts = [squash(u) for u in xs]
        w_clamped = layer.weights.clamp(-10.0, 3.3).detach().tolist()
        b_list = layer.bias.detach().tolist()
        out = []
        for idx in indices:
            group, row = idx % 2, idx // 2
            first = group * (len(xs) // 2)
            inp = xts[first : first + len(xs) // 2]
            acc = var(b_list[idx])
            for k, xk in enumerate(inp):
                wp = var(w_clamped[0][group][row][k])
                wm = var(w_clamped[1][group][row][k])
                t1 = dag.exp(dag.add(wp, xk))
                t2 = dag.exp(dag.sub(wp, xk))
                t3 = dag.exp(dag.add(wm, xk))
                t4 = dag.exp(dag.sub(wm, xk))
                acc = dag.add(acc, dag.sub(dag.sub(t1, t2), dag.sub(t3, t4)))
            out.append(acc)
        return out

    layer = model.blocks[0]
    ids = torch.tensor([[17, 29]])
    x = [var.tensor(r) for r in model.embedding(ids)[0]]
    q, k, v = [[sinh2_proj(center(z), w, range(8)) for z in x] for w in (layer.q, layer.k, layer.v)]
    s_h = max(0, int(round(0.5 * math.log2(4))))
    value = []
    for head in range(2):
        lo, hi = head * 4, (head + 1) * 4
        scores = []
        for i in range(2):
            acc = zero
            for j in range(lo, hi):
                qt, kt = squash(q[1][j]), squash(k[i][j])
                s1 = dag.exp(dag.add(qt, kt))
                s2 = dag.exp(dag.neg(dag.add(qt, kt)))
                s3 = dag.exp(dag.sub(qt, kt))
                s4 = dag.exp(dag.sub(kt, qt))
                acc = dag.add(acc, dag.sub(dag.add(s1, s2), dag.add(s3, s4)))
            scores.append(dag.sub(half_k(acc, s_h), dag.ln_pos(dag.integer(2 - i))))
        lse_s = dag.lse(scores)
        log_p = [dag.sub(sc, lse_s) for sc in scores]
        for j in range(lo, hi):
            acc_v = zero
            for i in range(2):
                vt = squash(v[i][j])
                acc_v = dag.add(acc_v, dag.sub(dag.exp(dag.add(log_p[i], vt)), dag.exp(dag.sub(log_p[i], vt))))
            value.append(acc_v)
    res = [dag.add(a, b) for a, b in zip(x[1], sinh2_proj(value, layer.o, range(8)))]
    h = [dag.softplus(u) for u in sinh2_proj(center(res), layer.up, range(16))]
    out_vec = [dag.add(a, b) for a, b in zip(res, sinh2_proj(h, layer.down, range(8)))]
    root = sinh2_proj(center(out_vec), model.output, [13])[0]
    vals, stats = dag.evaluate(np.array([var.values]), root)
    err = abs(vals.item() - model(ids)[0, 1, 13].item())
    if not err < 1e-11 or stats["gate0_pole_violations"]:
        raise ArithmeticError((err, stats))
    return dict(max_abs_error=err, **stats)

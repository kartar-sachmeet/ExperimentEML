"""DeepSeek opening pilot. Q16 linear scratch, Q9 log2, signed Q10 residuals."""

import json
import sys
from pathlib import Path

import torch

from experiments.eml_lm_scaling import r1_full_block_log8 as r1

q = r1.q
Q = 65536
ZERO = -65536


def rom(name):
    return torch.tensor(
        [int(x, 16) for x in Path(__file__).with_name(name).read_text().split()]
    )


LOG, EXP = rom("log.hex"), rom("exp.hex")


def fixed(x):
    return (x.double() * Q).round().long()


def log(x):
    a = x.abs()
    # frexp only locates the leading one (all inputs fit 48 bits).
    n = torch.frexp(a.double()).exponent.long() - 1
    return ((n - 16) * 512 + LOG[((a << 9) >> n.clamp_min(0)) & 511]).masked_fill(
        a == 0, ZERO
    )


def exp(t):
    shift = (t >> 9) + 1
    return (EXP[t & 511] << shift.clamp_min(0)) >> (-shift).clamp(0, 62)


def codes(logs, negative):
    peak = logs.amax(-1, keepdim=True)
    # R1 ties-to-even and cutoff, with the Q9 distances lifted exactly to Q18.
    c = r1.log_codes((peak - logs) << 9, negative)
    return c.masked_fill(logs <= ZERO // 2, 0), peak.clamp_min(-32768)


def encode(x):
    return codes(log(x), x < 0)


def correction(x, c, peak):
    mag = c.long() & 127
    y = exp(peak - ((mag - 1) << 6)).masked_fill(mag == 0, 0)
    return encode(x - torch.where(c >= 128, -y, y))


def drain(dot, scale):
    # A centered zero key can put the combined peak below -64 octaves.
    # Even INT32_MIN rounds to zero there. Saturate the external scale port.
    scale = scale.clamp_min(-32768)
    assert int(scale.max()) <= 32767
    n = 13 - (scale >> 9)
    # Large right shifts round to zero. Left shifts here stay within int64.
    assert int(n.min()) >= -15
    return r1.shift(dot.long() * EXP[scale & 511], n)


class Decoder:
    fmt = "Log8"
    batched = r1.Block.batched

    def __init__(self, dots, trace=None):
        self.trace = trace
        self.dots = dots
        self.bounds = []
        self.clips = {"linear": 0, "residual": 0}
        self.calls = []

    def linear(self, x):
        lo, hi = torch.aminmax(x)
        if lo < -(1 << 31) or hi >= 1 << 31:
            self.clips["linear"] += int(((x < -(1 << 31)) | (x >= 1 << 31)).sum())
            return x.clamp(-(1 << 31), (1 << 31) - 1)
        return x

    def residual(self, x):
        code = (x + 32) >> 6
        self.bounds.append(torch.aminmax(code))
        clipped = code.clamp(-(1 << 24), (1 << 24) - 1)
        self.clips["residual"] += int((clipped != code).sum())
        return clipped << 6

    def norm(self, layer, x):
        lx = log(x)
        width = x.size(-1)
        total = exp(lx + lx).sum(-1, keepdim=True) + round(
            width * layer.variance_epsilon * Q
        )
        assert int(total.max()) < 1 << 48
        g = fixed(layer.weight)
        offset = (log(torch.tensor(width * Q)) - log(total)) >> 1
        return codes(lx + log(g) + offset, (x < 0) ^ (g < 0))

    def project(self, layer, inputs):
        self.calls.append(layer)
        u, peak = inputs
        flat = u.flatten(0, -2).contiguous()
        out = torch.empty((*u.shape[:-1], layer.out_features), dtype=torch.long)
        for start in range(0, layer.out_features, 1024):
            sl = slice(start, start + 1024)
            w, sw = q.encode(layer.weight[sl].float(), self.fmt)
            z = self.dots(flat, q.pack_weights(w, self.fmt), self.fmt).view_as(
                out[..., sl]
            )
            y = self.linear(drain(z, peak + (sw.T.log2() * 512).round().long()))
            if layer.bias is not None:
                y = self.linear(y + fixed(layer.bias[sl]))
            out[..., sl] = y
        return out

    def rotate(self, x, cos, sin):
        lo, hi = x.chunk(2, -1)
        other = torch.cat((-hi, lo), -1)

        def term(a, b):
            return self.linear(exp(log(a) + log(b)) * a.sign() * b.sign())

        return self.linear(term(x, cos) + term(other, sin))

    def attention(self, query, key, value):
        key = self.linear(key - key[..., :1, :])
        a, pa = encode(query)
        b, pb = encode(key)
        db, sb = correction(key, b, pb)

        def score(k, peak, base=None):
            dot = self.batched(a, k)
            scale = (pa + peak.transpose(-1, -2) - 1792).clamp_min(-32768)
            term = self.linear(drain(dot, scale))
            y = term if base is None else self.linear(base + term)
            if self.trace is not None:
                # Last causal query of head zero, all keys, layers and openings.
                idx = (slice(None), 0, -1)
                prior = torch.zeros_like(dot[idx]) if base is None else base[idx]
                rows = torch.stack((dot[idx], scale[idx], prior, y[idx]), -1)
                for d, s, p, z in rows.reshape(-1, 4).tolist():
                    print(
                        f"{d & 0xFFFFFFFF:08x} {s & 65535:04x} {p & 0xFFFFFFFF:08x} {z & 0xFFFFFFFF:08x}",
                        file=self.trace,
                    )
            return y

        scores = score(db, sb, score(b, pb))
        mask = torch.ones(scores.shape[-2:], dtype=torch.bool).triu(1)
        maximum = scores.masked_fill(mask, -(1 << 62)).amax(-1, keepdim=True)
        t = ((self.linear(scores - maximum) * 739) >> 16).masked_fill(mask, ZERO)
        logp = t - log(exp(t).sum(-1, keepdim=True))
        v, pv = encode(value)
        p, pp = codes(
            logp + pv.transpose(-1, -2), torch.zeros_like(logp, dtype=torch.bool)
        )
        return self.linear(drain(self.batched(p, v.transpose(-1, -2)), pp))

    def forward(self, model, ids):
        body = model.model
        emb = model.get_input_embeddings()(ids).float()
        cos, sin = [
            fixed(z[:, None])
            for z in body.rotary_emb(emb, torch.arange(ids.size(1))[None])
        ]
        x = self.residual(fixed(emb))
        for layer in body.layers:
            u = self.norm(layer.input_layernorm, x)
            att = layer.self_attn
            a, b, v = [
                self.project(p, u).view(*ids.shape, -1, 128).transpose(1, 2)
                for p in (att.q_proj, att.k_proj, att.v_proj)
            ]
            context = self.attention(
                self.rotate(a, cos, sin),
                self.rotate(b, cos, sin).repeat_interleave(6, 1),
                v.repeat_interleave(6, 1),
            )
            x = self.residual(
                x
                + self.project(
                    att.o_proj, encode(context.transpose(1, 2).reshape_as(x))
                )
            )
            u = self.norm(layer.post_attention_layernorm, x)
            mlp = layer.mlp
            gate, up = self.project(mlp.gate_proj, u), self.project(mlp.up_proj, u)
            t = (gate * 739) >> 16
            logs = log(gate) + log(up) + t.clamp_max(0) - log(Q + exp(-t.abs()))
            h = codes(logs, (gate < 0) ^ (up < 0))
            x = self.residual(x + self.project(mlp.down_proj, h))
        return self.project(model.lm_head, self.norm(body.norm, x)).float() / Q


@torch.inference_mode()
def run(folder, trace):
    model, layers, logits, docs, ids = r1.load(folder, "FULL")
    indices = [0, 1, 48, 49]
    batch = ids[indices]
    dec = Decoder(q.kernel(), trace)
    gold = q.evaluate(model, layers, batch, "BF16", dec.dots, None, {}, logits)
    print("BF16 complete", flush=True)
    outputs = dec.forward(model, batch[:, :-1])
    assert len(dec.calls) == len(layers) and set(dec.calls) == set(layers)
    rows = []
    for i, output, baseline, labels in zip(
        indices, outputs, gold, batch[:, 1:], strict=True
    ):
        rtl, _ = q.study.measure(output, labels, torch.tensor(baseline.pop("pred")))
        rows.append(dict(index=i, **docs[i], bf16=baseline, rtl=rtl))
    nll = {
        m: sum(r[m]["loss"] for r in rows) / (128 * len(rows)) for m in ("bf16", "rtl")
    }
    return {
        "documents": rows,
        "nll": nll,
        "delta": nll["rtl"] - nll["bf16"],
        "clips": dec.clips,
        "projections": len(layers),
        "residual_range": [
            min(int(a) for a, b in dec.bounds),
            max(int(b) for a, b in dec.bounds),
        ],
    }


if __name__ == "__main__":
    root = Path(sys.argv[2])
    with (root / "nll-qk.txt").open("w") as trace:
        result = run(Path(sys.argv[1]), trace)
    (root / "nll.json").write_text(json.dumps(result, indent=2))

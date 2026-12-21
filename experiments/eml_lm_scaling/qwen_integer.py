"""Integer execution model for Qwen2.5-0.5B. Float operations are confined to
offline coefficient/weight conversion, reference comparisons and reporting."""

import ctypes as C
import hashlib
import json
import math
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import torch

from .qwen_equivalence import SHA, forward, pack, prompts

ROOT = Path(__file__).resolve().parents[2]
ONE = 1 << 18
UNIT = 1 << 32
# Freeze before scoring. Prompts used in the original Qwen study are regressions.
UNSEEN = [
    "A shelf holds 8 books. I take away 3. How many are left?",
    "What does print(3 + 4) display in Python?",
    "What is the smallest prime number?",
    "Lina has four coins and Omar has two. How many coins in total?",
    "Which is smaller, 6 or 9?",
    "A box contains 2 rows of 4 eggs. How many eggs?",
    "A leads to C. C leads to 7. Starting at A, what is the second destination?",
    "How many sides does a triangle have?",
]


def quant(t):
    if not torch.isfinite(t).all() or t.abs().max() >= 2**31:
        raise ArithmeticError("Q32.32 input out of range")
    return (t.double() * UNIT).round().long().contiguous()


class Integer:
    head_dim = 64
    query_heads = 14
    kv_groups = 7

    def __init__(self, threads=5, rtl=None, *, packed_scale=False):
        self.packed_scale = packed_scale
        if rtl is not None:
            self.lib = C.CDLL(str(Path(rtl).resolve()))
        else:
            with tempfile.TemporaryDirectory() as folder:
                lib = Path(folder) / "model.so"
                subprocess.run(
                    [
                        "g++",
                        "-std=c++17",
                        "-shared",
                        "-fPIC",
                        "-O3",
                        "-march=native",
                        "-fopenmp",
                        str(Path(__file__).with_suffix(".cc")),
                        "-o",
                        str(lib),
                    ],
                    check=True,
                )
                self.lib = C.CDLL(str(lib))
        p, i = C.c_void_p, C.c_int
        for name, args in [
            ("init_rom", [p, p, i]),
            ("dot", [p, p, p, i, i, i, p]),
            ("rms", [p, p, p, i, i, i, i, p]),
            ("binary_op", [p, p, p, i, i]),
            ("softmax", [p, p, p, i, i, i]),
            ("encode", [p, p, i]),
        ]:
            if rtl is not None and name == "init_rom":
                continue
            f = getattr(self.lib, name)
            f.argtypes = args
            f.restype = C.c_int64 if name in ("binary_op", "softmax") else None

        def rom(name):
            rows = (ROOT / "hardware/qwen_fixed" / name).read_text().splitlines()
            if len(rows) != 512:
                raise ValueError("bad ROM")
            return (C.c_uint64 * 512)(*[int(x, 16) for x in rows])

        if rtl is not None:
            self.lib.start.restype = None
            self.lib.start()
            import atexit

            self.lib.finish.restype = None
            atexit.register(self.lib.finish)
            self.lib.counters.argtypes = [p]
            self.lib.counters.restype = None
        else:
            self.lib.init_rom(rom("exp.hex"), rom("log.hex"), threads)
        self.stats = {}
        self.records = []
        self.stage = None

    def counters(self):
        c = (C.c_int64 * 3)()
        self.lib.counters(c)
        return list(c)

    def check(self, *tensors):
        if any(
            t.dtype != torch.long or t.device.type != "cpu" or not t.is_contiguous()
            for t in tensors
        ):
            raise TypeError("expected contiguous CPU int64")

    def stat(self, key, st, terms):
        if st[0]:
            raise OverflowError((key, st[0]))
        rec = self.stats.setdefault(
            key,
            {
                "calls": 0,
                "terms": 0,
                "rounded_zero": 0,
                "min_fraction": 63,
                "max_fraction": 0,
                "max_abs_sum": 0,
            },
        )
        rec["calls"] += 1
        rec["terms"] += terms
        rec["rounded_zero"] += st[1]
        rec["min_fraction"] = min(rec["min_fraction"], st[2])
        rec["max_fraction"] = max(rec["max_fraction"], st[3])
        rec["max_abs_sum"] = max(rec["max_abs_sum"], st[4])

    def encode(self, x):
        self.check(x)
        y = torch.empty_like(x, dtype=torch.int32)
        self.lib.encode(x.data_ptr(), y.data_ptr(), x.numel())
        return y

    def dot(self, x, w, key):
        self.check(x, w)
        m, d = x.shape
        n, width = w.shape
        if d != width or min(m, n, d) < 1 or max(m * n, m * d, n * d) >= 2**31:
            raise ValueError("matrix shape")
        y = torch.empty(m, n, dtype=torch.long)
        stats = (C.c_int64 * 5)()
        self.lib.dot(x.data_ptr(), w.data_ptr(), y.data_ptr(), m, n, d, stats)
        self.stat(key, stats, m * n * d)
        if self.stage is not None:
            # Include the maximum-magnitude product row and a real final-query dot.
            xm, xi = x.abs().max(0)
            wm, wi = w.abs().max(0)
            peak = (xm.double() * wm.double()).argmax()
            for a, b in [(int(xi[peak]), int(wi[peak])), (m - 1, n - 1)]:
                ax = self.encode(x[a])
                bw = self.encode(w[b])
                f = max(
                    0,
                    min(
                        62,
                        59
                        - (d - 1).bit_length()
                        - ((int(ax.max()) + int(bw.max())) >> 18),
                    ),
                )
                self.records.append(
                    (self.stage, key, f, int(y[a, b]), x[a].clone(), w[b].clone())
                )
        return y

    def rms(self, x, w, eps=1e-6):
        self.check(x, w)
        m, d = x.shape
        if w.shape != (d,) or eps <= 0:
            raise ValueError("RMS shape")
        y = torch.empty_like(x)
        stats = (C.c_int64 * 5)()
        self.lib.rms(
            x.data_ptr(),
            w.data_ptr(),
            y.data_ptr(),
            m,
            d,
            round(math.log2(d) * ONE),
            round(math.log2(d * eps) * ONE),
            stats,
        )
        self.stat("rms", stats, m * d)
        return y

    def op(self, a, b, op=0):
        a, b = [v.contiguous() for v in torch.broadcast_tensors(a, b)]
        self.check(a, b)
        if op not in (0, 1, 2):
            raise ValueError("op")
        y = torch.empty_like(a)
        if self.lib.binary_op(a.data_ptr(), b.data_ptr(), y.data_ptr(), a.numel(), op):
            raise OverflowError("binary")
        return y

    def attention(self, q, k, v, visible):
        m, n = len(q), len(k)
        if (
            visible.shape != (m, n)
            or visible.dtype != torch.uint8
            or not visible.is_contiguous()
            or visible.device.type != "cpu"
        ):
            raise ValueError("mask")
        if len(v) != n:
            raise ValueError("value length")
        # Compact first, so even headroom and denominator precision are causal.
        # packed_scale=True reproduces the original packed-tree experiment.
        if not self.packed_scale and not visible.all():
            outputs = []
            for row, mask in zip(q, visible, strict=True):
                idx = mask.nonzero().flatten()
                if not len(idx):
                    raise ArithmeticError("no visible keys")
                outputs.append(
                    self.attention(
                        row[None],
                        k[idx],
                        v[idx],
                        torch.ones(1, len(idx), dtype=torch.uint8),
                    )
                )
            return torch.cat(outputs)
        scores = self.dot(q.contiguous(), k.contiguous(), "qk")
        if self.head_dim == 128:
            # R1-Distill-Qwen uses 1/sqrt(128), not an integer shift.
            scores = self.op(
                scores, quant(torch.tensor(128**-0.5, dtype=torch.double)), 1
            )
            shift = 0
        elif self.head_dim == 64:
            shift = 3
        else:
            raise ValueError("unsupported head width")
        prob = torch.empty_like(scores)
        if self.lib.softmax(
            scores.data_ptr(), visible.data_ptr(), prob.data_ptr(), m, n, shift
        ):
            raise ArithmeticError("softmax")
        return self.dot(prob, v.T.contiguous(), "pv")

    def project(self, p, x, key):
        out = self.dot(x, quant(p.weight), key)
        return out if p.bias is None else self.op(out, quant(p.bias))

    def block(self, layer, x, coeff, visible, cache=None, index=None):
        m = len(x)

        def rotate(t):
            a, b = t.chunk(2, -1)
            return self.op(
                self.op(t, coeff[0], 1), self.op(torch.cat([-b, a], -1), coeff[1], 1)
            )

        att = layer.self_attn
        h = self.rms(x, quant(layer.input_layernorm.weight))
        q, k, v = [
            self.project(p, h, name).view(m, -1, self.head_dim).transpose(0, 1)
            for name, p in [("q", att.q_proj), ("k", att.k_proj), ("v", att.v_proj)]
        ]
        q, k = rotate(q), rotate(k)
        if cache is not None:
            if index in cache:
                k, v = [
                    torch.cat([old, new], 1) for old, new in zip(cache[index], (k, v))
                ]
            cache[index] = k, v
        ctx = torch.stack(
            [
                self.attention(
                    q[i], k[i // self.kv_groups], v[i // self.kv_groups], visible
                )
                for i in range(self.query_heads)
            ],
            dim=1,
        )
        x = self.op(x, self.project(att.o_proj, ctx.reshape(m, -1), "o"))
        z = self.rms(x, quant(layer.post_attention_layernorm.weight))
        mlp = layer.mlp
        gu = self.op(
            self.project(mlp.gate_proj, z, "gate"),
            self.project(mlp.up_proj, z, "up"),
            2,
        )
        return self.op(x, self.project(mlp.down_proj, gu, "down"))


def coefficients(pos, width=64, theta=1000000.0):
    inv = 1.0 / (theta ** (torch.arange(0, width, 2).float() / width))
    a = (pos[:, None].float() * inv).repeat(1, 2)
    return quant(a.cos()), quant(a.sin())


def model_and_tokenizer(folder):
    from transformers import AutoModelForCausalLM, AutoTokenizer

    with (folder / "model.safetensors").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("checkpoint")
    model = AutoModelForCausalLM.from_pretrained(
        folder, dtype=torch.double, local_files_only=True, attn_implementation="eager"
    ).eval()
    return model, AutoTokenizer.from_pretrained(folder, local_files_only=True)


def comparison(ref, val):
    margin = ref.topk(2).values
    errors = (ref - val).abs()
    return {
        "max_logit_error": errors.max().item(),
        "mean_logit_error": errors.mean().item(),
        "min_margin": (margin[:, 0] - margin[:, 1]).min().item(),
        "changed": int((ref.argmax(-1) != val.argmax(-1)).sum()),
        "count": len(ref),
        "decisions": val.argmax(-1).tolist(),
        "reference": ref.argmax(-1).tolist(),
    }


@torch.inference_mode()
def run(folder, mode):
    torch.set_num_threads(5)
    model, tok = model_and_tokenizer(folder)
    texts = [
        tok.apply_chat_template(
            [
                {"role": "system", "content": "Answer with a single digit only."},
                {"role": "user", "content": s},
            ],
            tokenize=True,
            add_generation_prompt=True,
        )
        for s in UNSEEN
    ]
    if mode == "regression":
        texts = prompts(tok)
    if mode == "smoke":
        texts = [[17, 29], [17, 23, 33]]
    if mode == "long":
        texts = [
            tok.encode(
                ("The small bird lives in a tall tree. " * 45) + "The bird lives in a",
                add_special_tokens=False,
            )
        ]
    if mode == "sequences":
        from .qwen_sequences import greedy_prefixes

        texts, spans, hf = greedy_prefixes(model, tok)
    if mode not in ["sequences", "regression", "smoke", "long", "unseen"]:
        raise ValueError(mode)
    batch = pack(texts)
    ids, pos, mask, ends = batch
    visible = mask.isfinite().byte()
    coeff = coefficients(pos)
    engine = Integer(packed_scale=True)
    print(mode, len(ids), "nodes", flush=True)
    reference, history = forward(model, batch)

    # Re-evaluate the exact masked tree with a single integer block inserted.
    def substitute(index, x):
        engine.stage = index
        y = engine.block(model.model.layers[index], quant(x), coeff, visible)
        engine.stage = None
        return y.double() / UNIT

    hybrid, _ = forward(model, batch, substitute={21: substitute})
    print("layer21", comparison(reference, hybrid), flush=True)
    torch.save(engine.records, folder / f"{mode}.dots")
    engine.records.clear()
    engine.stats = {}
    x = quant(model.model.embed_tokens.weight[ids])
    layer_errors = []
    start = time.perf_counter()
    for i, layer in enumerate(model.model.layers):
        x = engine.block(layer, x, coeff, visible)
        layer_errors.append((history[i] - x[ends].double() / UNIT).abs().max().item())
        print(i, layer_errors[-1], flush=True)
    z = engine.rms(x[ends], quant(model.model.norm.weight))
    # Tile head weights to bound temporary host buffers.
    output = torch.cat(
        [engine.dot(z, quant(w), "head") for w in model.lm_head.weight.split(4096)],
        dim=1,
    )
    elapsed = time.perf_counter() - start
    result = {
        "checkpoint": SHA,
        "mode": mode,
        "nodes": len(ids),
        "input_sha256": hashlib.sha256(json.dumps(texts).encode()).hexdigest(),
        "hybrid": comparison(reference, hybrid),
        "full": comparison(reference, output.double() / UNIT),
        "layer_peak": layer_errors,
        "stats": engine.stats,
        "seconds": elapsed,
        "overflow": 0,
    }
    if mode == "sequences":
        result["hf"] = comparison(hf, output.double() / UNIT)
        result["generated"] = [
            tok.decode(result["full"]["decisions"][span], skip_special_tokens=True)
            for span in spans
        ]
    print(result["full"], elapsed, flush=True)
    (folder / f"integer-{mode}.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]), sys.argv[2])

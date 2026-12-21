"""Local, pinned Qwen2.5 forward comparison. No remote model code."""

import ctypes
import hashlib
import json
import math
import subprocess
import sys
import time
from pathlib import Path

import torch
from torch.nn import functional as F

REVISION = "7ae557604adf67be50417f59c2c2f167def9a775"
SHA = "fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe"
# Each pair changes a premise and has two different one-token answers.
PAIRS = [
    ("addition", "What is 2 + {}?", ("3", "5"), "57"),
    ("subtraction", "What is 9 - {}?", ("2", "6"), "73"),
    ("multiplication", "What is 2 times {}?", ("3", "4"), "68"),
    ("division", "What is {} divided by 2?", ("8", "6"), "43"),
    ("story", "I had 3 apples and ate {}. How many remain?", ("1", "2"), "21"),
    ("two_operations", "What is (2 + {}) times 2?", ("1", "2"), "68"),
    ("comparison", "Which number is larger, 5 or {}?", ("3", "7"), "57"),
    (
        "chain",
        "A points to B. B points to {}. C points to 4. Starting at A, where do two steps lead?",
        ("6", "9"),
        "69",
    ),
]


def prompts(tok):
    texts = []
    for _, template, values, answers in PAIRS:
        for v, a in zip(values, answers, strict=True):
            assert len(tok.encode(a, add_special_tokens=False)) == 1
            texts.append(
                tok.apply_chat_template(
                    [
                        {
                            "role": "system",
                            "content": "Answer with a single digit only.",
                        },
                        {"role": "user", "content": template.format(v)},
                    ],
                    tokenize=True,
                    add_generation_prompt=True,
                )
            )
    return texts


def pack(texts):
    # Prefix trie. Each query can see only itself and its own ancestors.
    nodes = {}
    paths = []
    ids = []
    ends = []
    for seq in texts:
        parent = -1
        for token in seq:
            key = (parent, token)
            if key not in nodes:
                idx = len(ids)
                nodes[key] = idx
                paths.append((paths[parent] if parent >= 0 else []) + [idx])
                ids.append(token)
            parent = nodes[key]
        ends.append(parent)
    mask = torch.full((len(ids), len(ids)), -math.inf, dtype=torch.double)
    for i, p in enumerate(paths):
        mask[i, p] = 0
    return (
        torch.tensor(ids),
        torch.tensor([len(p) - 1 for p in paths]),
        mask,
        torch.tensor(ends),
    )


def signed(x, y):
    # Sign, magnitude and zero are separate channels.
    magnitude = (x.abs().log() + y.abs().log()).exp()
    return torch.where(x.signbit() ^ y.signbit(), -magnitude, magnitude)


class Dot:
    def __init__(self, folder, threads):
        lib = folder / "dot.so"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-fopenmp",
                "-ffast-math",
                "-march=native",
                "-shared",
                "-fPIC",
                str(Path(__file__).with_name("qwen_signed.cc")),
                "-o",
                str(lib),
            ],
            check=True,
        )
        self.fn = ctypes.CDLL(str(lib)).signed_dot
        self.fn.argtypes = [ctypes.c_void_p] * 3 + [ctypes.c_int] * 4
        self.fn.restype = None
        self.threads = threads
        self.calls = 0
        self.terms = 0
        self.samples = []
        self.rng = torch.Generator().manual_seed(77)
        self.weights = 0
        self.logs = 0
        self.io = 0

    def __call__(self, x, w):
        if (
            x.ndim != 2
            or w.ndim != 2
            or x.shape[1] != w.shape[1]
            or any(t.device.type != "cpu" or t.dtype != torch.double for t in (x, w))
        ):
            raise ValueError("expected matching CPU double matrices")
        x, w = x.contiguous(), w.contiguous()
        y = x.new_empty((len(x), len(w)))
        self.fn(
            x.data_ptr(),
            w.data_ptr(),
            y.data_ptr(),
            len(x),
            len(w),
            x.shape[1],
            self.threads,
        )
        self.calls += 1
        self.terms += len(x) * w.numel()
        self.weights += w.numel()
        self.logs += x.numel() + w.numel()
        self.io += x.numel() + w.numel() + y.numel()
        return y

    def capture(self, x, w):
        # Sample 64 products and the largest magnitude product per projection.
        i, j, k = [
            torch.randint(n, (64,), generator=self.rng)
            for n in (len(x), len(w), w.shape[1])
        ]
        xm = x.abs().amax(0)
        wm = w.abs().amax(0)
        peak = (xm * wm).argmax()
        self.samples.append(
            torch.cat(
                [
                    torch.stack([x[i, k], w[j, k]], 1),
                    torch.stack([xm[peak], wm[peak]])[None],
                ]
            )
        )


def forward(model, batch, dot=None, observe=None, track=None, substitute=None):
    ids, pos, mask, ends = batch
    mul = signed if dot else torch.mul
    cfg = model.config
    heads = cfg.num_attention_heads
    kv = cfg.num_key_value_heads
    d = cfg.hidden_size // heads
    x = model.model.embed_tokens.weight[ids]
    inv = 1.0 / (cfg.rope_theta ** (torch.arange(0, d, 2).float() / d))
    angles = (pos[:, None].float() * inv).repeat(1, 2)
    cos, sin = angles.cos().double(), angles.sin().double()

    def rope(z):
        a, b = z.chunk(2, -1)
        first = mul(z, cos)
        second = mul(torch.cat([-b, a], -1), sin)
        if track:
            track("rope_products", first)
            track("rope_products", second)
        return first + second

    def norm(layer, x):
        if track:
            track("norm_input", x)
            track("norm_square", x.square())
            track("norm_square_sum", x.square().sum(-1))
        if not dot:
            return F.rms_norm(x, (x.shape[-1],), layer.weight, cfg.rms_norm_eps)
        var = mul(x, x).mean(-1, keepdim=True)
        invstd = (-(var + cfg.rms_norm_eps).log() / 2).exp()
        return mul(mul(x, invstd), layer.weight)

    def proj(p, x):
        if not dot:
            return F.linear(x, p.weight, p.bias)
        dot.capture(x, p.weight)
        out = dot(x, p.weight)
        return out if p.bias is None else out + p.bias

    history = []
    for index, layer in enumerate(model.model.layers):
        if substitute and index in substitute:
            x = substitute[index](index, x)
            history.append(x[ends].clone())
            continue
        att = layer.self_attn
        z = norm(layer.input_layernorm, x)
        q, k, v = [
            proj(p, z).view(len(x), -1, d).transpose(0, 1)
            for p in (att.q_proj, att.k_proj, att.v_proj)
        ]
        q = rope(q)
        k = rope(k).repeat_interleave(heads // kv, dim=0)
        v = v.repeat_interleave(heads // kv, dim=0)
        if observe is not None:
            observe(q, k, v, mask, x, z)
        if dot:
            rows = []
            for qi, ki, vi in zip(q, k, v, strict=True):
                scores = dot(qi, ki) / math.sqrt(d) + mask
                weights = (scores - scores.logsumexp(-1, keepdim=True)).exp()
                rows.append(dot(weights, vi.T))
            ctx = torch.stack(rows)
        else:
            ctx = F.scaled_dot_product_attention(q, k, v, attn_mask=mask)
        x = x + proj(att.o_proj, ctx.transpose(0, 1).reshape(len(x), -1))
        z = norm(layer.post_attention_layernorm, x)
        mlp = layer.mlp
        g = proj(mlp.gate_proj, z)
        activation = (
            mul(g, (-torch.logaddexp(torch.zeros_like(g), -g)).exp())
            if dot
            else F.silu(g)
        )
        gate = mul(activation, proj(mlp.up_proj, z))
        if track:
            track("swiglu", gate)
        x = x + proj(mlp.down_proj, gate)
        if not torch.isfinite(x).all():
            raise ArithmeticError("nonfinite state")
        history.append(x[ends].clone())
    return proj(model.lm_head, norm(model.model.norm, x[ends])), torch.stack(history)


def compare(a, b):
    if not torch.isfinite(b).all():
        raise ArithmeticError("invalid logits")
    return {
        "max_abs": (a - b).abs().max().item(),
        "mean_abs": (a - b).abs().mean().item(),
        "disagree": int((a.argmax(-1) != b.argmax(-1)).sum()),
    }


@torch.inference_mode()
def run(folder):
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.set_num_threads(5)
    with (folder / "model.safetensors").open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("checkpoint hash mismatch")
    tokenizer = AutoTokenizer.from_pretrained(folder, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        folder, dtype=torch.float64, attn_implementation="eager", local_files_only=True
    ).eval()
    texts = prompts(tokenizer)
    batch = pack(texts)
    print("nodes", len(batch[0]), "tokens", sum(map(len, texts)), flush=True)
    ref = torch.cat(
        [
            model(torch.tensor([seq]), use_cache=False, logits_to_keep=1).logits[:, 0]
            for seq in texts
        ]
    )
    start = time.perf_counter()
    dense, h = forward(model, batch)
    seconds = time.perf_counter() - start
    print("HF vs dense", compare(ref, dense), seconds, flush=True)
    dot = Dot(folder, 5)
    start = time.perf_counter()
    exp, g = forward(model, batch, dot)
    elapsed = time.perf_counter() - start
    results = []
    for i, (name, _, _, answers) in enumerate(PAIRS):
        item = {"name": name, "target": list(answers)}
        for key, logits in [("hf", ref), ("dense", dense), ("eml", exp)]:
            item[key] = [
                tokenizer.decode([int(idx)])
                for idx in logits[2 * i : 2 * i + 2].argmax(-1)
            ]
        results.append(item)
    torch.save(torch.stack(dot.samples), folder / "products.pt")
    out = {
        "revision": REVISION,
        "sha256": SHA,
        "parameters": sum(p.numel() for p in model.parameters()),
        "tokens": sum(map(len, texts)),
        "nodes": len(batch[0]),
        "layers": len(g),
        "layer_end_peak": (h - g).abs().max().item(),
        "dense_seconds": seconds,
        "eml_seconds": elapsed,
        "hf_dense": compare(ref, dense),
        "dense_eml": compare(dense, exp),
        "hf_eml": compare(ref, exp),
        "dot_calls": dot.calls,
        "exp_terms": dot.terms,
        "log_inputs": dot.logs,
        "operand_elements": dot.io,
        "results": results,
    }
    (folder / "result.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    print(out, flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))

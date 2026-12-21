"""Pinned DeepSeek-R1-Distill-Qwen comparison, offline after download."""

import argparse
import ctypes as C
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import torch

from .qwen_compact import compress
from .qwen_equivalence import Dot, forward, pack
from .qwen_integer import Integer, coefficients, quant
from .qwen_prepacked import Matrix, Prepacked, linear, log_table

REVISION = "ad9f0ae0864d7fbcd1cd905e3c6c5b069cc8b562"
SHA = "58858233513d76b8703e72eed6ce16807b523328188e13329257fb9594462945"
PROBES = [
    ("addition", "2+3=", "5"),
    ("addition_edit", "2+5=", "7"),
    ("python", ">>> print(3 * 2)\n", "6"),
    ("python_edit", ">>> print(4 * 2)\n", "8"),
    ("two_steps", "(2+1)*2=", "6"),
    ("two_steps_edit", "(2+2)*2=", "8"),
]
CHAT = [
    ("math", "What is 17 + 25?", "42"),
    ("code", "What does Python print?\nprint(sum(range(4)))", "6"),
    (
        "story",
        "A box has 3 bags of 4 marbles. I add 2 more marbles. How many now?",
        "14",
    ),
]


def check(folder):
    for name, sha in {
        "model.safetensors": SHA,
        "config.json": "37bd455e9679d2959536270fed49d25cc7c290a64f6e52abb97c71345a9cee41",
        "tokenizer.json": "88145e3c3249adc2546ede277e9819d6e405e19072456e4b521cbc724bd60773",
        "tokenizer_config.json": "8ac8c85fb242563c2260baec0909debd69d718af6a0b3d90e6cab62b4d341cd5",
    }.items():
        with (folder / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != sha:
                raise ValueError(f"hash mismatch for {name}")
    cfg = json.loads((folder / "config.json").read_text())
    fields = (
        "hidden_size",
        "intermediate_size",
        "num_hidden_layers",
        "num_attention_heads",
        "num_key_value_heads",
        "rope_theta",
        "rms_norm_eps",
        "tie_word_embeddings",
        "vocab_size",
    )
    if tuple(cfg[k] for k in fields) != (
        1536,
        8960,
        28,
        12,
        2,
        10000,
        1e-6,
        False,
        151936,
    ):
        raise ValueError("unsupported configuration")


def load(folder, dtype):
    from transformers import AutoModelForCausalLM, AutoTokenizer

    model = AutoModelForCausalLM.from_pretrained(
        folder, local_files_only=True, dtype=dtype, attn_implementation="eager"
    ).eval()
    tokenizer = AutoTokenizer.from_pretrained(folder, local_files_only=True)
    if sum(w.numel() for w in model.parameters()) != 1777088000:
        raise ValueError("parameter count")
    return model, tokenizer


def save(folder, name, data):
    (folder / (name + ".json")).write_text(json.dumps(data, indent=2) + "\n")


def generate(model, tok, chat):
    """Greedy HF reference with left padding and explicit per-row RoPE positions."""
    tasks = CHAT if chat else PROBES
    cases = []
    for task, prompt, target in tasks:
        ids = (
            tok.apply_chat_template(
                [{"role": "user", "content": prompt}],
                tokenize=True,
                add_generation_prompt=True,
            )
            if chat
            else tok.encode(prompt)
        )
        cases.append(
            {
                "task": task,
                "prompt": prompt,
                "target": target,
                "inputs": ids,
                "generated": [],
                "eos": False,
            }
        )
    n = max(len(c["inputs"]) for c in cases)
    ids = torch.full((len(cases), n), tok.eos_token_id, dtype=torch.long)
    mask = torch.zeros_like(ids)
    for i, c in enumerate(cases):
        size = len(c["inputs"])
        ids[i, -size:] = torch.tensor(c["inputs"])
        mask[i, -size:] = 1
    cache = None
    refs = [[] for _ in cases]
    prefixes = [[] for _ in cases]
    for step in range(512 if chat else 2):
        position_ids = (mask.cumsum(1) - 1).clamp_min(0)[:, -ids.shape[1] :]
        # Keep padded queries finite in eager float32 softmax. A padding
        # query sees only itself. No real query can attend to a pad key.
        columns = torch.arange(mask.shape[1])
        rows = columns[-ids.shape[1] :, None]
        allowed = ((columns <= rows) & mask[:, None, :].bool()) | (columns == rows)
        additive = torch.zeros_like(allowed, dtype=model.dtype).masked_fill_(
            ~allowed, -torch.inf
        )
        output = model(
            ids,
            attention_mask=additive[:, None],
            position_ids=position_ids,
            past_key_values=cache,
            use_cache=True,
            logits_to_keep=1,
        )
        if not torch.isfinite(output.logits).all():
            raise ArithmeticError("nonfinite HF logits")
        cache = output.past_key_values
        ids = output.logits[:, -1].argmax(-1, keepdim=True)
        mask = torch.cat((mask, torch.ones_like(ids)), 1)
        for i, c in enumerate(cases):
            if c["eos"]:
                continue
            prefixes[i].append(c["inputs"] + c["generated"])
            refs[i].append(output.logits[i, -1].clone())
            c["generated"].append(int(ids[i, 0]))
            c["eos"] = int(ids[i, 0]) == tok.eos_token_id
        if step % 16 == 0:
            print("HF step", step + 1, flush=True)
        if all(c["eos"] for c in cases):
            break
    for c in cases:
        c["text"] = tok.decode(c["generated"])
        if not chat:
            c["first_digit_correct"] = tok.decode(c["generated"][:1]) == c["target"]
        print(c["task"], len(c["generated"]), repr(c["text"][-100:]), flush=True)
    # Restore case-major order to match the independently generated fixed-point runs.
    return (
        cases,
        [p for group in prefixes for p in group],
        torch.stack([r for group in refs for r in group]),
    )


def unpadded(model, cases):
    # Independently replay each sequence without left padding, explicit mask or cache.
    checks = []
    for case in cases:
        seq = case["inputs"] + case["generated"][:-1]
        n = len(case["generated"])
        logits = model(torch.tensor([seq]), use_cache=False, logits_to_keep=n).logits[0]
        if not torch.isfinite(logits).all():
            raise ArithmeticError("nonfinite unpadded reference")
        checks.extend(logits.argmax(-1).tolist())
    return checks


def floating(folder, threads, chat):
    model, tok = load(folder, torch.double)
    cases, prefixes, ref = generate(model, tok, chat)
    batch = pack(prefixes)
    save(folder, "reference_chat" if chat else "reference", cases)
    if chat:
        raw = json.loads((folder / "float.json").read_text())
        save(
            folder,
            "unpadded",
            {"float": unpadded(model, raw["cases"]), "chat": unpadded(model, cases)},
        )
    dense, h = forward(model, batch)
    libdir = folder / ("chat_kernel" if chat else "float_kernel")
    libdir.mkdir(exist_ok=True)
    dot = Dot(libdir, threads)
    # Qwen-specific range samples are unnecessary for this comparison.
    dot.capture = lambda x, w: None
    start = time.monotonic()

    def progress(q, k, v, mask, x, z):
        print("EML attention", dot.calls, "calls", dot.terms, "terms", flush=True)

    eml, g = forward(model, batch, dot, observe=progress)
    if not all(torch.isfinite(x).all() for x in (dense, h, ref, eml, g)):
        raise ArithmeticError("nonfinite output")
    top = dense.topk(2).values
    result = {
        "checkpoint": SHA,
        "cases": cases,
        "positions": len(batch[0]),
        "decisions": len(ref),
        "terms": dot.terms,
        "signed_seconds": time.monotonic() - start,
        "hf_tokens": ref.argmax(1).tolist(),
        "dense_tokens": dense.argmax(1).tolist(),
        "eml_tokens": eml.argmax(1).tolist(),
        "min_margin": float((top[:, 0] - top[:, 1]).min()),
        "hf_dense_max": float((ref - dense).abs().max()),
        "dense_eml_max": float((dense - eml).abs().max()),
        "layer_max": (g - h).abs().amax((1, 2)).tolist(),
    }
    if not chat:
        torch.save((dense, h), folder / "dense.pt")
    save(folder, "chat" if chat else "float", result)
    print("logits", result["dense_eml_max"], "decisions", len(ref), flush=True)


def codebook(engine):
    values = torch.arange(65536, dtype=torch.int32).short().view(torch.bfloat16)
    valid = values.abs() < 2**31
    raw = quant(values[valid])
    codes = compress(raw)
    if not torch.equal(linear(codes), raw) or not torch.equal(
        log_table()[codes], engine.encode(raw)
    ):
        raise ArithmeticError("BF16 codebook")
    lut = torch.full((65536,), -1, dtype=torch.int16)
    lut[valid] = codes.short()
    return lut.numpy()


class R1(Integer):
    head_dim = 128
    query_heads = 12
    kv_groups = 6

    def __init__(self, threads, tile=None):
        super().__init__(threads)
        p, i = C.c_void_p, C.c_int
        self.lib.dot_preencoded.argtypes = [p, p, p, p, p, i, i, i, p]
        self.lib.dot_preencoded.restype = None
        self.table = codebook(self)
        self.lookup = log_table().numpy()
        self.matrices = {}
        self.rounded = 0
        self.zero = 0
        self.weights = 0
        self.replay = None
        self.trace = []
        self.enable = False
        if tile:
            self.replay = C.CDLL(str(tile.resolve())).replay
            self.replay.argtypes = [p, p, p, i, i, p, p]
            self.replay.restype = i

    def convert(self, w):
        if w.dtype != torch.bfloat16:
            raise ValueError("expected bf16")
        bits = w.view(torch.int16).numpy().view(np.uint16)
        codes = self.table[bits]
        if codes.min() < 0:
            raise ArithmeticError("nonfinite or oversized weight")
        self.weights += codes.size
        self.zero += int(np.count_nonzero(codes == 0))
        self.rounded += int(np.count_nonzero((codes == 0) & ((bits & 32767) != 0)))
        return torch.from_numpy(codes)

    def prepare(self, model):
        for name, w in model.named_parameters():
            code = self.convert(w)
            if w.ndim == 2 and name != "model.embed_tokens.weight":
                logs = torch.from_numpy(self.lookup[code.numpy()])
                signs = (code < 8192).to(torch.int8).mul_(2).sub_(1)
                self.matrices[id(w)] = (Matrix(logs, signs, logs.amax(1)), code)
        if len(self.matrices) != 197:
            raise ValueError("missing projection")

    def project(self, p, x, key):
        w, codes = self.matrices[id(p.weight)]
        y = Prepacked.encoded_dot(self, x, w, key)
        if self.enable:
            # Only the final query position is replayed. Its preceding KV context
            # comes from the integer CPU model. Feed verified results onward.
            last = x[-1].contiguous()
            a = self.encode(last).long()
            activation = (
                (a & 0xFFFFFFFF)
                | ((last < 0).long() << 32)
                | ((last == 0).long() << 33)
            )
            rows, d = codes.shape
            frac = (
                (59 - (d - 1).bit_length() - ((w.peaks.long() + a.max()) >> 18))
                .clamp(0, 62)
                .byte()
            )
            out = torch.empty_like(y[-1])
            ticks = C.c_uint64()
            status = self.replay(
                activation.data_ptr(),
                codes.data_ptr(),
                frac.data_ptr(),
                rows,
                d,
                out.data_ptr(),
                C.byref(ticks),
            )
            if (
                status
                or not torch.equal(y[-1], out)
                or ticks.value != rows * d // 32 + 6
            ):
                raise ArithmeticError((key, status, rows, d, ticks.value))
            self.trace.append((key, rows, d, ticks.value))
            y[-1] = out
            if len(self.trace) % 35 == 0:
                print("RTL", len(self.trace), flush=True)
        return y if p.bias is None else self.op(y, quant(p.bias))


def integer(folder, threads, rtl):
    model, tok = load(folder, torch.bfloat16)
    engine = R1(threads, folder / "tile.so" if rtl else None)
    engine.prepare(model)
    print("translated", engine.weights, "rounded", engine.rounded, flush=True)
    cases = []
    predictions = []
    states = []
    for task, prompt, target in PROBES[:1] if rtl else PROBES:
        ids = tok.encode(prompt)
        new = []
        cache = {}
        for step in range(2):
            start = 0 if not step else len(ids) + len(new) - 1
            inputs = torch.tensor((ids + new)[start:])
            pos = torch.arange(start, start + len(inputs))
            vis = (pos[:, None] >= torch.arange(start + len(inputs))).byte()
            coeff = coefficients(pos, 128, 10000)
            x = quant(model.model.embed_tokens.weight[inputs])
            layers = []
            engine.enable = rtl
            for index, layer in enumerate(model.model.layers):
                x = engine.block(layer, x, coeff, vis, cache, index)
                layers.append(x[-1].clone())
            y = engine.project(
                model.lm_head,
                engine.rms(x[-1:], quant(model.model.norm.weight)),
                "head",
            )[0]
            predictions.append(y)
            states.append(torch.stack(layers))
            new.append(int(y.argmax()))
            print(task, step, new[-1], flush=True)
            if new[-1] == tok.eos_token_id:
                break
        cases.append(
            {
                "task": task,
                "inputs": ids,
                "generated": new,
                "text": tok.decode(new),
                "first_digit_correct": tok.decode(new[:1]) == target,
            }
        )
    logits = torch.stack(predictions)
    layers = torch.stack(states, 1)
    report = {
        "checkpoint": SHA,
        "parameters": engine.weights,
        "rounded_to_zero": engine.rounded,
        "zeros": engine.zero,
        "projections": len(engine.matrices),
        "cases": cases,
        "stats": engine.stats,
        "rtl_calls": len(engine.trace),
        "rtl_cycles": sum(t[3] for t in engine.trace),
        "rtl_terms": sum(t[1] * t[2] for t in engine.trace),
        "rtl_rows": sum(t[1] for t in engine.trace),
    }
    name = "rtl" if rtl else "integer"
    torch.save((logits, layers), folder / (name + ".pt"))
    save(folder, name, report)


@torch.inference_mode()
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("mode", choices=["float", "chat", "integer", "rtl"])
    parser.add_argument("--threads", type=int, default=6)
    args = parser.parse_args()
    torch.set_num_threads(args.threads)
    check(args.folder)
    if args.mode in ("float", "chat"):
        floating(args.folder, args.threads, args.mode == "chat")
    else:
        integer(args.folder, args.threads, args.mode == "rtl")


if __name__ == "__main__":
    main()

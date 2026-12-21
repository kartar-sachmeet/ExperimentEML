"""Run the cached Qwen integer graph from an offline image, without a checkpoint."""

import argparse
import ctypes as C
import hashlib
import json
import math
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import torch

from .qwen_compact import expand
from .qwen_integer import ONE, ROOT, SHA, UNIT, Integer, coefficients
from .qwen_prepacked_format import FORMAT, convert, digest, geometry, unstripe

EMBED = "model.embed_tokens.weight"
RESEARCH = ROOT / "docs/research"


def log_table():
    rom = (ROOT / "hardware/qwen_stream/mantissa.hex").read_text().splitlines()
    lut = torch.tensor([int(line, 16) for line in rom])
    return expand(torch.arange(16384), lut).int()


def linear(code):
    """Recover Q32.32 embedding rows and small vectors exactly."""
    code = code.long()
    e = (code >> 7) & 63
    mag = ((128 + (code & 127)) << (e - 8).clamp(min=0)) >> (8 - e).clamp(min=0)
    return torch.where(code >= 8192, -mag, mag)


@dataclass
class Matrix:
    logs: torch.Tensor
    signs: torch.Tensor
    peaks: torch.Tensor

    @classmethod
    def read(cls, streams, shape, lookup, keep_codes=False):
        rows, depth = shape
        geometry(rows, depth)
        logs = torch.empty(rows, depth, dtype=torch.int32)
        signs = torch.empty(rows, depth, dtype=torch.int8)
        peaks = torch.empty(rows, dtype=torch.int32)
        codes = torch.empty(rows, depth, dtype=torch.int16) if keep_codes else None
        for start in range(0, rows, 1024):
            end = min(rows, start + 1024)
            groups, beats = geometry(end - start, depth)
            data = [f.read(groups * beats * 32) for f in streams]
            code, peak = unstripe(data, end - start, depth)
            part = slice(start, end)
            logs[part].numpy()[:] = lookup.numpy()[code]
            signs[part].numpy()[:] = np.where(code >= 8192, np.int8(-1), np.int8(1))
            peaks[part].numpy()[:] = peak
            if not torch.equal(logs[part].amax(1), peaks[part]):
                raise ValueError("incorrect peak header")
            if keep_codes:
                codes[part].numpy()[:] = code
        return cls(logs, signs, peaks), codes


class Prepacked(Integer):
    def __init__(self, threads=3):
        if not 1 <= threads <= 3:
            raise ValueError("threads")
        super().__init__(threads, packed_scale=True)
        p, i = C.c_void_p, C.c_int
        self.lib.dot_preencoded.argtypes = [p, p, p, p, p, i, i, i, p]
        self.lib.rms_preencoded.argtypes = [p, p, p, p, i, i, i, i, p]
        self.lib.dot_preencoded.restype = self.lib.rms_preencoded.restype = None
        self.norm_logs = {}
        self.lookup = log_table()
        self.matrix_elements = self.norm_elements = self.groups = self.matrices = 0

    def load(self, folder):
        if self.matrices:
            raise RuntimeError("use a fresh engine to load an image")
        manifest = json.loads((folder / "manifest.json").read_text())
        if manifest["format"] != FORMAT or manifest["checkpoint"] != SHA:
            raise ValueError("wrong image")
        for name in ("channel0.bin", "channel1.bin", "vectors.bin"):
            info = manifest["files"][name]
            path = folder / name
            if path.stat().st_size != info["bytes"] or digest(path) != info["sha256"]:
                raise ValueError(name)
        tree = SimpleNamespace()
        with (
            (folder / "channel0.bin").open("rb") as low,
            (folder / "channel1.bin").open("rb") as high,
            (folder / "vectors.bin").open("rb") as vectors,
        ):
            for name, entry in sorted(manifest["tensors"].items()):
                node = tree
                *parts, attr = name.split(".")
                for part in parts:
                    node = vars(node).setdefault(part, SimpleNamespace())
                shape = entry["shape"]
                if len(shape) == 2:
                    if entry["offset"] != low.tell() or low.tell() != high.tell():
                        raise ValueError(name)
                    value, codes = Matrix.read(
                        (low, high), shape, self.lookup, name == EMBED
                    )
                    if name == EMBED:
                        self.embedding = codes
                    self.matrices += 1
                    self.matrix_elements += math.prod(shape)
                    self.groups += shape[0] // 32
                else:
                    if entry["offset"] != vectors.tell():
                        raise ValueError(name)
                    raw = np.fromfile(vectors, "<u2", shape[0])
                    if raw.size != shape[0] or raw.max() >= 16384:
                        raise ValueError(name)
                    code = torch.from_numpy(raw.astype(np.int64))
                    value = linear(code)
                    if attr == "weight":
                        # Integer.block passes a fresh quantized norm tensor on each call.
                        self.norm_logs[value.numpy().tobytes()] = self.lookup[code]
                        self.norm_elements += len(code)
                        value = value.double() / UNIT
                setattr(node, attr, value)
            if any(f.read(1) for f in (low, high, vectors)):
                raise ValueError("unexpected trailing data")
        self.layers = [getattr(tree.model.layers, str(i)) for i in range(24)]
        self.head = tree.model.embed_tokens.weight
        self.norm = (tree.model.norm.weight * UNIT).long()
        return manifest

    def dot(self, x, w, key):
        # Only dynamic attention operands may use the original ABI.
        if key not in ("qk", "pv"):
            raise ValueError("static weights require encoded_dot")
        return super().dot(x, w, key)

    def project(self, p, x, key):
        out = self.encoded_dot(x, p.weight, key)
        return self.op(out, p.bias) if hasattr(p, "bias") else out

    def encoded_dot(self, x, w, key):
        self.check(x)
        m, d = x.shape
        n, width = w.logs.shape
        if d != width or min(m, n, d) < 1 or max(m * n, m * d, n * d) >= 2**31:
            raise ValueError("matrix shape")
        for t, shape, dtype in (
            (w.logs, (n, d), torch.int32),
            (w.signs, (n, d), torch.int8),
            (w.peaks, (n,), torch.int32),
        ):
            if (
                t.shape != shape
                or t.dtype != dtype
                or not t.is_contiguous()
                or t.device.type != "cpu"
            ):
                raise ValueError("encoded matrix")
        out = torch.empty(m, n, dtype=torch.long)
        stats = (C.c_int64 * 5)()
        self.lib.dot_preencoded(
            x.data_ptr(),
            w.logs.data_ptr(),
            w.signs.data_ptr(),
            w.peaks.data_ptr(),
            out.data_ptr(),
            m,
            n,
            d,
            stats,
        )
        self.stat(key, stats, m * n * d)
        rec = self.stats[key]
        rec["weight_elements"] = rec.get("weight_elements", 0) + n * d
        return out

    def rms(self, x, w, eps=1e-6):
        self.check(x, w)
        m, d = x.shape
        if w.shape != (d,) or eps <= 0:
            raise ValueError("RMS shape")
        logs = self.norm_logs[w.numpy().tobytes()]
        out = torch.empty_like(x)
        stats = (C.c_int64 * 5)()
        self.lib.rms_preencoded(
            x.data_ptr(),
            w.data_ptr(),
            logs.data_ptr(),
            out.data_ptr(),
            m,
            d,
            round(math.log2(d) * ONE),
            round(math.log2(d * eps) * ONE),
            stats,
        )
        self.stat("rms", stats, m * d)
        return out

    def step(self, inputs, cache):
        start = cache[0][0].shape[1] if cache else 0
        pos = torch.arange(start, start + len(inputs))
        visible = (pos[:, None] >= torch.arange(start + len(inputs))).byte()
        coeff = coefficients(pos)
        x = linear(self.embedding[torch.tensor(inputs)])
        hashes = []
        for i, layer in enumerate(self.layers):
            x = self.block(layer, x, coeff, visible, cache, i)
            hashes.append(sha(x))
        logits = self.encoded_dot(self.rms(x[-1:], self.norm), self.head, "head")
        return logits, hashes


def sha(x):
    return hashlib.sha256(x.numpy().tobytes()).hexdigest()


@torch.inference_mode()
def verify(folder):
    from tokenizers import Tokenizer

    reference = json.loads((RESEARCH / "qwen_fixed.json").read_text())["rtl"]
    if reference["checkpoint"] != SHA or reference["prompt"] != "2+3=":
        raise ValueError("fixture")
    engine = Prepacked()
    manifest = engine.load(folder)
    tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
    ids = tokenizer.encode("2+3=", add_special_tokens=False).ids
    cache, steps = {}, []
    for phase, expected in zip(("prefill", "decode"), reference["steps"], strict=True):
        engine.stats.clear()
        inputs = ids if not cache else ids[-1:]
        logits, hashes = engine.step(inputs, cache)
        token = int(logits.argmax())
        terms = sum(v["terms"] for key, v in engine.stats.items() if key != "rms")
        row = {
            "phase": phase,
            "ids": ids.copy(),
            "layer_sha256": hashes,
            "logits_sha256": sha(logits),
            "token": tokenizer.decode([token]),
            "dot_terms": terms,
        }
        for key, actual in row.items():
            if actual != expected[key]:
                raise ArithmeticError((phase, key))
        if [token] != expected["comparison"]["decisions"]:
            raise ArithmeticError("argmax")
        if len(cache) != 24 or any(
            t.shape != (2, len(ids), 64) for pair in cache.values() for t in pair
        ):
            raise ArithmeticError("KV cache")
        static = [v for v in engine.stats.values() if "weight_elements" in v]
        calls = sum(v["calls"] for v in static)
        weights = sum(v["weight_elements"] for v in static)
        if calls != engine.matrices or weights != engine.matrix_elements:
            raise ArithmeticError("incomplete weight coverage")
        row.update(
            token_id=token,
            query_rows=len(inputs),
            kv_length=len(ids),
            preencoded_dots=calls,
            rms_calls=engine.stats["rms"]["calls"],
            matrix_weight_logs_avoided=weights,
            rms_weight_logs_avoided=engine.stats["rms"]["terms"],
            online_weight_logs=0,
            faults=0,
        )
        print(phase, row["logits_sha256"], token, flush=True)
        steps.append(row)
        ids.append(token)
    return {
        "checkpoint": SHA,
        "format": FORMAT,
        "files": manifest["files"],
        "prompt": "2+3=",
        "reference": "qwen_fixed.json#rtl",
        "tensors": len(manifest["tensors"]),
        "matrices": engine.matrices,
        "matrix_elements": engine.matrix_elements,
        "norm_elements": engine.norm_elements,
        "bias_elements": manifest["files"]["vectors.bin"]["bytes"] // 2
        - engine.norm_elements,
        "groups": engine.groups,
        "header_bytes": 128 * engine.groups,
        "zeros": manifest["zeros"],
        "steps": steps,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--convert", type=Path, metavar="CHECKPOINT")
    args = parser.parse_args()
    torch.set_num_threads(3)
    if args.convert:
        convert(args.convert, args.image)
    else:
        result = verify(args.image)
        (args.image / "qwen_prepacked.json").write_text(
            json.dumps(result, indent=2) + "\n"
        )

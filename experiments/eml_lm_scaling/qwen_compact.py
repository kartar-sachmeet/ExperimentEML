"""Offline, exact 14-bit transport for the BF16 checkpoint after Q32.32 rounding."""

import hashlib
import json
import sys
from pathlib import Path

import torch

from .qwen_integer import ONE, ROOT, SHA, Integer, quant


def table(engine):
    return engine.encode(torch.arange(128, 256, dtype=torch.long) << 25).long()


def compress(x):
    # Nonzero raw magnitudes have exponent 0..62. Code 0 denotes exact zero.
    frac, exponent = torch.frexp(x.abs().double())
    field = (frac * 256).long() & 127
    if (exponent > 63).any() or (exponent < 0).any():
        raise ValueError("exponent")
    code = ((x < 0).long() << 13) | (exponent.long() << 7) | field
    mantissa = field + 128
    shift = exponent.long() - 8
    recovered = (mantissa << shift.clamp(min=0)) >> (-shift).clamp(min=0)
    if not torch.equal(recovered, x.abs()):
        raise ValueError("weight needs more than eight significant bits")
    return code


def expand(code, lut):
    e = (code >> 7) & 63
    return torch.where(e == 0, -100000000, (e - 33) * ONE + lut[code & 127])


def audit(folder):
    from safetensors import safe_open

    with (folder / "model.safetensors").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("checkpoint")
    torch.set_num_threads(3)
    engine = Integer(3)
    lut = table(engine)
    (ROOT / "hardware/qwen_stream/mantissa.hex").write_text(
        "".join(f"{v:05x}\n" for v in lut.tolist())
    )
    counts = {
        "tensors": 0,
        "weights": 0,
        "zeros": 0,
        "rounded_to_zero": 0,
        "changed_codes": 0,
    }
    with safe_open(folder / "model.safetensors", framework="pt") as src:
        for name in src:
            t = src.get_tensor(name)
            if t.dtype != torch.bfloat16:
                raise TypeError(name)
            counts["tensors"] += 1
            for chunk in t.flatten().split(1 << 20):
                raw = quant(chunk)
                code = compress(raw)
                mismatch = (expand(code, lut) != engine.encode(raw)) | (
                    (code >> 13) != (raw < 0)
                )
                counts["weights"] += raw.numel()
                counts["zeros"] += int((raw == 0).sum())
                counts["rounded_to_zero"] += int(((chunk != 0) & (raw == 0)).sum())
                counts["changed_codes"] += int(mismatch.sum())
    print(counts, flush=True)
    if counts["changed_codes"]:
        raise ValueError("non-lossless encoding")
    (folder / "qwen_compact.json").write_text(
        json.dumps({"checkpoint": SHA, **counts}, indent=2) + "\n"
    )


if __name__ == "__main__":
    audit(Path(sys.argv[1]))

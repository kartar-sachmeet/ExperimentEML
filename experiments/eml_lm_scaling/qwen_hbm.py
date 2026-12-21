"""Build independent 128-row expected outputs from raw model tensors.

The RTL reads its own weights from the offline image. Only activations and
integer reference outputs are in this file.
"""

import hashlib
import json
import sys
from pathlib import Path

import torch

from .qwen_integer import SHA, Integer, quant


def fixtures(folder, image, out):
    from safetensors import safe_open

    manifest = json.loads((image / "manifest.json").read_text())
    if manifest["checkpoint"] != SHA or manifest["format"] != "qwen-q18-32x14-v1":
        raise ValueError("image identity")
    for name, info in manifest["files"].items():
        with (image / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != info["sha256"]:
                raise ValueError(name)
    checkpoint = folder / "model.safetensors"
    with checkpoint.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("checkpoint")
    records = torch.load(folder / "unseen.dots", weights_only=True, map_location="cpu")
    engine = Integer(2)
    out.mkdir(exist_ok=True, parents=True)
    meta = []
    with (
        safe_open(checkpoint, framework="pt") as src,
        (out / "cases.bin").open("wb") as f,
    ):
        for key, suffix in [("q", "self_attn.q_proj"), ("down", "mlp.down_proj")]:
            name = f"model.layers.21.{suffix}.weight"
            entry = manifest["tensors"][name]
            w = quant(src.get_tensor(name))
            m, d = w.shape
            if m != 896 or [m, d] != entry["shape"]:
                raise ValueError("shape")
            x = torch.stack(
                [a for layer, op, _, _, a, _ in records if layer == 21 and op == key]
            )
            if x.shape != (2, d):
                raise ValueError("need peak and final activations")
            expected = engine.dot(x, w, key)
            code = (
                (engine.encode(x).long() & 0xFFFFFFFF)
                | ((x < 0).long() << 32)
                | ((x == 0).long() << 33)
            )
            # Two different activations reuse the same matrix bytes.
            for i in range(2):
                for row in range(0, m, 128):
                    offset = entry["offset"] + row // 32 * (2 + d * 7 // 8) * 32
                    meta.append(
                        {"matrix": name, "activation": i, "row": row, "offset": offset}
                    )
                    for t in (
                        torch.tensor([d, offset]),
                        code[i],
                        expected[i, row : row + 128],
                    ):
                        f.write(t.numpy().astype("<i8").tobytes())
    (out / "cases.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    fixtures(*map(Path, sys.argv[1:]))

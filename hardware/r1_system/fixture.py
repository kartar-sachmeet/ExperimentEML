"""Generate a sparse read-only constant image and independent integer reference."""

import json
import sys
from pathlib import Path

import numpy as np
import torch

from experiments.eml_lm_scaling.deepseek_r1 import SHA, check, load
from experiments.eml_lm_scaling.qwen_integer import coefficients, quant
from experiments.eml_lm_scaling.r1_hbm import Reference, replay


@torch.inference_mode()
def prepare(checkpoint, image, dest):
    dest.mkdir(exist_ok=True, parents=True)
    check(checkpoint)
    model, tok = load(checkpoint, torch.bfloat16)
    ids = tok.encode("2+3=")
    manifest = json.loads((image / "manifest.json").read_text())
    assert manifest["checkpoint"] == SHA
    with (dest / "constants.bin").open("wb") as f:

        def store(addr, value):
            f.seek(addr * 8)
            f.write(np.asarray(value, dtype="<i8").tobytes())

        store(0, ids)
        for i, chunk in enumerate(model.model.embed_tokens.weight.split(512)):
            store(0x10000000 + i * 512 * 1536, quant(chunk))
        cos, sin = coefficients(torch.arange(8), 128, 10000)
        store(0x20000000, torch.stack((cos, sin), dim=1))
        entries = manifest["entries"]
        for i, layer in enumerate(model.model.layers):
            base = 0x30000000 + i * 8192
            for offset, w in [
                (0, layer.input_layernorm),
                (1536, layer.post_attention_layernorm),
            ]:
                store(base + offset, quant(w.weight))
            for offset, w in zip(
                (3072, 4608, 4864),
                (
                    layer.self_attn.q_proj,
                    layer.self_attn.k_proj,
                    layer.self_attn.v_proj,
                ),
                strict=True,
            ):
                store(base + offset, quant(w.bias))
            for op, name in [
                (3, "self_attn.q"),
                (4, "self_attn.k"),
                (5, "self_attn.v"),
                (11, "self_attn.o"),
                (14, "mlp.gate"),
                (15, "mlp.up"),
                (17, "mlp.down"),
            ]:
                store(
                    0x40000000 + i * 32 + op,
                    entries[f"model.layers.{i}.{name}_proj.weight"]["offset"],
                )
        store(0x30000000 + 28 * 8192, quant(model.model.norm.weight))
        store(0x40000000 + 27 * 32 + 20, entries["lm_head.weight"]["offset"])
    ref = Reference(4)
    ref.prepare(model)
    steps = replay(ref, model, ids[:1])
    (dest / "gold.json").write_text(json.dumps(steps))


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:]))

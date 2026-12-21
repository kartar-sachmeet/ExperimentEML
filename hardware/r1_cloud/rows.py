"""Stream raw BF16 rows using the R1 block trainer's safetensors slicing convention."""
from pathlib import Path
import sys

import torch
from safetensors import safe_open

from experiments.eml_lm_scaling.deepseek_r1 import check


def selected_rows(path, ids):
    with safe_open(path, framework="pt", device="cpu") as weights:
        table = weights.get_slice("model.embed_tokens.weight")
        rows = torch.cat([table[i:i + 1] for i in ids])
    if rows.dtype != torch.bfloat16 or rows.shape != (len(ids), 1536):
        raise ValueError("expected 1536-wide BF16 embedding rows")
    return rows.contiguous().view(torch.uint8).numpy().tobytes()


if __name__ == "__main__":
    path = Path(sys.argv[1])
    if path.name != "model.safetensors":
        raise ValueError("expected pinned model.safetensors")
    check(path.parent)
    sys.stdout.buffer.write(selected_rows(path, [151646, 692, 151649, *range(21)]))

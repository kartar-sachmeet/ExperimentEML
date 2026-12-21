"""Separate dense replay for all packed QK and probability-value product peaks."""

import hashlib
import json
import math
import sys
from pathlib import Path

import torch

from .qwen_equivalence import SHA, forward, pack, prompts


@torch.inference_mode()
def measure(folder):
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.set_num_threads(5)
    with (folder / "model.safetensors").open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("checkpoint hash mismatch")
    tok = AutoTokenizer.from_pretrained(folder, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        folder, dtype=torch.float64, attn_implementation="eager", local_files_only=True
    ).eval()
    table = []

    def observe(q, k, v, mask, x, z):
        raw = q @ k.transpose(-1, -2)
        weights = (raw / math.sqrt(q.shape[-1]) + mask).softmax(-1)
        # Every query/key pair is evaluated before masking. Audit live pairs separately.
        live = mask.isfinite().nonzero()
        allowed = (q[:, live[:, 0]] * k[:, live[:, 1]]).abs().amax((1, 2))
        all_pairs = (q.abs().amax(1) * k.abs().amax(1)).amax(1)
        pv = (weights.amax(1) * v.abs().amax(-1)).amax(1)
        table.append(
            {
                "qk": all_pairs.tolist(),
                "qk_live": allowed.tolist(),
                "pv": pv.tolist(),
                "max_abs_qk_sum": raw.abs().max().item(),
                "max_abs_residual_input": x.abs().max().item(),
                "max_norm_input_square": x.square().max().item(),
            }
        )

    peaks = {}

    def track(key, x):
        peaks[key] = max(peaks.get(key, 0.0), x.abs().max().item())

    forward(model, pack(prompts(tok)), observe=observe, track=track)
    out = {}
    for key in ["qk", "qk_live", "pv"]:
        a = torch.tensor([r[key] for r in table], dtype=torch.double)
        out[key] = {
            "heads": a.numel(),
            "over": int((a >= 128).sum()),
            "max": a.max().item(),
            "shift": int((a.max() / 64).log2().ceil().clamp_min(0)),
        }
    for key in ["max_abs_qk_sum", "max_abs_residual_input", "max_norm_input_square"]:
        out[key] = max(r[key] for r in table)
    peaks["qk_sum"] = out["max_abs_qk_sum"]
    peaks["scaled_score"] = peaks["qk_sum"] / math.sqrt(64)
    out["q8_24_if_unscaled"] = {
        k: {
            "max_abs": v,
            "over": v >= 128,
            "shift_to_64": max(0, math.ceil(math.log2(v / 64))),
        }
        for k, v in peaks.items()
    }
    print(out)
    Path("docs/research/qwen_attention_range.json").write_text(
        json.dumps(out, indent=2) + "\n"
    )


if __name__ == "__main__":
    measure(Path(sys.argv[1]))

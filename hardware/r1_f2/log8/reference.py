"""Independent two-decision integer replay from BF16, without reading HBM ports."""
import json
from pathlib import Path
import sys

import torch

from experiments.eml_lm_scaling.deepseek_r1 import check, load
from experiments.eml_lm_scaling.qwen_integer import Integer, quant
from experiments.eml_lm_scaling.r1_hbm import replay
from experiments.eml_lm_scaling.r1_q14_model import encode, kernel
from .verify import rescale


class Log8Reference(Integer):
    head_dim = 128
    query_heads = 12
    kv_groups = 6

    def __init__(self):
        super().__init__(threads=2)
        self.dots = kernel()

    def project(self, p, x, key):
        log = self.encode(x.contiguous()).long()
        peak = log.amax()
        distance = (peak-log).double()/2**18
        codes = (1+8*distance).round().clamp(1, 127).byte()
        codes += (x < 0).byte()*128
        codes[(x == 0) | (distance > 16.75)] = 0
        blocks = []
        for w in p.weight.split(1024):
            weights, scale = encode(w.float(), "Log8")
            dots = self.dots(codes, weights, "Log8")
            combined = (scale.flatten().log2()*2**18).round().long() + peak
            blocks.append(torch.from_numpy(rescale(dots.numpy(), combined.numpy())))
        y = torch.cat(blocks, dim=1)
        return self.op(y, quant(p.bias)) if p.bias is not None else y


@torch.inference_mode()
def reference(folder, output):
    check(folder)
    model, tok = load(folder, torch.bfloat16)
    ids = tok.encode("2+3=")[:1]
    if ids != [151646]:
        raise ValueError("unexpected prompt")
    steps = replay(Log8Reference(), model, ids)
    output.write_text(json.dumps(steps, indent=2)+"\n")


if __name__ == "__main__":
    reference(*map(Path, sys.argv[1:]))

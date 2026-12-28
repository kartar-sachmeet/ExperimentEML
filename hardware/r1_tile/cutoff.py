"""Local paired teacher forcing and full-scale projection trace export."""
import ctypes
import json
import math
from pathlib import Path
import sys

import numpy as np
import torch

from experiments.eml_lm_scaling import r1_q14_multi_model as multi

q = multi.q
CUTS = (112, 96, 88, 80, 72, 64, 56)


class Counter:
    def __init__(self):
        self.fn = q.compile_kernel(Path(__file__).with_suffix(".cpp")).gated
        self.fn.argtypes = [ctypes.c_void_p]*3 + [ctypes.c_int]*4
        self.fn.restype = ctypes.c_uint64

    def reset(self, cutoff):
        self.cutoff = cutoff
        self.skipped = self.total = 0

    def __call__(self, x, w, fmt):
        w = w.codes
        q.check_bytes(x)
        q.check_bytes(w)
        m, k = x.shape
        n = len(w)
        if fmt != "Log8" or w.shape[1] != k or k % 32 or self.cutoff not in CUTS:
            raise ValueError("expected packed Log8 and whole SIMD blocks")
        out = torch.empty(m, n, dtype=torch.int32)
        self.skipped += self.fn(x.data_ptr(), w.data_ptr(), out.data_ptr(), m, n, k, self.cutoff)
        self.total += m*n*k
        return out


@torch.inference_mode()
def run(folder, output, expected):
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(folder, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        folder, local_files_only=True, dtype=torch.float32, attn_implementation="eager")
    layers = multi.prepare(model, expected)
    bos = model.config.bos_token_id
    docs, ids = q.pinned_corpus(multi.OpeningTokenizer(tok, tok.bos_token_id if bos is None else bos))
    ids = ids[[0, 48]]
    report = dict(model=type(model).__name__, checkpoint=multi.digest(folder/"model.safetensors"),
                  ids=ids.tolist(), projections=expected, targets=256, runs=[])
    cache = {}
    counter = Counter()
    if expected == 197:
        def capture(layer, args):
            x = args[0].reshape(-1, args[0].size(-1))[:32]
            rows = torch.cat([x, layer.weight[:512]])
            np.save(output.with_suffix(".npy"), (rows / rows.abs().amax(1, keepdim=True))[:, :16].numpy())
        hook = model.model.layers[14].mlp.down_proj.register_forward_pre_hook(capture)
    baseline = q.kernel()
    for cut in (None, *CUTS):
        counter.reset(cut)
        scores = q.evaluate(model, layers, ids, "Log8-Q14", counter if cut else baseline,
                            None, cache, multi.causal_logits)
        if cut is None and expected == 197:
            hook.remove()
        nll = sum(s["loss"] for s in scores)/256
        total = 256*sum(layer.weight.numel() for layer in layers)
        if cut and counter.total != total:
            raise RuntimeError("product count mismatch")
        row = dict(cut=cut, nll=nll, ppl=math.exp(nll), total=total,
                   gated=counter.skipped, fraction=counter.skipped/total)
        report["runs"].append(row)
        print(row, flush=True)
        output.write_text(json.dumps(report, indent=2)+"\n")


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]))

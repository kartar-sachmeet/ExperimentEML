"""Offline DeepSeek projection comparison against the local Log8 and INT8 PEs."""
import argparse
import ctypes
import json
from pathlib import Path
import resource
import subprocess
import tempfile
import time

import torch

from . import r1_log_expanded as study

pilot = study.pilot
WORK = Path.home()/".local/share/r1-direct32/20261219-q14"
CPP = Path(__file__).with_name("r1_q14_kernel.cpp")
RTL = pilot.ROOT/"hardware/r1_local/pe.sv"
MODES = ("BF16", "INT8", "INT8-Q14", "Log8", "Log8-Q14")


def ready():
    while int(Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0]) < 10*1024**2:
        time.sleep(5)


def kernel():
    with tempfile.TemporaryDirectory() as d:
        lib = Path(d)/"dots.so"
        subprocess.run(["g++", "-std=c++17", "-O3", "-mavx2", "-fopenmp",
                        "-shared", "-fPIC", str(CPP), "-o", str(lib)], check=True)
        fn = ctypes.CDLL(str(lib)).project_bytes
    fn.argtypes = [ctypes.c_void_p]*3 + [ctypes.c_int]*4
    fn.restype = None

    def dots(x, w, mode):
        if mode not in ("INT8", "Log8") or any(
            t.device.type != "cpu" or t.dtype != torch.uint8 or t.ndim != 2
            or not t.is_contiguous() for t in (x, w)
        ):
            raise ValueError("expected contiguous CPU byte matrices")
        m, k = x.shape
        n = len(w)
        if k != w.size(1) or not 0 < k <= 8960 or not 0 < max(m, n) <= 4096:
            raise ValueError("projection block shape")
        out = torch.empty(m, n, dtype=torch.int32)
        fn(x.data_ptr(), w.data_ptr(), out.data_ptr(), m, n, k, mode == "Log8")
        return out

    return dots


def encode(x, mode):
    scale = x.abs().amax(-1, keepdim=True)
    scale.masked_fill_(scale == 0, 1)
    y = x / scale
    if mode == "INT8":
        return y.mul_(128).round_().clamp_(-128, 127).to(torch.int8).view(torch.uint8), scale
    a = y.abs()
    code = a.clamp_min(2**-16).log2_().mul_(-8).add_(1).round_().clamp_(1, 127)
    code.add_((y < 0).byte()*128).masked_fill_(a < 2**-16.75, 0)
    return code.byte(), scale


def project(layer, x, mode, dots):
    if not mode.endswith("-Q14"):
        return study.linear_rows(layer, study.decode(x, mode), mode)
    fmt = mode.split("-")[0]
    u, sx = encode(x.reshape(-1, x.size(-1)).contiguous(), fmt)
    out = x.new_empty(len(u), layer.out_features)
    for start in range(0, layer.out_features, 1024):
        s = slice(start, start+1024)
        v, sw = encode(layer.weight[s].float(), fmt)
        block = dots(u, v, fmt).float().mul_(1/16384).mul_(sx).mul_(sw.T)
        if layer.bias is not None:
            block.add_(layer.bias[s].float())
        out[:, s] = block
    return out.view(*x.shape[:-1], layer.out_features)


def evaluate(model, layers, ids, mode, dots, gold):
    calls = []

    def forward(layer, x):
        calls.append(layer)
        return project(layer, x, mode, dots)

    for layer in layers:
        layer.forward = lambda x, p=layer: forward(p, x)
    emb = model.model.embed_tokens(ids[:, :-1]).float()
    pos = torch.arange(emb.size(1))[None]
    mask = torch.full((emb.size(1),)*2, -torch.inf).triu_(1)
    states = model.model(inputs_embeds=emb, attention_mask=mask[None, None],
                         position_ids=pos, use_cache=False).last_hidden_state
    logits = model.lm_head(states)
    if len(calls) != len(layers) or set(calls) != set(layers):
        raise RuntimeError("incomplete projection coverage")
    rows = []
    for i, row in enumerate(logits):
        score, pred = study.measure(row, ids[i, 1:], None if gold is None else torch.tensor(gold[i]))
        rows.append(dict(**score, pred=pred.tolist()))
    return rows


@torch.inference_mode()
def run(folder, pairs):
    ready()
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    dots = kernel()
    pilot.r1.check(folder)
    model, tok = pilot.r1.load(folder, torch.bfloat16)
    docs, ids = study.corpus(tok, False)
    layers = [p for p in model.modules() if isinstance(p, torch.nn.Linear)]
    if len(layers) != 197 or model.lm_head not in layers or any(
            p.weight.device.type != "cpu" or p.weight.dtype != torch.bfloat16 for p in layers):
        raise ValueError("projection layout")
    files = [Path(__file__), CPP, RTL, Path(study.__file__), Path(pilot.__file__), Path(pilot.r1.__file__)]
    plan = dict(checkpoint=pilot.r1.SHA, torch=str(torch.__version__),
                sources={f.name: study.digest(f.read_bytes()) for f in files},
                projections=len(layers), weights=sum(p.weight.numel() for p in layers))
    WORK.mkdir(parents=True, exist_ok=True)
    path = WORK/"progress.json"
    state = json.loads(path.read_text()) if path.exists() else dict(plan=plan, batches={})
    if plan != state["plan"]:
        raise ValueError("incompatible resume")
    for i in range(pairs):
        indices = [i, 48+i]
        batch = state["batches"].setdefault(str(i), dict(docs=[docs[j] for j in indices], runs={}))
        if batch["docs"] != [docs[j] for j in indices]:
            raise ValueError("prefix mismatch")
        runs = batch["runs"]
        for mode in MODES:
            if mode in runs:
                continue
            ready()
            print("starting", i, mode, flush=True)
            gold = None if mode == "BF16" else [r["pred"] for r in runs["BF16"]["rows"]]
            start = time.monotonic()
            rows = evaluate(model, layers, ids[indices], mode, dots, gold)
            seconds = time.monotonic()-start
            runs[mode] = dict(rows=rows, seconds=seconds,
                              peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            study.save(path, state)
            print(i, mode, seconds, sum(r["loss"] for r in rows)/256, runs[mode]["peak_kib"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--pairs", type=int, choices=range(1, 17), default=1)
    args = parser.parse_args()
    run(args.folder, args.pairs)

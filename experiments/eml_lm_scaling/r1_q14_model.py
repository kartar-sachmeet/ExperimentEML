"""Offline causal LM projection comparison against the local Log8 and INT8 PEs."""
import argparse
import ctypes
from contextlib import ExitStack
from unittest.mock import patch
from dataclasses import dataclass
import json
from pathlib import Path
import resource
import subprocess
import tempfile
import time

import torch

from . import r1_log_expanded as study

pilot = study.pilot
WORK = Path.home()/".local/share/r1-direct32/q14-avx2"
CPP = Path(__file__).with_name("r1_q14_kernel.cpp")
RTL = pilot.ROOT/"hardware/r1_local/pe.sv"
MODES = ("BF16", "INT8", "INT8-Q14", "Log8", "Log8-Q14")


def ready():
    while int(Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0]) < 10*1024**2:
        time.sleep(5)


@dataclass(frozen=True)
class PackedWeights:
    codes: torch.Tensor
    mode: str


def check_bytes(t):
    if (t.device.type != "cpu" or t.dtype != torch.uint8 or t.ndim != 2
            or not t.is_contiguous()):
        raise ValueError("expected contiguous CPU byte matrices")


def pack_weights(w, mode):
    """Snapshot encoded rows. INT8 already has the native SIMD layout."""
    check_bytes(w)
    if mode == "INT8":
        return PackedWeights(w.clone(), mode)
    if mode != "Log8":
        raise ValueError(mode)
    return PackedWeights(((w-1) & 127) | (w & 128), mode)


def compile_kernel(source):
    with tempfile.TemporaryDirectory() as d:
        lib = Path(d)/"dots.so"
        subprocess.run(["g++", "-std=c++17", "-O3", "-mavx2", "-fopenmp",
                        "-shared", "-fPIC", str(source), "-o", str(lib)], check=True)
        return ctypes.CDLL(str(lib))


def kernel():
    lib = compile_kernel(CPP)
    fn, packed = lib.project_bytes, lib.project_log_packed
    packed.argtypes = [ctypes.c_void_p]*3 + [ctypes.c_int]*3
    fn.argtypes = packed.argtypes + [ctypes.c_int]
    fn.restype = packed.restype = None

    def dots(x, w, mode):
        if mode not in ("INT8", "Log8"):
            raise ValueError(mode)
        prepacked = isinstance(w, PackedWeights)
        if prepacked:
            if w.mode != mode:
                raise ValueError("packed weight format mismatch")
            w = w.codes
        check_bytes(x)
        check_bytes(w)
        m, k = x.shape
        n = len(w)
        if k != w.size(1) or max(m, n, k) >= 2**31:
            raise ValueError("projection block shape")
        if not (m and n and k):
            return torch.zeros(m, n, dtype=torch.int32)
        out = torch.empty(m, n, dtype=torch.int32)
        args = x.data_ptr(), w.data_ptr(), out.data_ptr(), m, n, k
        if prepacked and mode == "Log8":
            packed(*args)
        else:
            fn(*args, mode == "Log8")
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


def project(layer, x, mode, dots, cache=None):
    """Pass a shared dict for frozen inference. Clear it if weights change."""
    if not mode.endswith("-Q14"):
        return study.linear_rows(layer, study.decode(x, mode), mode)
    fmt = mode.split("-")[0]
    u, sx = encode(x.reshape(-1, x.size(-1)).contiguous(), fmt)
    out = x.new_empty(len(u), layer.out_features)
    for start in range(0, layer.out_features, 1024):
        s = slice(start, start+1024)
        key = (layer, fmt, start)
        if cache is None:
            v, sw = encode(layer.weight[s].float(), fmt)
        else:
            if key not in cache:
                codes, scale = encode(layer.weight[s].detach().float(), fmt)
                cache[key] = pack_weights(codes, fmt), scale
            v, sw = cache[key]
        block = dots(u, v, fmt).float().mul_(1/16384).mul_(sx).mul_(sw.T)
        if layer.bias is not None:
            block.add_(layer.bias[s].float())
        out[:, s] = block
    return out.view(*x.shape[:-1], layer.out_features)


def deepseek_logits(model, inputs):
    emb = model.model.embed_tokens(inputs).float()
    pos = torch.arange(emb.size(1))[None]
    mask = torch.full((emb.size(1),)*2, -torch.inf).triu_(1)
    states = model.model(inputs_embeds=emb, attention_mask=mask[None, None],
                         position_ids=pos, use_cache=False).last_hidden_state
    return model.lm_head(states)


def evaluate(model, layers, ids, mode, dots, gold, cache=None, logits_fn=deepseek_logits):
    calls = []

    def forward(layer, x):
        calls.append(layer)
        return project(layer, x, mode, dots, cache)

    with ExitStack() as stack:
        for layer in layers:
            stack.enter_context(patch.object(layer, "forward", lambda x, p=layer: forward(p, x)))
        logits = logits_fn(model, ids[:, :-1])
    if len(calls) != len(layers) or set(calls) != set(layers):
        raise RuntimeError("incomplete projection coverage")
    if logits.shape[:2] != ids[:, :-1].shape:
        raise RuntimeError("incomplete logits")
    rows = []
    for i, row in enumerate(logits):
        score, pred = study.measure(row, ids[i, 1:], None if gold is None else torch.tensor(gold[i]))
        rows.append(dict(**score, pred=pred.tolist()))
    return rows


def pinned_corpus(tok):
    """Read the original Python prefixes even when the worktree has changed."""
    root = pilot.ROOT
    with tempfile.TemporaryDirectory() as tmp:
        archive = subprocess.check_output(
            ["git", "archive", study.COMMIT, "eml"], cwd=root)
        subprocess.run(["tar", "-x", "-C", tmp], input=archive, check=True)
        try:
            pilot.ROOT = Path(tmp)
            return study.corpus(tok, False)
        finally:
            pilot.ROOT = root


@torch.inference_mode()
def run(folder, pairs=None):
    ready()
    torch.set_num_interop_threads(1)
    dots = kernel()
    pilot.r1.check(folder)
    model, tok = pilot.r1.load(folder, torch.bfloat16)
    docs, ids = pinned_corpus(tok)
    layers = [p for p in model.modules() if isinstance(p, torch.nn.Linear)]
    if len(layers) != 197 or model.lm_head not in layers or any(
            p.weight.device.type != "cpu" or p.weight.dtype != torch.bfloat16 for p in layers):
        raise ValueError("projection layout")
    files = [Path(__file__), CPP, RTL, Path(study.__file__), Path(pilot.__file__), Path(pilot.r1.__file__)]
    plan = dict(checkpoint=pilot.r1.SHA, torch=str(torch.__version__),
                sources={f.name: study.digest(f.read_bytes()) for f in files},
                projections=len(layers), weights=sum(p.weight.numel() for p in layers))
    WORK.mkdir(parents=True, exist_ok=True)
    if pairs is None:
        groups = [list(range(i, i+8)) for i in range(0, len(docs), 8)]
        modes = ("BF16", "INT8-Q14", "Log8-Q14")
        plan.update(docs=docs, threads=torch.get_num_threads(), batch_size=8)
        path = WORK/"full.json"
    else:
        groups = [[i, 48+i] for i in range(pairs)]
        modes = MODES
        path = WORK/"progress.json"
    run_batches(model, layers, docs, ids, dots, plan, groups, modes, path)


def run_batches(model, layers, docs, ids, dots, plan, groups, modes, path,
                logits_fn=deepseek_logits):
    state = json.loads(path.read_text()) if path.exists() else dict(plan=plan, batches={})
    if plan != state["plan"]:
        raise ValueError("incompatible resume")
    cache = {} if len(groups) > 1 else None
    for i, indices in enumerate(groups):
        batch = state["batches"].setdefault(str(i), dict(docs=[docs[j] for j in indices], runs={}))
        if batch["docs"] != [docs[j] for j in indices]:
            raise ValueError("prefix mismatch")
        runs = batch["runs"]
        for mode in modes:
            if mode in runs:
                continue
            ready()
            print("starting", i, mode, flush=True)
            gold = None if mode == "BF16" else [r["pred"] for r in runs["BF16"]["rows"]]
            start = time.monotonic()
            rows = evaluate(model, layers, ids[indices], mode, dots, gold, cache, logits_fn)
            seconds = time.monotonic()-start
            runs[mode] = dict(rows=rows, seconds=seconds,
                              peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            study.save(path, state)
            nll = sum(r["loss"] for r in rows) / (len(indices) * (ids.size(1) - 1))
            print(i, mode, seconds, nll, runs[mode]["peak_kib"], flush=True)
    return state


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--full", action="store_true", help="score all 64 documents in three modes")
    group.add_argument("--pairs", type=int, choices=range(1, 17), default=1)
    args = parser.parse_args()
    run(args.folder, None if args.full else args.pairs)

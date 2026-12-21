"""Local CPU projection SGD. Run as python -m hardware.r1_training.bench."""

import ctypes as ct
import hashlib
import json
import os
import platform
import subprocess
import tempfile
from pathlib import Path
from statistics import median
from time import perf_counter_ns

import numpy as np

HERE = Path(__file__).resolve().parent
MODEL = Path("/tmp/eml-r1/model.safetensors")
IDS = [
    151646,
    151644,
    3838,
    374,
    220,
    16,
    22,
    488,
    220,
    17,
    20,
    30,
    151645,
    151648,
    198,
    40,
]
FLAGS = "-std=c++17 -Ofast -march=native -fopenmp-simd -shared -fPIC"
MODES = ("dense", "eml", "blas")
LR = 0.01
STEPS = 9
TOL = 1e-4


def build():
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        so = Path(tmp) / "kernel.so"
        subprocess.run(
            ["g++", *FLAGS.split(), HERE / "kernel.cpp", "-o", so],
            env=dict(os.environ, TMPDIR=tmp),
            check=True,
        )
        lib = ct.CDLL(str(so))
    arr = np.ctypeslib.ndpointer(np.float32, flags=("C_CONTIGUOUS", "ALIGNED"))
    lib.encode.argtypes = [ct.c_int, arr, arr]
    lib.contract.argtypes = [ct.c_int] * 5 + [arr] * 5
    lib.encode.restype = lib.contract.restype = None
    return lib


def inputs(hashes):
    with MODEL.open("rb") as fp:
        header = json.loads(fp.read(int.from_bytes(fp.read(8), "little")))
        base = fp.tell()

    def read(key, rows=None):
        info = header[key]
        if info["dtype"] != "BF16":
            raise ValueError(key)
        raw = np.memmap(
            MODEL, "<u2", "r", base + info["data_offsets"][0], tuple(info["shape"])
        )
        if rows is not None:
            raw = raw[rows]
        hashes[key] = hashlib.sha256(raw).hexdigest()
        return (raw.astype("<u4") << 16).view("<f4")

    x = read("model.embed_tokens.weight", IDS)
    x /= np.sqrt((x * x).mean(axis=1, keepdims=True) + 1e-6)
    x *= read("model.layers.0.input_layernorm.weight")
    rng = np.random.default_rng(42)
    for name in "qkv":
        key = f"model.layers.0.self_attn.{name}_proj"
        w = read(key + ".weight")
        bias = read(key + ".bias")
        target = rng.standard_normal((len(x), len(w)), dtype=np.float32)
        yield key, x, w, bias, target


def step(lib, mode, x, w, bias, target):
    """Update W in place. Return pre-update values and phase wall times."""
    if mode not in MODES:
        raise ValueError(mode)
    m, k = x.shape
    n = len(w)
    if w.shape != (n, k) or bias.shape != (n,) or target.shape != (m, n):
        raise ValueError("inconsistent shapes")

    def logs(a):
        if mode != "eml":
            return a  # unused in dense specialization
        out = np.empty_like(a)
        lib.encode(a.size, a, out)
        return out

    start = perf_counter_ns()
    lx, lw = logs(x), logs(w)
    if mode == "blas":
        y = x @ w.T
    else:
        y = np.empty((m, n), np.float32)
        lib.contract(mode == "eml", 0, m, n, k, x, w, lx, lw, y)
    y += bias
    forward = perf_counter_ns()
    residual = y - target
    loss = float(np.sum(residual**2)) / (2 * m)
    g = residual / m
    lg = logs(g)
    prepared = perf_counter_ns()
    if mode == "blas":
        dx = g @ w
    else:
        dx = np.empty_like(x)
        lib.contract(mode == "eml", 1, m, n, k, g, w, lg, lw, dx)
    input_grad = perf_counter_ns()
    if mode == "blas":
        dw = g.T @ x
    else:
        dw = np.empty_like(w)
        lib.contract(mode == "eml", 2, n, m, k, g, x, lg, lx, dw)
    weight_grad = perf_counter_ns()
    w -= LR * dw
    end = perf_counter_ns()
    return (y, dx, dw, loss), {
        "forward": forward - start,
        "loss_and_g": prepared - forward,
        "dx": input_grad - prepared,
        "dw": weight_grad - input_grad,
        "backward": weight_grad - prepared,
        "update": end - weight_grad,
        "step": end - start,
    }


def reference(x, w, bias, target):
    x, w = x.astype(float), w.astype(float)
    y = x @ w.T + bias
    residual = y - target
    g = residual / len(x)
    dw = g.T @ x
    return y, g @ w, dw, np.sum(residual**2) / (2 * len(x)), w - LR * dw


def check(values, expected):
    errors = {}
    for key, a, b in zip(
        ("y", "dx", "dw", "loss", "w_after"), values, expected, strict=True
    ):
        diff = np.asarray(a, float) - b
        rel = float(np.linalg.norm(diff) / max(np.linalg.norm(b), 1e-30))
        if not rel <= TOL:
            raise ArithmeticError((key, rel))
        errors[key] = {"relative_l2": rel, "max_abs": float(np.max(np.abs(diff)))}
    return errors


def benchmark(lib, x, w, bias, target):
    weights = {mode: w.copy() for mode in MODES}
    runs = {mode: {"loss": [], "samples_ms": []} for mode in MODES}
    for mode in MODES:
        step(lib, mode, x, w.copy(), bias, target)
    ref_w = w
    for i in range(STEPS):
        offset = i % len(MODES)
        outputs = {}
        for mode in MODES[offset:] + MODES[:offset]:
            result, ns = step(lib, mode, x, weights[mode], bias, target)
            outputs[mode] = (*result, weights[mode])
            runs[mode]["loss"].append(result[-1])
            runs[mode]["samples_ms"].append({k: v / 1e6 for k, v in ns.items()})
        ref = reference(x, ref_w, bias, target)
        ref_w = ref[-1]
        for mode in MODES:
            errors = check(outputs[mode], ref)
            worst = runs[mode].setdefault("worst_vs_fp64", {})
            for name, metrics in errors.items():
                worst[name] = {
                    k: max(v, worst.get(name, {}).get(k, 0)) for k, v in metrics.items()
                }
        del outputs
    for run in runs.values():
        samples = run["samples_ms"]
        run["median_ms"] = {k: median(s[k] for s in samples) for k in samples[0]}
        if run["loss"][-1] >= run["loss"][0]:
            raise ArithmeticError("loss did not decrease")
    return {
        "weight_shape": w.shape,
        "runs": runs,
        "eml_over_dense": {
            k: runs["eml"]["median_ms"][k] / v
            for k, v in runs["dense"]["median_ms"].items()
        },
    }


def main():
    if os.getenv("OPENBLAS_NUM_THREADS") != "1":
        raise RuntimeError("Set OPENBLAS_NUM_THREADS=1 before starting Python")
    lib = build()
    hashes = {}
    report = {
        "model": str(MODEL),
        "bf16_sha256": hashes,
        "token_ids": IDS,
        "cpu": next(
            line.split(":")[1].strip()
            for line in Path("/proc/cpuinfo").read_text().splitlines()
            if line.startswith("model name")
        ),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "compiler": subprocess.check_output(
            ["g++", "--version"], text=True
        ).splitlines()[0],
        "flags": FLAGS,
        "threads": 1,
        "warmups": 1,
        "steps": STEPS,
        "lr": LR,
        "target_seed": 42,
        "tolerance": TOL,
        "projections": {},
    }
    for key, *args in inputs(hashes):
        row = report["projections"][key] = benchmark(lib, *args)
        print(key, {mode: run["median_ms"] for mode, run in row["runs"].items()})
    path = HERE.parents[1] / "docs/research/r1_training.json"
    path.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()

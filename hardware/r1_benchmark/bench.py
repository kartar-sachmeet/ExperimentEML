import ctypes as ct
import hashlib
import json
import os
import statistics
import sys
import time
from pathlib import Path

os.environ.update(
    OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MESA_SHADER_CACHE_DISABLE="true"
)
import numpy as np

here = Path(__file__).resolve().parent
dest = Path(
    os.environ.get("R1_RESULT", here.parents[1] / "docs/research/r1_packed.json")
)
model = Path(os.environ.get("R1_MODEL", "/tmp/eml-r1")) / "model.safetensors"
fp = model.open("rb")
header = json.loads(fp.read(int.from_bytes(fp.read(8), "little")))
base = fp.tell()
ids = [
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
hashes = {}


def load(name, rows=None):
    key = "model." + ("" if rows else "layers.0.") + name
    info = header[key]
    assert info["dtype"] == "BF16"
    w = np.memmap(
        model, "<u2", "r", base + info["data_offsets"][0], tuple(info["shape"])
    )
    if rows:
        w = w[rows]
    hashes[key] = hashlib.sha256(w).hexdigest()
    return (w.astype("<u4") << 16).view("<f4")


def norm(x, name):
    return x / np.sqrt((x * x).mean(1, keepdims=True) + 1e-6) * load(name + ".weight")


def attention(x):
    def heads(name):
        a = "self_attn." + name + "_proj."
        return (
            (x @ load(a + "weight").T + load(a + "bias"))
            .reshape(len(x), -1, 128)
            .transpose(1, 0, 2)
        )

    angles = np.outer(np.arange(len(x)), 10000.0 ** (-np.arange(64) / 64))
    theta = np.tile(angles, (1, 2)).astype("f")

    def rotate(z):
        return z * np.cos(theta) + np.concatenate(
            (-z[:, :, 64:], z[:, :, :64]), 2
        ) * np.sin(theta)

    q = rotate(heads("q"))
    k = rotate(heads("k")).repeat(6, 0)
    v = heads("v").repeat(6, 0)
    s = (q @ k.transpose(0, 2, 1)) / 128**0.5
    s[:, *np.triu_indices(len(x), 1)] = -np.inf
    p = np.exp(s - s.max(2, keepdims=True))
    return ((p / p.sum(2, keepdims=True)) @ v).transpose(1, 0, 2).reshape(x.shape)


def measure(call, modes):
    samples = {mode: [] for mode in modes}
    for i in range(33):
        for mode in modes[i % len(modes) :] + modes[: i % len(modes)]:
            t = time.perf_counter_ns()
            call(mode)
            elapsed = (time.perf_counter_ns() - t) / 1e6
            if i >= 6:
                samples[mode].append(elapsed)
    return {m: {"ms": s, "median_ms": statistics.median(s)} for m, s in samples.items()}


def check(y, ref):
    diff = y - ref
    err = np.linalg.norm(diff) / np.linalg.norm(ref)
    assert np.isfinite(y).all() and err < 1e-4, err
    return {"relative_l2": float(err), "max_abs": float(abs(diff).max())}


cpu = ct.CDLL(str(here / "cpu.so"))
P = ct.c_void_p
cpu.run.argtypes = [ct.c_int] * 4 + [P] * 5
cpu.prepare.argtypes = [ct.c_int, P, P]
cpu.run.restype = cpu.prepare.restype = None
gpu = None
result = {
    "model": "deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B",
    "token_ids": ids,
    "bf16_sha256": hashes,
    "threads": 1,
    "precision": "FP32",
    "cpu": next(
        l.split(":")[1].strip()
        for l in Path("/proc/cpuinfo").read_text().splitlines()
        if l.startswith("model name")
    ),
    "numpy": np.__version__,
    "gpu": "not requested",
    "cases": [],
}
if "--gpu" in sys.argv:
    gpu = ct.CDLL(str(here / "gpu.so"))
    gpu.init.restype = ct.c_char_p
    result["gpu"] = gpu.init().decode()
    if result["gpu"].startswith("error"):
        raise RuntimeError(result["gpu"])
    else:
        gpu.dispatch.argtypes = [ct.c_int] * 4 + [P]
        gpu.dispatch.restype = ct.c_int
    print(result["gpu"], flush=True)


def bench(name, inputs):
    w = load(name + ".weight")
    logs = np.empty_like(w)
    prep = measure(
        lambda _: cpu.prepare(w.size, w.ctypes.data, logs.ctypes.data), ["log"]
    )["log"]
    for x in (inputs[-1:], inputs):
        bench_case(name, x, w, logs, prep)


def bench_case(name, x, w, logs, prep):
    n, k = w.shape
    x = np.ascontiguousarray(x)
    m = len(x)
    assert m in (1, 16) and k == 1536 and n in (256, 1536, 8960)
    ref = x.astype("d") @ w.astype("d").T
    modes = ["dense", "online", "cached", "blas"]
    ys = {mode: np.empty((m, n), "f") for mode in modes}
    scratch = np.empty_like(x)
    args = [a.ctypes.data for a in (x, w, logs, scratch)]

    def call(mode):
        cpu.run(modes.index(mode), m, n, k, *args, ys[mode].ctypes.data)

    stats = measure(call, modes)
    for mode in modes:
        stats[mode].update(check(ys[mode], ref))
    case = {
        "layer": 0,
        "name": name,
        "m": m,
        "n": n,
        "k": k,
        "cpu": stats,
        "weight_log_cpu": prep,
    }
    if gpu:
        data = np.concatenate(
            [
                w.ravel(),
                logs.ravel(),
                (w.view("<u4").ravel() >> 16).astype("<u2").view("<f4"),
                x.ravel(),
                scratch.ravel(),
                ys["dense"].ravel(),
            ]
        )

        def dispatch(i):
            if gpu.dispatch(i, m, n, k, data.ctypes.data):
                raise RuntimeError("Vulkan dispatch failed")

        dispatch(-1)
        gpu_modes = modes[:3] + ["dense_bf16", "online_bf16"]
        case["gpu"] = measure(lambda mode: dispatch(gpu_modes.index(mode)), gpu_modes)
        for i, mode in enumerate(gpu_modes):
            dispatch(i + len(gpu_modes))
            case["gpu"][mode].update(check(data[-m * n :].reshape(m, n), ref))
    result["cases"].append(case)
    print(name, m, [round(v["median_ms"], 3) for v in stats.values()], flush=True)
    time.sleep(0.1)


emb = load("embed_tokens.weight", ids)
x = norm(emb, "input_layernorm")
for name in ("self_attn.q_proj", "self_attn.k_proj"):
    bench(name, x)
post = norm(
    emb + attention(x) @ load("self_attn.o_proj.weight").T, "post_attention_layernorm"
)
bench("mlp.gate_proj", post)
dest.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")

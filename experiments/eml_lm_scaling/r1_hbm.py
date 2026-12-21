"""R1-Distill-Qwen: striped HBM projections and RTL arithmetic under host control."""

import argparse
import hashlib
import json
import struct
import subprocess
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path

import numpy as np
import torch

from .deepseek_r1 import R1, SHA, check, load
from .qwen_hbm_evidence import require
from .qwen_integer import Integer, coefficients, quant
from .qwen_prepacked_format import digest, stripe, unstripe


def fingerprint(x):
    return hashlib.sha256(x.contiguous().numpy().tobytes()).hexdigest()


def write_image(folder, model, engine):
    folder.mkdir(parents=True, exist_ok=True)
    entries = {}
    with (
        (folder / "channel0.bin").open("wb") as low,
        (folder / "channel1.bin").open("wb") as high,
    ):
        for name, w in model.named_parameters():
            if id(w) not in engine.matrices:
                continue
            matrix, codes = engine.matrices[id(w)]
            entries[name] = {"shape": list(codes.shape), "offset": low.tell()}
            for start in range(0, len(codes), 1024):
                code = codes[start : start + 1024].numpy()
                peaks = matrix.peaks[start : start + 1024].numpy()
                halves = stripe(code, peaks)
                decoded, maximum = unstripe(halves, *code.shape)
                require(
                    np.array_equal(code, decoded) and np.array_equal(peaks, maximum),
                    "stripe",
                )
                low.write(halves[0])
                high.write(halves[1])
    files = {}
    for p in (folder / "channel0.bin", folder / "channel1.bin"):
        files[p.name] = {"bytes": p.stat().st_size, "sha256": digest(p)}
    manifest = {"checkpoint": SHA, "files": files, "entries": entries}
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2))
    return manifest


class Reference(R1):
    def project(self, p, x, key):
        y = super().project(p, x, key)
        self.projections.append([key, list(y.shape), fingerprint(y)])
        return y


def replay(engine, model, ids):
    cache = {}
    steps = []
    for step in range(2):
        engine.projections = []
        engine.metrics = np.zeros(6, dtype=np.int64)
        start = 0 if not step else len(ids) - 1
        pos = torch.arange(start, len(ids))
        visible = (pos[:, None] >= torch.arange(len(ids))).byte()
        coeff = coefficients(pos, 128, 10000)
        x = quant(model.model.embed_tokens.weight[torch.tensor(ids[start:])])
        layers = []
        for i, layer in enumerate(model.model.layers):
            x = engine.block(layer, x, coeff, visible, cache, i)
            layers.append(fingerprint(x))
            print("layer", step, i + 1, engine.metrics.tolist(), flush=True)
        y = engine.project(
            model.lm_head, engine.rms(x[-1:], quant(model.model.norm.weight)), "head"
        )
        token = int(y.argmax())
        ids.append(token)
        steps.append(
            {
                "token": token,
                "logits": fingerprint(y),
                "layers": layers,
                "cache": [[fingerprint(v) for v in cache[i]] for i in range(28)],
                "projections": engine.projections,
                "metrics": engine.metrics.tolist(),
            }
        )
        print("decision", step, token, flush=True)
    return steps


def prepare(model, tok, image):
    ref = Reference(5)
    ref.prepare(model)
    manifest = write_image(image, model, ref)
    print(manifest["files"], flush=True)
    result = replay(ref, model, tok.encode("2+3="))
    (image / "reference.json").write_text(json.dumps(result))


def issue(proc, offset, rows, vector):
    d = len(vector)
    require(rows > 0 and rows % 128 == 0 and d in (1536, 8960), "geometry")
    proc.stdin.write(struct.pack("<QQQQ", d, offset, rows, 1))
    proc.stdin.write(vector.numpy().astype("<u8", copy=False).tobytes())
    proc.stdin.flush()
    count = rows // 128
    size = count * 133 * 8
    buf = proc.stdout.read(size)
    require(len(buf) == size, "truncated HBM response")
    reply = np.frombuffer(buf, dtype="<i8").reshape(count, 133)
    ticks, starved, beats, issues, loads = reply[:, 128:].sum(0)
    require(
        issues == rows * d // 32 and beats == 2 * rows // 32 * (2 + 7 * d // 8),
        "issue/beat count",
    )
    require(
        0 <= starved < ticks and ticks >= issues + starved and loads in (0, d), "timing"
    )
    return reply[:, :128].reshape(-1), np.array(
        [ticks, starved, beats, issues, loads, count]
    )


class Replay(Integer):
    head_dim = 128
    query_heads = 12
    kv_groups = 6

    def __init__(self, model, manifest, workers, pool, stream):
        super().__init__(rtl=stream)
        params = dict(model.named_parameters())
        self.offsets = {}
        for name, item in manifest["entries"].items():
            w = params[name]
            require(list(w.shape) == item["shape"], "weight shape")
            self.offsets[id(w)] = item["offset"]
        require(len(self.offsets) == 197, "matrix count")
        self.workers, self.pool = workers, pool

    def project(self, p, x, key):
        rows = p.weight.shape[0]
        offset = self.offsets[id(p.weight)]
        code = (
            (self.encode(x).long() & 0xFFFFFFFF)
            | ((x < 0).long() << 32)
            | ((x == 0).long() << 33)
        )
        # Separate Verilator processes accelerate simulation only. Sum all
        # counters and report each preloaded vector, including repeated loads.
        replies = []
        for group in code.split(len(self.workers)):
            jobs = [
                self.pool.submit(issue, proc, offset, rows, v)
                for proc, v in zip(self.workers, group, strict=False)
            ]
            for job in jobs:
                values, counters = job.result()
                replies.append(values)
                self.metrics += counters
        y = torch.from_numpy(np.stack(replies))
        if p.bias is not None:
            y = self.op(y, quant(p.bias))
        self.projections.append([key, list(y.shape), fingerprint(y)])
        return y


def compare(steps, control):
    require(len(steps) == len(control) == 2, "step count")
    for step, ref in zip(steps, control, strict=True):
        for k in ("layers", "logits", "cache", "token", "projections"):
            require(step[k] == ref[k], k)
        require(
            len(step["layers"]) == len(step["cache"]) == 28
            and len(step["projections"]) == 197,
            "coverage",
        )


def simulate(model, tok, image, build, workers, controller=False):
    manifest = json.loads((image / "manifest.json").read_text())
    require(manifest["checkpoint"] == SHA, "checkpoint")
    for name in ("channel0.bin", "channel1.bin"):
        require(digest(image / name) == manifest["files"][name]["sha256"], "image hash")
    with ExitStack() as stack:
        processes = [
            stack.enter_context(
                subprocess.Popen(
                    [build / "obj/Vhbm_bank", "--serve-tile", image],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                )
            )
            for _ in range(workers)
        ]
        pool = stack.enter_context(ThreadPoolExecutor(workers))
        engine = Replay(model, manifest, processes, pool, build / "stream.so")
        if controller:
            from .r1_control import controlled

            steps = controlled(engine, model, tok.encode("2+3="), build)
        else:
            steps = replay(engine, model, tok.encode("2+3="))
        for proc in processes:
            proc.stdin.close()
            require(proc.wait() == 0, "simulator exit")
        cycles, errors, terms = engine.counters()
        require(errors == 0, "stream errors")
    control = json.loads((image / "reference.json").read_text())
    compare(steps, control)
    result = {
        "checkpoint": SHA,
        "files": manifest["files"],
        "workers": workers,
        "steps": steps,
        "stream": {"cycles": cycles, "errors": errors, "terms": terms},
    }
    (build / "replay.json").write_text(json.dumps(result, indent=2) + "\n")


@torch.inference_mode()
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["prepare", "simulate", "control"])
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("image", type=Path)
    parser.add_argument("build", type=Path)
    parser.add_argument("--workers", type=int, choices=[1, 5], default=5)
    args = parser.parse_args()
    check(args.checkpoint)
    model, tok = load(args.checkpoint, torch.bfloat16)
    if args.mode == "prepare":
        prepare(model, tok, args.image)
    else:
        simulate(
            model, tok, args.image, args.build, args.workers, args.mode == "control"
        )


if __name__ == "__main__":
    main()

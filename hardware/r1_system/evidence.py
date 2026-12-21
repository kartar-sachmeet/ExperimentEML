"""Check complete system trace, simulated KV traffic and isolated attention."""

import hashlib
import json
import re
import sys
from pathlib import Path

import torch

from experiments.eml_lm_scaling.deepseek_r1 import SHA
from experiments.eml_lm_scaling.qwen_hbm_evidence import require
from experiments.eml_lm_scaling.qwen_integer import Integer
from experiments.eml_lm_scaling.r1_hbm import fingerprint


def probe(folder):
    model = Integer(1)
    model.head_dim = 128
    records = []
    for n in (16, 128, 512):

        def sample(i):
            return ((i * 173 + 17) % 401 - 200) * 12345678

        q = sample(torch.arange(128) + 99).reshape(1, 128)
        data = sample(torch.arange(n * 512)).reshape(n, 512)
        reference = model.attention(
            q, data[:, 128:256], data[:, 384:], torch.ones(1, n, dtype=torch.uint8)
        )
        raw = (folder / f"{n}.txt").read_text()
        result = torch.tensor([int(v) for v in raw.split()]).reshape(1, 128)
        require(torch.equal(result, reference), f"attention length {n}")
        records.append(
            {
                "length": n,
                "digest": fingerprint(result),
                "expected_single_beats": 320 * (n - 1),
            }
        )
    return records


def validate(record):
    require(record["checkpoint"] == SHA and record["prompt"] == [151646], "checkpoint")
    require(len(record["steps"]) == 2, "count")
    for idx, step in enumerate(record["steps"]):
        require(step["token"] == (692, 151649)[idx], "token")
        require(len(step["layers"]) == 28 and len(step["cycles"]) == 28, "layers")
        require(
            step["layers"] == step["reference_layers"]
            and step["logits"] == step["reference_logits"],
            "arithmetic",
        )
        for value in [*step["layers"], step["logits"]]:
            require(re.fullmatch("[a-f0-9]{64}", value), "hash")
    clocks = [c for step in record["steps"] for c in step["cycles"]]
    require(
        all(
            a < b
            for a, b in zip([0, *clocks], [*clocks, record["cycles"]], strict=True)
        ),
        "cycles",
    )
    require(record["weight_beats"] == 2 * 84513584, "weights")
    require(record["kv_written"] == 2 * 28 * 128, "stores")
    # One historical position. Both value scans and the four adjacent
    # channels hit the same beat. With multiple previous rows they evict it.
    key_reads = 2 * (128 // 4)
    value_reads = 128 // 4
    require(
        record["kv_read"] == 2 * 28 * 128 + 12 * 28 * (key_reads + value_reads), "reads"
    )
    require([p["length"] for p in record["probe"]] == [16, 128, 512], "probe lengths")
    for p in record["probe"]:
        require(p["expected_single_beats"] == 320 * (p["length"] - 1), "probe traffic")


def collect_trace(folder, reference):
    gold = json.loads(reference.read_text())
    trace = (folder / "full.log").read_text()
    require("fault 1" not in trace, "fault")
    counters = re.findall(
        r"^cycles (\d+) weight_beats (\d+) kv_written (\d+) kv_read (\d+)$",
        trace,
        re.MULTILINE,
    )
    require(len(counters) == 1, "completion")
    ticks, beats, stored, read = map(int, counters[0])
    tokens = list(map(int, re.findall(r"^token (\d+)$", trace, re.MULTILINE)))
    layers = [
        tuple(map(int, row))
        for row in re.findall(r"^layer (\d+) (\d+) (\d+)$", trace, re.MULTILINE)
    ]
    require(
        [(a, b) for a, b, _ in layers] == [(a, b) for a in range(2) for b in range(28)],
        "layer schedule",
    )
    steps = []
    with (folder / "out.bin").open("rb") as stream:
        for i, (token, ref) in enumerate(zip(tokens, gold, strict=True)):
            hashes = [
                hashlib.sha256(stream.read(1536 * 8)).hexdigest() for _ in range(28)
            ]
            data = stream.read(151936 * 8)
            require(
                len(data) == 151936 * 8
                and int(torch.frombuffer(bytearray(data), dtype=torch.int64).argmax())
                == token
                == ref["token"],
                "argmax",
            )
            steps.append(
                {
                    "token": token,
                    "cycles": [t for step, _, t in layers if step == i],
                    "layers": hashes,
                    "reference_layers": ref["layers"],
                    "logits": hashlib.sha256(data).hexdigest(),
                    "reference_logits": ref["logits"],
                }
            )
        require(not stream.read(1), "trailing data")
    report = {
        "checkpoint": SHA,
        "prompt": [151646],
        "steps": steps,
        "cycles": ticks,
        "weight_beats": beats,
        "kv_written": stored,
        "kv_read": read,
    }
    return report


def collect(folder, reference):
    report = collect_trace(folder, reference)
    report["probe"] = probe(folder)
    validate(report)
    return report


if __name__ == "__main__":
    print(json.dumps(collect(*map(Path, sys.argv[1:])), indent=2))

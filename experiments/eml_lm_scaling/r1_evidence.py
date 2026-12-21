"""Check DeepSeek artifacts and compare only logits from matching prefixes."""

import hashlib
import json
import math
import sys
from pathlib import Path

import torch

from .deepseek_r1 import CHAT, PROBES, REVISION, SHA
from .qwen_hbm_evidence import require
from .qwen_integer import UNIT


def generated(run):
    return [v for c in run["cases"] for v in c["generated"]]


PROMPTS = {
    "float": "f7d744eaf604b5a2ab5f3fa86cd88f53420a98d4872247c67d30858f940ec1a6",
    "chat": "5acc0c4040bd0d20fa1173f5cf8e7f8f74b717bde3221101a463dd180281486a",
}


def equivalence(data):
    """Separate numerical acceptance from structural integrity of a failed run."""
    for name in ("float", "chat"):
        run = data[name]
        require(data["unpadded"][name] == run["hf_tokens"], "unpadded reference")
        require(
            run["dense_tokens"] == run["eml_tokens"] == run["hf_tokens"],
            "token disagreement",
        )
        require(
            0 <= run["dense_eml_max"] < 1e-7 and max(run["layer_max"]) < 1e-6,
            "signed error",
        )
    require(
        data["match"]["argmax_mismatches"] == 0
        and generated(data["integer"]) == data["float"]["dense_tokens"],
        "integer disagreement",
    )
    require(
        data["match"]["positions"] == data["float"]["decisions"],
        "incomplete comparison",
    )


def verify(data):
    require(data["revision"] == REVISION, "revision")
    for name in ("chat", "float", "integer", "rtl"):
        run = data[name]
        require(run["checkpoint"] == SHA, "checkpoint")
        expected = CHAT if name == "chat" else PROBES[:1] if name == "rtl" else PROBES
        for case, (task, prompt, target) in zip(run["cases"], expected, strict=True):
            require(case["task"] == task and case["inputs"][0] == 151646, "prompt")
            ids = case["generated"]
            cap = 512 if name == "chat" else 2
            require(
                1 <= len(ids) <= cap and (len(ids) == cap or ids[-1] == 151643),
                "generation",
            )
            if name in ("float", "chat"):
                require(case["prompt"] == prompt and case["target"] == target, "task")
        if name in ("float", "chat"):
            digest = hashlib.sha256(
                json.dumps([c["inputs"] for c in run["cases"]]).encode()
            ).hexdigest()
            require(digest == PROMPTS[name], "prompt digest")
            require(
                len(run["layer_max"]) == 28
                and all(math.isfinite(x) for x in run["layer_max"]),
                "layers",
            )
            require(
                run["hf_tokens"] == generated(run)
                and run["decisions"] == len(run["hf_tokens"]),
                "reference",
            )
            require(
                len(run["dense_tokens"]) == len(run["eml_tokens"]) == run["decisions"],
                "logits",
            )
            require(
                math.isfinite(run["dense_eml_max"])
                and math.isfinite(run["hf_dense_max"]),
                "error",
            )
            n = run["positions"]
            expected_terms = (
                n * 28 * (1536 * (1536 * 2 + 256 * 2 + 8960 * 3) + 2 * 1536 * n)
                + run["decisions"] * 151936 * 1536
            )
            require(run["terms"] == expected_terms, "signed terms")
        else:
            require(
                run["parameters"] == 1777088000 and run["projections"] == 197,
                "coverage",
            )
            for c, ref in zip(
                run["cases"], data["float"]["cases"][: len(expected)], strict=True
            ):
                require(c["inputs"] == ref["inputs"], "integer prompt")
    rtl = data["rtl"]
    count = len(generated(rtl))
    require(rtl["cases"] == data["integer"]["cases"][:1], "RTL decisions")
    terms = count * 1536 * (28 * (1536 * 2 + 256 * 2 + 8960 * 3) + 151936)
    rows = count * (28 * (1536 * 3 + 256 * 2 + 8960 * 2) + 151936)
    require(
        rtl["rtl_calls"] == 197 * count
        and rtl["rtl_rows"] == rows
        and rtl["rtl_terms"] == terms,
        "RTL coverage",
    )
    require(rtl["rtl_cycles"] == terms // 32 + 6 * 197 * count, "RTL cycles")
    require(data["match"]["positions"] >= len(PROBES), "matching prefixes")
    require(len(data["match"]["layer_max"]) == 28, "layer count")


def collect(folder):
    data = {
        "revision": REVISION,
        "unpadded": json.loads((folder / "unpadded.json").read_text()),
    }
    for name in ("float", "chat", "integer", "rtl"):
        data[name] = json.loads((folder / f"{name}.json").read_text())

    def load(name):
        return torch.load(folder / f"{name}.pt", weights_only=True)

    y, h = load("dense")
    iy, ih = load("integer")
    ry, rh = load("rtl")
    for name, logits, layers in [("float", y, h), ("integer", iy, ih), ("rtl", ry, rh)]:
        count = len(generated(data[name]))
        require(
            logits.shape == (count, 151936) and layers.shape == (28, count, 1536),
            "tensor coverage",
        )
    require(
        torch.equal(ry, iy[: len(ry)]) and torch.equal(rh, ih[:, : len(ry)]),
        "RTL tensors",
    )
    require(y.argmax(-1).tolist() == data["float"]["dense_tokens"], "dense predictions")
    require(iy.argmax(-1).tolist() == generated(data["integer"]), "integer predictions")
    a = b = 0
    left, right = [], []
    for fc, ic in zip(data["float"]["cases"], data["integer"]["cases"], strict=True):
        fg, ig = fc["generated"], ic["generated"]
        for j in range(min(len(fg), len(ig))):
            if fg[:j] == ig[:j]:
                left.append(a + j)
                right.append(b + j)
        a += len(fg)
        b += len(ig)
    data["match"] = {
        "positions": len(left),
        "argmax_mismatches": int((y[left].argmax(-1) != iy[right].argmax(-1)).sum()),
        "logits_max": float((y[left] - iy[right].double() / UNIT).abs().max()),
        "layer_max": (h[:, left] - ih[:, right].double() / UNIT)
        .abs()
        .amax((1, 2))
        .tolist(),
        "rtl_logits_sha256": hashlib.sha256(ry.numpy().tobytes()).hexdigest(),
        "rtl_layers_sha256": hashlib.sha256(rh.numpy().tobytes()).hexdigest(),
    }
    verify(data)
    return data


if __name__ == "__main__":
    print(json.dumps(collect(Path(sys.argv[1])), indent=2, allow_nan=False))

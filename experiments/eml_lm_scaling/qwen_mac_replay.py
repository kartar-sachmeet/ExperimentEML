"""Check MAC inference from the original checkpoint using wide CPU products."""

import ctypes as C
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import torch

from .qwen_hbm_inference import Hardware
from .qwen_prepacked import RESEARCH, SHA, sha
from .qwen_prepacked_format import digest, quant


class Replay(Hardware):
    def encoded_dot(self, x, w, key):
        name = self.names[self.offsets[id(w)]]
        weight = quant(self.src.get_tensor(name)).contiguous()
        x = x.contiguous()
        rows, depth = weight.shape
        if x.dtype != torch.long or weight.dtype != torch.long or x.shape[1] != depth:
            raise ValueError(name)
        result = torch.empty(len(x), rows, dtype=torch.long)
        if not self.reference(
            x.data_ptr(), weight.data_ptr(), result.data_ptr(), len(x), rows, depth
        ):
            raise OverflowError(name)
        self.stream.write(result.numpy().astype("<i8").tobytes())
        self.rows += result.numel()
        return result


@torch.inference_mode()
def run(folder, image, out):
    from safetensors import safe_open

    torch.set_num_threads(2)
    model = folder / "model.safetensors"
    if digest(model) != SHA:
        raise ValueError("wrong checkpoint")
    e = Replay(image, None, False, True)
    manifest = json.loads((image / "manifest.json").read_text())
    e.names = {
        v["offset"]: k for k, v in manifest["tensors"].items() if len(v["shape"]) == 2
    }
    steps = json.loads((RESEARCH / "qwen_fixed.json").read_text())["rtl"]["steps"]
    ids = steps[0]["ids"].copy()
    cache = {}
    report = []
    with (
        TemporaryDirectory() as tmp,
        safe_open(model, framework="pt") as src,
        (out / "rows.bin").open("wb") as stream,
    ):
        e.stream = stream
        so = Path(tmp) / "reference.so"
        subprocess.run(
            [
                "c++",
                "-O3",
                "-std=c++20",
                "-shared",
                "-fPIC",
                Path(__file__).with_name("qwen_mac_reference.cc"),
                "-o",
                so,
            ],
            check=True,
        )
        e.reference = C.CDLL(str(so)).mac_reference
        e.reference.argtypes = [C.c_void_p] * 3 + [C.c_int] * 3
        e.reference.restype = C.c_bool
        e.src = src
        for step in steps:
            e.rows = 0
            logits, hashes = e.step(ids if not cache else ids[-1:], cache)
            token = int(logits.argmax())
            report.append(
                {
                    "phase": step["phase"],
                    "token_id": token,
                    "compared_rows": e.rows,
                    "logits_sha256": sha(logits),
                    "layer_sha256": hashes,
                }
            )
            ids.append(token)
    (out / "reference.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

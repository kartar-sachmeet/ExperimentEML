"""Offline R1 sensitivity sweep. Substitute only projection weights in the existing integer runner."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import torch

from experiments.eml_lm_scaling import deepseek_r1 as r1


def remap(table, bits):
    # Reserve magnitude zero. Place other magnitudes uniformly on log2 [-11, -1].
    if bits not in (4, 6, 8):
        raise ValueError(bits)
    values = table[:8192].astype(np.float64) / 2**18
    levels = (1 << (bits - 1)) - 1
    grid = np.linspace(-11, -1, levels)
    choices = np.array([np.abs(values - x).argmin() for x in grid])
    index = np.rint((values + 11) * (levels - 1) / 10).astype(int)
    mag = np.where(values < -12, 0, choices[index.clip(0, levels - 1)])
    return np.concatenate([mag, np.where(mag, mag + 8192, 0)]).astype(np.int16)


class Reduced(r1.R1):
    bits = 8

    def convert(self, w):
        codes = super().convert(w)
        if w.ndim == 2:
            lut = remap(self.lookup, self.bits)
            rows = codes.numpy()
            for i in range(0, len(rows), 512):
                rows[i:i+512] = lut[rows[i:i+512]]
        return codes


@torch.inference_mode()
def run(folder, bits, threads):
    r1.check(folder)
    original = json.loads((folder / "integer.json").read_text())
    assert original["checkpoint"] == r1.SHA
    gold = torch.load(folder / "integer.pt", weights_only=True)[0]
    with TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        for name in ("model.safetensors", "config.json", "tokenizer_config.json",
                     "tokenizer.json", "generation_config.json"):
            if (folder / name).exists():
                (scratch / name).symlink_to((folder / name).resolve())
        with patch.object(Reduced, "bits", bits), patch.object(r1, "R1", Reduced):
            r1.integer(scratch, threads, False)
        report = json.loads((scratch / "integer.json").read_text())
        logits = torch.load(scratch / "integer.pt", weights_only=True)[0]
    i = j = 0
    errors = []
    for base, case in zip(original["cases"], report["cases"], strict=True):
        assert base["inputs"] == case["inputs"]
        case["reference"] = base["generated"]
        assert gold[i].argmax().item() == base["generated"][0]
        assert logits[j].argmax().item() == case["generated"][0]
        errors.append(float((logits[j].double()-gold[i]).norm()/gold[i].double().norm()))
        i += len(base["generated"])
        j += len(case["generated"])
    assert i == len(gold) and j == len(logits)
    cases = report["cases"]
    return dict(bits=bits, checkpoint=r1.SHA, projections=report["projections"], cases=cases,
                first_logit_relative_l2=errors, first_match=sum(c["generated"][0]==c["reference"][0] for c in cases),
                sequence_match=sum(c["generated"]==c["reference"] for c in cases))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("bits", type=int, choices=[8, 6, 4])
    p.add_argument("--folder", type=Path, default=Path("/tmp/eml-r1"))
    args = p.parse_args()
    result = run(args.folder, args.bits, 4)
    Path(f"docs/research/r1_local/log{args.bits}.json").write_text(json.dumps(result, indent=2)+"\n")

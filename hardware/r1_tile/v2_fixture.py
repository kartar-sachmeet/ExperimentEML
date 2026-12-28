"""Keep full-vector normalization when selecting a 16-column tile."""
from pathlib import Path
import runpy
import sys

import numpy as np

from hardware.r1_tile.array_bench import ROOT, fixture, write_words, encode


def generate(root, name, mode, cutoff=112):
    reference = runpy.run_path(str(ROOT/"tests/test_r1_tile.py"))["reference"]
    for trace in ("uniform", "real"):
        folder = root/name/trace
        folder.mkdir(exist_ok=True, parents=True)
        bits = 16 if mode == 2 else 8
        if trace == "uniform":
            fixture(folder, mode)
            if cutoff == 112:
                continue
            x = np.loadtxt(folder/"vectors.hex", dtype=str)
            vectors = np.array([int(i, 16) for i in x]).reshape(32, 16)
            words = (folder/"weights.hex").read_text().split()
            weights = np.array([list(bytes.fromhex(i))[::-1] for i in words])
            weights = weights.reshape(-1,16,16).transpose(0,2,1).reshape(-1,16)
        else:
            rows = np.load(root/"197.npy")
            assert rows.shape == (544,16) and np.max(np.abs(rows)) <= 1
            # Append a unit so the shared encoder leaves the scale unchanged.
            packed = np.stack([np.frombuffer(encode(np.append(row, np.float32(1)))[0],
                                             dtype=np.uint32)[:-1] for row in rows])
            codes = (packed >> (8,0,16)[mode]) & ((1 << bits)-1)
            vectors, weights = codes[:32], codes[32:]
            write_words(folder/"vectors.hex", vectors.reshape(-1,1), bits)
            write_words(folder/"weights.hex", weights.reshape(-1,16,16).transpose(0,2,1).reshape(-1,16), bits)
        golden = []
        for matrix in np.split(weights, 2):
            for x in vectors.tolist():
                for row in matrix.tolist():
                    pairs = [(a,b) for a,b in zip(x,row)
                             if mode or (a & 127)+(b & 127)-2 <= cutoff]
                    golden.append(reference(mode, pairs, 0))
        write_words(folder/"golden.hex", np.array(golden).reshape(-1,16), 32)


if __name__ == "__main__":
    for name, mode in (("log8",0), ("int8",1), ("bf16",2), ("v2",0)):
        generate(Path(sys.argv[1]), name, mode, 80 if name == "v2" else 112)

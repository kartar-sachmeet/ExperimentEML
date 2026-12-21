"""Replay identical scaled inputs and report errors for the three RTL lanes."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from hardware.r1_training import bench


def encode(x):
    scale = float(np.max(np.abs(x)))
    x = x / scale
    a = np.abs(x)
    i = np.rint(128*x).clip(-128,127).astype(np.int8).view(np.uint8)
    m = np.rint(1-8*np.log2(a.clip(2**-16))).clip(1,127)
    l = np.where(a<2**-16.75, 0, m+128*(x<0))
    # Round to nearest BF16, ties to even.
    bits = x.view(np.uint32)
    f = (bits + 32767 + ((bits >> 16) & 1)) >> 16
    return (i | (l.astype(np.uint32)<<8) | (f<<16)).tobytes(), scale


def run(binary):
    hashes = {}
    rows = {}
    for key, x, w, _, _ in bench.inputs(hashes):
        w = w[:64]
        a, sx = encode(x)
        b, sw = encode(w)
        proc = subprocess.run([binary], input=a+b, stdout=subprocess.PIPE, check=True)
        out = np.fromstring(proc.stdout, sep=" ").reshape(16,64,3)*sx*sw/16384
        ref = x.astype(float) @ w.astype(float).T
        rows[key] = dict(scales=[sx,sw], relative_l2=dict(zip(
            ["int8","bf16","log8"], np.linalg.norm(out-ref[:,:,None],axis=(0,1))/np.linalg.norm(ref))))
    return dict(input_hashes=hashes, projections=rows)


if __name__ == "__main__":
    Path("docs/research/r1_local/accuracy.json").write_text(json.dumps(run(sys.argv[1]),indent=2)+"\n")

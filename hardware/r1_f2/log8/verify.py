"""Check full wave outputs against the CPU Q14 kernel and fixed-point row drain."""
import argparse
import ctypes
from pathlib import Path
import subprocess
import tempfile

import numpy as np

# In waves.cpp order. Virtual offsets are shared with the original DDR image.
SHAPES = ((0, 1536, 1536), (4824064, 8960, 1536), (28944384, 1536, 8960))


def kernel():
    with tempfile.TemporaryDirectory() as tmp:
        library = Path(tmp) / "kernel.so"
        subprocess.run(["g++", "-std=c++17", "-O3", "-mavx2", "-shared", "-fPIC", "-fopenmp",
                        "experiments/eml_lm_scaling/r1_q14_kernel.cpp", "-o", library], check=True)
        project = ctypes.CDLL(str(library)).project_bytes
        project.argtypes = [ctypes.c_void_p]*3 + [ctypes.c_int]*4
        project.restype = None
        return project


def rescale(dots, scale):
    """Q14 products times an exp2 Q15 mantissa, into Q32.32."""
    rom = np.array([int(v, 16) for v in Path("hardware/qwen_hbm/exp36.hex").read_text().split()])
    factor = 32768 + ((rom[(scale >> 9) & 511] >> 15) & 32767)
    product = np.abs(dots.astype(np.int64)) * factor
    shift = (scale >> 18) + 3
    right = np.maximum(-shift, 0)
    result = ((product << np.maximum(shift, 0)) + ((1 << right) >> 1)) >> right
    return np.sign(dots) * result


def verify(ports, output):
    project = kernel()
    images = [np.memmap(ports / f"port{i:02}.bin", mode="r", dtype=np.uint8) for i in range(32)]
    with output.open("rb") as stream:
        for base, rows, depth in SHAPES:
            weights = np.empty((rows, depth), dtype=np.uint8)
            peaks = np.empty(rows, dtype=np.int64)
            for r in range(0, rows, 32):
                port = r//32 % 16 * 2
                pos = base//8 + r//512 * 2*(64+28*depth)
                raw = np.stack([a[pos:pos+64+16*depth].reshape(-1, 32)
                                for a in images[port:port+2]], axis=1)
                peaks[r:r+32] = raw[:2].view("<i4").reshape(-1)
                weights[r:r+32] = raw[2:].reshape(depth, 32).T
            j = np.arange(depth)
            log = j % 23 * 5000 - 90000
            x = (np.rint(1+(log.max()-log)/32768)+128*(j % 3 == 0)).astype(np.uint8)
            dots = np.empty(rows, dtype=np.int32)
            project(x.ctypes.data, weights.ctypes.data, dots.ctypes.data, 1, rows, depth, 1)
            scale = peaks + log.max()
            expected = rescale(dots, scale)
            for _ in range(2):
                np.testing.assert_array_equal(np.fromfile(stream, "<i8", rows), expected)
        if stream.read(1):
            raise ValueError("extra outputs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ports", type=Path)
    parser.add_argument("output", type=Path)
    verify(**vars(parser.parse_args()))
    print("PASS 24064 outputs")

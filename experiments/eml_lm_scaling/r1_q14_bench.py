"""Local Q14 projection benchmark. Two operations per product and accumulation."""
import argparse
import ctypes
from statistics import median
from time import perf_counter

import torch

from . import r1_q14_model as q


def main(m, repeats):
    old = q.compile_kernel(q.pilot.ROOT/"tests/fixtures/q14/r1_q14_kernel.cpp").project_bytes
    old.argtypes = [ctypes.c_void_p]*3 + [ctypes.c_int]*4
    old.restype = None
    dots = q.kernel()
    gen = torch.Generator().manual_seed(735)
    for mode in ("Log8", "INT8"):
        for k, n in ((1536, 1536), (1536, 8960), (8960, 1536)):
            x, w = [torch.randint(256, (r, k), dtype=torch.uint8, generator=gen) for r in (m, n)]
            packed = q.pack_weights(w, mode)

            def baseline():
                out = torch.empty(m, n, dtype=torch.int32)
                old(x.data_ptr(), w.data_ptr(), out.data_ptr(), m, n, k, mode == "Log8")
                return out

            expected = baseline()
            paths = dict(old=baseline, raw=lambda: dots(x, w, mode),
                         packed=lambda: dots(x, packed, mode))
            times = {name: [] for name in paths}
            for i in range(repeats+1):
                for name, fn in paths.items():
                    start = perf_counter()
                    actual = fn()
                    elapsed = perf_counter()-start
                    if not torch.equal(actual, expected):
                        raise AssertionError((mode, m, k, n, name))
                    if i:
                        times[name].append(elapsed)
            rates = {name: 2*m*n*k/median(t)/1e9 for name, t in times.items()}
            print(mode, m, k, n, "Gops/s", *(f"{key}={v:.3f}" for key, v in rates.items()),
                  f"packed/old={rates['packed']/rates['old']:.3f}x", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=32)
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    main(args.rows, args.repeats)

"""Verify no-stall launch intervals on the four fixed PE_PIPE RTL builds."""
import argparse
import math
from pathlib import Path
import subprocess


def vectors(mode):
    # Use the existing check.cpp interface. req_ready and response are checked
    # immediately after each rising edge. Keep rsp_ready asserted throughout.
    def edge(reset=0, valid=0, run=0, index=0, ready=1, response=0, value=0):
        operand = (1, 64, 0x3f00, 0)[mode]
        fields = (reset, valid, run, index, operand, operand, mode, 0, 1,
                  ready, response, 0, value, 8 if mode == 3 else 0)
        return " ".join(map(str, fields))

    for n in range(1, 17):
        yield edge(reset=1, ready=0)
        latency = 2*n + 9 if mode == 3 else n + 2
        expected = (n*16384, n*4096, n*4096, round(math.log(n)*2**22))[mode]
        for load in (True, False, True):
            if load:
                for j in range(n):
                    yield edge(valid=1, index=j)
            yield edge(valid=1, run=1, index=n-1, ready=0)
            for _ in range(latency - 1):
                yield edge(ready=0)
            yield edge(ready=0, response=1, value=expected)
            yield edge()  # response transfer, then the port is ready again


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binaries", nargs=4, type=Path,
                        help="Vr1_tile executables in FORMAT order 0 through 3")
    args = parser.parse_args()
    for mode, binary in enumerate(args.binaries):
        trace = "\n".join(vectors(mode)) + "\n"
        proc = subprocess.run([binary.resolve()], cwd=Path(__file__).resolve().parents[2],
                              input=trace, text=True, check=True, timeout=15,
                              stdout=subprocess.PIPE)
        print(("log8", "int8", "bf16", "lse")[mode], proc.stdout.strip())

"""Exhaust the guarded binary32 encodings, with a 256-bit real power oracle."""
import math
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

from flint import acb, arb, ctx

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eml.gate_jump import EXPONENT, LOW, HIGH, guarded, binary32_power, round_binary32
from experiments.emlc_gate_jump import available, kernel


def bits(a):
    return struct.unpack(">I", struct.pack(">f", a))[0]


def value(word):
    return struct.unpack(">f", struct.pack(">I", word))[0]


def stock_binary32(a, exponent):
    # Native translation: recover log via subtraction from 1 in binary32.
    log_a = round_binary32(math.log(a))
    recovered = 1.0 - round_binary32(1.0 - log_a)
    return round_binary32(math.exp(round_binary32(recovered * exponent)))


@dataclass
class Result:
    count: int = 0
    failures: int = 0
    worst: object = None
    word: int = 0
    output: complex = 0j

    def observe(self, word, output, ref, threshold):
        error = abs(acb(output.real, output.imag) - ref)
        if error > threshold:
            self.failures += 1
        elif not error <= threshold:
            raise ArithmeticError(f"undecidable threshold at {word:x}: {error}")
        if self.worst is None or error > self.worst:
            self.worst, self.word, self.output = error, word, output
        elif not error <= self.worst:
            raise ArithmeticError(f"undecidable maximum at {word:x}: {error}")
        self.count += 1


def sweep(include_chip=False, *, exponent=EXPONENT, bounds=(LOW, HIGH)):
    lo, hi = bounds
    if not guarded(exponent, bounds) or any(round_binary32(x) != x for x in bounds):
        raise ValueError("expected guarded binary32 endpoints")
    exponent = int(exponent)
    kernels = {}
    if include_chip:
        kernels = {name: kernel(name, exponent, bounds) for name in ("stock", "direct")}
    results = {name: Result() for name in ["binary32.stock", "binary32.direct",
                                           *("chip." + n for n in kernels)]}
    first, end = bits(lo), bits(hi) + 1
    with ctx.workprec(256):
        threshold = arb(5) / 10**6
        for start in range(first, end, 64):
            bases = [value(w) for w in range(start, min(start + 64, end))]
            # Pad the last hardware warp. Count only the real inputs.
            batch = [[a] for a in bases + [hi] * (64 - len(bases))]
            rows = {name: k.launch(batch) for name, k in kernels.items()}
            for i, a in enumerate(bases):
                ref = arb(a)**exponent
                outputs = {"binary32.stock": stock_binary32(a, exponent),
                           "binary32.direct": binary32_power(a, exponent)}
                outputs.update({"chip." + n: row[i][0] for n, row in rows.items()})
                for n, z in outputs.items():
                    results[n].observe(start + i, z, ref, threshold)
    return results


if __name__ == "__main__":
    if not available():
        print("EML-chip model unavailable; checking binary32 only")
    for name, r in sweep(available()).items():
        print(f"{name} count={r.count} failures={r.failures} argmax=0x{r.word:08x} "
              f"output={r.output!r} max_abs_error={r.worst.str(35)}")

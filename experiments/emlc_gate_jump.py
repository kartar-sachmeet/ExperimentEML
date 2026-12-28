"""Compile the three EMLC kernels and compare their complex words with Arb."""
import os
import sys
from pathlib import Path

from flint import arb, acb, ctx

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eml.gate_jump import EXPONENT, HIGH, LOW, guarded, lower_power

CHIP = Path(os.environ["EML_CHIP"]).expanduser().resolve() if os.getenv("EML_CHIP") else None


def available():
    return CHIP is not None and (CHIP / "model/emlc.py").is_file()


def chip_api():
    if not available():
        raise RuntimeError("Set EML_CHIP to the external chip checkout")
    # Keep the external reference checkout read-only, including its bytecode cache.
    old_path = sys.path.copy()
    old = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        sys.path.insert(0, str(CHIP / "model"))
        import emlc
    finally:
        sys.path[:] = old_path
        sys.dont_write_bytecode = old
    return emlc


def kernel(name, exponent=EXPONENT, bounds=(LOW, HIGH)):
    api = chip_api()
    ec = api.compiler.ExprCompiler()
    x = ec.var(1)
    if name == "squares":
        if exponent < 1 or exponent & (exponent - 1):
            raise ValueError("squaring requires a power of two")
        result = x
        for _ in range(exponent.bit_length() - 1):
            result = ec.mul(result, result)
    elif name == "stock":
        result = ec.pow_const(x, exponent)
    elif name == "direct":
        result = lower_power(ec, x, exponent, binary32_bounds=bounds)
    else:
        raise ValueError(name)
    t = api.TARGET_ARTY_4L
    prog = ec.compile([result], lanes=t.lanes, latency=t.latency, batch=t.warp_threads)
    return api.CompiledKernel(name, prog, t, 1)


def main():
    if not available():
        print("Skipping chip compilation. Set EML_CHIP to enable it.")
        return
    api = chip_api()
    bases = [LOW, 1 - 2**-10, 1 - 2**-24, HIGH]
    with ctx.workprec(256):
        for name in ("squares", "stock", "direct"):
            k = kernel(name)
            rows = k.launch([[a] for a in bases] * (k.target.warp_threads // len(bases)))
            for a, (z,) in zip(bases, rows):
                error = abs(acb(z.real, z.imag) - arb(a)**EXPONENT)
                print(name, k.program.gate_count, a, error)
    ec = api.compiler.ExprCompiler()
    x = ec.var(1)
    for a, n in [(0, EXPONENT), (-1, EXPONENT), (float('nan'), EXPONENT),
                 (float('inf'), EXPONENT), (1, 0), (1, -1), (1, 0.5)]:
        assert not guarded(n, (a, a))
        assert lower_power(ec, x, n, binary32_bounds=(a, a)) is ec.pow_const(x, n)
    print("7 fallback expressions matched the existing compiler")


if __name__ == "__main__":
    main()

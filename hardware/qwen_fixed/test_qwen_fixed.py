"""qf_pe tests. Run: .venv/bin/python -m pytest -s hardware/qwen_fixed

Model vs real math (catches shared misreadings of the spec), RTL vs model
(bit-exact, via CXXRTL), runner format errors, and the no-multiplier synthesis checks.
"""

import math
import random
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from gen_vectors import generate, rand_raw  # noqa: E402
from model import MAX, Model  # noqa: E402

ONE = 1 << 18


@pytest.fixture(scope="module")
def model():
    return Model()


@pytest.fixture(scope="module")
def runner():
    return subprocess.run([str(HERE / "build.sh")], check=True, capture_output=True, text=True).stdout.strip()


def test_hex_matches_gen_rom_formula(model):
    # Recompute gen_rom.py's endpoints in memory; never rewrite the hex files.
    for rom, fn in ((model.exp, math.exp2), (model.log_rom, lambda x: math.log2(1 + x))):
        ends = [round(fn(i / 512) * (1 << 30)) for i in range(513)]
        assert rom == [(a, b - a) for a, b in zip(ends, ends[1:])]


def test_log_accuracy(model):
    rng = random.Random(3)
    worst = 0.0
    for _ in range(20000):
        raw = rand_raw(rng)
        L, s, z = model.log(raw)
        if raw == 0:
            assert (L, s, z) == (0, 0, 1)
            continue
        assert s == (raw < 0) and z == 0
        worst = max(worst, abs(L / ONE - (math.log2(abs(raw)) - 32)) * ONE)
    print(f"\nLOG max |error| = {worst:.3f} Q18 ulp")
    # 18-bit truncation (<= 1.443 ulp) + interpolation (~0.18) + rounding (0.5)
    assert worst < 2.2


def test_exp_accuracy(model):
    rng = random.Random(4)
    worst = 0.0
    for _ in range(20000):
        L = rng.randint(-30 * ONE, 30 * ONE)
        raw, ovf = model.exp_op(L, 0, 0)
        assert not ovf
        exact = Fraction(2) ** (L // ONE) * 2 ** ((L % ONE) / ONE) * (1 << 32)
        err = abs(raw - float(exact))
        worst = max(worst, (err - 0.5) / float(exact))
    print(f"\nEXP max relative error beyond output rounding = {worst:.3g}")
    assert worst < 5e-7  # 512-row linear interpolation of 2^x
    assert model.exp_op(31 * ONE, 0, 0) == (MAX, 1)
    assert model.exp_op(31 * ONE, 1, 0) == (-MAX, 1)
    assert model.exp_op(-40 * ONE, 0, 0) == (0, 0)
    assert model.exp_op(123, 1, 1) == (0, 0)


def test_dot_accuracy(model):
    rng = random.Random(5)
    checked = 0
    worst = 0.0
    for _ in range(300):
        F = rng.randint(33, 60)
        terms, exact, absum = [], Fraction(0), Fraction(0)
        for _ in range(rng.randint(1, 64)):
            xa, xb = (rng.randint(-(8 << 32), 8 << 32) for _ in range(2))
            terms.append(model.log(xa) + model.log(xb))
            exact += Fraction(xa * xb, 1 << 64)
            absum += abs(Fraction(xa * xb, 1 << 64))
        raw, ovf = model.dot(F, terms)
        if ovf:
            continue
        err = abs(Fraction(raw, 1 << 32) - exact)
        bound = Fraction(2, 10**5) * absum + Fraction(len(terms), 1 << F) + Fraction(1, 1 << 32)
        checked += 1
        worst = max(worst, float(err / absum))
        assert err <= bound, (F, float(err), float(bound))
    print(f"\nDOT {checked}/300 without overflow, max |error| / sum |products| = {worst:.4g}")
    assert checked > 200


def test_dot_rounding_and_overflow(model):
    one = (0, 0, 0, 0, 0, 0)  # 1 * 1
    assert model.dot(32, [one]) == (1 << 32, 0)
    assert model.dot(0, [one]) == (1 << 32, 0)
    # Saturate at F=100, then round MAX / 2^68 to zero. Overflow stays set.
    assert model.dot(100, [one]) == (0, 1)
    assert model.dot(101, [(-80 * ONE, 0, 0, 0, 0, 0)])[1] == 1  # F > 100 is flagged
    half = (-33 * ONE, 0, 0, 0, 0, 0)  # 2^-33 = half an output ulp: rounds up at F > 32
    assert model.dot(40, [half]) == (1, 0)
    assert model.dot(40, [(-33 * ONE, 1, 0, 0, 0, 0)]) == (-1, 0)  # half-up on magnitude
    assert model.dot(32, [half]) == (1, 0)  # term rounding at F = 32
    big = (30 * ONE, 0, 0, 0, 0, 0)
    assert model.dot(32, [big, big])[1] == 1  # 2^62 + 2^62 saturates


def test_rtl_matches_model_bit_exact(runner, tmp_path):
    vec = tmp_path / "vectors.txt"
    lines = generate(seed=11)
    vec.write_text("\n".join(lines) + "\n")
    n = sum(1 for ln in lines if ln.split()[0] in ("log", "exp", "add", "shift", "end"))
    ends = [ln.split() for ln in lines if ln.startswith("end")]
    assert sum(e[2] == "1" for e in ends) > 50 and sum(e[2] == "0" and e[1] != "0" for e in ends) > 500
    assert sum(e[1] == "0" for e in ends) > 20  # zero results, including all-zero dots
    for args in ([], ["--stress", "99"]):
        r = subprocess.run([runner, "--quiet", *args, str(vec)], capture_output=True, text=True)
        assert r.returncode == 0, r.stdout[-2000:] + r.stderr
        print(args, r.stdout.strip())
        assert r.stdout.strip().splitlines()[-1] == f"summary records={n} checked={n} mismatches=0"


def test_runner_reports_mismatch_and_parse_errors(runner, tmp_path):
    bad = tmp_path / "bad.txt"
    bad.write_text("add 1 2 4 0\n")
    r = subprocess.run([runner, str(bad)], capture_output=True, text=True)
    assert r.returncode == 1 and "MISMATCH" in r.stdout
    for text in ("dot 32\nend\n", "l 1 0 0 1 0 0\n", "dot 32\nq 1 2\n", "log 010x\n", "shift 1 200\n", "frob 1\n"):
        bad.write_text(text)
        assert subprocess.run([runner, str(bad)], capture_output=True).returncode == 2, text


def test_format_example_runs(runner):
    text = (HERE / "FORMAT.md").read_text()
    example = text.split("## Example")[1].split("```")[1]
    r = subprocess.run([runner, "-"], input=example, capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.startswith("dot 0 F=48 terms=3")
    err = float(r.stdout.split("err=")[1].split()[0])
    assert "ovf=0" in r.stdout and "ref=0.0625 " in r.stdout
    assert abs(err) < 2e-5 * (0.1875 + 0.75 + 0.5)


def test_directed_rtl(runner):
    # Hand-derived expectations, independent of model.py and the ROM reader.
    vectors = """\
log -9223372036854775808 8126464 1 0
log 0 0 0 1
exp -8650752 1 0 -1 0
add -9223372036854775808 0 -9223372036854775807 1
shift -9223372036854775808 -64 -1 0
dot 100
l 0 0 0 0 0 0
end 0 1
dot 32
l 7864320 0 0 0 0 0
l 7864320 0 0 0 0 0
l 7864320 1 0 0 0 0
end 4611686018427387903 1  # saturation then cancellation
dot 32
l 2147483647 0 0 2147483647 0 0
l -2147483648 1 0 -2147483648 0 0
end 9223372036854775807 1  # log sums need 33 bits
dot 0
l 8126464 1 0 0 0 0
end -9223372036854775807 1  # final shift alone overflows
dot 40
l -8650752 1 0 0 0 0
end -1 0
dot 101
l 0 0 1 0 0 0
end 0 1
dot 48
l 0 0 0 0 0 0
q 4294967296 -4294967296
f -0.000000000116415321826934814453125 1
end -1 0  # decimal half-ulp, mixed encodings, fresh accumulator
"""
    result = subprocess.run([runner, "--stress", "42", "-"], input=vectors,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.endswith("summary records=12 checked=12 mismatches=0\n")


def test_invalid_fields_and_options(runner):
    for text in ("dot -1", "dot 128", "dot 1\ndot 2", "end", "dot 1\nadd 1 2",
                 "log 9223372036854775808", "exp 2147483648 0 0", "exp 0 0 2",
                 "dot 32\nl 0 0 0 0 -1 0\nend", "shift 1 -129", "log 1 2",
                 "dot 32\nf nan 1\nend", "dot 32\nf 2147483648 1\nend",
                 "dot 32\nf 0x1 1\nend"):
        result = subprocess.run([runner, "-"], input=text, capture_output=True, text=True)
        assert result.returncode == 2 and "parse error line" in result.stderr, text
    for args in (["--stress", "abc", "-"], ["--invalid", "-"], ["-", "-"]):
        assert subprocess.run([runner, *args], input=b"", capture_output=True).returncode == 2


def test_synthesis_has_no_multipliers():
    r = subprocess.run([str(HERE / "check_synth.sh")], capture_output=True, text=True)
    print("\n" + r.stdout)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "premap: 0 objects" in r.stdout and "DSP=0" in r.stdout

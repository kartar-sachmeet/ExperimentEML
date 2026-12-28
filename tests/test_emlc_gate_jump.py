import math

import pytest

from eml.gate_jump import EXPONENT, HIGH, LOW, binary32_power, guarded, lower_power
from experiments.emlc_gate_jump import available, kernel
from experiments.emlc_near_one_jump import bits, sweep, value


@pytest.mark.parametrize("bounds,n", [
    (None, EXPONENT), ((0, 0), EXPONENT), ((-1, -1), EXPONENT),
    ((math.nan, HIGH), EXPONENT), ((LOW, math.nan), EXPONENT),
    ((LOW, math.inf), EXPONENT), ((-math.inf, HIGH), EXPONENT),
    ((value(bits(LOW) - 1), HIGH), EXPONENT), ((LOW, value(bits(HIGH) + 1)), EXPONENT),
    ((HIGH, LOW), EXPONENT), ((LOW, HIGH), 0), ((LOW, HIGH), -1),
    ((LOW, HIGH), 0.5), ((LOW, HIGH), True), ((LOW, HIGH), 4097), ((LOW, HIGH), 2),
    ((1, 1), 2**24+1), ((True, True), 3), ((.49, 1), 3), ((1,), 3),
])
def test_fallback(bounds, n):
    class ExistingCompiler:
        def pow_const(self, base, exponent):
            return base, exponent

    base = object()
    assert lower_power(ExistingCompiler(), base, n, binary32_bounds=bounds) == (base, n)


def test_domain():
    for bounds in ((LOW, LOW), (HIGH, HIGH), (LOW, HIGH)):
        assert guarded(EXPONENT, bounds)
    for a, n in ((LOW + 2**-40, EXPONENT), (math.nan, EXPONENT), (math.inf, EXPONENT),
                 (-1, EXPONENT), (0, EXPONENT), (HIGH, 0), (HIGH, -1), (HIGH, 2.5)):
        marker = object()
        assert binary32_power(a, n, fallback=lambda *_: marker) is marker


has_chip = pytest.mark.skipif(not available(), reason="requires EML-chip")


@has_chip
def test_compiled_gate_counts():
    assert [kernel(n).program.gate_count for n in ("squares", "stock", "direct")] == [85, 8, 6]


@pytest.mark.parametrize("target,stock_failures", [("binary32", 11602),
                         pytest.param("chip", 14738, marks=has_chip)])
def test_exhaustive_arb(target, stock_failures):
    results = sweep(include_chip=(target == "chip"))
    direct, stock = (results[f"{target}.{n}"] for n in ("direct", "stock"))
    assert direct.count == stock.count == 32737
    assert direct.failures == 0
    assert direct.worst < (5e-8 if target == "binary32" else 2e-7)
    assert direct.word == (0x3f7ff7a7 if target == "binary32" else 0x3f7ff1d6)
    assert stock.failures == stock_failures


@pytest.mark.parametrize("n,lo", [(3, .5), (17, .75), (4095, LOW), (8192, 1-2**-11),
                                  (2**24, 1-2**-24)])
def test_general_lowering(n, lo):
    class Builder:
        def eml(self, a, b):
            return "eml", a, b

        def mul(self, a, b):
            return "*", a, b

        def exp(self, a):
            return "exp", a

    assert lower_power(Builder(), "x", n, binary32_bounds=(lo, 1)) == (
        "exp", ("*", -n, ("eml", -math.inf, "x")))
    end = min(bits(1), bits(lo)+1024)
    results = sweep(exponent=n, bounds=(lo, value(end)))
    direct = results["binary32.direct"]
    assert direct.count == end - bits(lo) + 1
    assert direct.failures == 0
    assert direct.worst < 2e-7


def test_sweep_rejects_fallback():
    with pytest.raises(ValueError):
        sweep(exponent=4097)
    with pytest.raises(ValueError):
        sweep(bounds=(LOW + 2**-40, 1))


@has_chip
def test_non_power_of_two_exponent_chip():
    results = sweep(True, exponent=17, bounds=(.75, value(bits(.75)+128)))
    assert results["chip.direct"].count == 129
    assert results["chip.direct"].failures == 0

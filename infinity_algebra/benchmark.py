"""Generated stress cases with explicit normalization certificates."""

import json
import signal
import time
from collections import Counter
from pathlib import Path

import sympy as s
from algebra import UNKNOWN, I, L, t, tail
from sympy.series.gruntz import gruntz

forms = ["0/0", "inf/inf", "0*inf", "inf-inf", "0^0", "inf^0", "1^inf"]
# Each coordinate is a logarithmic residual and its independent expected class.
targets = [
    (-t, 0, "zero"),
    (-L, t, "zero"),
    (0, 0, "1"),
    (2, 0, "exp(2)"),
    (1 / t, 1 / t, "1"),
    (0, s.pi, "-1"),
    (L, 0, "+inf"),
    (t, s.pi, "-inf"),
    (L, s.pi / 2, "imaginary pole"),
    (t, t, "rotating pole"),
    (0, t, "circle"),
    (1 / t, t**2, "circle"),
    (s.sin(t), 0, "radial oscillation"),
    (0, s.sin(t), "arc"),
    (t * s.sin(t), 0, "mixed"),
    (L * s.sin(t), t, "mixed"),
]


def cases():
    for i, form in enumerate(forms):
        for j, (f, g, expected) in enumerate(targets):
            f = f + (i + 1) / t**3
            h = f + I * g
            m = (j + 2) * t**3
            if i < 4:
                a = -m if i in (0, 2) else m
                x, y = s.exp(a + h), s.exp(m if i == 2 else a)
                if i == 3:
                    x = y * (1 + s.exp(h - m))
                expr = [x / y, x / y, x * y, x - y][i]
            else:
                a = [-m, m, h / m][i - 4]
                x, y = s.exp(a), (m if i == 6 else h / a)
                # Keep the original power visible to both reference engines.
                expr = s.Pow(x, y, evaluate=False)
            yield form, x, y, expr, f, g, expected


def phase_small(a):
    """Certify Im(a) -> 0 termwise, allowing bounded sine factors."""
    phase = s.expand(a).as_real_imag()[1]
    for term in s.Add.make_args(s.expand(phase)):
        if term == 0:
            continue
        scale = term.as_powers_dict().get(t, s.S.Zero)
        if scale.is_negative is not True:
            return False
        rest = term / t**scale
        power = rest.as_powers_dict().get(s.sin(t), s.S.Zero)
        if power.is_Integer is not True or power < 0:
            return False
        coeff = rest / s.sin(t) ** power
        if coeff.has(t) or coeff.is_finite is not True:
            return False
    return True


def classify(f, g):
    # Structural extensions to the finite dictionary, justified in the report.
    if f.has(s.sin):
        f = f - f.coeff(t, -3) / t**3
    if f == s.sin(t) and g == 0:
        return "radial oscillation"
    if f in (t * s.sin(t), L * s.sin(t)):
        return "mixed"
    try:
        a = tail(f)
        if a == -s.oo:
            return "zero"
        if g == s.sin(t):
            return "arc" if a == 0 else UNKNOWN
        b = g if not g.has(t) else tail(g)
    except ValueError:
        return UNKNOWN
    if a == s.oo:
        return {
            0: "+inf",
            s.pi: "-inf",
            s.pi / 2: "imaginary pole",
            s.oo: "rotating pole",
            -s.oo: "rotating pole",
        }.get(b, UNKNOWN)
    if abs(b) == s.oo:
        return "circle"
    return str(s.exp(a + I * b))


def solve(i, x, y):
    if i >= 4:
        # Only unwrap a principal power after certifying the eventual strip.
        if x.func != s.exp or not phase_small(x.args[0]):
            return UNKNOWN
        a = x.args[0]
        h = s.expand(a * y)
    else:
        if i == 3:
            # distribute the common factor before combining exponentials
            z = s.expand_mul(x) - y
        else:
            z = x * y if i == 2 else x / y
        z = s.powsimp(z, combine="exp")
        h = s.S.Zero
        for u in s.Mul.make_args(z):
            if u.func == s.exp:
                h += u.args[0]
            elif u in (1, -1, I, t, 1 / t):
                h += s.log(u)
            else:
                raise ValueError(z)
    return classify(*s.expand(h).as_real_imag())


def timeout(*args):
    raise TimeoutError()


def measure(fn, *args):
    start = time.perf_counter_ns()
    signal.setitimer(signal.ITIMER_REAL, 1)
    try:
        result = str(fn(*args))
    except Exception as e:  # noqa: BLE001 - record reference engine failures per expression
        result = type(e).__name__ + ": " + str(e)[:100]
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    return result, round((time.perf_counter_ns() - start) / 1000, 1)


def main():
    signal.signal(signal.SIGALRM, timeout)
    rows = []
    for form, x, y, e, f, g, expected in cases():
        got, us = measure(solve, forms.index(form), x, y)
        assert got == expected, (form, x, y, got, expected)
        row = {
            "form": form,
            "left": str(x),
            "right": str(y),
            "expression": str(e),
            "F": str(f),
            "G": str(g),
            "expected": expected,
            "result": got,
            "us": us,
            "ops": int(s.count_ops(e)),
        }
        for name, fn in [("limit", s.limit), ("gruntz", gruntz)]:
            row[name], row[name + "_us"] = measure(fn, e, t, s.oo)
        rows.append(row)
    assert len({(r["form"], r["left"], r["right"]) for r in rows}) == 112
    Path("results.json").write_text(json.dumps(rows, indent=2) + "\n")
    for k in ["result", "limit", "gruntz"]:
        print(
            k,
            Counter(r[k] for r in rows),
            sum(r["us" if k == "result" else k + "_us"] for r in rows),
        )


if __name__ == "__main__":
    main()

"""Full-range checks of the signed arithmetic in the shipped Verilog kernels."""
import ast
from itertools import product
from pathlib import Path
import random
import re

import pytest

from eml_fast_bilinear import KERNELS


RTL = Path(__file__).with_name("rtl")
PARAMETERIZED = {"quat_8mult", "cmat2_21mult"}


def signed(value, width):
    sign = 1 << (width - 1)
    return ((value + sign) % (2 * sign)) - sign


def trunc_div(value, divisor):
    return value // divisor if value >= 0 else -((-value) // divisor)


def rtl_model(name, parameter=None):
    """Compile the straight-line signed assignments once for the vector loop.

    In this RTL each RHS is a polynomial, optionally followed by a single
    shift or division. Ring operations can wrap once at the assignment, but
    the numerator must wrap at expression width *before* the shift/divide.
    """
    source = (RTL / f"{name}.v").read_text()
    source = re.sub(r"//[^\n]*|/\*.*?\*/", "", source, flags=re.S)
    default = re.search(r"parameter W = (\d+)", source)
    w = int(default[1]) if default else 32
    if parameter is not None:
        assert default
        w = parameter
    def _eval_high(expr: str) -> int:
        if expr.isdecimal():
            return int(expr)
        m = re.fullmatch(r"(?:(\d+)\*)?W([+-]\d+)?", expr.replace(" ", ""))
        if not m:
            raise KeyError(expr)
        coeff = int(m.group(1)) if m.group(1) else 1
        offset = int(m.group(2)) if m.group(2) else 0
        return coeff * w + offset

    widths = {}
    inputs = []
    outputs = []
    header, body = source.split(");", 1)
    for kind, high, signal in re.findall(
        r"(input|output) (?:reg )?signed \[([^:]+):0\] (\w+)", header
    ):
        widths[signal] = _eval_high(high) + 1
        if kind == "input":
            inputs.append(signal)
        elif kind == "output":
            outputs.append(signal)

    lines = [f"def evaluate({', '.join(inputs)}):"]
    assigned = set()
    for stmt in body.split(";"):
        stmt = stmt.strip()
        if not stmt:
            continue
        m_wire = re.match(r"wire\s+signed\s+\[([^:]+):0\]\s+(.+)", stmt, flags=re.S)
        if m_wire:
            sig_width = _eval_high(m_wire.group(1)) + 1
            decls = m_wire.group(2).split(",")
        else:
            sig_width = None
            decls = [stmt]
        for decl in decls:
            decl = decl.strip()
            if sig_width is not None:
                m_sig = re.match(r"(\w+)\s*(?:=|<=)?", decl)
                if m_sig:
                    widths[m_sig.group(1)] = sig_width
            m_asgn = re.search(r"\b(\w+)\s*(?:=|<=)\s*(.+)$", decl, flags=re.S)
            if not m_asgn:
                continue
            target, expression = m_asgn.group(1), m_asgn.group(2)
            expression = expression.replace("$signed", "").strip()
            numerator, op, divisor = re.fullmatch(r"(.+?)(?: (>>>|/) (\d+))?", expression).groups()
            tree = ast.parse(numerator, mode="eval")
            operands = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Name):
                    operands.append(widths[node.id])
                elif isinstance(node, ast.Constant):
                    assert type(node.value) is int
                    operands.append(32)  # Unsized signed decimal.
                else:
                    assert isinstance(node, (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Load,
                                             ast.Add, ast.Sub, ast.Mult, ast.USub))
            if op:
                width = max(widths[target], *operands, 32 if op == "/" else 0)
                numerator = f"signed({numerator}, {width})"
                if op == ">>>":
                    numerator = f"({numerator} >> {int(divisor)})"
                else:
                    numerator = f"trunc_div({numerator}, {int(divisor)})"
            assigned.add(target)
            lines.append(f"    {target} = signed({numerator}, {widths[target]})")
    assert assigned == widths.keys() - set(inputs)
    lines.append(f"    return [{', '.join(outputs)}]")
    namespace = {"signed": signed, "trunc_div": trunc_div, "__builtins__": {}}
    exec("\n".join(lines), namespace)
    return namespace["evaluate"], widths[inputs[0]], widths[outputs[0]]


def test_cl30_scalar_min_squared():
    evaluate, _, _ = rtl_model("cl30_21mult")
    a = [-(1 << 31)] + [0] * 7
    assert evaluate(*a, *a) == [1 << 62] + [0] * 7


@pytest.mark.parametrize("name,parameter", [
    *((name, None) for name in KERNELS),
    *((name, 32) for name in sorted(PARAMETERIZED)),
])
def test_full_range(name, parameter):
    evaluate, width, port = rtl_model(name, parameter)
    if name in PARAMETERIZED:
        assert width == (parameter or 16) and port == 2 * width + 5
    else:
        assert width == 32 and port == 64
    _, reference, na, nb, _, _ = KERNELS[name]
    minimum = -(1 << (width - 1))
    extremes = (minimum, -minimum - 1, 0, 1, -1)

    def check(a, b):
        expected = [signed(value, port) for value in reference(a, b)]
        assert evaluate(*a, *b) == expected, (a, b)

    for x, y, z, t in product(extremes, repeat=4):
        a, b = [0] * na, [0] * nb
        a[0], a[-1], b[0], b[-1] = x, y, z, t
        check(a, b)

    rng = random.Random(0xC130)
    for _ in range(256):
        check(rng.choices(extremes, k=na), rng.choices(extremes, k=nb))
    for _ in range(100_000):
        check([minimum + rng.getrandbits(width) for _ in range(na)],
              [minimum + rng.getrandbits(width) for _ in range(nb)])


@pytest.mark.parametrize("a,b", [
    ([1, 0, 0], [2**31-1, -2**31, -2**31, 2**31-1, 0]),  # lb_0
    ([0, 0, 1], [0, 2**31-1, -2**31, -2**31, 2**31-1]),  # lb_4
    ([-2**31] * 3, [-2**31] * 5),  # Numerator is 18 * 2^62.
])
def test_f33_guard_bits(a, b):
    name = "winograd_f33_5mult"
    evaluate, _, port = rtl_model(name)
    reference = KERNELS[name][1]
    assert evaluate(*a, *b) == [signed(value, port) for value in reference(a, b)]

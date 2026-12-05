"""Extract depth-one bilinear forms and export BN254 R1CS gadgets."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from random import Random

from eml_fast_bilinear import KERNELS
from rtl_area_report import NAIVE_MULTS

HERE = Path(__file__).resolve().parent
BN254_SCALAR = 21888242871839275222246405745257275088548364400416034343698204186575808495617
SparseRow = dict[int, int]


@dataclass(frozen=True)
class BilinearForm:
    U: list[SparseRow]
    V: list[SparseRow]
    W: list[SparseRow]
    div: int

    @property
    def fast_muls(self) -> int:
        return len(self.U)


@dataclass(frozen=True)
class R1CS:
    A: list[SparseRow]
    B: list[SparseRow]
    C: list[SparseRow]
    outputs: list[SparseRow]

    @property
    def num_constraints(self) -> int:
        return len(self.C)

    def is_satisfied(self, witness: list[int]) -> bool:
        p = BN254_SCALAR
        return witness[0] == 1 and all(
            (_dot(a, witness) * _dot(b, witness) - _dot(c, witness)) % p == 0
            for a, b, c in zip(self.A, self.B, self.C, strict=True)
        )


def _dot(row: SparseRow, vector: list[int]) -> int:
    return sum(coefficient * vector[i] for i, coefficient in row.items())


def extract_form(name: str, *, reference: bool = False) -> BilinearForm:
    """Trace integer linear combinations, recording each A-by-B product once."""
    fast, ref, na, nb, no, div = KERNELS[name]
    u: list[SparseRow] = []
    v: list[SparseRow] = []
    divisions: list[int] = []

    @dataclass(frozen=True)
    class Linear:
        group: str
        terms: SparseRow

        def __add__(self, other: Linear) -> Linear:
            if self.group != other.group:
                raise ValueError("Cannot add signals from different stages")
            indices = self.terms.keys() | other.terms.keys()
            terms = {i: self.terms.get(i, 0) + other.terms.get(i, 0) for i in sorted(indices)}
            return Linear(self.group, {i: c for i, c in terms.items() if c})

        def __neg__(self) -> Linear:
            return -1 * self

        def __sub__(self, other: Linear) -> Linear:
            return self + (-other)

        def __rmul__(self, coefficient: int) -> Linear:
            return Linear(self.group, {i: coefficient * c for i, c in self.terms.items() if coefficient * c})

        def __mul__(self, other: Linear | int) -> Linear:
            if isinstance(other, int):
                return other * self
            if (self.group, other.group) != ("a", "b"):
                raise ValueError("Expected a left-input form times a right-input form")
            product = Linear("m", {len(u): 1})
            u.append(self.terms)
            v.append(other.terms)
            return product

        def __truediv__(self, _: int) -> Linear:
            raise ValueError("Division must go through div_fn")

    def record_division(numerator: Linear, divisor: int) -> Linear:
        divisions.append(divisor)
        return numerator

    a = [Linear("a", {i: 1}) for i in range(na)]
    b = [Linear("b", {i: 1}) for i in range(nb)]
    result = (ref if reference else fast)(a, b, div_fn=record_division)
    divisor = 1 if reference else div
    expected_divisions = [] if divisor == 1 else [divisor] * no
    expected_muls = NAIVE_MULTS[name] if reference else int(name.rsplit("_", 1)[1][:-4])
    if (len(u), len(result), divisions) != (expected_muls, no, expected_divisions):
        raise ValueError(f"Unexpected bilinear structure for {name}")
    if any(row.group != "m" for row in result):
        raise ValueError(f"Non-bilinear output in {name}")
    return BilinearForm(u, v, [row.terms for row in result], divisor)


def build_r1cs(form: BilinearForm, na: int, nb: int) -> R1CS:
    """Witness order is [1, a..., b..., products...]. Outputs are linear wires."""
    offset = 1 + na + nb
    p = BN254_SCALAR
    inv = pow(form.div, -1, p)
    return R1CS(
        [{1 + i: c % p for i, c in row.items()} for row in form.U],
        [{1 + na + i: c % p for i, c in row.items()} for row in form.V],
        [{offset + k: 1} for k in range(form.fast_muls)],
        [{offset + i: c * inv % p for i, c in row.items()} for row in form.W],
    )


def verify_r1cs_bn254(trials: int = 32, seed: int = 2026) -> dict:
    """Check every bilinear coefficient and evaluate randomized full-field witnesses."""
    if trials < 1:
        raise ValueError("At least one randomized trial is required")
    rng = Random(seed)
    p = BN254_SCALAR
    rows = []
    for name, (_, ref, na, nb, _, _) in KERNELS.items():
        form = extract_form(name)
        system = build_r1cs(form, na, nb)

        def check(a: list[int], b: list[int]) -> None:
            products = [_dot(u, a) * _dot(v, b) % p for u, v in zip(form.U, form.V, strict=True)]
            witness = [1, *a, *b, *products]
            actual = [_dot(row, witness) % p for row in system.outputs]
            if not system.is_satisfied(witness) or actual != [x % p for x in ref(a, b)]:
                raise ValueError(f"Invalid BN254 witness or output for {name}")

        for i in range(na):
            for j in range(nb):
                check([int(k == i) for k in range(na)], [int(k == j) for k in range(nb)])
        for _ in range(trials):
            check([rng.randrange(p) for _ in range(na)], [rng.randrange(p) for _ in range(nb)])

        naive = NAIVE_MULTS[name]
        rows.append({
            "kernel": name, "divisor": form.div, "num_constraints": system.num_constraints,
            "naive_constraints": naive,
            "saving_pct": round(100 * (naive - system.num_constraints) / naive, 2),
            "basis_pairs_checked": na * nb, "random_witnesses_checked": trials,
            "all_passed": True,
        })
    return {
        "epistemic_grade": "BOUNDED_FINITE_CHECK",
        "field_modulus": str(p), "seed": seed, "all_passed": True, "kernels": rows,
    }


def linear_expression(row: SparseRow, variable) -> str:
    """Render a signed integer linear expression for Circom or Verilog."""
    terms = []
    for i, c in row.items():
        term = variable(i) if abs(c) == 1 else f"{abs(c)} * {variable(i)}"
        terms.append(("- " if c < 0 else "+ ") + term)
    return " ".join(terms).removeprefix("+ ") or "0"


def render_circom() -> str:
    lines = [
        "pragma circom 2.1.0;", "",
        "// Generated by zk_gadgets.py for the BN254 scalar field.", "",
    ]
    for name, (_, _, na, nb, no, _) in KERNELS.items():
        form = extract_form(name)
        lines.extend([
            f"template {name}() {{",
            f"    signal input a[{na}];",
            f"    signal input b[{nb}];",
            f"    signal output out[{no}];",
            f"    signal m[{form.fast_muls}];",
        ])
        if form.div != 1:
            lines.append(f"    var inv_div = {pow(form.div, -1, BN254_SCALAR)};")
        for k, (u, v) in enumerate(zip(form.U, form.V, strict=True)):
            lhs = linear_expression(u, lambda i: f"a[{i}]")
            rhs = linear_expression(v, lambda i: f"b[{i}]")
            lines.append(f"    m[{k}] <== ({lhs}) * ({rhs});")
        for j, w in enumerate(form.W):
            expr = linear_expression(w, lambda i: f"m[{i}]")
            value = expr if form.div == 1 else f"({expr}) * inv_div"
            lines.append(f"    out[{j}] <== {value};")
        lines.extend(["}", ""])
    return "\n".join(lines)


def render_arkworks() -> str:
    lines = [
        "// Generated by zk_gadgets.py.",
        "use ark_ff::PrimeField;",
        "use ark_r1cs_std::fields::fp::FpVar;", "",
        "fn linear<F: PrimeField>(values: &[FpVar<F>], terms: &[(usize, i64)]) -> FpVar<F> {",
        "    terms.iter().fold(FpVar::Constant(F::from(0u64)), |acc, &(i, c)| {",
        "        let coefficient = F::from(c.unsigned_abs());",
        "        let term = &values[i] * coefficient;",
        "        if c < 0 { acc - term } else { acc + term }",
        "    })",
        "}", "",
    ]
    for name, (_, _, na, nb, no, _) in KERNELS.items():
        form = extract_form(name)
        lines.append(
            f"pub fn {name}<F: PrimeField>(a: &[FpVar<F>; {na}], b: &[FpVar<F>; {nb}]) -> [FpVar<F>; {no}] {{"
        )
        if form.div != 1:
            lines.append(f'    let inv_div = F::from({form.div}u64).inverse().expect("noninvertible divisor");')
        lines.append("    let m = [")
        for u, v in zip(form.U, form.V, strict=True):
            lines.append(f"        linear(a, &{list(u.items())}) * linear(b, &{list(v.items())}),")
        lines.extend(["    ];", "    ["])
        scale = " * inv_div" if form.div != 1 else ""
        lines.extend(f"        linear(&m, &{list(w.items())}){scale}," for w in form.W)
        lines.extend(["    ]", "}", ""])
    return "\n".join(lines)


def main() -> None:
    report = verify_r1cs_bn254()
    for relative, content in (
        ("zk/circom/eml_fast_bilinear.circom", render_circom()),
        ("zk/arkworks/eml_fast_bilinear.rs", render_arkworks()),
        ("zk_r1cs_report.json", json.dumps(report, indent=2) + "\n"),
    ):
        path = HERE / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    rows = report["kernels"]
    def counts(key: str) -> int:
        return sum(row[key] for row in rows)

    print(f"BN254_R1CS_OK kernels={len(rows)} constraints={counts('num_constraints')} "
          f"naive={counts('naive_constraints')} basis_pairs={counts('basis_pairs_checked')} "
          f"random_witnesses={counts('random_witnesses_checked')}")


if __name__ == "__main__":
    main()

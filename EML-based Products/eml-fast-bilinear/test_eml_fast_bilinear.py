"""Cross-check all 13 kernels in Python, C99, Verilog and BN254 R1CS."""
from __future__ import annotations

import ast
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import benchmark_fhe_and_block as BF
import eml_fast_bilinear as EFB
import rtl_area_report as RAR
import zk_gadgets as ZK


@pytest.mark.parametrize("name", EFB.KERNELS)
def test_int64_and_float64(name):
    fn, ref, na, nb, no, _ = EFB.KERNELS[name]
    rng = np.random.default_rng(2026)
    for _ in range(25):
        a = list(rng.integers(-50, 51, size=na, dtype=np.int64))
        b = list(rng.integers(-50, 51, size=nb, dtype=np.int64))
        actual = fn(a, b)
        assert len(actual) == no and all(isinstance(x, np.int64) for x in actual)
        assert actual == ref(a, b)

        a_f = list(rng.standard_normal(na))
        b_f = list(rng.standard_normal(nb))
        np.testing.assert_allclose(fn(a_f, b_f), ref(a_f, b_f), rtol=1e-12, atol=1e-11)


@pytest.mark.parametrize("name", EFB.KERNELS)
def test_finite_field_depth_one(name):
    fn, ref, na, nb, no, _ = EFB.KERNELS[name]
    rng = np.random.default_rng(7)
    for _ in range(16):
        a = [BF.MeteredFieldElem(x) for x in rng.integers(0, BF.PRIME, size=na)]
        b = [BF.MeteredFieldElem(x) for x in rng.integers(0, BF.PRIME, size=nb)]
        BF.MeteredFieldElem.reset()
        actual = fn(a, b, div_fn=BF._fp_div)
        assert BF.MeteredFieldElem.ct_muls == int(name.rsplit("_", 1)[1][:-4])
        assert len(actual) == no and max(x.depth for x in actual) == 1

        BF.MeteredFieldElem.reset()
        assert [x.val for x in actual] == [x.val for x in ref(a, b)]
        assert BF.MeteredFieldElem.ct_muls == RAR.NAIVE_MULTS[name]


def test_c99_all_kernels(tmp_path):
    exe = tmp_path / "verify"
    subprocess.run(
        ["gcc", "-O2", "-std=c99", "-Wall", "-Wextra", "-Werror",
         str(HERE / "c99" / "verify_kernels.c"), "-o", str(exe)],
        check=True,
    )
    output = subprocess.check_output([str(exe)], text=True)
    assert output.strip() == "C99_VERIFY_OK total_scalar_checks=164000"


def test_c99_full_int32(tmp_path):
    """Check both C implementations against unbounded Python under UBSan."""
    source = ['#include "fast_bilinear_kernels.h"', '#include <stdio.h>', 'int main(void) {']
    inputs, expected = [], []
    rng = np.random.default_rng(20261221)
    lo, hi = -(1 << 31), (1 << 31) - 1
    for name, (_, ref, na, nb, no, _) in EFB.KERNELS.items():
        pairs = [([x] * na, [y] * nb) for x in (lo, hi) for y in (lo, hi)]
        pairs.append(([lo] + [0] * (na - 1), [lo] + [0] * (nb - 1)))
        for row in rng.integers(lo, hi + 1, size=(1024, na + nb)).tolist():
            pairs.append((row[:na], row[na:]))
        for a, b in pairs:
            inputs.extend(a + b)
            expected.extend(((x + 2**63) % 2**64) - 2**63 for x in ref(a, b))
        source.append(f"""
    for (int trial = 0; trial < {len(pairs)}; ++trial) {{
        int64_t a[{na}], b[{nb}], fast[{no}], naive[{no}];
        if (fread(a, sizeof a, 1, stdin) != 1 || fread(b, sizeof b, 1, stdin) != 1) return 1;
        {name}(a, b, fast);
        {name}_ref(a, b, naive);
        for (int i = 0; i < {no}; ++i) {{
            if (fast[i] != naive[i]) {{
                fprintf(stderr, "{name} trial %d component %d mismatch\\n", trial, i);
                return 2;
            }}
        }}
        fwrite(fast, sizeof fast, 1, stdout);
    }}""")
    source.append("}")
    exe = tmp_path / "full_range"
    subprocess.run(
        ["gcc", "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-fsanitize=undefined",
         "-fno-sanitize-recover=undefined", "-I", str(HERE / "c99"), "-x", "c", "-", "-o", str(exe)],
        input="\n".join(source), text=True, check=True,
    )
    output = subprocess.check_output([str(exe)], input=np.asarray(inputs, dtype=np.int64).tobytes())
    np.testing.assert_array_equal(np.frombuffer(output, dtype=np.int64), expected)


def test_rtl_all_modules():
    modules = {p.stem: p for p in RAR.RTL_DIR.glob("*.v") if p.stem != "tb_all_kernels"}
    assert len(modules) == 13 and modules.keys() == EFB.KERNELS.keys() == RAR.NAIVE_MULTS.keys()
    for name, path in modules.items():
        info = RAR.analyze_rtl_file(path)
        _, _, na, nb, no, _ = EFB.KERNELS[name]
        assert (info["inputs"], info["outputs"]) == (na + nb, no)
        assert info["rtl_dsp48_mults"] == int(name.rsplit("_", 1)[1][:-4])
        assert info["rtl_dsp48_mults"] < info["naive_dsp48_mults"]
        assert info["multiplicative_depth"] == 1


def test_iverilog_all_modules(tmp_path):
    if not (iverilog := shutil.which("iverilog")) or not (vvp := shutil.which("vvp")):
        pytest.skip("Icarus Verilog and vvp are needed for live simulation")
    exe = tmp_path / "sim"
    subprocess.run(
        [iverilog, "-g2001", "-s", "tb_all_kernels", "-o", str(exe),
         *map(str, sorted(RAR.RTL_DIR.glob("*.v")))],
        check=True,
    )
    output = subprocess.check_output([vvp, str(exe)], text=True)
    assert output.splitlines()[0] == "RTL_VERIFY_OK modules=13 total_scalar_checks=1751"


def test_bn254_r1cs():
    report = ZK.verify_r1cs_bn254()
    rows = report["kernels"]
    assert report["all_passed"] and len(rows) == 13
    assert sum(row["basis_pairs_checked"] for row in rows) == 522
    assert sum(row["random_witnesses_checked"] for row in rows) == 416
    assert sum(row["num_constraints"] for row in rows) == 197
    for row in rows:
        name = row["kernel"]
        _, _, na, nb, _, _ = EFB.KERNELS[name]
        form = ZK.extract_form(name)
        system = ZK.build_r1cs(form, na, nb)
        assert system.num_constraints == row["num_constraints"] == int(name.rsplit("_", 1)[1][:-4])
        witness = [1] + [0] * (na + nb + system.num_constraints)
        assert system.is_satisfied(witness)
        witness[-1] = 1
        assert not system.is_satisfied(witness)


@pytest.mark.parametrize("name", EFB.KERNELS)
def test_arb_256b_and_exact_coefficients(name):
    flint = pytest.importorskip("flint")
    fn, ref, na, nb, _, _ = EFB.KERNELS[name]
    form = ZK.extract_form(name)
    for i in range(na):
        for j in range(nb):
            a = [int(k == i) for k in range(na)]
            b = [int(k == j) for k in range(nb)]
            products = [u.get(i, 0) * v.get(j, 0) for u, v in zip(form.U, form.V, strict=True)]
            assert [ZK._dot(w, products) for w in form.W] == [form.div * x for x in ref(a, b)]

    with flint.ctx.workprec(256):
        a = [flint.arb(i - 4) / 13 for i in range(na)]
        b = [flint.arb(3 - j) / 17 for j in range(nb)]
        for x, y in zip(fn(a, b), ref(a, b), strict=True):
            diff = x - y
            assert diff.contains(0) and abs(diff).upper() < flint.arb("1e-55")


def test_circom_export_syntax(tmp_path):
    source = HERE / "zk" / "circom" / "eml_fast_bilinear.circom"
    text = source.read_text()
    assert text == ZK.render_circom()
    assert text.startswith("pragma circom 2.1.0;")
    templates = dict(re.findall(r"template (\w+)\(\) \{\n(.*?)\n\}", text, re.S))
    assert templates.keys() == EFB.KERNELS.keys()
    for name, body in templates.items():
        _, _, na, nb, no, div = EFB.KERNELS[name]
        statements = iter(body.splitlines())
        count = int(name.rsplit("_", 1)[1][:-4])
        assert [next(statements).strip() for _ in range(4)] == [
            f"signal input a[{na}];", f"signal input b[{nb}];",
            f"signal output out[{no}];", f"signal m[{count}];",
        ]
        if div != 1:
            assert next(statements).strip() == f"var inv_div = {pow(div, -1, ZK.BN254_SCALAR)};"
        for target, size in (("m", count), ("out", no)):
            for i in range(size):
                statement = next(statements).strip()
                prefix = f"{target}[{i}] <== "
                assert statement.startswith(prefix) and statement.endswith(";")
                expression = ast.parse(statement[len(prefix):-1], mode="eval").body
                if target == "m":
                    assert isinstance(expression, ast.BinOp) and isinstance(expression.op, ast.Mult)
                assert not any(isinstance(node, (ast.Div, ast.FloorDiv)) for node in ast.walk(expression))
        assert list(statements) == []

    if compiler := (shutil.which("circom") or shutil.which("circom2")):
        shutil.copyfile(source, tmp_path / source.name)
        for name in templates:
            (tmp_path / "main.circom").write_text(
                f'pragma circom 2.1.0;\ninclude "{source.name}";\ncomponent main = {name}();\n'
            )
            result = subprocess.run([compiler, "main.circom", "--r1cs", "--O2"], cwd=tmp_path,
                                    check=True, capture_output=True, text=True)
            count = int(name.rsplit("_", 1)[1][:-4])
            assert re.search(rf"^non-linear constraints: {count}$", result.stdout, re.M)
            assert re.search(r"^linear constraints: 0$", result.stdout, re.M)


def test_arkworks_export_syntax():
    source = HERE / "zk" / "arkworks" / "eml_fast_bilinear.rs"
    text = source.read_text()
    assert text == ZK.render_arkworks()
    assert set(re.findall(r"pub fn (\w+)<F: PrimeField>", text)) == EFB.KERNELS.keys()
    assert text.count("linear(a, &") == text.count("linear(b, &") == 197

    if rustfmt := shutil.which("rustfmt"):
        subprocess.run([rustfmt, "--edition", "2021", "--emit", "stdout", str(source)],
                       check=True, capture_output=True, text=True)


def test_paired_xc7_report():
    import hashlib
    import json
    import yosys_synth_report as synthesis

    report = json.loads((HERE / "yosys_synthesis_report.json").read_text())
    assert report["epistemic_grade"] == "YOSYS_XILINX_SYNTHESIS"
    assert report["family"] == "xc7" and report["pre_fix_revision"] == synthesis.PRE_FIX
    assert tuple(row["kernel"] for row in report["kernels"]) == synthesis.CORRECTED
    for row in report["kernels"]:
        source = (RAR.RTL_DIR / (row["kernel"] + ".v")).read_bytes()
        assert row["fast"]["rtl_sha256"] == hashlib.sha256(source).hexdigest()
        assert row["pre_fix_fast"]["rtl_sha256"] != row["fast"]["rtl_sha256"]
        for key in ("reference", "fast", "pre_fix_fast"):
            counts = row[key]
            cells = counts["cell_types"]
            assert counts["total_cells"] == sum(cells.values())
            assert counts["DSP48E1"] == cells["DSP48E1"]
            assert counts["LUTs"] == sum(cells.get(f"LUT{i}", 0) for i in range(1, 7))

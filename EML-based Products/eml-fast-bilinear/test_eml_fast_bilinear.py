"""Comprehensive pytest suite for eml-fast-bilinear (all 11 kernels: int64, float64, F_p, C99, RTL)."""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import benchmark_fhe_and_block as BF
import eml_fast_bilinear as EFB
import rtl_area_report as RAR


def test_all_11_kernels_exact_over_integers_and_float64():
    assert len(EFB.KERNELS) == 11
    rng = np.random.default_rng(2026)
    for name, (fn, ref_fn, na, nb, no, div_val) in EFB.KERNELS.items():
        for _ in range(25):
            a_i = [int(x) for x in rng.integers(-50, 51, size=na)]
            b_i = [int(x) for x in rng.integers(-50, 51, size=nb)]
            assert fn(a_i, b_i) == ref_fn(a_i, b_i), f"int64 mismatch on {name}"

            a_f = [float(x) for x in rng.standard_normal(na)]
            b_f = [float(x) for x in rng.standard_normal(nb)]
            out_f = fn(a_f, b_f)
            ref_f = ref_fn(a_f, b_f)
            assert np.allclose(out_f, ref_f, atol=1e-11), f"float64 mismatch on {name}"


def test_all_11_kernels_exact_over_finite_field_depth_1():
    rng = np.random.default_rng(7)
    for name, (fn, ref_fn, na, nb, no, div_val) in EFB.KERNELS.items():
        a_fp = [BF.MeteredFieldElem(int(x)) for x in rng.integers(1, 100000, size=na)]
        b_fp = [BF.MeteredFieldElem(int(x)) for x in rng.integers(1, 100000, size=nb)]
        BF.MeteredFieldElem.reset()
        out_fast = fn(a_fp, b_fp, div_fn=BF._fp_div)
        fast_muls = BF.MeteredFieldElem.ct_muls
        depth = max(x.depth for x in out_fast)

        BF.MeteredFieldElem.reset()
        out_ref = ref_fn(a_fp, b_fp)
        ref_muls = BF.MeteredFieldElem.ct_muls

        assert all(x.val == y.val for x, y in zip(out_fast, out_ref)), f"F_p mismatch on {name}"
        assert depth == 1, f"Expected depth=1 on {name}, got {depth}"
        assert fast_muls < ref_muls, f"No mult reduction on {name}: {fast_muls} vs {ref_muls}"


def test_c99_all_11_kernels_compile_and_verify():
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        # 1. Existing 90k scalar check harness
        exe1 = td_p / "verify9"
        subprocess.run(["gcc", "-O2", "-std=c99", str(HERE / "c99" / "verify_kernels.c"), "-o", str(exe1)], check=True)
        out = subprocess.check_output([str(exe1)], text=True)
        assert "C99_VERIFY_OK" in out

        # 2. Verify cmat2_21mult and quat_8mult in C99 with -Wall -Wextra
        src2 = td_p / "verify_extra.c"
        exe2 = td_p / "verify_extra"
        src2.write_text(
            f'#include <stdint.h>\n#include <stdlib.h>\n#include "{HERE / "c99" / "fast_bilinear_kernels.h"}"\n'
            'int main(void) {\n'
            '  srand(42);\n'
            '  for (int t = 0; t < 2000; ++t) {\n'
            '    int64_t a8[8], b8[8], o1[8], o2[8];\n'
            '    for (int i = 0; i < 8; ++i) { a8[i] = (rand()%41)-20; b8[i] = (rand()%41)-20; }\n'
            '    cmat2_21mult(a8, b8, o1); cmat2_21mult_ref(a8, b8, o2);\n'
            '    for (int i = 0; i < 8; ++i) if (o1[i] != o2[i]) return 1;\n'
            '    int64_t q1[4], q2[4], qo1[4], qo2[4];\n'
            '    for (int i = 0; i < 4; ++i) { q1[i] = (rand()%41)-20; q2[i] = (rand()%41)-20; }\n'
            '    quat_8mult(q1, q2, qo1); quat_8mult_ref(q1, q2, qo2);\n'
            '    for (int i = 0; i < 4; ++i) if (qo1[i] != qo2[i]) return 2;\n'
            '  }\n'
            '  return 0;\n'
            '}\n'
        )
        subprocess.run(["gcc", "-O2", "-std=c99", "-Wall", "-Wextra", str(src2), "-o", str(exe2)], check=True)
        subprocess.run([str(exe2)], check=True)


def test_rtl_all_11_verilog_modules_structural():
    v_files = sorted(p for p in (HERE / "rtl").glob("*.v") if p.name != "tb_all_kernels.v")
    assert len(v_files) == 11
    for p in v_files:
        info = RAR.analyze_rtl_file(p)
        assert info["rtl_dsp48_mults"] < info["naive_dsp48_mults"]
        assert info["multiplicative_depth"] == 1

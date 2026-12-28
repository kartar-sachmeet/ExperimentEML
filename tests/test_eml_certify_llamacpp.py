"""Tests for the llama.cpp numerical audit (experiments/eml_certify_llamacpp). They run the real ggml CPU library.

The library is built on first use from the pinned commit (needs cmake, g++ and, if /tmp was cleared, network)."""
import json
import math
import subprocess
import sys
import time
import unittest
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / "experiments" / "eml_certify_llamacpp"
REPORT = REPO / "docs" / "research" / "EML_CERTIFY_LLAMACPP_AUDIT.json"
_NAMES = ("build", "common", "continuum", "family_a", "family_b", "family_c", "family_d", "run_audit")
# These modules have generic names shared with other audits, so import them in isolation.
_saved = {m: sys.modules.pop(m) for m in _NAMES if m in sys.modules}
sys.path.insert(0, str(ROOT))
try:
    import build
    import common
    import continuum
    import family_a
    import family_b
    import family_c
    import family_d
    import run_audit
finally:
    sys.path.remove(str(ROOT))
    for _m in _NAMES:
        sys.modules.pop(_m, None)
    sys.modules.update(_saved)

REPROS = sorted((ROOT / "repros").glob("f*.py"))


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.libs = {"native": common.Lib(), "scalar": common.Lib("scalar")}
        cls.lib = cls.libs["native"]
        cls.report = json.loads(REPORT.read_text())

    # ---- source and oracle
    def test_source_is_the_pinned_clean_commit(self):
        self.assertEqual(build.SHA, "b95d4dc4cb72b8a12559b8a853e03345957bcd19")
        build.check_source()

    def test_arb_oracle_is_correctly_rounded(self):
        """The round-to-odd oracle must agree with direct 400-bit Arb rounding to fp32, fp16 and bf16."""
        from flint import arb, ctx
        x = np.random.default_rng(5).uniform(-8, 8, 300).astype(np.float32).astype(np.float64)
        got = common.arb_ref("silu", x)
        old, ctx.prec = ctx.prec, 400
        try:
            for a, g in zip(x, got):
                e = arb(a) / (1 + (-arb(a)).exp())
                for dt in ("fp32", "fp16", "bf16"):
                    r = float(common.round_to(np.array([g]), dt)[0])
                    d = abs(e - arb(r))
                    for toward in (-np.inf, np.inf):  # no neighbour in the format may be closer
                        enc = common.round_to(np.array([r + math.copysign(1, toward) * 0.75 * float(common.ulp(np.array([r]), dt)[0])]), dt)[0]
                        self.assertFalse(abs(e - arb(float(enc))) < d, (a, dt))
        finally:
            ctx.prec = old

    # ---- family A
    def test_conversions_are_exact_for_all_65536_patterns(self):
        for lib in self.libs.values():
            for k, r in family_a.check_conversions(lib).items():
                self.assertEqual((r["widened"], r["widen_wrong"], r["narrow_wrong"]), (65536, 0, 0), k)

    def test_unary_and_glu_have_no_spurious_nonfinite(self):
        for op in common.UNARY:
            for dt in common.DTYPES:
                r = family_a.check_unary(self.libs, op, dt, stride=41)
                for path in ("simd", "tail", "baseline_x86"):
                    self.assertEqual(r[path]["B1"], 0, (op, dt, path))
                    self.assertTrue(r[path]["same_verdict_with_f64_reference"], (op, dt, path))
                    if (op, dt) != ("gelu", "fp32"):  # served from an fp16 table on purpose
                        self.assertEqual(r[path]["outside_tol"], 0, (op, dt, path))
        for op in common.GLU:
            for dt in common.DTYPES:
                self.assertEqual(family_a.check_glu(self.libs, op, dt, stride=41)["simd"]["B1"], 0, (op, dt))

    def test_monotone_ops_on_every_fp16_and_bf16_value(self):
        self.assertEqual(set(family_a.check_monotone(self.lib).values()), {0})

    def test_f3_expm1(self):
        r = family_a.expm1_cancellation(self.lib)
        zeros, n = r["zero_outputs_for_nonzero_x_below_2^-25"]
        self.assertEqual(zeros, n)
        self.assertTrue(all(v != 0 for v in r["elu_same_x"]))
        self.assertEqual(family_a.random_expm1(self.lib), {"seeds_flagging_nmse_1e-7": 0, "seeds_flagging_allclose": 20, "of": 20})

    # ---- family B
    def test_ordinary_blocks_round_trip(self):
        for q, rows in family_b.probe_table(self.libs).items():
            for name in ("const_1", "const_-1", "const_0.3", "one_hot"):
                self.assertLess(rows[name]["rel_rms"], 1e-3, (q, name))
            for name in ("zero", "negative_zero"):
                self.assertEqual((rows[name]["nonfinite"], rows[name]["erased"]), (0, False), (q, name))
            for name, r in rows.items():
                if r["nonfinite"] and q != "q8_K":
                    self.assertFalse(r["validator_accepts"], (q, name))

    def test_vec_dot_simd_generic_and_exact_agree(self):
        for q, r in family_b.vec_dot_paths_agree(self.libs, 150).items():
            self.assertLess(r["simd_vs_generic"], 1e-6, q)
            self.assertLess(r["simd_vs_exact"], 1e-4, q)

    def test_f1_scale_underflow(self):
        x = (family_b.unit_block() * 1e-4).astype(np.float32)
        blob = self.lib.quantize("q6_K", x)
        self.assertFalse(self.lib.dequantize("q6_K", blob).any())
        self.assertTrue(self.lib.valid("q6_K", blob))
        for q, limit in (("q6_K", 0.08), ("q4_K", 0.1)):  # the same format, decoded by upstream, does hold these blocks
            enc = getattr(family_b, f"encode_{q}")
            for a in (1e-4, 1e-5):
                y = (family_b.unit_block() * a).astype(np.float32)
                self.assertTrue(self.lib.valid(q, enc(y)))
                self.assertLess(family_b.relrms(self.lib.dequantize(q, enc(y)), y), limit)
        z = (family_b.unit_block() * 1e-5).astype(np.float32)
        self.assertGreater(family_b.relrms(self.lib.roundtrip("q4_K", z), z), 1.5)

    def test_f1_threshold_is_about_4096_times_half_the_smallest_fp16(self):
        """About, because the scale search may pick max/31 instead of max/32 for a sub-block."""
        x = np.zeros(256, np.float32)
        for a, erased in ((4096 * 2.0 ** -25 * 0.95, True), (4096 * 2.0 ** -25 * 1.05, False)):
            x[5] = a
            self.assertEqual(not self.lib.roundtrip("q6_K", x).any(), erased)

    def test_f2_only_q8_1_consumers_overflow(self):
        r = family_b.q8_1_sum_overflow(self.libs)
        for q in ("q4_1", "q5_1"):
            for path in ("native", "scalar", "generic_c"):
                self.assertTrue(math.isfinite(r[q]["2046"][path]))
                self.assertFalse(math.isfinite(r[q]["2048"][path]))
        self.assertTrue(all(math.isfinite(r[q]["2048"][p]) for q in ("q4_0", "q4_K") for p in ("native", "scalar")))

    def test_f5_zeros_pass_the_validator(self):
        r = family_b.huge_weights(self.lib)
        for q in ("q3_K", "q6_K"):
            self.assertEqual(r[q]["1e+20"], {"result": "zeros", "validator_accepts": True})
        for q in ("q2_K", "q4_K", "q4_0", "q8_0"):
            self.assertFalse(r[q]["1e+20"]["validator_accepts"])

    # ---- Round 2 adversarial regression tests
    def test_r2_f1_q5_K_and_imatrix_scale_underflow(self):
        """R2 caught Q5_K (omitted from R1) and imatrix paths suffering the exact same F1 d-underflow bug."""
        u = family_b.unit_block()
        ones = np.ones(256, np.float32)
        for a, min_err in ((2e-5, 2.0), (1e-5, 2.5)):
            x = (u * a).astype(np.float32)
            for b in (self.lib.quantize("q5_K", x), self.lib.quantize_imatrix("q5_K", x, ones)):
                self.assertTrue(self.lib.valid("q5_K", b))
                self.assertGreater(family_b.relrms(self.lib.dequantize("q5_K", b), x), min_err)
        x1 = (u * 1e-5).astype(np.float32)
        self.assertGreater(family_b.relrms(self.lib.dequantize("q4_K", self.lib.quantize_imatrix("q4_K", x1, ones)), x1), 1.5)
        self.assertFalse(self.lib.dequantize("q6_K", self.lib.quantize_imatrix("q6_K", (u * 1e-4).astype(np.float32), ones)).any())

    def test_r2_f4_matches_standard_fp32_layernorm_rounding(self):
        """R2 falsification of F4: plain NumPy fp32 LayerNorm matches ggml_norm on 768x1000.1 and fails more constants."""
        x = np.full((1, 768), 1000.1, np.float32)
        m = x.mean(axis=-1, keepdims=True)
        d = x - m
        v = (d * d).mean(axis=-1, keepdims=True)
        for eps in (1e-5, 1e-12):
            np_ln = float((d / np.sqrt(v + np.float32(eps)))[0, 0])
            gg_ln = float(self.lib.norm(x, eps, "norm")[0, 0])
            self.assertAlmostEqual(gg_ln, np_ln, places=5)
        cs = np.exp(np.random.default_rng(0).uniform(np.log(1e-3), np.log(1e4), 1000)).astype(np.float32)
        X = np.repeat(cs[:, None], 768, 1)
        Xm = X.mean(axis=-1, keepdims=True)
        Xd = X - Xm
        Xv = (Xd * Xd).mean(axis=-1, keepdims=True)
        np_wrong = int((np.abs(Xd / np.sqrt(Xv + np.float32(1e-5))).max(1) > 1e-3).sum())
        gg_wrong = int((np.abs(self.lib.norm(X, 1e-5, "norm")).max(1) > 1e-3).sum())
        self.assertGreater(np_wrong, gg_wrong)

    def test_r2_f5_q3_K_imatrix_silently_zeroes_huge_weights(self):
        """R2 check: Q3_K imatrix also silently zeroes 1e20 weights and passes validation (unlike Q6_K imatrix)."""
        x = (family_b.unit_block() * 1e20).astype(np.float32)
        ones = np.ones(256, np.float32)
        b3 = self.lib.quantize_imatrix("q3_K", x, ones)
        self.assertFalse(self.lib.dequantize("q3_K", b3).any())
        self.assertTrue(self.lib.valid("q3_K", b3))
        b6 = self.lib.quantize_imatrix("q6_K", x, ones)
        self.assertFalse(self.lib.valid("q6_K", b6))

    def test_r2_gelu_erf_cutoff_cancellation_within_atol(self):
        """R2 unary check: gelu_erf fp32 has ~57% relative cancellation right at x=-5.5 (vec.h:1015), but abs err < 1e-7."""
        x = np.float32([-5.5])
        got = float(self.lib.unary("gelu_erf", x, "fp32")[0])
        exact = float(common.arb_ref("gelu_erf", x.astype(np.float64))[0])
        self.assertGreater(abs(got - exact) / abs(exact), 0.5)
        self.assertLess(abs(got - exact), 1e-7)

    # ---- family C
    def test_norms_and_softmax_pass(self):
        for k, r in family_c.check_norms(self.libs).items():
            for v in r.values():
                self.assertEqual(v["B1"], 0, k)
                self.assertLess(v.get("max_err_vs_arb", 0), 5e-6, k)
        for k, r in family_c.check_softmax(self.libs).items():
            if not k.endswith("all_masked") and k != "softcap_30":
                for v in r.values():
                    self.assertEqual(v["B1"], 0, k)
                    self.assertLess(v["max_err_vs_arb"], 1e-7, k)

    def test_f4_constant_rows(self):
        r = family_c.constant_rows(self.lib, 1000)
        self.assertGreater(r["n=768,eps=1e-05"]["wrong"], 0)
        self.assertEqual(r["n=1024,eps=1e-12"]["wrong"], 0)
        self.assertEqual(r["example_768x1000.1"]["arb"], 0)
        self.assertEqual(r["example_768x1000.1"]["float64"], 0)

    # ---- family D
    def test_rope_variants_and_f6(self):
        for k, r in family_d.check_yarn(self.libs).items():
            self.assertLess(max(r.values()), 2e-4, k)
        lay = family_d.check_layouts(self.lib)
        self.assertTrue(all(v for k, v in lay.items() if not k.endswith("nonfinite")))
        self.assertEqual((lay["fp16_4e4_nonfinite"], lay["bf16_4e4_nonfinite"]), (0, 0))
        r = family_d.angle_drift(self.libs)["d=128,base=10000,pos=131071"]
        self.assertGreater(r["ggml"], 2 * r["direct_fp32"])
        self.assertLess(r["float64"], 1e-9)

    # ---- baselines and Arb
    def test_random_baselines(self):
        r = family_b.random_baselines(self.lib)
        self.assertEqual([r[f]["seeds_flagging"] for f in ("F1", "F2", "F5")], [0, 0, 0])
        self.assertEqual((r["F1"]["with_1e-5_scaled_randn"], r["F2"]["with_3e4_scaled_randn"]), (20, 20))
        self.assertEqual(family_c.random_norm(self.lib)["seeds_flagging"], 0)
        d = family_d.random_rope(self.lib)
        self.assertEqual((d["seeds_flagging"], d["with_positions_below_131072"]), (2, 20))

    def test_float64_and_arb_flag_all_six(self):
        self.assertEqual(set(run_audit.reference_verdicts(self.lib).values()), {(True, True)})

    def test_exp_polynomial_bound(self):
        r = continuum.expf_polynomial_bound(1 << 13)
        self.assertLess(r["attained_lower_bound_rel"], r["proved_upper_bound_rel"])
        self.assertLess(r["proved_upper_bound_fp32_ulp"], 1.2)
        text = (build.SRC / "ggml/src/ggml-cpu/vec.h").read_text()
        for h in ("0x1.ffffecp-1f", "0x1.fffdb6p-2f", "0x1.555e66p-3f", "0x1.573e2ep-5f", "0x1.0e4020p-7f"):
            self.assertIn(h, text)

    # ---- deliverables
    def test_repros(self):
        self.assertEqual(len(REPROS), 6)
        for script in REPROS:
            with self.subTest(script.stem):
                t = time.time()
                p = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, timeout=60)
                self.assertLess(time.time() - t, 3)
                self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
                self.assertTrue(p.stdout.splitlines()[-1].startswith("REPRODUCED"), p.stdout)

    def test_report_matches_code_and_citations(self):
        r = self.report
        self.assertEqual(r["upstream"]["sha"], build.SHA)
        self.assertEqual([f["id"] for f in r["findings"]], ["F1", "F2", "F3", "F4", "F5", "F6"])
        t = r["totals"]
        self.assertEqual((t["findings"], t["confirmed_defects"], t["confirmed_pr_worthy_unreported"],
                          t["confirmed_already_tracked"], t["confirmed_real_low_severity"], t["downgraded_not_a_bug"],
                          t["reproduced"], t["appear_unreported"], t["already_tracked"], t["arb_unique_findings"]),
                         (6, 5, 1, 3, 1, 1, 6, 2, 3, 0))
        # each citation must still contain the code the finding is about
        anchors = {"F1": ["iscale = -128.f/max_scale", "GROUP_MAX_EPS", "GROUP_MAX_EPS", "max_scale/63.f", "max_scale/63.f", "ggml_validate_row_data"],
                   "F2": ["y[i].s = GGML_CPU_FP32_TO_FP16", "summs +=", "summs +=", "y[i].s = GGML_FP32_TO_FP16(sum*d)"],
                   "F3": ["expf(x) - 1.0f", "expm1f(x)"], "F4": ["float mean = sum/ne00", "1.0f/sqrtf(variance + eps)", "*s = (float)sum"],
                   "F5": ["x[i] * x[i]", "x[i]*x[i]", "abs_scale > max_abs_scale", "ggml_validate_row_data"], "F6": ["theta *= theta_scale", "powf(freq_base"]}
        md = REPORT.with_suffix(".md").read_text()
        self.assertIn(build.SHA, md)
        for f in r["findings"]:
            self.assertTrue(f["reproduced"] and f["float64_catches"] and f["arb_catches"])
            self.assertFalse(f["arb_unique"] or f["maintainer_confirmed"])
            self.assertTrue((REPO / f["repro"]).exists())
            self.assertIn(f"### {f['id']}", md)
            self.assertEqual(len(f["where"]), len(anchors[f["id"]]))
            for where, code in zip(f["where"], anchors[f["id"]]):
                path, lines = where.rsplit(":", 1)
                a, b = (lines.split("-") * 2)[:2]
                self.assertIn(code, "\n".join((build.SRC / path).read_text().splitlines()[int(a) - 1:int(b)]), where)


if __name__ == "__main__":
    unittest.main()

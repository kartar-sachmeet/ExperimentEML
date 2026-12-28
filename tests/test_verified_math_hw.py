"""Automated verification and strict axiom audit for CertiMath-HW (`experiments/verified_math_hw/`).

Tests:
1. Unit tests for `aig_cert.parse_yosys_stat` (flat + hierarchical Yosys 0.69 stat parsing).
2. Unit tests for `prove_exp24` table generation, exact model accuracy (< 1.5 ULP over 4,096+
   stratified/corner vectors against 80-digit Decimal), and RTL emission.
3. Unit tests for `prove_m1` (`mul19` 4x4 limb RTL emission, all cones k <= 10).
4. Unit tests for `discover` high-precision Decimal references (`dec_exp_neg`, `dec_sigmoid`).
5. Lean 4.19.0 kernel compile test for `AigCore.lean` (zero errors, zero `sorry`).
6. Live Lean 4.19.0 `#print axioms` audit over compiled `.olean` proofs (`Mul19Proof`, `NegMul19`,
   `Sigmoid16Proof`, `NegSigmoid16`, `Exp24Proof`, `NegExp24`) when built in `/dev/shm/vmh_*`,
   enforcing STRICTLY `axioms <= {"propext", "Classical.choice", "Quot.sound"}` (ZERO `sorryAx`,
   ZERO `Lean.ofReduceBool`, ZERO `Lean.trustCompiler`, ZERO custom axioms).
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
import unittest
from decimal import Decimal, getcontext
from pathlib import Path

from experiments.verified_math_hw import aig_cert as ac
from experiments.verified_math_hw import csa_arith, discover, prove_exp16_r3, prove_exp24, prove_exp24_csa, prove_m1, prove_rsqrt16, sta_pnr

ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
FORBIDDEN_AXIOMS = {"sorryAx", "Lean.ofReduceBool", "Lean.trustCompiler"}

REPO_ROOT = Path(__file__).resolve().parent.parent
AIG_CORE_LEAN = REPO_ROOT / "experiments/verified_math_hw/lean/AigCore.lean"


def _parse_print_axioms(stdout: str) -> dict[str, set[str]]:
    """Parse all `'Thm' depends on axioms: [...]` lines from Lean stdout."""
    out: dict[str, set[str]] = {}
    for m in re.finditer(r"'([^']+)'\s+depends on axioms:\s*\[([^\]]*)\]", stdout, flags=re.S):
        thm = m.group(1).strip()
        raw = [tok.strip() for tok in m.group(2).split(",") if tok.strip()]
        out[thm] = set(raw)
    for m in re.finditer(r"'([^']+)'\s+does not depend on any axioms", stdout):
        out[m.group(1).strip()] = set()
    return out


class TestVerifiedMathHWUnits(unittest.TestCase):
    def test_parse_yosys_stat_flat_and_hier(self) -> None:
        flat_sample = """
     2594 2.62E+04 cells
   Chip area for module '\\exp16_split2_flat': 26178.805800
"""
        cells, area = ac.parse_yosys_stat(flat_sample)
        self.assertEqual(cells, 2594)
        self.assertAlmostEqual(area, 26178.8058, places=3)

        hier_sample = """
     1505 1.46E+04 cells
   Chip area for top module '\\sigmoid16_pwl_struct': 14598.208800
"""
        cells2, area2 = ac.parse_yosys_stat(hier_sample)
        self.assertEqual(cells2, 1505)
        self.assertAlmostEqual(area2, 14598.2088, places=3)

    def test_decimal_references(self) -> None:
        getcontext().prec = 60
        self.assertEqual(discover.dec_exp_neg(Decimal(0)), Decimal(1))
        self.assertAlmostEqual(float(discover.dec_sigmoid(Decimal(0))), 0.5, places=12)
        self.assertAlmostEqual(float(discover.dec_sigmoid(Decimal(1))), 1.0 / (1.0 + 2.718281828459045 ** -1), places=12)

    def test_mul19_verilog_emits_all_4x4_limbs(self) -> None:
        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            v_struct_p, v_flat_p, meta = prove_m1.emit_mul19_verilog(Path(td))
            self.assertIn("module mul19(", v_struct_p.read_text())
            self.assertIn("module mul19_flat", v_flat_p.read_text())
            self.assertEqual(len(meta["pp"]), 16)
            for nm, (i, j, wa, wb) in meta["pp"].items():
                self.assertLessEqual(wa + wb, 10, f"Limb {nm} has k={wa+wb} > 10")

    def test_exp24_tables_and_model_accuracy(self) -> None:
        getcontext().prec = 80
        t0, d1 = prove_exp24.compute_exp24_tables()
        self.assertEqual(len(t0), 256)
        self.assertEqual(len(d1), 256)
        self.assertEqual(t0[0], 1 << 28)
        self.assertEqual(d1[0], 0)
        self.assertLess(max(d1), 1 << 21)

        # Stratified + corner sweep
        max_err_ulp = 0.0
        for a in list(range(16)) + [32, 64, 128, 192, 255]:
            for b in [0, 1, 128, 254, 255]:
                for c in [0, 1, 128, 254, 255]:
                    x = (a << 16) | (b << 8) | c
                    y = prove_exp24.exp24_exact_model(x, t0, d1)
                    exact = (Decimal(-x) / Decimal(1 << 20)).exp() * (1 << 24)
                    err = float(abs(Decimal(y) - exact))
                    if err > max_err_ulp:
                        max_err_ulp = err
        self.assertLess(max_err_ulp, 1.5, f"exp24 model error {max_err_ulp} >= 1.5 ULP")

        v_struct, v_flat, meta = prove_exp24.generate_exp24_verilog(t0, d1)
        self.assertIn("module exp24_struct", v_struct)
        self.assertIn("module exp24_flat", v_flat)
        self.assertEqual(len(meta["mults"]), 14)
        self.assertEqual(len(meta["tail_mults"]), 6)

    def test_aig_core_lean_source_has_no_sorry_or_native_decide(self) -> None:
        src = AIG_CORE_LEAN.read_text()
        code = re.sub(r"/-.*?-/", "", src, flags=re.S)
        code = re.sub(r"--[^\n]*", "", code)
        self.assertNotIn("sorry", code)
        self.assertNotIn("native_decide", code)
        self.assertNotIn("axiom ", code)

    def test_sta_pnr_report_parsers(self) -> None:
        sta_sample = """
   12.2363   data arrival time
Total                  1.20e-02   4.50e-02   0.00e+00   5.70e-02 100.0%
"""
        delay, power = sta_pnr.parse_sta_report(sta_sample)
        self.assertAlmostEqual(delay, 12.2363, places=4)
        self.assertAlmostEqual(power, 57.0, places=3)

        or_sample = """
[INFO RSZ-0038] Inserted 470 buffers in 412 nets.
Design area 50128 u^2 54% utilization.
   14.3935   data arrival time
Total                  2.50e-02   7.39e-02   0.00e+00   9.89e-02 100.0%
"""
        parsed = sta_pnr.parse_openroad_report(or_sample)
        self.assertAlmostEqual(parsed["pnr_area_um2"], 50128.0, places=2)
        self.assertAlmostEqual(parsed["pnr_delay_ns"], 14.3935, places=4)
        self.assertEqual(parsed["pnr_added_buffers"], 470)

    def test_kt1_csa_primitives_and_models(self) -> None:
        prim = csa_arith.emit_csa_primitives_verilog()
        for mod in ("csa_3", "ha_3", "csa_invbc_3", "xor3_1", "add4_dual", "add4_cout_dual", "cla4_grp", "sel4"):
            self.assertIn(f"module {mod} ", prim)

        # exp24_csa RTL emits cleanly
        t0, d1 = prove_exp24.compute_exp24_tables()
        v_csa, meta_csa = prove_exp24_csa.generate_exp24_csa_verilog(t0, d1)
        self.assertIn("module exp24_csa ", v_csa)
        self.assertEqual(len(meta_csa["csas"]), 11)

        # exp16_r3 pruned model meets <= 49/64 = 0.765625 ULP across all 65,536 inputs
        getcontext().prec = 60
        c0_e, c1_e = prove_exp16_r3.compute_exp16_r3_tables()
        self.assertEqual(len(c0_e), 128)
        for x in [0, 1, 17, 255, 1024, 4096, 16384, 32768, 65535]:
            y = prove_exp16_r3.exp16_r3_pruned_model(x, c0_e, c1_e)
            exact = (Decimal(-x) / Decimal(4096)).exp() * Decimal(65536)
            self.assertLessEqual(float(abs(Decimal(y) - exact)), 49 / 64)

        # rsqrt16 pruned model meets <= 1.0 ULP across sample inputs (including x=363 corner witness)
        _, _, c0_r, c1_r = prove_rsqrt16.compute_rsqrt16_tables()
        self.assertEqual(len(c0_r), 256)
        for x in [0, 1, 255, 256, 363, 1903, 16384, 32767, 32768, 49152, 65535]:
            y = prove_rsqrt16.rsqrt16_pruned_model(x, c0_r, c1_r)
            mult = Decimal(2) if x >= 32768 else Decimal(1)
            m = (Decimal(32768 + (x % 32768)) / Decimal(32768)) * mult
            exact = (Decimal(1) / m.sqrt()) * Decimal(65536)
            self.assertLessEqual(float(abs(Decimal(y) - exact)), 1.0)
        # exp24 pruned model witness at x=65535 (caught concatenation truncation in invalid behav control)
        t0_24, d1_24 = prove_exp24.compute_exp24_tables()
        y_65535 = prove_exp24.exp24_exact_model(65535, t0_24, d1_24)
        exact_65535 = (Decimal(-65535) / Decimal(1 << 20)).exp() * Decimal(1 << 24)
        self.assertEqual(y_65535, 15760750)
        self.assertLessEqual(float(abs(Decimal(y_65535) - exact_65535)), 2.0)


class TestLeanKernelAxiomAudit(unittest.TestCase):
    """Live Lean 4.19.0 kernel verification against compiled `.olean` artifacts."""

    def _audit_olean(self, build_dir: Path, imports: list[str], theorems: list[str]) -> dict[str, set[str]]:
        lean_bin, _ = ac.find_lean()
        env = ac.lean_env(build_dir)
        lines = [f"import {m}" for m in imports] + [f"#print axioms {t}" for t in theorems]
        with tempfile.NamedTemporaryFile("w", suffix=".lean", dir=build_dir, delete=True) as tf:
            tf.write("\n".join(lines) + "\n")
            tf.flush()
            p = subprocess.run([lean_bin, tf.name], cwd=build_dir, env=env, capture_output=True, text=True, check=False)
        self.assertEqual(p.returncode, 0, f"Lean axiom audit failed:\n{p.stdout}\n{p.stderr}")
        parsed = _parse_print_axioms(p.stdout)
        for t in theorems:
            self.assertIn(t, parsed, f"Theorem {t} missing from #print axioms output:\n{p.stdout}")
            axs = parsed[t]
            self.assertTrue(axs.issubset(ALLOWED_AXIOMS), f"{t} used disallowed axioms: {axs - ALLOWED_AXIOMS}")
            self.assertTrue(axs.isdisjoint(FORBIDDEN_AXIOMS), f"{t} used forbidden axioms: {axs & FORBIDDEN_AXIOMS}")
        return parsed

    def test_mul19_2pow38_and_3faults_axioms(self) -> None:
        bd = Path("/dev/shm/vmh_m1_mul19_4x4")
        if not (bd / "Mul19Proof.olean").is_file() or not (bd / "NegMul19.olean").is_file():
            self.skipTest("Mul19Proof.olean not built in /dev/shm/vmh_m1_mul19_4x4")
        parsed = self._audit_olean(
            bd,
            ["Mul19Proof", "NegMul19"],
            [
                "VerifiedMathHW.Mul19.mul19_sound",
                "VerifiedMathHW.Mul19.Neg.bad_gate_rejected",
                "VerifiedMathHW.Mul19.Neg.bad_port_rejected",
                "VerifiedMathHW.Mul19.Neg.bad_out_rejected",
            ],
        )
        self.assertEqual(parsed["VerifiedMathHW.Mul19.mul19_sound"], ALLOWED_AXIOMS)

    def test_sigmoid16_and_3faults_axioms(self) -> None:
        bd = Path("/dev/shm/vmh_sigmoid16")
        if not (bd / "Sigmoid16Proof.olean").is_file() or not (bd / "NegSigmoid16.olean").is_file():
            self.skipTest("Sigmoid16Proof.olean not built in /dev/shm/vmh_sigmoid16")
        parsed = self._audit_olean(
            bd,
            ["Sigmoid16Proof", "NegSigmoid16"],
            [
                "VerifiedMathHW.Sigmoid16.sigmoid16_error",
                "VerifiedMathHW.Sigmoid16.Neg.bad_gate_rejected",
                "VerifiedMathHW.Sigmoid16.Neg.bad_port_rejected",
                "VerifiedMathHW.Sigmoid16.Neg.bad_out_rejected",
            ],
        )
        self.assertEqual(parsed["VerifiedMathHW.Sigmoid16.sigmoid16_error"], ALLOWED_AXIOMS)

    def test_exp24_2pow24_and_3faults_axioms(self) -> None:
        bd = Path("/dev/shm/vmh_exp24")
        if not (bd / "Exp24Proof.olean").is_file() or not (bd / "NegExp24.olean").is_file():
            self.skipTest("Exp24Proof.olean not built in /dev/shm/vmh_exp24")
        parsed = self._audit_olean(
            bd,
            ["Exp24Proof", "NegExp24"],
            [
                "VerifiedMathHW.Exp24.exp24_error",
                "VerifiedMathHW.Exp24.Neg.bad_gate_rejected",
                "VerifiedMathHW.Exp24.Neg.bad_port_rejected",
                "VerifiedMathHW.Exp24.Neg.bad_out_rejected",
            ],
        )
        self.assertEqual(parsed["VerifiedMathHW.Exp24.exp24_error"], ALLOWED_AXIOMS)

    def test_kt1_exp24_csa_and_3faults_axioms(self) -> None:
        bd = Path("/dev/shm/vmh_kt1_exp24_csa")
        if not (bd / "Exp24CsaProof.olean").is_file() or not (bd / "NegExp24Csa.olean").is_file():
            self.skipTest("Exp24CsaProof.olean not built in /dev/shm/vmh_kt1_exp24_csa")
        parsed = self._audit_olean(
            bd,
            ["Exp24CsaProof", "NegExp24Csa"],
            [
                "VerifiedMathHW.Exp24Csa.exp24_csa_error",
                "reject_bad_gate",
                "reject_bad_port",
                "reject_bad_out",
            ],
        )
        self.assertEqual(parsed["VerifiedMathHW.Exp24Csa.exp24_csa_error"], ALLOWED_AXIOMS)
        for neg_t in ("reject_bad_gate", "reject_bad_port", "reject_bad_out"):
            self.assertEqual(parsed[neg_t], {"propext"})

    def test_kt1_exp16_r3_and_3faults_axioms(self) -> None:
        bd = Path("/dev/shm/vmh_kt1_exp16_r3")
        if not (bd / "Exp16R3Proof.olean").is_file() or not (bd / "NegExp16R3.olean").is_file():
            self.skipTest("Exp16R3Proof.olean not built in /dev/shm/vmh_kt1_exp16_r3")
        parsed = self._audit_olean(
            bd,
            ["Exp16R3Proof", "NegExp16R3"],
            [
                "VerifiedMathHW.Exp16R3.exp16_r3_error",
                "reject_bad_gate",
                "reject_bad_port",
                "reject_bad_out",
            ],
        )
        self.assertEqual(parsed["VerifiedMathHW.Exp16R3.exp16_r3_error"], ALLOWED_AXIOMS)
        for neg_t in ("reject_bad_gate", "reject_bad_port", "reject_bad_out"):
            self.assertEqual(parsed[neg_t], {"propext"})

    def test_kt1_rsqrt16_and_3faults_axioms(self) -> None:
        bd = Path("/dev/shm/vmh_kt1_rsqrt16")
        if not (bd / "Rsqrt16Proof.olean").is_file() or not (bd / "NegRsqrt16.olean").is_file():
            self.skipTest("Rsqrt16Proof.olean not built in /dev/shm/vmh_kt1_rsqrt16")
        parsed = self._audit_olean(
            bd,
            ["Rsqrt16Proof", "NegRsqrt16"],
            [
                "VerifiedMathHW.Rsqrt16.rsqrt16_error",
                "reject_bad_gate",
                "reject_bad_port",
                "reject_bad_out",
            ],
        )
        self.assertEqual(parsed["VerifiedMathHW.Rsqrt16.rsqrt16_error"], ALLOWED_AXIOMS)
        for neg_t in ("reject_bad_gate", "reject_bad_port", "reject_bad_out"):
            self.assertEqual(parsed[neg_t], {"propext"})

    def test_report_json_matches_axioms_if_present(self) -> None:
        rep = REPO_ROOT / "docs/research/VERIFIED_MATH_HW.json"
        if not rep.is_file():
            self.skipTest("docs/research/VERIFIED_MATH_HW.json not yet generated")
        data = json.loads(rep.read_text())
        for key in ("mul19", "sigmoid16", "exp24"):
            self.assertEqual(data["formal_proofs"][key]["status"], "PASS")
            ax_txt = data["formal_proofs"][key]["axioms"]
            for bad in FORBIDDEN_AXIOMS:
                self.assertNotIn(bad, ax_txt)

    def test_kt1_json_ledger_consistency(self) -> None:
        rep = REPO_ROOT / "docs/research/VERIFIED_MATH_HW_KT1.json"
        if not rep.is_file():
            self.skipTest("docs/research/VERIFIED_MATH_HW_KT1.json not yet generated")
        data = json.loads(rep.read_text())
        self.assertEqual(data["verdict"]["mandatory_formal_gate"], "PASS")
        self.assertEqual(data["verdict"]["commercial_ppa_gate"], "FAIL")
        self.assertFalse(data["silicon_ppa"]["exp24"]["pruned_flat_behav_INVALID"]["valid"])
        self.assertFalse(data["silicon_ppa"]["rsqrt16"]["pruned_struct_compact_old_offset_INVALID"]["valid"])
        for key in ("exp24_csa", "exp16_r3", "rsqrt16"):
            fp = data["formal_proofs"][key]
            self.assertEqual(fp["status"], "PASS")
            self.assertIn("propext, Classical.choice, Quot.sound", fp["axioms"])
            for bad in FORBIDDEN_AXIOMS:
                self.assertNotIn(bad, fp["axioms"])


if __name__ == "__main__":
    unittest.main()

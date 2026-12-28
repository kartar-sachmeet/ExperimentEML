"""Regression tests for Track 3: Radiation-Hard R2_Log8_z127 / Log4_z7 RTL + IHP 130nm PPA + TT IHP 27a PIO+DMA.

Exercises REAL `iverilog` RTL simulation for:
  1. Exhaustive Hamming(22,16) SEC-DED ECC (22/22 single-bit corrected, 231/231 double-bit detected).
  2. Bit-exact clean arithmetic parity across all 6 16-lane MAC tiles vs Python reference.
  3. Cycle-accurate RP2040 PIO+DMA 50 MHz simulator driving real `tt_um_r1_log8_reuse.sv` RTL
     (bit-exact golden (38001, 38976), exact 80.00% active MAC duty, exact 0.00% idle baseline).
  4. Master JSON ledger consistency checks (real IHP SG13G2 post-OpenROAD PPA, zero-multiplier
     assertions, ECC overhead, 1,000-trial SEU shootout invariants, and Locked Gate verdict).
"""
from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RADHARD_DIR = ROOT / "experiments" / "r2_radhard_rtl"
PIO_DIR = ROOT / "hardware" / "tt_r1_log8_reuse" / "host" / "pio_bringup"
LEDGER_JSON = ROOT / "docs" / "research" / "R2_RADHARD_RTL_AND_TT_PIO.json"
REPORT_MD = ROOT / "docs" / "research" / "R2_RADHARD_RTL_AND_TT_PIO.md"

for _p in (str(RADHARD_DIR), str(PIO_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import host_rp2_stub  # noqa: E402
import pio_sim_verify  # noqa: E402
import tt_ihp27a_pio_dma as pio_kit  # noqa: E402
import ref_model  # noqa: E402
import verify_clean_and_ecc  # noqa: E402


class TestPartARadHardRTL(unittest.TestCase):
    def test_hamming22_16_secded_exhaustive_iverilog(self) -> None:
        res = verify_clean_and_ecc.run_ecc_exhaustive_iverilog()
        self.assertTrue(res["passed"])
        self.assertIn("clean=8/8 sbu=176/176 dbu=1848/1848", res["iverilog_output"])

    def test_clean_rtl_parity_all_6_tiles_iverilog(self) -> None:
        res = verify_clean_and_ecc.run_clean_parity_iverilog(num_trials=64, seed=12345)
        self.assertTrue(res["passed"])
        self.assertEqual(res["scale_mismatches"], 0)
        self.assertEqual(res["ecc_spurious_flags"], 0)
        for tile, count in res["mismatches"].items():
            self.assertEqual(count, 0, f"Parity mismatch on {tile}")

    def test_reset_is_zero_and_uncorrectable_is_failsafe(self) -> None:
        """Audit: z127/z7 banks used to reset to 0x00 (= full scale), and 488/1540 triple upsets with an
        impossible syndrome were reported as corrected single errors."""
        res = verify_clean_and_ecc.run_reset_and_triple_iverilog()
        self.assertEqual(set(res["unloaded_mac_acc"].values()), {0})
        self.assertEqual((res["triple_flagged_uncorrectable"], res["triple_silently_miscorrected"]), (488, 1052))
        self.assertEqual(res["triple_flag_errors"], 0)

    def test_fp8_zero_code_is_as_flip_tolerant_as_z127(self) -> None:
        """Audit: any k flips of FP8 0x00 reach within 7% of what k flips of Log8 0x7F reach."""
        def worst(pe, x, zero, div, k):
            return max(abs(pe(x, zero ^ m)) for m in range(256) if bin(m).count("1") == k) / div
        for k in (1, 2, 3):
            log8 = worst(ref_model.pe_r2_log8_z127, 0, 0x7F, 16384, k)
            fp8 = worst(ref_model.pe_fp8_sat, 0x7E, 0, 50176, k)
            self.assertAlmostEqual(fp8 / log8, 1.05, delta=0.015)

    def test_master_ledger_ihp130_ppa_and_seu_invariants(self) -> None:
        self.assertTrue(LEDGER_JSON.is_file(), "Missing master JSON ledger")
        self.assertTrue(REPORT_MD.is_file(), "Missing master Markdown report")
        data = json.loads(LEDGER_JSON.read_text())

        ppa = data["part_a_ihp130_ppa"]
        tiles = ppa["tiles"]
        for name in (
            "tile_r2_log8_z127",
            "tile_r2_log4_z7",
            "tile_int8_sm_ecc",
            "tile_fp8_sat_ecc",
            "tile_r2_log8_z127_noecc",
            "hamming22_16_unit",
        ):
            self.assertIn(name, tiles)
            self.assertGreater(tiles[name]["pnr_area_um2"], 0.0)
            self.assertGreater(tiles[name]["pnr_power"]["total_mw"], 0.0)

        # R2 tiles strictly verified 0 hardware multipliers
        self.assertTrue(tiles["tile_r2_log8_z127"]["zero_multipliers_asserted"])
        self.assertTrue(tiles["tile_r2_log4_z7"]["zero_multipliers_asserted"])
        self.assertFalse(tiles["tile_int8_sm_ecc"]["zero_multipliers_asserted"])
        self.assertFalse(tiles["tile_fp8_sat_ecc"]["zero_multipliers_asserted"])

        # R2 Log8 z127 & Log4 z7 beat INT8_SM on post-P&R area and power
        self.assertLess(tiles["tile_r2_log8_z127"]["pnr_area_um2"], tiles["tile_int8_sm_ecc"]["pnr_area_um2"])
        self.assertLess(tiles["tile_r2_log4_z7"]["pnr_area_um2"], tiles["tile_r2_log8_z127"]["pnr_area_um2"])
        self.assertLess(
            tiles["tile_r2_log8_z127"]["pnr_power"]["total_mw"],
            tiles["tile_int8_sm_ecc"]["pnr_power"]["total_mw"],
        )

        # Explicit positive Hamming(22,16) ECC overhead
        ov = ppa["hamming22_16_ecc_overhead"]
        self.assertEqual(ov["in_tile_delta_ff_cells"], 6)
        self.assertGreater(ov["in_tile_delta_pnr_area_um2"], 0.0)
        self.assertGreater(ov["in_tile_delta_pnr_power_mw"], 0.0)

        # 1,000-trial RTL SEU shootout invariants
        seu = data["part_a_rtl_seu_shootout"]
        self.assertGreaterEqual(seu["num_trials_per_point"], 1000)

        # 90%-sparse weight-only @ BER=1e-2: R2_Log8_z127 beats both INT8_SM and legacy z0
        sp_w = seu["runs"]["sparse_90"]["weights_only"]["1e-02"]
        self.assertLess(
            sp_w["tile_r2_log8_z127"]["nrmse_all_finite"],
            sp_w["tile_int8_sm_ecc"]["nrmse_all_finite"],
        )
        self.assertLess(
            sp_w["tile_r2_log8_z127"]["nrmse_all_finite"],
            sp_w["tile_r2_log8_z0_ecc"]["nrmse_all_finite"] * 0.4,
        )

        # Un-ECC'd negative control reproduces real FP16 scale crashes (> ECC fail-safe)
        dn_ws = seu["runs"]["dense"]["weights_and_scale"]["1e-02"]
        self.assertGreater(
            dn_ws["tile_r2_log8_z127_noecc"]["crash_rate_pct"],
            dn_ws["tile_r2_log8_z127"]["crash_rate_ecc_failsafe_pct"],
        )
        self.assertGreater(dn_ws["tile_r2_log8_z127"]["ecc_sbu_corrected_pct"], 10.0)

        # Hardware fail-safe: gating in software after the fact must change nothing
        for density in seu["runs"].values():
            for t, m in density["weights_and_scale"]["1e-02"].items():
                self.assertEqual(m["nrmse_all_finite"], m["nrmse_ecc_failsafe"], t)

        # Audit corrections: R2 loses on real-activity power at 90% sparsity, ties FP8 on SEU
        aud = data["part_a_locked_gate"]["audited_40k_trials_and_vcd"]
        self.assertGreater(aud["r2_vs_int8_sparse90_vcd_power_pct"], 5.0)
        _, lo, hi = aud["weights_only_nrmse_ratio_and_ci95"]["fp8_sat_over_r2_nrmse"]
        self.assertTrue(lo < 1.0 < hi)
        w = data["part_a_audit_probes"]["widths"]["tiles"]
        self.assertGreater(w["r2_accecc"]["pnr_area_um2"] / w["r2_base"]["pnr_area_um2"], 1.03)

        # Locked gate present and honest
        lg = data["part_a_locked_gate"]
        self.assertEqual(lg["verdict"], "PARTIAL_AREA_AND_SPARSE_WEIGHT_SEU_ONLY")
        self.assertTrue(lg["sparse_90_weights_only_1e2"]["r2_beats_int8"])


class TestPartBTinyTapeoutPioDma(unittest.TestCase):
    def test_pio_word_packing_and_ring_alignment(self) -> None:
        rings = pio_kit.build_active_power_ring_buffers()
        self.assertEqual(rings["ring_words"], 16)
        self.assertEqual(rings["ring_bytes"], 64)
        self.assertEqual(rings["ring_size_bits"], 6)
        # Every window drives uio_in[3:0] = [0x1, 0x2, 0x2, 0x2, 0x2] -> 0x00022221
        for w in rings["sm2_uio_lo"]:
            self.assertEqual(w, 0x00022221)
        for w in rings["sm3_uio_hi"]:
            self.assertEqual(w, 0x00000000)

    def test_pio_sim_drives_real_tt_rtl_bit_exact_and_80pct_duty(self) -> None:
        res = pio_sim_verify.verify_all(num_power_windows=80)
        self.assertTrue(res["passed"])
        self.assertEqual(tuple(res["selftest"]["got_sums"]), (38001, 38976))
        self.assertTrue(res["selftest"]["bit_exact_match"])
        act = res["active_power_50mhz"]
        self.assertEqual(act["mac_active_cycles"], 80 * 4)
        self.assertAlmostEqual(act["mac_duty_pct"], 80.0, places=3)
        self.assertEqual(act["window_q14_mismatches"], 0)
        self.assertEqual(act["pio_dma_stats"]["effective_asic_clk_mhz"], 50.0)
        self.assertEqual(act["pio_dma_stats"]["total_fifo_stalls"], 0)
        self.assertEqual(act["pio_dma_stats"]["setup_violations"], 0)
        self.assertEqual(act["pio_dma_stats"]["clock_glitches"], 0)
        idle = res["idle_baseline_50mhz"]
        self.assertEqual(idle["mac_active_cycles"], 0)
        self.assertEqual(idle["accumulator_changes"], 0)

    def test_selftest_put_order_matters_on_real_rtl(self) -> None:
        """Audit: feeding SM0 (the clock) first makes the ASIC sample stale pins."""
        seq = pio_kit.build_selftest_cycles()
        good, _ = pio_sim_verify.simulate_pio_step_sequence(seq)
        bad, _ = pio_sim_verify.simulate_pio_step_sequence(seq, put_order=(0, 1, 2, 3))
        self.assertEqual(good, seq)
        self.assertNotEqual(bad, seq)

    def test_real_driver_code_on_both_boards(self) -> None:
        for rp2350 in (True, False):
            with self.subTest(rp2350=rp2350):
                result, board = host_rp2_stub.run_selftest(rp2350)
                self.assertNotIsInstance(result, Exception, result)
                self.assertEqual(result[1], (38001, 38976))
                self.assertLessEqual(board.max_programs, 32)

                run = host_rp2_stub.run_power(rp2350)
                self.assertEqual(run["edges_per_tick"], 0.5)  # 50 MHz at 100 MHz sys_clk
                rows = run["rows"][len(pio_kit.build_weight_load_cycles()):]
                rows = rows[: len(rows) // 5 * 5]
                self.assertEqual(sum(r["step"] for r in rows) / len(rows), 0.8)
                self.assertTrue(all(d.closed and not d.running for d in run["board"].dma))
                self.assertEqual(run["board"].freq, 125_000_000)

                idle = host_rp2_stub.run_power(rp2350, idle=True)
                self.assertEqual(sum(r["step"] for r in idle["rows"]), 0)

    def test_declared_pio_specs_match_real_asm_programs(self) -> None:
        kit, _, _, restore = host_rp2_stub.load_driver(True)
        restore()
        for spec, prog in (("PIO_CLK_NIBBLE_SPEC", "_pio_clk_nibble_20"), ("PIO_DATA_NIBBLE_SPEC", "_pio_data_nibble_20"),
                           ("PIO_CLK_STEP_SPEC", "_pio_clk_nibble_4"), ("PIO_DATA_STEP_SPEC", "_pio_data_nibble_4")):
            want = {k: v for k, v in getattr(kit, spec).items() if k != "name"}
            self.assertEqual(getattr(kit, prog).spec, want)

    def test_kit_imports_on_real_micropython(self) -> None:
        hits = [os.environ.get("MICROPYTHON")] + sorted(glob.glob("/nix/store/*-micropython-*/bin/micropython"))
        exe = next((h for h in hits if h), None)
        if exe is None:
            self.skipTest("no micropython binary ($MICROPYTHON)")
        code = ("import tt_ihp27a_pio_dma as k; r = k.build_active_power_ring_buffers(); "
                "print(k.expected_sums(), r['ring_size_bits'], len(k.build_selftest_cycles()))")
        out = subprocess.run([exe, "-c", code], cwd=PIO_DIR, capture_output=True, text=True)
        self.assertEqual(out.stdout.strip(), "(38001, 38976) 6 25", out.stdout + out.stderr)


if __name__ == "__main__":
    unittest.main()

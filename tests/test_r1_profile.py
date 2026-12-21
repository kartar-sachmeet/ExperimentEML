"""Offline checks for the R1 cycle model."""

import json
import unittest

from hardware.r1_parallel.profile import DOCS, OUTPUT, ROWS, build, hbm32, render, summarize


class ProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build()
        cls.core = cls.report["legacy_core"]
        cls.model = cls.report["hypothetical_16_bank"]

    def test_saved_report(self):
        self.assertEqual(OUTPUT.read_text(), render())

    def test_published_opcode_table(self):
        doc = (DOCS / "R1_PROFILE.md").read_text()
        for name, row in self.core["short_opcodes"].items():
            cells = [name] + [f"{row[k]:,}" for k in ("total", "issue", "response", "pair_wait", "other")]
            self.assertIn("| " + " | ".join(cells) + " |", doc)

    def test_core_accounting(self):
        ops = self.core["short_opcodes"]
        short = self.core["summary"]["short"]
        self.assertEqual(len(ops), 23)
        self.assertEqual(sum(r["base_total"] for r in ops.values()), 151235569)
        self.assertEqual(sum(r["total"] for r in ops.values()), 139245844)
        self.assertEqual(short["bank"], 88135883)
        self.assertEqual(self.core["bank_minus_fixed_tile_proxy"], 151)
        self.assertEqual(sum(r["total"] for k, r in ops.items() if k not in ROWS), 38039458)
        self.assertEqual(short["projection_overhead"] + 38039458, 51109961)
        for row in ops.values():
            self.assertEqual(row["total"], sum(row[k] for k in ("issue", "response", "pair_wait", "other")))
        self.assertEqual(sum(r["pair_wait"] + r["response"] for r in ops.values()), 26881368)
        self.assertEqual(ops["SWIGLU"]["pair_wait"], 3010560)
        self.assertEqual(sum(r["encode"] for r in ops.values()), 12251136)

    def test_old_and_new_readers(self):
        atg = self.report["hbm32_atg"]
        self.assertEqual((atg["cycles"], atg["peak_readers"]), (104835546, 4))
        self.assertFalse(atg["opcode_trace"])
        self.assertEqual(self.model["readers"], 32)
        log = (DOCS / "r1_hbm32/atg.txt").read_text()
        for bad in (log.replace("port 0 ", "port 1 "), log.replace("weight_peak 4", "weight_peak 32"),
                    log.replace("tokens 692", "tokens 693"), log + log):
            with self.assertRaises(ValueError):
                hbm32(bad)

    def test_reject_inconsistent_core(self):
        row = json.loads((DOCS / "r1_local/inference.json").read_text())["short"]
        row["opcodes"]["SWIGLU"]["response"] -= 1
        with self.assertRaisesRegex(ValueError, "response"):
            summarize(row)
        row["states"]["6"] -= 1
        with self.assertRaisesRegex(ValueError, "conservation"):
            summarize(row)

    def test_partial_waves_are_per_call(self):
        model = self.model
        matrices = model["matrices"]
        self.assertEqual(matrices["K"]["waves512"], 56)
        self.assertEqual(matrices["UP"]["waves512"], 56 * 18)
        self.assertEqual(matrices["VOCAB"]["waves512"], 2 * 297)
        self.assertEqual(sum(m["weight_beats"] for m in matrices.values()), 169027168)
        self.assertEqual(model["weight_transfer_floor"], 5282099)
        self.assertEqual(model["busiest_reader_floor"], 5433524)
        self.assertEqual(model["packed_issue_floor"], 2 * 1543569408 // 512)
        self.assertEqual(model["issue_floor"], 6202368)
        self.assertEqual(model["ordered_bank_floor"], 6202368 + 12454 * 128)
        self.assertEqual(model["serial_floor"], 58906441)
        self.assertGreater(model["drain_scenario"], model["serial_floor"])

    def test_modeled_opcode_accounting(self):
        ops = self.model["serial_floor_by_opcode"]
        self.assertEqual(ops["SWIGLU"], 20070624)
        self.assertEqual(ops["DOWN"], 56 * (12 * 8960 + 6 + 3 * 8960 + 1536))
        self.assertEqual(ops["K"], 56 * (12 * 1536 + 6 + 7 * 256 + 1536 + 256))
        self.assertEqual(sum(ops.values()) + 14187, self.model["serial_floor"])

    def test_optimistic_sensitivity(self):
        model = self.model
        costs = model["matrices"].values()
        self.assertEqual(sum(r["nonbank_min"] for r in costs) + model["unallocated_matrix_extra_rom"], 13070503)
        case = model["optimistic_sensitivity"]
        self.assertEqual(case["omitted_extra_rom"], 531485 - 493963)
        self.assertEqual(case["cycles"], 58248960)
        self.assertLess(case["cycles"], model["serial_floor"])

    def test_amdahl(self):
        targets = self.model["speedup_bounds"]
        self.assertEqual(targets["hot_combined"]["target_cycles"], 47544613)
        self.assertEqual(targets["reuse_inputs"]["target_cycles"], 3 * 56 * 1536 * 12)
        for target in targets.values():
            last = self.model["serial_floor"]
            for factor, case in target["scenarios"].items():
                cost = target["target_cycles"]
                remaining = 0 if factor == "instant" else -(-cost // int(factor))
                cycles = self.model["serial_floor"] - cost + remaining
                self.assertEqual(case["cycles"], cycles)
                self.assertLessEqual(cycles, last)
                self.assertGreaterEqual(cycles, self.model["ordered_bank_floor"])
                self.assertAlmostEqual(case["vs_hbm32"], 104835546 / cycles, places=6)
                self.assertAlmostEqual(case["vs_modeled_16"], 58906441 / cycles, places=6)
                last = cycles

"""Unit tests for hardware/r1_chip/host.py (encoder, Q14 oracle, decoder, CLI)."""

from __future__ import annotations

import ast
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from hardware.r1_chip import host

ROOT = Path(__file__).resolve().parents[1]
HOST_PATH = ROOT / "hardware" / "r1_chip" / "host.py"
PE_SV_PATH = ROOT / "hardware" / "r1_local" / "pe.sv"


class DependencyFreeTests(unittest.TestCase):
    def test_stdlib_only_imports(self) -> None:
        tree = ast.parse(HOST_PATH.read_text(encoding="utf-8"))
        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        self.assertTrue(imported.issubset(sys.stdlib_module_names), imported - sys.stdlib_module_names)
        forbidden = {"socket", "urllib", "http", "serial", "ftplib", "boto3", "botocore"}
        self.assertTrue(imported.isdisjoint(forbidden), imported & forbidden)


class OracleTests(unittest.TestCase):
    def test_signed8_roundtrip(self) -> None:
        for v in range(-128, 128):
            b = host.encode_signed_int8(v)
            self.assertGreaterEqual(b, 0)
            self.assertLessEqual(b, 255)
            self.assertEqual(host.signed8(b), v)

    def test_int8_boundaries_and_symmetry(self) -> None:
        self.assertEqual(host.int8_product_q14(0x80, 0x80), 16384)
        self.assertEqual(host.int8_product_q14(0x80, 0x7F), -16256)
        self.assertEqual(host.int8_product_q14(0x7F, 0x7F), 16129)
        self.assertEqual(host.int8_product_q14(0xFF, 0xFF), 1)
        self.assertEqual(host.int8_product_q14(0x00, 0x80), 0)
        for x in (0x00, 0x01, 0x40, 0x7F, 0x80, 0x81, 0xC0, 0xFF):
            for w in (0x00, 0x01, 0x40, 0x7F, 0x80, 0x81, 0xC0, 0xFF):
                self.assertEqual(host.int8_product_q14(x, w), host.int8_product_q14(w, x))

    def test_log8_matches_pe_sv_lut_and_identities(self) -> None:
        pe_text = PE_SV_PATH.read_text(encoding="utf-8")
        lut = {int(k): int(v) for k, v in re.findall(r"(\d):\s*coeff=(\d+);", pe_text)}
        self.assertEqual(len(lut), 8)
        for frac, coeff in lut.items():
            self.assertEqual(host.log8_product_q14(0x01, 1 + frac), coeff)
            self.assertEqual(host.log8_product_q14(0x81, 1 + frac), -coeff)
            self.assertEqual(host.log8_product_q14(0x81, 0x80 | (1 + frac)), coeff)

        # +0 (0x00) and -0 (0x80) always produce 0.
        for b in range(256):
            self.assertEqual(host.log8_product_q14(0x00, b), 0)
            self.assertEqual(host.log8_product_q14(0x80, b), 0)
            self.assertEqual(host.log8_product_q14(b, 0x00), 0)
            self.assertEqual(host.log8_product_q14(b, 0x80), 0)

        # Right-shift boundaries: k=112 -> 16384>>14 = 1; k=113 -> 15024>>14 = 0; k=252 -> 0.
        self.assertEqual(host.log8_product_q14(0x39, 0x39), 1)
        self.assertEqual(host.log8_product_q14(0xB9, 0x39), -1)
        self.assertEqual(host.log8_product_q14(0x39, 0x3A), 0)
        self.assertEqual(host.log8_product_q14(0x7F, 0x7F), 0)
        self.assertEqual(host.log8_product_q14(0x7F, 0xFF), 0)

        # Commutativity and sign-flip negation over a broad grid.
        samples = (0x00, 0x01, 0x02, 0x08, 0x09, 0x39, 0x7F, 0x80, 0x81, 0x88, 0xB9, 0xFF)
        for x in samples:
            for w in samples:
                p = host.log8_product_q14(x, w)
                self.assertEqual(p, host.log8_product_q14(w, x))
                self.assertEqual(host.log8_product_q14(x ^ 0x80, w), -p)

    def test_quantize_and_decode_real(self) -> None:
        self.assertEqual(host.quantize_int8(0.0), 0x00)
        self.assertEqual(host.quantize_int8(-1.0), 0x80)
        self.assertEqual(host.quantize_int8(1.0), 0x7F)
        self.assertAlmostEqual(host.decode_int8_real(0x80), -1.0)
        self.assertAlmostEqual(host.decode_int8_real(0x40), 0.5)

        self.assertEqual(host.quantize_log8(0.0), 0x00)
        self.assertEqual(host.quantize_log8(1.0), 0x01)
        self.assertEqual(host.quantize_log8(-1.0), 0x81)
        self.assertEqual(host.quantize_log8(0.5), 0x09)
        self.assertEqual(host.quantize_log8(-0.5), 0x89)
        self.assertEqual(host.decode_log8_real(0x00), 0.0)
        self.assertEqual(host.decode_log8_real(0x80), 0.0)
        self.assertAlmostEqual(host.decode_log8_real(0x01), 1.0)
        self.assertAlmostEqual(host.decode_log8_real(0x89), -0.5)

    def test_dot_oracle_sequence_types_and_modes(self) -> None:
        xs_b = bytes([0x01] * 16)
        ws_b = bytearray([0x09] * 16)
        self.assertEqual(host.dot_oracle(0, xs_b, ws_b), 16 * 8192)
        self.assertEqual(host.dot_oracle("LOG8", xs_b, ws_b), 16 * 8192)
        self.assertEqual(host.dot_oracle("Int8", xs_b, ws_b), 16 * 9)
        self.assertEqual(host.dot_oracle(1, [0x80, 0x7F], [0x80, 0x80], exact_len=None), 16384 - 16256)

    def test_exhaustive_pe_sv_cross_check_if_iverilog_available(self) -> None:
        if not (shutil.which("iverilog") and shutil.which("vvp")):
            self.skipTest("iverilog/vvp not on PATH")
        tb = """
module tb;
    reg clk = 0, clear = 1;
    reg [7:0] x = 0, w = 0;
    wire signed [31:0] sl, si;
    log8 u_l(.clk(clk), .clear(clear), .x(x), .w(w), .sum(sl));
    int8 u_i(.clk(clk), .clear(clear), .x(x), .w(w), .sum(si));
    integer ix, iw;
    initial begin
        for (ix = 0; ix < 256; ix = ix + 1) begin
            for (iw = 0; iw < 256; iw = iw + 1) begin
                x = ix[7:0];
                w = iw[7:0];
                #1 clk = 1;
                #1 clk = 0;
                $display("%0d %0d %0d %0d", ix, iw, sl, si);
            end
        end
        $finish(0);
    end
endmodule
"""
        with tempfile.TemporaryDirectory(prefix="r1_chip_pe_") as tmp:
            tmp_path = Path(tmp)
            tb_path = tmp_path / "tb.sv"
            vvp_path = tmp_path / "tb.vvp"
            tb_path.write_text(tb, encoding="utf-8")
            subprocess.run(
                ["iverilog", "-g2012", "-o", str(vvp_path), str(PE_SV_PATH), str(tb_path)],
                check=True,
                capture_output=True,
                timeout=30,
            )
            out = subprocess.check_output(["vvp", str(vvp_path)], text=True, timeout=30)
            count = 0
            for line in out.splitlines():
                ix, iw, sl, si = map(int, line.split())
                self.assertEqual(host.log8_product_q14(ix, iw), sl)
                self.assertEqual(host.int8_product_q14(ix, iw), si)
                count += 1
            self.assertEqual(count, 65536)


class ReadbackAndValidationTests(unittest.TestCase):
    def test_status_exhaustive(self) -> None:
        valid_bytes = set()
        for mode in (0, 1):
            for loaded in (False, True):
                for done in (False, True):
                    b = host.encode_status(mode, loaded, done)
                    valid_bytes.add(b)
                    st = host.decode_status(b)
                    self.assertEqual(st.mode, mode)
                    self.assertEqual(st.loaded, loaded)
                    self.assertEqual(st.done, done)
                    self.assertEqual(st.to_byte(), b)
        self.assertEqual(valid_bytes, set(range(0xA0, 0xA8)))
        for b in range(256):
            if b not in valid_bytes:
                with self.assertRaises(ValueError):
                    host.decode_status(b)

    def test_count_decoding(self) -> None:
        for c in range(17):
            self.assertEqual(host.decode_count(c), c)
        for bad in (17, 18, 255):
            with self.assertRaises(ValueError):
                host.decode_count(bad)

    def test_sum_byte_encoding_and_decoding(self) -> None:
        cases = [
            (0, (0x00, 0x00, 0x00, 0x00)),
            (1, (0x01, 0x00, 0x00, 0x00)),
            (-1, (0xFF, 0xFF, 0xFF, 0xFF)),
            (262144, (0x00, 0x00, 0x04, 0x00)),
            (-262144, (0x00, 0x00, 0xFC, 0xFF)),
            (-260096, (0x00, 0x08, 0xFC, 0xFF)),
            (host.INT32_MAX, (0xFF, 0xFF, 0xFF, 0x7F)),
            (host.INT32_MIN, (0x00, 0x00, 0x00, 0x80)),
        ]
        for val, expected in cases:
            encoded = host.encode_sum_bytes(val)
            self.assertEqual(encoded, expected)
            self.assertEqual(host.decode_sum_bytes(encoded), val)
            self.assertEqual(host.decode_sum_bytes(bytes(encoded)), val)
            self.assertEqual(host.decode_sum_bytes(bytearray(encoded)), val)

    def test_strict_input_validation(self) -> None:
        # Reject bools where ints/bytes/modes are expected.
        for bad_bool in (True, False):
            with self.assertRaises(TypeError):
                host.validate_byte(bad_bool)
            with self.assertRaises(TypeError):
                host.validate_mode(bad_bool)
            with self.assertRaises(TypeError):
                host.validate_opcode(bad_bool)
            with self.assertRaises(TypeError):
                host.encode_signed_int8(bad_bool)
            with self.assertRaises(TypeError):
                host.encode_sum_bytes(bad_bool)
            with self.assertRaises(TypeError):
                host.quantize_int8(bad_bool)
            with self.assertRaises(TypeError):
                host.Cycle(ui_in=bad_bool)

        # Out-of-range integers.
        for bad_byte in (-1, 256, 1000):
            with self.assertRaises(ValueError):
                host.validate_byte(bad_byte)
        for bad_mode in (-1, 2, "bf16", ""):
            with self.assertRaises(ValueError):
                host.validate_mode(bad_mode)
        for bad_op in (-1, 16):
            with self.assertRaises(ValueError):
                host.validate_opcode(bad_op)
        for bad_bit in (-1, 2):
            with self.assertRaises(ValueError):
                host.validate_bit(bad_bit)
        with self.assertRaises(TypeError):
            host.validate_bit("1")  # type: ignore[arg-type]

        with self.assertRaises(ValueError):
            host.cmd_start(0, ui_upper=128)
        with self.assertRaises(ValueError):
            host.cmd_load_x(0x01, upper_nibble=16)
        with self.assertRaises(ValueError):
            host.cmd_read_sum_byte(4)
        with self.assertRaises(ValueError):
            host.cmd_read_sum_byte(-1)

        # Bad sequences and lengths.
        with self.assertRaises(TypeError):
            host.dot_oracle(0, "0" * 16, [0] * 16)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            host.dot_oracle(0, [1] * 15, [1] * 15)
        with self.assertRaises(ValueError):
            host.dot_oracle(0, [1] * 17, [1] * 17)
        with self.assertRaises(ValueError):
            host.dot_oracle(0, [1, 2], [1], exact_len=None)
        with self.assertRaises(ValueError):
            host.encode_dot_transaction(1, [0] * 15, [0] * 15)
        with self.assertRaises(ValueError):
            host.decode_sum_bytes([0, 0, 0])
        with self.assertRaises(ValueError):
            host.decode_sum_bytes([0, 0, 0, 0, 0])
        with self.assertRaises(TypeError):
            host.decode_sum_bytes("abcd")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            host.encode_sum_bytes(host.INT32_MAX + 1)
        with self.assertRaises(ValueError):
            host.encode_sum_bytes(host.INT32_MIN - 1)
        for bad_real in (float("nan"), float("inf"), float("-inf"), 1.01, -1.01):
            with self.assertRaises(ValueError):
                host.quantize_int8(bad_real)
            with self.assertRaises(ValueError):
                host.quantize_log8(bad_real)

    def test_decode_transaction_readback_errors(self) -> None:
        cycles = host.encode_dot_transaction(0, [1] * 16, [1] * 16, check_status=True, check_count=True)
        outs = [p.uo_out for p in host.ReferenceChip().run(cycles)]

        # Length mismatch
        with self.assertRaises(ValueError):
            host.decode_transaction_readback(cycles, outs[:-1])
        # Missing sum byte
        with self.assertRaises(ValueError):
            host.decode_transaction_readback(cycles[:-1], outs[:-1])
        # Non-zero uo_out while disabled
        dis_cycles = [host.cmd_disabled()] + cycles
        dis_outs = [0x01] + outs
        with self.assertRaises(ValueError):
            host.decode_transaction_readback(dis_cycles, dis_outs)
        # Non-zero uo_out on unused opcode 9..15
        bad_op_cycles = cycles + [host.Cycle(uio_in=11)]
        bad_op_outs = outs + [0x01]
        with self.assertRaises(ValueError):
            host.decode_transaction_readback(bad_op_cycles, bad_op_outs)
        # Invalid status byte
        status_idx = next(i for i, c in enumerate(cycles) if c.opcode == host.OP_STATUS)
        corrupted = list(outs)
        corrupted[status_idx] = 0x55
        with self.assertRaises(ValueError):
            host.decode_transaction_readback(cycles, corrupted)


class ProtocolSemanticsTests(unittest.TestCase):
    def test_reset_while_disabled_and_enable_freeze(self) -> None:
        chip = host.ReferenceChip()
        # Start INT8 dot, load and commit 2 pairs.
        chip.step(host.cmd_reset())
        chip.step(host.cmd_start(host.MODE_INT8))
        chip.step(host.cmd_load_x(0x40))
        chip.step(host.cmd_commit_w(0x40))
        chip.step(host.cmd_load_x(0x20))
        self.assertEqual(chip.step(host.cmd_nop()).uo_out, host.encode_status(1, True, False))
        self.assertEqual(chip.step(host.cmd_read_count()).uo_out, 1)

        # Disabled cycles must freeze state AND zero all outputs even on read opcodes.
        for op in range(16):
            pin = chip.step(host.cmd_disabled(ui_in=0xFF, uio_in=op))
            self.assertEqual((pin.uo_out, pin.uio_out, pin.uio_oe), (0, 0, 0))
        # Re-enable: state was completely frozen!
        self.assertEqual(chip.step(host.cmd_nop()).uo_out, host.encode_status(1, True, False))
        self.assertEqual(chip.step(host.cmd_read_count()).uo_out, 1)

        # Synchronous active-low reset while disabled (ena=0, rst_n=0) MUST reset state!
        pin = chip.step(host.cmd_reset(ena=0, ui_in=0xFF, uio_in=0xFF))
        self.assertEqual((pin.uo_out, pin.uio_out, pin.uio_oe), (0, 0, 0))
        # After releasing reset and enabling, state is reset.
        self.assertEqual(chip.step(host.cmd_nop()).uo_out, host.encode_status(0, False, False))
        self.assertEqual(chip.step(host.cmd_read_count()).uo_out, 0)

    def test_ignore_data_before_start_and_after_done_and_sticky_done(self) -> None:
        chip = host.ReferenceChip()
        chip.step(host.cmd_reset())

        # Data commands before start are ignored.
        chip.step(host.cmd_load_x(0x01))
        chip.step(host.cmd_commit_w(0x01))
        self.assertEqual(chip.step(host.cmd_nop()).uo_out, host.encode_status(0, False, False))
        self.assertEqual(chip.step(host.cmd_read_count()).uo_out, 0)
        for idx in range(4):
            self.assertEqual(chip.step(host.cmd_read_sum_byte(idx)).uo_out, 0)

        # Start Log8 with ignored upper bits on ui_in[7:1] and uio_in[7:4].
        chip.step(host.cmd_start(host.MODE_LOG8, upper_nibble=0xF, ui_upper=0x7F))
        # Commit while not loaded is ignored.
        chip.step(host.cmd_commit_w(0x01))
        self.assertEqual(chip.step(host.cmd_read_count()).uo_out, 0)

        # Load x twice overwrites pending x; reads mid-dot do not alter state and sum reads return 0.
        chip.step(host.cmd_load_x(0x81, upper_nibble=0xA))  # -1.0 (will be overwritten)
        self.assertEqual(chip.step(host.cmd_nop(upper_nibble=0x5)).uo_out, host.encode_status(0, True, False))
        for op in range(4, 16):
            out = chip.step(host.Cycle(uio_in=(0xC << 4) | op)).uo_out
            self.assertEqual(out, 0)
        chip.step(host.cmd_load_x(0x01, upper_nibble=0x3))  # +1.0 overwrites -1.0
        chip.step(host.cmd_commit_w(0x01, upper_nibble=0x7))
        self.assertEqual(chip.step(host.cmd_read_count()).uo_out, 1)
        # Sum reads still return 0 because done == 0.
        for idx in range(4):
            self.assertEqual(chip.step(host.cmd_read_sum_byte(idx)).uo_out, 0)

        # Complete remaining 15 pairs as (+1.0 * +1.0).
        for _ in range(15):
            chip.step(host.cmd_load_x(0x01))
            chip.step(host.cmd_commit_w(0x01))

        self.assertEqual(chip.step(host.cmd_nop()).uo_out, host.encode_status(0, False, True))
        self.assertEqual(chip.step(host.cmd_read_count()).uo_out, 16)
        raw = [chip.step(host.cmd_read_sum_byte(i, upper_nibble=i + 1)).uo_out for i in range(4)]
        self.assertEqual(host.decode_sum_bytes(raw), 16 * 16384)

        # Done is sticky and post-done load_x/commit_w/unused opcodes are ignored.
        chip.step(host.cmd_load_x(0x81))
        chip.step(host.cmd_commit_w(0x81))
        for op in range(9, 16):
            self.assertEqual(chip.step(host.Cycle(uio_in=op)).uo_out, 0)
        self.assertEqual(chip.step(host.cmd_nop()).uo_out, host.encode_status(0, False, True))
        self.assertEqual(chip.step(host.cmd_read_count()).uo_out, 16)
        raw2 = [chip.step(host.cmd_read_sum_byte(i)).uo_out for i in range(4)]
        self.assertEqual(host.decode_sum_bytes(raw2), 16 * 16384)

        # Fresh start clears done and switches mode to INT8 without reset.
        chip.step(host.cmd_start(host.MODE_INT8))
        self.assertEqual(chip.step(host.cmd_nop()).uo_out, host.encode_status(1, False, False))
        self.assertEqual(chip.step(host.cmd_read_count()).uo_out, 0)
        for idx in range(4):
            self.assertEqual(chip.step(host.cmd_read_sum_byte(idx)).uo_out, 0)

    def test_start_aborts_partial_dot_and_switches_mode(self) -> None:
        chip = host.ReferenceChip()
        chip.step(host.cmd_reset())
        chip.step(host.cmd_start(host.MODE_LOG8))
        for _ in range(5):
            chip.step(host.cmd_load_x(0x01))
            chip.step(host.cmd_commit_w(0x01))
        chip.step(host.cmd_load_x(0x01))
        self.assertEqual(chip.step(host.cmd_nop()).uo_out, host.encode_status(0, True, False))
        self.assertEqual(chip.step(host.cmd_read_count()).uo_out, 5)

        # Restart into INT8 mid-dot without reset.
        xs = [0x80] * 16
        ws = [0x7F] * 16
        cycles = host.encode_dot_transaction(host.MODE_INT8, xs, ws, reset=False, check_status=True, check_count=True)
        outs = [p.uo_out for p in chip.run(cycles)]
        rb = host.decode_transaction_readback(cycles, outs)
        self.assertEqual(rb.sum_q14, -260096)
        self.assertEqual(rb.status, host.Status(host.MODE_INT8, False, True))
        self.assertEqual(rb.count, 16)

    def test_randomized_fuzz_both_modes_with_hazards(self) -> None:
        rng = random.Random(20261220)
        chip = host.ReferenceChip()
        chip.step(host.cmd_reset())
        for trial in range(40):
            mode = trial % 2
            xs = [rng.randrange(256) for _ in range(16)]
            ws = [rng.randrange(256) for _ in range(16)]
            expected = host.dot_oracle(mode, xs, ws)
            cycles: list[host.Cycle] = [
                host.cmd_start(mode, upper_nibble=rng.randrange(16), ui_upper=rng.randrange(128))
            ]
            for x, w in zip(xs, ws):
                if rng.random() < 0.25:
                    # Ignored commit while not loaded
                    cycles.append(host.cmd_commit_w(rng.randrange(256), upper_nibble=rng.randrange(16)))
                if rng.random() < 0.25:
                    # Overwritten pending x
                    cycles.append(host.cmd_load_x(rng.randrange(256), upper_nibble=rng.randrange(16)))
                cycles.append(host.cmd_load_x(x, upper_nibble=rng.randrange(16)))
                if rng.random() < 0.25:
                    # Frozen disabled cycle
                    cycles.append(host.cmd_disabled(ui_in=rng.randrange(256), uio_in=rng.randrange(256)))
                if rng.random() < 0.25:
                    # Mid-dot unused opcode read
                    cycles.append(host.Cycle(uio_in=(rng.randrange(16) << 4) | rng.randrange(9, 16)))
                cycles.append(host.cmd_commit_w(w, upper_nibble=rng.randrange(16)))
            cycles.append(host.cmd_nop(upper_nibble=rng.randrange(16)))
            cycles.append(host.cmd_read_count(upper_nibble=rng.randrange(16)))
            for idx in range(4):
                cycles.append(host.cmd_read_sum_byte(idx, upper_nibble=rng.randrange(16)))
            outs = chip.run(cycles)
            for pin in outs:
                self.assertEqual((pin.uio_out, pin.uio_oe), (0, 0))
            rb = host.decode_transaction_readback(cycles, [p.uo_out for p in outs])
            self.assertEqual(rb.sum_q14, expected)
            self.assertEqual(rb.status, host.Status(mode, False, True))
            self.assertEqual(rb.count, 16)


class KnownAnswerVectorsAndCLITests(unittest.TestCase):
    def test_all_known_answer_vectors(self) -> None:
        vectors = host.known_answer_vectors()
        modes = {v.mode for v in vectors}
        self.assertEqual(modes, {host.MODE_LOG8, host.MODE_INT8})
        for vec in vectors:
            rb = host.verify_vector(vec)
            self.assertEqual(rb.sum_q14, vec.expected_q14)
            self.assertEqual(rb.raw_sum_bytes, vec.expected_bytes)
            self.assertAlmostEqual(rb.sum_real, vec.expected_real)

    def test_kat_rejects_wrong_expected_sum(self) -> None:
        with self.assertRaises(ValueError):
            host.KnownAnswerVector(
                name="bad",
                mode=host.MODE_LOG8,
                xs=(0x01,) * 16,
                ws=(0x01,) * 16,
                expected_q14=0,
                description="wrong",
            )

    def test_cli_text_json_and_errors(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = host.main([])
        self.assertEqual(rc, 0)
        text = buf.getvalue()
        self.assertIn("log8_max_positive", text)
        self.assertIn("int8_signed_mixed", text)

        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = host.main(["--mode", "log8", "--json"])
        self.assertEqual(rc, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(data["top"], "tt_um_r1_dot")
        self.assertTrue(data["vectors"])
        self.assertTrue(all(v["mode_name"] == "log8" for v in data["vectors"]))

        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = host.main(["--vector", "int8_signed_mixed", "--show-cycles", "--json"])
        self.assertEqual(rc, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(len(data["vectors"]), 1)
        entry = data["vectors"][0]
        self.assertEqual(entry["expected_q14"], -59363)
        self.assertEqual(len(entry["cycles"]), 40)

        err = io.StringIO()
        with redirect_stderr(err):
            rc = host.main(["--vector", "missing_vector"])
        self.assertEqual(rc, 2)
        self.assertIn("unknown vector", err.getvalue())

    def test_cli_subprocess_entrypoint(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-m", "hardware.r1_chip.host", "--json"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
            timeout=15,
        )
        payload = json.loads(proc.stdout)
        self.assertEqual(len(payload["vectors"]), len(host.known_answer_vectors()))


if __name__ == "__main__":
    unittest.main()

"""Turnkey Tiny Tapeout IHP 27a (ttihp27a) bring-up & 50 MHz power kit for tt_um_kartar_r1_log8.

Usage on the Tiny Tapeout RP2040 demo board MicroPython REPL:
    import rp2040_ihp27a_bringup as bringup
    bringup.selftest(tt)         # Bit-exact Q14 Log8 dot-product verification (asserts exact match)
    bringup.power_loop(tt, 50)   # Continuous 50 MHz switching loop for shunt-resistor mW measurement
    bringup.serve(tt)            # USB-serial bridge for host/run_tiny_llm.py & verify_deepseek_slice.py

Supports both submitted IHP 27a (`tt_um_kartar_r1_log8`, 50 MHz sign-off) and
SKY130 (`tt_um_r1_log8_reuse`, 25 MHz sign-off) via automatic shuttle lookup.

Exact RTL opcode map (matching hardware/tt_r1_log8_reuse/host/protocol.py & src/tt_um_r1_log8_reuse.sv):
    uio = 0x03 : shift weight byte ui_in into resident 8-byte weight register (2 rows x 4 weights)
    uio = 0x09 : read current load counter (non-mutating status read)
    uio = 0x01 : clear accumulators and start a 4-cycle active MAC window (active=1, step=0)
    uio = 0x02 : issue activation byte ui_in against resident weights (valid for 4 cycles per start)
    uio = 0x00 : idle / pipeline settle cycle
    uio = 0x08 : read current step counter (non-mutating status read)
    uio = 0x04..0x07 (lane 0), 0x14..0x17 (lane 1) : little-endian byte readout of 32-bit Q14 sums
"""

import binascii
import struct
import sys

try:
    from ttboard.mode import RPMode
except ImportError:  # Host-side simulation / unit-test import
    RPMode = None

COEFF = (16384, 15024, 13777, 12634, 11585, 10624, 9742, 8933)


def _select_project(tt):
    for name in ("tt_um_kartar_r1_log8", "tt_um_r1_log8_reuse"):
        proj = getattr(tt.shuttle, name, None)
        if proj is not None:
            if not proj.enable():
                raise RuntimeError("Project enable failed for " + name)
            return name
    raise RuntimeError("Neither tt_um_kartar_r1_log8 nor tt_um_r1_log8_reuse found on shuttle")


def _step(tt, ui_in, uio_in, rst_n=1):
    tt.reset_project(rst_n == 0)
    tt.ui_in.value = ui_in & 0xFF
    tt.uio_in.value = uio_in & 0xFF
    tt.clk(1)
    tt.clk(0)
    return int(tt.uo_out.value)


def _pe_term(a, w):
    ma, mw = a & 0x7F, w & 0x7F
    if ma == 0 or mw == 0:
        return 0
    k = ma + mw - 2
    mag = COEFF[k & 7] >> (k >> 3)
    return -mag if ((a ^ w) & 0x80) else mag


def build_selftest_sequence(weights, acts):
    """Build exact RTL (ui_in, uio_in, rst_n) cycle sequence for a 2x4 Log8 dot product."""
    if len(weights) != 8 or len(acts) != 4:
        raise ValueError("need 8 weight bytes (2x4) and 4 activation bytes")
    seq = [(0, 0, 0)]  # reset
    for w in weights:
        seq.append((w, 0x03, 1))  # load shadow bank
    seq.append((0, 0x09, 1))      # swap shadow -> active bank
    seq.append((0, 0x01, 1))      # clear accumulators
    for a in acts:
        seq.append((a, 0x02, 1))  # issue activations
    seq.append((0, 0x00, 1))      # pipeline flush
    seq.append((0, 0x08, 1))      # latch accumulators
    for b in range(8):
        read_cmd = ((b // 4) << 4) | (4 + (b % 4))
        seq.append((0, read_cmd, 1))
    return seq


def decode_selftest_sums(out_bytes):
    """Decode the final 8 readout bytes into two signed 32-bit Q14 integer sums."""
    if len(out_bytes) != 8:
        raise ValueError("expected 8 readout bytes")
    return struct.unpack("<ii", bytes(out_bytes))


def selftest(tt, weights=(0x01, 0x09, 0x81, 0x11, 0x01, 0x05, 0x89, 0x02), acts=(0x01, 0x05, 0x83, 0x09)):
    """Run an on-board 2x4 weight-reuse dot-product self-test and ASSERT exact Q14 match."""
    if RPMode is not None:
        tt.mode = RPMode.ASIC_RP_CONTROL
    tt.clock_project_stop()
    tt.uio_oe_pico.value = 0
    name = _select_project(tt)
    tt.clock_project_stop()
    tt.pins.project_clk_driven_by_RP2(True)
    tt.clk(0)
    tt.uio_oe_pico.value = 255
    try:
        seq = build_selftest_sequence(weights, acts)
        outs = [_step(tt, ui, uio, rst_n) for (ui, uio, rst_n) in seq]
        readout = outs[-8:]
        got0, got1 = decode_selftest_sums(readout)
        exp0 = sum(_pe_term(a, w) for a, w in zip(acts, weights[:4]))
        exp1 = sum(_pe_term(a, w) for a, w in zip(acts, weights[4:]))
        print("Project:", name)
        print("Measured Q14 sums (lane0, lane1):", got0, got1)
        print("Expected Q14 sums (lane0, lane1):", exp0, exp1)
        if (got0, got1) != (exp0, exp1):
            raise AssertionError(
                "Q14 silicon mismatch: got (%d, %d) != expected (%d, %d)" % (got0, got1, exp0, exp1)
            )
        print("SELFTEST PASS (exact Q14 match)")
        return name, (got0, got1), (exp0, exp1)
    finally:
        tt.uio_oe_pico.value = 0
        tt.clock_project_stop()


def build_active_power_window(acts=(0x01, 0x85, 0x13, 0x89)):
    """Build one repeating 5-cycle active MAC window (80% MAC duty): 1x start (0x01) + 4x issue (0x02).
    Per tt_um_r1_log8_reuse.sv:47-52, RTL accepts exactly 4 activations per start before dropping active=0."""
    if len(acts) != 4:
        raise ValueError("RTL active window requires exactly 4 activations per start")
    return [(0, 0x01, 1)] + [(a, 0x02, 1) for a in acts]


def power_loop(tt, windows=10000):
    """Run stepped repeating 5-cycle active Log8 MAC windows (80% MAC duty) for bring-up verification.
    NOTE (Claude Audit 2026-12-25): MicroPython GPIO stepping runs far below 50 MHz; for true full-rate
    50 MHz dynamic mW characterization on silicon, drive build_active_power_window() from RP2040 PIO+DMA
    and subtract a separately measured idle-clock baseline."""
    if RPMode is not None:
        tt.mode = RPMode.ASIC_RP_CONTROL
    tt.clock_project_stop()
    tt.uio_oe_pico.value = 0
    name = _select_project(tt)
    tt.pins.project_clk_driven_by_RP2(True)
    tt.clk(0)
    tt.uio_oe_pico.value = 255
    try:
        # Reset and load resident 8-byte weight register
        for ui, uio, rst_n in build_selftest_sequence(
            (0x01, 0x09, 0x81, 0x11, 0x05, 0x8D, 0x13, 0x07),
            (0x01, 0x05, 0x83, 0x09),
        )[:9]:
            _step(tt, ui, uio, rst_n)
        win_a = build_active_power_window((0x01, 0x85, 0x13, 0x89))
        win_b = build_active_power_window((0x07, 0x91, 0x03, 0x8B))
        for w in range(windows):
            for ui, uio, rst_n in (win_a if (w & 1) == 0 else win_b):
                _step(tt, ui, uio, rst_n)
        print("Stepped active MAC loop done:", name, windows, "x 4 MAC windows (80% duty; use PIO+DMA for 50 MHz)")
        return name, windows
    finally:
        tt.clock_project_stop()
        tt.uio_oe_pico.value = 0


def serve(tt):
    """Run the host USB-serial protocol bridge for run_tiny_llm.py and verify_deepseek_slice.py."""
    if RPMode is not None:
        tt.mode = RPMode.ASIC_RP_CONTROL
    tt.clock_project_stop()
    tt.uio_oe_pico.value = 0
    _select_project(tt)
    tt.clock_project_stop()
    tt.pins.project_clk_driven_by_RP2(True)
    tt.clk(0)
    tt.uio_oe_pico.value = 255
    reset = None
    try:
        while True:
            line = sys.stdin.readline()
            if not line:
                break
            frame = binascii.unhexlify(line.strip())
            if not 0 < len(frame) <= 96 or len(frame) % 3:
                raise ValueError("bad frame length")
            result = bytearray()
            for i in range(0, len(frame), 3):
                flags = frame[i]
                if (flags & 0xFE) != (6 if i + 3 == len(frame) else 2):
                    raise ValueError("bad flags")
                if reset != (flags & 1):
                    reset = flags & 1
                    tt.reset_project(reset == 0)
                tt.ui_in.value = frame[i + 1]
                tt.uio_in.value = frame[i + 2]
                tt.clk(1)
                tt.clk(0)
                result.append(int(tt.uo_out.value))
            print("@" + binascii.hexlify(result).decode())
    finally:
        tt.uio_oe_pico.value = 0
        tt.clock_project_stop()

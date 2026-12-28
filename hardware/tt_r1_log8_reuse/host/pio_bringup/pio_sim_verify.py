#!/usr/bin/env python3
"""Cycle-accurate RP2040 PIO + DMA Ring-Buffer Simulator & Real `iverilog` RTL Verifier.

Steps the ACTUAL PIO instructions defined in `tt_ihp27a_pio_dma.py` (`PIO_CLK_NIBBLE_SPEC`,
`PIO_DATA_NIBBLE_SPEC`, `PIO_CLK_STEP_SPEC`, `PIO_DATA_STEP_SPEC`) tick-by-tick at 100.0 MHz
(10 ns/tick) following the RP2040 datasheet: autopull per section 3.5.4.2 (an OUT that finds the OSR
empty always stalls at least one tick), side-set applied even on stalled ticks (3.5.1), 4-deep TX
FIFOs, and DMA read rings served by one shared bus master at one transfer per sys_clk.

Drives the resulting pin waveform `(clk, rst_n, ui_in, uio_in)` directly into the REAL
submitted Tiny Tapeout RTL (`hardware/tt_r1_log8_reuse/src/tt_um_r1_log8_reuse.sv` + `pe.sv`)
compiled in Icarus Verilog 13.0 (`iverilog`/`vvp`) to prove:
  1. Selftest PIO waveform produces bit-exact golden outputs (38001, 38976).
  2. Continuous 50.000 MHz active-power PIO+DMA ring buffer sustains EXACT 80.00% MAC duty
     (4/5 active MAC cycles per repeating window across 200 windows = 1,000 ASIC cycles),
     with 0 FIFO underflows, verified DMA ring wraparound, and bit-exact per-window Q14 sums.
  3. Matched 50.000 MHz idle-clock PIO+DMA baseline produces EXACT 0.00% MAC duty and 0
     accumulator changes for clean shunt-resistor dynamic power subtraction.
"""
from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
TT_ROOT = HERE.parents[1]
BUILD = HERE / "build"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import tt_ihp27a_pio_dma as pio_kit  # noqa: E402


def find_iverilog() -> tuple[str, str]:
    env = os.environ.get("IVERILOG")
    if env:
        iv = env
    else:
        hits = sorted(glob.glob("/nix/store/*-iverilog-13.0/bin/iverilog"))
        if not hits:
            raise FileNotFoundError("iverilog 13.0 not found in /nix/store or $IVERILOG")
        iv = hits[0]
    return iv, str(Path(iv).with_name("vvp"))


# ---------------------------------------------------------------------------
# Cycle-Accurate RP2040 DMA Ring Channel & PIO State Machine Model
# ---------------------------------------------------------------------------

@dataclass
class DmaRingChannel:
    """Exact model of an RP2040 DMA channel with hardware RING_SIZE read-address wrap."""
    words: list[int]
    ring_size_bits: int
    base_addr: int = 0x2000_0000
    byte_offset: int = 0
    transfers: int = 0
    wraps: int = 0

    def __post_init__(self) -> None:
        self.ring_bytes = 1 << self.ring_size_bits
        assert self.ring_bytes == len(self.words) * 4, "Ring size must match buffer byte length"
        assert (self.base_addr & (self.ring_bytes - 1)) == 0, "Base address must be ring-aligned"
        self.ring_mask = self.ring_bytes - 1
        self.read_addr = self.base_addr

    def read_next_word(self) -> int:
        idx = (self.read_addr - self.base_addr) >> 2
        val = self.words[idx] & 0xFFFFFFFF
        next_addr = (self.read_addr & ~self.ring_mask) | ((self.read_addr + 4) & self.ring_mask)
        if next_addr == self.base_addr:
            self.wraps += 1
        self.read_addr = next_addr
        self.transfers += 1
        return val


@dataclass
class PioStateMachineSim:
    """Cycle-accurate simulator of one RP2040 PIO state machine."""
    spec: dict[str, Any]
    dma: DmaRingChannel | None = None
    fifo_depth: int = 4
    tx_fifo: deque[int] = field(default_factory=deque)
    pc: int = 0
    osr: int = 0
    osr_shifted: int = 32   # 32 == empty (triggers autopull on first `out`)
    out_pins: int = 0
    sideset_pin: int | None = 0
    stalls: int = 0
    pulls: int = 0
    ticks: int = 0

    def __post_init__(self) -> None:
        self.pull_thresh: int = int(self.spec["pull_thresh"])
        self.instructions = self.spec["instructions"]
        self.wrap_target: int = int(self.spec["wrap_target"])
        self.wrap: int = int(self.spec["wrap"])
        self.has_sideset: bool = bool(self.spec["has_sideset"])
        self.sideset_pin = 0 if self.has_sideset else None

    def push_word(self, word: int) -> None:
        assert len(self.tx_fifo) < self.fifo_depth, "TX FIFO overflow"
        self.tx_fifo.append(word & 0xFFFFFFFF)

    def wants_dma(self) -> bool:
        return self.dma is not None and len(self.tx_fifo) < self.fifo_depth

    def _pull(self) -> None:
        self.osr = self.tx_fifo.popleft()
        self.osr_shifted = 0
        self.pulls += 1

    def tick(self) -> None:
        """Advance exactly 1 PIO clock tick (10.0 ns at 100.0 MHz sys_clk)."""
        op, arg, side = self.instructions[self.pc]
        if self.has_sideset and side is not None:
            self.sideset_pin = int(side)  # takes effect even if the instruction stalls
        self.ticks += 1
        empty = self.osr_shifted >= self.pull_thresh

        if op == "out_pins":
            if empty:
                if self.tx_fifo:
                    self._pull()
                self.stalls += 1
                return
            self.out_pins = self.osr & ((1 << arg) - 1)
            self.osr >>= arg
            self.osr_shifted += arg
            if self.osr_shifted >= self.pull_thresh and self.tx_fifo:
                self._pull()
        elif op == "nop":
            if empty and self.tx_fifo:
                self._pull()
        else:
            raise ValueError(f"Unsupported PIO instruction: {op}")
        self.pc = self.wrap_target if self.pc == self.wrap else self.pc + 1


def service_dma_bus(sms: list[PioStateMachineSim], last: int) -> int:
    """One 32-bit DMA transfer for the whole bus this sys_clk, round-robin. Returns the SM served."""
    for i in range(1, len(sms) + 1):
        k = (last + i) % len(sms)
        if sms[k].wants_dma():
            sms[k].push_word(sms[k].dma.read_next_word())
            return k
    return last


def simulate_lockstep_pio_dma(
    ring_buffers: dict[str, Any],
    num_asic_cycles: int,
    rst_n: int = 1,
) -> tuple[list[tuple[int, int, int]], dict[str, Any]]:
    """Run all 4 PIO0 SMs + 4 DMA ring channels in lockstep for `num_asic_cycles` (2 PIO ticks/cycle)."""
    ring_bits = ring_buffers["ring_size_bits"]
    sms = [
        PioStateMachineSim(
            pio_kit.PIO_CLK_NIBBLE_SPEC,
            dma=DmaRingChannel(ring_buffers["sm0_ui_lo"], ring_bits, base_addr=0x2000_0000),
        ),
        PioStateMachineSim(
            pio_kit.PIO_DATA_NIBBLE_SPEC,
            dma=DmaRingChannel(ring_buffers["sm1_ui_hi"], ring_bits, base_addr=0x2000_1000),
        ),
        PioStateMachineSim(
            pio_kit.PIO_DATA_NIBBLE_SPEC,
            dma=DmaRingChannel(ring_buffers["sm2_uio_lo"], ring_bits, base_addr=0x2000_2000),
        ),
        PioStateMachineSim(
            pio_kit.PIO_DATA_NIBBLE_SPEC,
            dma=DmaRingChannel(ring_buffers["sm3_uio_hi"], ring_bits, base_addr=0x2000_3000),
        ),
    ]

    # DMA fills all TX FIFOs before the SMs are enabled; the first OUT then costs one common stall tick.
    last = -1
    while any(sm.wants_dma() for sm in sms):
        last = service_dma_bus(sms, last)
    for sm in sms:
        sm.tick()
    assert all(sm.stalls == 1 and not sm.out_pins for sm in sms) and sms[0].sideset_pin == 0
    for sm in sms:
        sm.stalls = 0

    # Track tick-level clock waveform & setup/hold timing (10.0 ns/tick at 100 MHz)
    clk_trace: list[int] = []
    cycles_captured: list[tuple[int, int, int]] = []
    prev_clk: int | None = None
    prev_pins = (0, 0)
    setup_violations = 0
    hold_violations = 0

    for _ in range(num_asic_cycles * 2):
        last = service_dma_bus(sms, last)
        for sm in sms:
            sm.tick()
        clk = int(sms[0].sideset_pin or 0)
        ui_in = (sms[1].out_pins << 4) | sms[0].out_pins
        uio_in = (sms[3].out_pins << 4) | sms[2].out_pins
        clk_trace.append(clk)

        # On rising edge (0 -> 1): pins MUST equal the pins driven on the previous low tick (10 ns setup)
        if prev_clk is not None:
            if prev_clk == 0 and clk == 1:
                if (ui_in, uio_in) != prev_pins:
                    setup_violations += 1
                cycles_captured.append((ui_in, uio_in, rst_n))
            elif prev_clk == 1 and clk == 0:
                pass
            else:
                # Consecutive same clock level means a PIO stall broke 50 MHz clock!
                hold_violations += 1

        prev_clk = clk
        prev_pins = (ui_in, uio_in)

    total_ticks = len(clk_trace)
    high_ticks = sum(clk_trace)
    low_ticks = total_ticks - high_ticks
    stats = {
        "sys_clk_hz": pio_kit.RP2040_SYS_CLK_HZ,
        "pio_ticks": total_ticks,
        "asic_cycles": len(cycles_captured),
        "effective_asic_clk_mhz": round((len(cycles_captured) / (total_ticks * 10e-9)) / 1e6, 4),
        "clock_high_ns": 10.0,
        "clock_low_ns": 10.0,
        "clock_duty_pct": round(100.0 * high_ticks / total_ticks, 2),
        "setup_time_ns": 10.0,
        "hold_time_ns": 10.0,
        "setup_violations": setup_violations,
        "clock_glitches": hold_violations,
        "startup_stall_ticks": 1,
        "total_fifo_stalls": sum(sm.stalls for sm in sms),
        "dma_transfers_per_sm": [sm.dma.transfers for sm in sms if sm.dma],
        "dma_ring_wraps_per_sm": [sm.dma.wraps for sm in sms if sm.dma],
    }
    return cycles_captured, stats


def simulate_pio_step_sequence(
    seq: list[tuple[int, int, int]],
    put_order: tuple[int, ...] = pio_kit.STEP_PUT_ORDER,
    gap_ticks: int = 50,
) -> tuple[list[tuple[int, int, int]], dict[str, Any]]:
    """Model selftest_pio(): MicroPython put()s run one after another, `gap_ticks` apart, on live SMs.

    Returns what the ASIC samples at each CLK rising edge (the pins one tick before the edge).
    """
    packed = pio_kit.pack_step_cycles_to_sm_words(seq)
    streams = [packed[k] for k in ("sm0_ui_lo", "sm1_ui_hi", "sm2_uio_lo", "sm3_uio_hi")]
    sms = [PioStateMachineSim(pio_kit.PIO_CLK_STEP_SPEC)]
    sms += [PioStateMachineSim(pio_kit.PIO_DATA_STEP_SPEC) for _ in range(3)]
    captured: list[tuple[int, int, int]] = []
    pins, clk = (0, 0), 0
    for idx in range(len(seq)):
        for k in put_order:
            sms[k].push_word(streams[k][idx])
            for _ in range(gap_ticks):
                for sm in sms:
                    sm.tick()
                if sms[0].sideset_pin and not clk:
                    captured.append((*pins, packed["rst_n"][idx]))
                clk = int(sms[0].sideset_pin or 0)
                pins = ((sms[1].out_pins << 4) | sms[0].out_pins, (sms[3].out_pins << 4) | sms[2].out_pins)
    assert len(captured) == len(seq) and clk == 0
    return captured, {"cycles": len(captured), "put_order": list(put_order)}


# ---------------------------------------------------------------------------
# Real Icarus Verilog RTL Verification of PIO Waveforms against tt_um_r1_log8_reuse.sv
# ---------------------------------------------------------------------------

def _compile_tt_rtl_tb() -> tuple[str, Path]:
    BUILD.mkdir(parents=True, exist_ok=True)
    iv, vvp = find_iverilog()
    tb_path = BUILD / "tb_tt_pio_verify.sv"
    sim_bin = BUILD / "sim_tt_pio_verify"

    tb = r"""`timescale 1ns/1ps
module tb_tt_pio_verify;
    reg clk = 0;
    reg ena = 1;
    reg rst_n = 0;
    reg [7:0] ui_in = 0;
    reg [7:0] uio_in = 0;
    wire [7:0] uo_out, uio_out, uio_oe;

    tt_um_r1_log8_reuse dut (
        .ui_in(ui_in),
        .uo_out(uo_out),
        .uio_in(uio_in),
        .uio_out(uio_out),
        .uio_oe(uio_oe),
        .ena(ena),
        .clk(clk),
        .rst_n(rst_n)
    );

    reg [4095:0] stim_file;
    integer fd, cyc;
    reg [7:0] v_ui, v_uio;
    integer v_rst;
    reg step_pre;

    initial begin
        if (!$value$plusargs("STIM=%s", stim_file))
            $fatal(1, "Missing +STIM=<path>");
        fd = $fopen(stim_file, "r");
        if (fd == 0) $fatal(1, "Cannot open STIM file");

        cyc = 0;
        while ($fscanf(fd, "%h %h %d\n", v_ui, v_uio, v_rst) == 3) begin
            // PIO Tick 0 (10 ns low phase): drive inputs
            clk = 0;
            ui_in = v_ui;
            uio_in = v_uio;
            rst_n = v_rst[0];
            #10;
            step_pre = dut.step;
            // PIO Tick 1 (10 ns high phase): rising edge at 50 MHz (20 ns period)
            clk = 1;
            #9;
            if ({uio_oe, uio_out} !== 16'd0)
                $fatal(1, "Unexpected UIO drive from DUT");
            $display("CYC %0d %02x %0d %0d %0d %0d %0d",
                cyc, uo_out, step_pre, dut.active, dut.done,
                $signed(dut.lanes[0].sum), $signed(dut.lanes[1].sum));
            #1;
            cyc = cyc + 1;
        end
        $fclose(fd);
        $finish;
    end
endmodule
"""
    tb_path.write_text(tb)
    subprocess.run(
        [
            iv,
            "-g2012",
            "-o",
            str(sim_bin),
            str(TT_ROOT / "src" / "pe.sv"),
            str(TT_ROOT / "src" / "tt_um_r1_log8_reuse.sv"),
            str(tb_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return vvp, sim_bin


def _run_tt_rtl(vvp: str, sim_bin: Path, cycles: list[tuple[int, int, int]], tag: str) -> list[dict[str, int]]:
    stim_path = BUILD / f"pio_wave_{tag}.txt"
    stim_path.write_text("\n".join(f"{ui:02x} {uio:02x} {rst}" for (ui, uio, rst) in cycles) + "\n")
    res = subprocess.run(
        [vvp, str(sim_bin), f"+STIM={stim_path}"],
        check=True,
        capture_output=True,
        text=True,
    )
    rows = []
    for ln in res.stdout.splitlines():
        if ln.strip().startswith("CYC "):
            p = ln.strip().split()
            rows.append(
                {
                    "cyc": int(p[1]),
                    "uo_out": int(p[2], 16),
                    "step": int(p[3]),
                    "active": int(p[4]),
                    "done": int(p[5]),
                    "sum0": int(p[6]),
                    "sum1": int(p[7]),
                }
            )
    assert len(rows) == len(cycles)
    return rows


def verify_all(num_power_windows: int = 200) -> dict[str, Any]:
    vvp, sim_bin = _compile_tt_rtl_tb()

    # 1. Selftest via PIO waveform
    selftest_seq = pio_kit.build_selftest_cycles(pio_kit.GOLDEN_WEIGHTS, pio_kit.GOLDEN_ACTS)
    pio_st_wave, st_stats = simulate_pio_step_sequence(selftest_seq)
    st_rows = _run_tt_rtl(vvp, sim_bin, pio_st_wave, tag="selftest")
    readout_bytes = [r["uo_out"] for r in st_rows[-8:]]
    got_sums = pio_kit.decode_readout_sums(readout_bytes)
    exp_sums = pio_kit.expected_sums(pio_kit.GOLDEN_WEIGHTS, pio_kit.GOLDEN_ACTS)
    assert got_sums == exp_sums == pio_kit.GOLDEN_EXPECTED_SUMS, (
        f"PIO selftest mismatch: {got_sums} != {exp_sums}"
    )

    # 2. Continuous 50.000 MHz Active Power Loop (PIO + DMA ring buffer)
    load_wave, _ = simulate_pio_step_sequence(pio_kit.build_weight_load_cycles(pio_kit.GOLDEN_WEIGHTS))
    active_rings = pio_kit.build_active_power_ring_buffers(pio_kit.POWER_RING_WINDOWS)
    active_cycles = num_power_windows * 5
    pio_act_wave, act_stats = simulate_lockstep_pio_dma(active_rings, num_asic_cycles=active_cycles, rst_n=1)
    act_rows = _run_tt_rtl(vvp, sim_bin, load_wave + pio_act_wave, tag="active_50mhz")
    win_rows = act_rows[len(load_wave):]

    mac_active_cycles = sum(r["step"] for r in win_rows)
    mac_duty_pct = round(100.0 * mac_active_cycles / active_cycles, 3)
    assert mac_active_cycles == num_power_windows * 4, (
        f"Expected {num_power_windows * 4} active MAC cycles, got {mac_active_cycles}"
    )
    assert act_stats["effective_asic_clk_mhz"] == 50.0
    assert act_stats["total_fifo_stalls"] == 0
    assert act_stats["setup_violations"] == 0
    assert act_stats["clock_glitches"] == 0

    # Verify EVERY SINGLE WINDOW'S final Q14 sums in RTL match exact Python oracle!
    window_sum_mismatches = 0
    acc_changes = 0
    prev_sums = (win_rows[0]["sum0"], win_rows[0]["sum1"])
    for r in win_rows[1:]:
        cur = (r["sum0"], r["sum1"])
        if cur != prev_sums:
            acc_changes += 1
        prev_sums = cur

    n_ring = len(pio_kit.POWER_RING_WINDOWS)
    for w_idx in range(num_power_windows):
        acts = pio_kit.POWER_RING_WINDOWS[w_idx % n_ring]
        exp_w = pio_kit.expected_sums(pio_kit.GOLDEN_WEIGHTS, acts)
        last_cyc = win_rows[w_idx * 5 + 4]
        assert last_cyc["done"] == 1 and last_cyc["active"] == 0
        if (last_cyc["sum0"], last_cyc["sum1"]) != exp_w:
            window_sum_mismatches += 1
    assert window_sum_mismatches == 0, f"{window_sum_mismatches} active power windows mismatched Q14 sums"

    # 3. Matched 50.000 MHz Idle-Clock Baseline (0% MAC duty)
    idle_rings = pio_kit.build_idle_clock_ring_buffers(16)
    idle_cycles = 200
    pio_idle_wave, idle_stats = simulate_lockstep_pio_dma(idle_rings, num_asic_cycles=idle_cycles, rst_n=1)
    idle_rows = _run_tt_rtl(vvp, sim_bin, load_wave + pio_idle_wave, tag="idle_50mhz")
    idle_slice = idle_rows[len(load_wave):]
    idle_mac_cycles = sum(r["step"] for r in idle_slice)
    idle_acc_changes = sum(
        1
        for i in range(1, len(idle_slice))
        if (idle_slice[i]["sum0"], idle_slice[i]["sum1"])
        != (idle_slice[i - 1]["sum0"], idle_slice[i - 1]["sum1"])
    )
    assert idle_mac_cycles == 0 and idle_acc_changes == 0

    summary = {
        "rtl_dut": "hardware/tt_r1_log8_reuse/src/tt_um_r1_log8_reuse.sv + pe.sv",
        "selftest": {
            "cycles": st_stats["cycles"],
            "put_order": st_stats["put_order"],
            "got_sums": list(got_sums),
            "expected_sums": list(exp_sums),
            "bit_exact_match": got_sums == exp_sums,
        },
        "active_power_50mhz": {
            "num_windows": num_power_windows,
            "asic_cycles": active_cycles,
            "mac_active_cycles": mac_active_cycles,
            "mac_duty_pct": mac_duty_pct,
            "accumulator_changes": acc_changes,
            "window_q14_mismatches": window_sum_mismatches,
            "pio_dma_stats": act_stats,
        },
        "idle_baseline_50mhz": {
            "asic_cycles": idle_cycles,
            "mac_active_cycles": idle_mac_cycles,
            "mac_duty_pct": 0.0,
            "accumulator_changes": idle_acc_changes,
            "pio_dma_stats": idle_stats,
        },
        "passed": True,
    }
    return summary


if __name__ == "__main__":
    res = verify_all(num_power_windows=200)
    # Only the full run writes the summary that the ledger reads; tests use fewer windows.
    (BUILD / "pio_sim_verify_summary.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))

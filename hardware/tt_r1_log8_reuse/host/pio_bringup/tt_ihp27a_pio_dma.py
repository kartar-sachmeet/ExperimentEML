"""RP2350B / RP2040 PIO + DMA 50 MHz Bring-Up Kit for Tiny Tapeout IHP 27a (`tt_um_kartar_r1_log8`).

Fixes the Claude-audited `power_loop` defect (`CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md` §3.4):
  - Old MicroPython GPIO loop ran far below 50 MHz and stalled after 4 MAC cycles (0.008% duty).
  - Boards: TT09+ shuttles (so IHP 27a) use the ETR demo board with an RP2350B; only TT04-TT08 used
    the RP2040 board. `preset="auto"` picks the pin map from the running firmware. Pin numbers come
    from TinyTapeout/tt-micropython-firmware `gpio_map_dbv3.py` and `platform/rp2040.py`.
  - This kit runs the RP2 chip at 100.0 MHz (RP2040 limit 133 MHz, RP2350 limit 150 MHz) and uses
    4 lockstep PIO0 state machines + 4 DMA ring-buffer channels to sustain continuous, gapless
    50.000 MHz ASIC clocking with exact 5-cycle repeating active MAC windows (`1x start + 4x issue`
    = 80.00% MAC duty, 10.0 ns setup / 10.0 ns hold, 0% CPU overhead once started).

Hardware architecture (PIO0, 100 MHz sys_clk, clkdiv = 1.0 -> 10 ns/PIO tick):
  - 2 PIO instructions per ASIC clock cycle = exact 50.000 MHz (20 ns period, 50% clock duty):
      wrap_target:
        out(pins, 4).side(0)   # 10 ns: CLK=0, present next 4-bit nibble (10.0 ns setup time)
        nop().side(1)          # 10 ns: CLK=1, rising edge captures data (10.0 ns hold time)
      wrap
  - 4 lockstep state machines started atomically on the exact same cycle via PIO0_CTRL:
      SM0 : sideset = project_clk, out = ui_in[3:0]
      SM1 : out = ui_in[7:4]
      SM2 : out = uio_in[3:0]
      SM3 : out = uio_in[7:4]
  - Split-nibble 4-bit SMs work identically on Tiny Tapeout Demo Boards (where ui_in[3:0] and
    ui_in[7:4] sit on non-contiguous GPIO groups) AND on standalone $4 Pico direct wiring.
  - With `pull_thresh = 20` (5 cycles x 4 bits = 20 bits), ONE 32-bit DMA word encodes ONE
    complete 5-cycle active MAC window (`start + 4x issue`). Each SM draws 10 Mwords/s (40 MB/s),
    for 160 MB/s aggregate across 4 SMs (40% of RP2040's 400 MB/s AHB bus bandwidth).

Usage on the Tiny Tapeout demo board MicroPython REPL (not yet run on a physical board):
    import tt_ihp27a_pio_dma as pio_kit
    pio_kit.selftest_pio(tt)                    # Bit-exact Q14 (38001, 38976) via PIO waveform
    handle = pio_kit.start_active_power_50mhz(tt)   # Continuous 50 MHz 80%-duty MAC power loop
    # ... measure shunt voltage / current on board ...
    pio_kit.stop_power_50mhz(handle)
    idle = pio_kit.start_idle_clock_50mhz(tt)       # Matched 50 MHz 0%-duty idle baseline
    # ... measure idle shunt current, subtract for true dynamic MAC mW ...
    pio_kit.stop_power_50mhz(idle)

Also cleanly importable on desktop Python 3 for cycle-accurate PIO+DMA simulation & RTL verification.
"""
# No `from __future__` import: stock MicroPython does not ship that module.
import struct

try:
    import machine
    import rp2
    from micropython import const
except ImportError:  # Host-side simulation / verification import
    machine = None
    rp2 = None

    def const(x):
        return x


try:
    from ttboard.mode import RPMode
except ImportError:
    RPMode = None

# ---------------------------------------------------------------------------
# RP2040 Hardware Constants & Pinout Presets
# ---------------------------------------------------------------------------

RP2040_SYS_CLK_HZ = const(100_000_000)   # 100 MHz (within 133 MHz RP2040 spec)
TARGET_ASIC_CLK_HZ = const(50_000_000)   # 50.000 MHz = sys_clk / 2 PIO ticks

# PIO0 registers used here have the same address and layout on RP2040 and RP2350. The DMA CTRL fields
# and trigger/abort offsets do NOT, so DMA goes through MicroPython's portable rp2.DMA class.
PIO0_CTRL = const(0x50200000)            # [3:0] SM_ENABLE, [11:8] CLKDIV_RESTART
PIO0_TXF0 = const(0x50200010)            # TX FIFO for SM0 (+4 per SM)

DREQ_PIO0_TX0 = const(0)                 # DREQ 0..3 = PIO0 TX0..TX3 (both chips)
# Words per DMA leg before chaining to the partner channel. A multiple of every ring length, and below
# 2^28 because RP2350 uses TRANS_COUNT[31:28] as a mode field.
DMA_TRANS_COUNT = const(0x0FFF0000)

# Pinout presets (override via pin_map dict or auto-detect from `tt.pins`)
PIN_PRESETS = {
    # Tiny Tapeout ETR demo board (DBv3, TT09+ and IHP 27a), RP2350B. Reaches GPIO32 -> PIO GPIO base 16.
    "tt_dbv3_rp2350": {
        "clk": 16,
        "rst_n": 14,
        "ui_lo_base": 17,   # GPIO 17..20 -> ui_in[3:0]
        "ui_hi_base": 21,   # GPIO 21..24 -> ui_in[7:4]
        "uio_lo_base": 25,  # GPIO 25..28 -> uio_in[3:0]
        "uio_hi_base": 29,  # GPIO 29..32 -> uio_in[7:4]
    },
    # Tiny Tapeout RP2040 demo board (TT04-TT08 only). On an ETR board GPIO0/1 are the project-mux
    # enable/reset lines, so never use this preset there.
    "tt_dbv2_rp2040": {
        "clk": 0,
        "rst_n": 1,
        "ui_lo_base": 9,    # GPIO 9..12  -> ui_in[3:0]
        "ui_hi_base": 17,   # GPIO 17..20 -> ui_in[7:4]
        "uio_lo_base": 21,  # GPIO 21..24 -> uio_in[3:0]
        "uio_hi_base": 25,  # GPIO 25..28 -> uio_in[7:4]
    },
    # Standalone $4 Raspberry Pi Pico direct test header (contiguous GPIOs)
    "pico_direct": {
        "clk": 0,
        "rst_n": 1,
        "ui_lo_base": 2,    # GPIO 2..5   -> ui_in[3:0]
        "ui_hi_base": 6,    # GPIO 6..9   -> ui_in[7:4]
        "uio_lo_base": 10,  # GPIO 10..13 -> uio_in[3:0]
        "uio_hi_base": 14,  # GPIO 14..17 -> uio_in[7:4]
    },
}

# Exact Log8 Q14 coefficients matching hardware/tt_r1_log8_reuse/src/pe.sv
COEFF = (16384, 15024, 13777, 12634, 11585, 10624, 9742, 8933)

# Default golden selftest vectors (produces exact Q14 sums (38001, 38976))
GOLDEN_WEIGHTS = (0x01, 0x09, 0x81, 0x11, 0x01, 0x05, 0x89, 0x02)
GOLDEN_ACTS = (0x01, 0x05, 0x83, 0x09)
GOLDEN_EXPECTED_SUMS = (38001, 38976)

# 16 diverse 4-activation windows (64 bytes = 2^6 -> exact RP2040 DMA RING_SIZE=6!)
# Every window exercises high toggle activity across signs, octaves, and fractions.
POWER_RING_WINDOWS = (
    (0x01, 0x85, 0x13, 0x89),
    (0x07, 0x91, 0x03, 0x8B),
    (0x82, 0x0C, 0x95, 0x04),
    (0x11, 0x81, 0x06, 0x99),
    (0x88, 0x02, 0x19, 0x83),
    (0x05, 0x8E, 0x01, 0x92),
    (0x94, 0x09, 0x84, 0x0F),
    (0x03, 0x87, 0x15, 0x81),
    (0x8A, 0x04, 0x0D, 0x96),
    (0x0E, 0x83, 0x91, 0x02),
    (0x81, 0x12, 0x08, 0x8C),
    (0x06, 0x97, 0x82, 0x0B),
    (0x8F, 0x01, 0x16, 0x85),
    (0x04, 0x89, 0x0A, 0x93),
    (0x90, 0x07, 0x86, 0x01),
    (0x02, 0x8B, 0x14, 0x88),
)


# ---------------------------------------------------------------------------
# Portable PIO Program Specifications (executed by BOTH RP2040 PIO & Python Sim!)
# ---------------------------------------------------------------------------

# Each instruction is represented as (mnemonic, arg, sideset_val_or_None)
# so pio_sim_verify.py steps the EXACT SAME instructions as @rp2.asm_pio below.
PIO_CLK_NIBBLE_SPEC = {
    "name": "pio_clk_nibble",
    "pull_thresh": 20,          # 5 cycles x 4 bits = 20 bits per 32-bit DMA word
    "out_shiftdir": "right",
    "autopull": True,
    "has_sideset": True,
    "wrap_target": 0,
    "wrap": 1,
    "instructions": (
        ("out_pins", 4, 0),     # Tick 0: CLK=0, drive 4-bit nibble (10 ns setup)
        ("nop", 0, 1),          # Tick 1: CLK=1, rising edge captures data (10 ns hold)
    ),
}

PIO_DATA_NIBBLE_SPEC = {
    "name": "pio_data_nibble",
    "pull_thresh": 20,
    "out_shiftdir": "right",
    "autopull": True,
    "has_sideset": False,
    "wrap_target": 0,
    "wrap": 1,
    "instructions": (
        ("out_pins", 4, None),  # Tick 0: drive 4-bit nibble in exact phase lock with SM0
        ("nop", 0, None),       # Tick 1: hold nibble stable across rising edge of CLK
    ),
}

# Order in which selftest_pio() feeds the four SMs. SM0 owns the clock and fires as soon as it has a
# word, so it must be fed last, after SM1..SM3 already hold their nibbles on the pins.
STEP_PUT_ORDER = (1, 2, 3, 0)

# Variable-length cycle program (pull_thresh=4 -> 1 cycle per FIFO word) for selftest/load
PIO_CLK_STEP_SPEC = dict(PIO_CLK_NIBBLE_SPEC, name="pio_clk_step", pull_thresh=4)
PIO_DATA_STEP_SPEC = dict(PIO_DATA_NIBBLE_SPEC, name="pio_data_step", pull_thresh=4)

if rp2 is not None:
    @rp2.asm_pio(
        sideset_init=rp2.PIO.OUT_LOW,
        out_init=(rp2.PIO.OUT_LOW,) * 4,
        out_shiftdir=rp2.PIO.SHIFT_RIGHT,
        autopull=True,
        pull_thresh=20,
    )
    def _pio_clk_nibble_20():
        wrap_target()
        out(pins, 4).side(0)
        nop().side(1)
        wrap()

    @rp2.asm_pio(
        out_init=(rp2.PIO.OUT_LOW,) * 4,
        out_shiftdir=rp2.PIO.SHIFT_RIGHT,
        autopull=True,
        pull_thresh=20,
    )
    def _pio_data_nibble_20():
        wrap_target()
        out(pins, 4)
        nop()
        wrap()

    @rp2.asm_pio(
        sideset_init=rp2.PIO.OUT_LOW,
        out_init=(rp2.PIO.OUT_LOW,) * 4,
        out_shiftdir=rp2.PIO.SHIFT_RIGHT,
        autopull=True,
        pull_thresh=4,
    )
    def _pio_clk_nibble_4():
        wrap_target()
        out(pins, 4).side(0)
        nop().side(1)
        wrap()

    @rp2.asm_pio(
        out_init=(rp2.PIO.OUT_LOW,) * 4,
        out_shiftdir=rp2.PIO.SHIFT_RIGHT,
        autopull=True,
        pull_thresh=4,
    )
    def _pio_data_nibble_4():
        wrap_target()
        out(pins, 4)
        nop()
        wrap()


# ---------------------------------------------------------------------------
# Pure-Python Protocol & DMA Ring-Buffer Word Packers (Shared by RP2040 & Sim)
# ---------------------------------------------------------------------------

def pe_term(a: int, w: int) -> int:
    ma, mw = a & 0x7F, w & 0x7F
    if ma == 0 or mw == 0:
        return 0
    k = ma + mw - 2
    mag = COEFF[k & 7] >> (k >> 3)
    return -mag if ((a ^ w) & 0x80) else mag


def expected_sums(weights=GOLDEN_WEIGHTS, acts=GOLDEN_ACTS) -> tuple[int, int]:
    s0 = sum(pe_term(a, w) for a, w in zip(acts, weights[:4]))
    s1 = sum(pe_term(a, w) for a, w in zip(acts, weights[4:]))
    return s0, s1


def _log2(n: int) -> int:
    """log2 of a power of two (MicroPython ints have no .bit_length())."""
    k = 0
    while (1 << k) < n:
        k += 1
    return k


def pack_5_nibbles(nibbles) -> int:
    """Pack 5 cycles of 4-bit nibbles (cycle 0 in bits [3:0] .. cycle 4 in bits [19:16])."""
    if len(nibbles) != 5:
        raise ValueError("Expected exactly 5 nibbles per 20-bit PIO word")
    word = 0
    for c, n in enumerate(nibbles):
        word |= (int(n) & 0xF) << (4 * c)
    return word


def pack_active_window_words(acts) -> tuple[int, int, int, int]:
    """Pack one 5-cycle active MAC window (start + 4x issue = 80% MAC duty) into 4 SM words.

    Cycle 0: ui_in = 0x00, uio_in = 0x01 (start: requires ui_in[0]==0!)
    Cycle 1: ui_in = a0,   uio_in = 0x02 (issue 0, clear=1)
    Cycle 2: ui_in = a1,   uio_in = 0x02 (issue 1)
    Cycle 3: ui_in = a2,   uio_in = 0x02 (issue 2)
    Cycle 4: ui_in = a3,   uio_in = 0x02 (issue 3, active->0, done->1)
    """
    if len(acts) != 4:
        raise ValueError("Active window requires exactly 4 activations")
    ui_seq = (0x00, acts[0] & 0xFF, acts[1] & 0xFF, acts[2] & 0xFF, acts[3] & 0xFF)
    uio_seq = (0x01, 0x02, 0x02, 0x02, 0x02)
    w_ui_lo = pack_5_nibbles([v & 0xF for v in ui_seq])
    w_ui_hi = pack_5_nibbles([(v >> 4) & 0xF for v in ui_seq])
    w_uio_lo = pack_5_nibbles([v & 0xF for v in uio_seq])   # 0x00022221
    w_uio_hi = pack_5_nibbles([(v >> 4) & 0xF for v in uio_seq])  # 0x00000000
    return w_ui_lo, w_ui_hi, w_uio_lo, w_uio_hi


def build_active_power_ring_buffers(windows=POWER_RING_WINDOWS) -> dict[str, list[int]]:
    """Build power-of-2 ring-buffer DMA word tables for SM0..SM3 (default 16 words = 64 bytes)."""
    n = len(windows)
    if n == 0 or (n & (n - 1)) != 0:
        raise ValueError("DMA ring buffer length must be a power of 2 (e.g., 16 words = 64 bytes)")
    buf_ui_lo, buf_ui_hi, buf_uio_lo, buf_uio_hi = [], [], [], []
    for acts in windows:
        a, b, c, d = pack_active_window_words(acts)
        buf_ui_lo.append(a)
        buf_ui_hi.append(b)
        buf_uio_lo.append(c)
        buf_uio_hi.append(d)
    return {
        "sm0_ui_lo": buf_ui_lo,
        "sm1_ui_hi": buf_ui_hi,
        "sm2_uio_lo": buf_uio_lo,
        "sm3_uio_hi": buf_uio_hi,
        "ring_words": n,
        "ring_bytes": n * 4,
        "ring_size_bits": _log2(n * 4),  # 6 for 64 bytes
    }


def build_idle_clock_ring_buffers(ring_words: int = 16) -> dict[str, list[int]]:
    """Build matched 50 MHz 0%-MAC-duty idle-clock DMA ring buffers (ui_in=0x00, uio_in=0x00)."""
    if ring_words == 0 or (ring_words & (ring_words - 1)) != 0:
        raise ValueError("ring_words must be a power of 2")
    zeros = [0] * ring_words
    return {
        "sm0_ui_lo": list(zeros),
        "sm1_ui_hi": list(zeros),
        "sm2_uio_lo": list(zeros),
        "sm3_uio_hi": list(zeros),
        "ring_words": ring_words,
        "ring_bytes": ring_words * 4,
        "ring_size_bits": _log2(ring_words * 4),
    }


def build_weight_load_cycles(weights=GOLDEN_WEIGHTS) -> list[tuple[int, int, int]]:
    """Build exact (ui_in, uio_in, rst_n) sequence to reset & load 8 resident weight bytes."""
    if len(weights) != 8:
        raise ValueError("Need exactly 8 weight bytes (2 lanes x 4 terms)")
    seq = [(0x00, 0x00, 0)]  # synchronous reset
    for w in weights:
        seq.append((w & 0xFF, 0x03, 1))
    seq.append((0x00, 0x09, 1))  # non-mutating status read (loaded == 8)
    return seq


def build_selftest_cycles(weights=GOLDEN_WEIGHTS, acts=GOLDEN_ACTS) -> list[tuple[int, int, int]]:
    """Build exact (ui_in, uio_in, rst_n) cycle sequence for golden 2x4 dot product (38001, 38976)."""
    if len(weights) != 8 or len(acts) != 4:
        raise ValueError("Need 8 weight bytes and 4 activation bytes")
    seq = build_weight_load_cycles(weights)
    seq.append((0x00, 0x01, 1))  # start (active=1, count=0)
    for a in acts:
        seq.append((a & 0xFF, 0x02, 1))  # 4 active MAC cycles
    seq.append((0x00, 0x00, 1))  # status check (done=1, active=0)
    seq.append((0x00, 0x08, 1))  # count read (4)
    for b in range(8):
        read_cmd = ((b // 4) << 4) | (4 + (b % 4))
        seq.append((0x00, read_cmd, 1))
    return seq


def pack_step_cycles_to_sm_words(cycles) -> dict[str, list[int]]:
    """Pack arbitrary (ui_in, uio_in, rst_n) sequence into 1-cycle-per-word SM streams (pull_thresh=4)."""
    return {
        "sm0_ui_lo": [ui & 0xF for (ui, _, _) in cycles],
        "sm1_ui_hi": [(ui >> 4) & 0xF for (ui, _, _) in cycles],
        "sm2_uio_lo": [uio & 0xF for (_, uio, _) in cycles],
        "sm3_uio_hi": [(uio >> 4) & 0xF for (_, uio, _) in cycles],
        "rst_n": [rst_n for (_, _, rst_n) in cycles],
    }


def decode_readout_sums(out_bytes) -> tuple[int, int]:
    if len(out_bytes) != 8:
        raise ValueError("Expected 8 readout bytes")
    return struct.unpack("<ii", bytes(out_bytes))


# ---------------------------------------------------------------------------
# RP2040 Hardware Drivers (MicroPython on-board execution)
# ---------------------------------------------------------------------------

def _require_rp2040():
    if machine is None or rp2 is None:
        raise RuntimeError("This function runs on RP2040 MicroPython; use pio_sim_verify.py on host")


def _select_project(tt) -> str:
    for name in ("tt_um_kartar_r1_log8", "tt_um_r1_log8_reuse"):
        proj = getattr(tt.shuttle, name, None)
        if proj is not None:
            if not proj.enable():
                raise RuntimeError("Project enable failed for " + name)
            return name
    raise RuntimeError("Neither tt_um_kartar_r1_log8 nor tt_um_r1_log8_reuse found on shuttle")


def _alloc_aligned_ring(words: list[int], align_bytes: int):
    """Allocate a bytearray aligned to `align_bytes` (required for DMA RING_SIZE wrap)."""
    import uctypes

    n_bytes = len(words) * 4
    backing = bytearray(n_bytes + align_bytes)
    base_addr = uctypes.addressof(backing)
    aligned_addr = (base_addr + align_bytes - 1) & ~(align_bytes - 1)
    offset = aligned_addr - base_addr
    for i, w in enumerate(words):
        struct.pack_into("<I", backing, offset + 4 * i, w & 0xFFFFFFFF)
    return backing, aligned_addr


def _start_dma_ring_pair(read_addr: int, write_addr: int, dreq: int, ring_size_bits: int):
    """Claim two DMA channels that chain to each other, both reading the same hardware-wrapped ring."""
    pair = (rp2.DMA(), rp2.DMA())
    for ch, peer in (pair, pair[::-1]):
        ctrl = ch.pack_ctrl(
            size=2, inc_read=True, inc_write=False,
            ring_size=ring_size_bits, ring_sel=False,
            chain_to=peer.channel, treq_sel=dreq,
        )
        ch.config(read=read_addr, write=write_addr, count=DMA_TRANS_COUNT, ctrl=ctrl, trigger=False)
    pair[0].active(1)  # fills the 4-word TX FIFO, then waits on DREQ until the SM is enabled
    return pair


def _resolve_pin_map(preset: str, pin_map):
    if pin_map is not None:
        return pin_map
    if preset == "auto":
        from ttboard.util.platform import IsRP2350

        preset = "tt_dbv3_rp2350" if IsRP2350 else "tt_dbv2_rp2040"
    return PIN_PRESETS[preset]


def _claim_pio0(pin_map: dict) -> None:
    """Halt PIO0 and, for RP2350B pins above GPIO31, move its 32-pin window to GPIO16..47."""
    machine.mem32[PIO0_CTRL] = 0
    if max(v for k, v in pin_map.items() if k.endswith("_base")) + 3 > 31:
        pio = rp2.PIO(0)
        pio.remove_program()   # gpio_base() is only allowed while no program is loaded
        pio.gpio_base(16)


def _start_pio0_dma_ring(ring_buffers: dict, pin_map: dict, sys_clk_hz: int = RP2040_SYS_CLK_HZ):
    """Launch 4 lockstep PIO0 state machines + 4 ping-pong DMA ring pairs at sys_clk_hz / 2."""
    _require_rp2040()
    prev_freq = machine.freq()
    machine.freq(sys_clk_hz)

    _claim_pio0(pin_map)

    sm0 = rp2.StateMachine(
        0,
        _pio_clk_nibble_20,
        freq=sys_clk_hz,
        sideset_base=machine.Pin(pin_map["clk"]),
        out_base=machine.Pin(pin_map["ui_lo_base"]),
    )
    sm1 = rp2.StateMachine(
        1,
        _pio_data_nibble_20,
        freq=sys_clk_hz,
        out_base=machine.Pin(pin_map["ui_hi_base"]),
    )
    sm2 = rp2.StateMachine(
        2,
        _pio_data_nibble_20,
        freq=sys_clk_hz,
        out_base=machine.Pin(pin_map["uio_lo_base"]),
    )
    sm3 = rp2.StateMachine(
        3,
        _pio_data_nibble_20,
        freq=sys_clk_hz,
        out_base=machine.Pin(pin_map["uio_hi_base"]),
    )

    ring_bytes = ring_buffers["ring_bytes"]
    ring_bits = ring_buffers["ring_size_bits"]
    streams = (
        ring_buffers["sm0_ui_lo"],
        ring_buffers["sm1_ui_hi"],
        ring_buffers["sm2_uio_lo"],
        ring_buffers["sm3_uio_hi"],
    )

    keepalive = []
    dmas = []
    for idx, words in enumerate(streams):
        buf, addr = _alloc_aligned_ring(words, ring_bytes)
        keepalive.append(buf)
        dmas.extend(_start_dma_ring_pair(addr, PIO0_TXF0 + 4 * idx, DREQ_PIO0_TX0 + idx, ring_bits))

    # Atomically restart clock dividers and enable SM0..SM3 on the exact same sys_clk cycle.
    machine.mem32[PIO0_CTRL] = (0xF << 8) | 0xF

    return {
        "sms": (sm0, sm1, sm2, sm3),
        "dmas": tuple(dmas),
        "keepalive": keepalive,
        "prev_freq": prev_freq,
        "asic_clk_hz": sys_clk_hz // 2,
    }


def stop_power_50mhz(handle: dict) -> None:
    """Cleanly abort DMA ring channels, halt PIO0 SMs, and restore previous RP2040 sys_clk."""
    _require_rp2040()
    # Halt PIO0 first
    machine.mem32[PIO0_CTRL] = 0
    # Drop EN and CHAIN_TO on every channel first, so aborting one cannot retrigger its partner.
    for ch in handle["dmas"]:
        ch.ctrl = ch.pack_ctrl(enable=False)
    for ch in handle["dmas"]:
        ch.active(0)
        ch.close()
    machine.freq(handle["prev_freq"])


def _load_weights_gpio(tt, weights=GOLDEN_WEIGHTS) -> str:
    if RPMode is not None:
        tt.mode = RPMode.ASIC_RP_CONTROL
    tt.clock_project_stop()
    tt.uio_oe_pico.value = 0
    name = _select_project(tt)
    tt.clock_project_stop()
    tt.pins.project_clk_driven_by_RP2(True)
    tt.clk(0)
    tt.uio_oe_pico.value = 255
    for ui, uio, rst_n in build_weight_load_cycles(weights):
        tt.reset_project(rst_n == 0)
        tt.ui_in.value = ui
        tt.uio_in.value = uio
        tt.clk(1)
        tt.clk(0)
    tt.reset_project(False)
    return name


def start_active_power_50mhz(
    tt,
    weights=GOLDEN_WEIGHTS,
    windows=POWER_RING_WINDOWS,
    preset: str = "auto",
    pin_map: dict | None = None,
) -> dict:
    """Load resident weights and start continuous 50.000 MHz 80%-MAC-duty PIO+DMA cycling."""
    _require_rp2040()
    name = _load_weights_gpio(tt, weights)
    pmap = _resolve_pin_map(preset, pin_map)
    rings = build_active_power_ring_buffers(windows)
    handle = _start_pio0_dma_ring(rings, pmap, sys_clk_hz=RP2040_SYS_CLK_HZ)
    handle["project"] = name
    handle["mode"] = "active_80pct_mac"
    print(
        "PIO+DMA ACTIVE 50.000 MHz running:",
        name,
        "duty=80.0% (1x start + 4x issue), ring=",
        rings["ring_words"],
        "windows",
    )
    return handle


def start_idle_clock_50mhz(
    tt,
    preset: str = "auto",
    pin_map: dict | None = None,
) -> dict:
    """Start matched 50.000 MHz 0%-MAC-duty idle-clock PIO+DMA baseline for shunt subtraction."""
    _require_rp2040()
    name = _load_weights_gpio(tt, GOLDEN_WEIGHTS)
    pmap = _resolve_pin_map(preset, pin_map)
    rings = build_idle_clock_ring_buffers(16)
    handle = _start_pio0_dma_ring(rings, pmap, sys_clk_hz=RP2040_SYS_CLK_HZ)
    handle["project"] = name
    handle["mode"] = "idle_0pct_mac"
    print("PIO+DMA IDLE 50.000 MHz baseline running:", name, "duty=0.0%")
    return handle


def selftest_pio(
    tt,
    weights=GOLDEN_WEIGHTS,
    acts=GOLDEN_ACTS,
    preset: str = "auto",
    pin_map: dict | None = None,
):
    """Run bit-exact selftest driving (clk, ui_in, uio_in) through PIO0 SM0..SM3 and ASSERT (38001, 38976)."""
    _require_rp2040()
    if RPMode is not None:
        tt.mode = RPMode.ASIC_RP_CONTROL
    tt.clock_project_stop()
    tt.uio_oe_pico.value = 0
    name = _select_project(tt)
    tt.pins.project_clk_driven_by_RP2(True)
    tt.uio_oe_pico.value = 255
    pmap = _resolve_pin_map(preset, pin_map)

    seq = build_selftest_cycles(weights, acts)
    packed = pack_step_cycles_to_sm_words(seq)
    prev_freq = machine.freq()
    machine.freq(RP2040_SYS_CLK_HZ)
    _claim_pio0(pmap)
    try:
        sm0 = rp2.StateMachine(
            0, _pio_clk_nibble_4, freq=RP2040_SYS_CLK_HZ,
            sideset_base=machine.Pin(pmap["clk"]),
            out_base=machine.Pin(pmap["ui_lo_base"]),
        )
        sm1 = rp2.StateMachine(
            1, _pio_data_nibble_4, freq=RP2040_SYS_CLK_HZ,
            out_base=machine.Pin(pmap["ui_hi_base"]),
        )
        sm2 = rp2.StateMachine(
            2, _pio_data_nibble_4, freq=RP2040_SYS_CLK_HZ,
            out_base=machine.Pin(pmap["uio_lo_base"]),
        )
        sm3 = rp2.StateMachine(
            3, _pio_data_nibble_4, freq=RP2040_SYS_CLK_HZ,
            out_base=machine.Pin(pmap["uio_hi_base"]),
        )
        machine.mem32[PIO0_CTRL] = (0xF << 8) | 0xF
        sms = (sm0, sm1, sm2, sm3)
        streams = (packed["sm0_ui_lo"], packed["sm1_ui_hi"], packed["sm2_uio_lo"], packed["sm3_uio_hi"])
        outs = []
        for idx in range(len(seq)):
            tt.reset_project(packed["rst_n"][idx] == 0)
            for k in STEP_PUT_ORDER:
                sms[k].put(streams[k][idx])
            outs.append(int(tt.uo_out.value))
        got = decode_readout_sums(outs[-8:])
        exp = expected_sums(weights, acts)
        if got != exp:
            raise AssertionError("PIO selftest mismatch: got %r != expected %r" % (got, exp))
        print("PIO SELFTEST PASS:", name, got)
        return name, got, exp
    finally:
        machine.mem32[PIO0_CTRL] = 0
        machine.freq(prev_freq)
        tt.uio_oe_pico.value = 0
        tt.clock_project_stop()

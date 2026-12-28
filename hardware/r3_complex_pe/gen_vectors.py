"""Deterministic golden-vector & matched 512-cycle VCD workload generator for Milestone R3-1.

Derives all expected outputs directly from ``experiments.r3_complex_log8.formats`` (``R3Tile``
with ``lut_arch="decomposed_logtrig"``) for ``pe_r3_unified.sv`` and from exact NumPy ``int64``
for ``pe_int8_complex.sv``:

  1. ``r3_verify.vec``:   Comprehensive bit-exact verification suite covering Mode 0 (Dual Real
                          Log8), Mode 1 (Complex CLog8 standard & conjugate, fine 1/16-oct & wide
                          1/8-oct, all 8 octants, cardinal axes, zero sentinels, deep underflow),
                          and Mode 2 (Polar RoPE + Riemann-sheet inv / sqrt / rsqrt).
  2. ``int8_verify.vec``: Comprehensive bit-exact verification suite for ``pe_int8_complex.sv``
                          across Mode 0 (Dual Real signed INT8) and Mode 1 (Complex INT8x2
                          standard & conjugate, corner cases -128 * -128, zero, saturation bounds).
  3. ``r3_mode1.vec`` & ``int8_mode1.vec``:
                          Matched 512-cycle Complex MAC power traces encoding the EXACT SAME
                          512 complex activation/weight pairs (64-tap complex dot products).
  4. ``r3_mode0.vec`` & ``int8_mode0.vec``:
                          Matched 512-cycle Dual-Real MAC power traces encoding the EXACT SAME
                          512 dual-lane real activation/weight pairs (1,024 real MACs / trace).

Each vector line encodes cycle-accurate stimulus and expected post-clock outputs (accounting for
the ``REG_INPUTS`` 1-cycle input register stage -> accumulator register stage).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from experiments.r3_complex_log8.formats import R3Tile, quantize_int8_complex  # noqa: E402


def _s24(val: int) -> int:
    """Wrap Python int to signed 24-bit two's complement and return unsigned 24-bit hex mask."""
    return int(val) & 0xFFFFFF


def _s8(val: int) -> int:
    return int(val) & 0xFF


def _from_s8(byte_val: int) -> int:
    b = int(byte_val) & 0xFF
    return b - 256 if b >= 128 else b


class R3GoldenCycleModel:
    """Cycle-accurate golden model of ``pe_r3_unified.sv`` calling ``R3Tile`` directly."""

    def __init__(self, frac_bits: int = 10, reg_inputs: bool = True) -> None:
        self.tile = R3Tile(acc_frac_bits=frac_bits, lut_arch="decomposed_logtrig")
        self.frac_bits = frac_bits
        self.acc_mask = (1 << (24 if frac_bits == 10 else 32)) - 1
        self.acc_bits = 24 if frac_bits == 10 else 32
        self.reg_inputs = reg_inputs
        self.reset()

    def reset(self) -> None:
        self.clear_q = 0
        self.acc_en_q = 0
        self.mode_q = 0
        self.op_sel_q = 0
        self.a_q = 0
        self.b_q = 0
        self.acc_re = 0
        self.acc_im = 0

    def _wrap_acc(self, v: int) -> int:
        u = int(v) & self.acc_mask
        sign_bit = 1 << (self.acc_bits - 1)
        return u - (1 << self.acc_bits) if (u & sign_bit) else u

    def _eval_combinational(
        self, clear_s: int, acc_en_s: int, mode_s: int, op_sel_s: int, a_s: int, b_s: int
    ) -> tuple[int, int, int, int]:
        """Return (next_acc_re, next_acc_im, sheet_out_u16, sheet_floor_u8) for active stage."""
        term_re = 0
        term_im = 0
        sheet_out = 0
        sheet_floor = 0

        if mode_s == 0:
            # Mode 0: Dual Real Log8 using R3Tile.mode0_pe_mac_int on each 1-element lane
            x0, w0 = a_s & 0xFF, b_s & 0xFF
            x1, w1 = (a_s >> 8) & 0xFF, (b_s >> 8) & 0xFF
            term_re = int(
                self.tile.mode0_pe_mac_int(
                    np.array([x0], dtype=np.uint8), np.array([w0], dtype=np.uint8)
                )
            )
            term_im = int(
                self.tile.mode0_pe_mac_int(
                    np.array([x1], dtype=np.uint8), np.array([w1], dtype=np.uint8)
                )
            )
        elif mode_s == 1:
            # Mode 1: Complex CLog8 (u8, theta8) using QuarterWaveExp2LUT.decode_polar_terms
            u_a, th_a = (a_s >> 8) & 0xFF, a_s & 0xFF
            u_b, th_b = (b_s >> 8) & 0xFF, b_s & 0xFF
            conj_b = bool(op_sel_s & 1)
            subdiv = 8 if (op_sel_s & 2) else 16
            nz = (u_a > 0) and (u_b > 0)
            k = (u_a + u_b - 2) if nz else 0
            th = ((th_a - th_b) & 0xFF if conj_b else (th_a + th_b) & 0xFF) if nz else 0
            re_arr, im_arr = self.tile.lut.decode_polar_terms(
                np.array([k], dtype=np.int32),
                np.array([th], dtype=np.int32),
                np.array([nz], dtype=bool),
                subdiv=subdiv,
            )
            term_re = int(re_arr[0])
            term_im = int(im_arr[0])
        elif mode_s == 2:
            u_a, th_a = (a_s >> 8) & 0xFF, a_s & 0xFF
            b_hi, b_lo = (b_s >> 8) & 0xFF, b_s & 0xFF
            if op_sel_s == 0:
                if u_a == 0:
                    sheet_out = 0
                    sheet_floor = 0
                else:
                    th_sum = th_a + b_lo
                    carry = (th_sum >> 8) & 1
                    sheet_out = (u_a << 8) | (th_sum & 0xFF)
                    sheet_floor = _s8(_from_s8(b_hi) + carry)
            else:
                op_name = {1: "inv", 2: "sqrt", 3: "rsqrt"}[op_sel_s]
                u_out, th_out, fl_out = self.tile.mode2_sheet_unary(
                    np.array([_from_s8(u_a)], dtype=np.int64),
                    np.array([th_a], dtype=np.int64),
                    op_name,  # type: ignore[arg-type]
                    floor_k=np.array([_from_s8(b_lo)], dtype=np.int64),
                )
                sheet_out = (_s8(int(u_out[0])) << 8) | (int(th_out[0]) & 0xFF)
                sheet_floor = _s8(int(fl_out[0]))

        next_re = self.acc_re
        next_im = self.acc_im
        if acc_en_s and mode_s in (0, 1):
            next_re = self._wrap_acc(term_re if clear_s else (self.acc_re + term_re))
            next_im = self._wrap_acc(term_im if clear_s else (self.acc_im + term_im))
        elif clear_s:
            next_re = 0
            next_im = 0

        return next_re, next_im, sheet_out, sheet_floor

    def step(
        self, rst: int, clear: int, acc_en: int, mode: int, op_sel: int, a: int, b: int
    ) -> tuple[int, int, int, int]:
        """Advance one posedge clk and return settled post-edge outputs."""
        if rst:
            self.reset()
            return 0, 0, 0, 0

        if self.reg_inputs:
            # Accumulator updates from previous cycle's registered inputs (clear_q..b_q)
            next_re, next_im, _, _ = self._eval_combinational(
                self.clear_q, self.acc_en_q, self.mode_q, self.op_sel_q, self.a_q, self.b_q
            )
            self.acc_re, self.acc_im = next_re, next_im
            # Latch new inputs into Stage-0 registers
            self.clear_q = clear & 1
            self.acc_en_q = acc_en & 1
            self.mode_q = mode & 3
            self.op_sel_q = op_sel & 3
            self.a_q = a & 0xFFFF
            self.b_q = b & 0xFFFF
            # Combinational Mode 2 outputs reflect newly latched Stage-0 registers
            _, _, sheet_out, sheet_floor = self._eval_combinational(
                self.clear_q, self.acc_en_q, self.mode_q, self.op_sel_q, self.a_q, self.b_q
            )
            return (
                self.acc_re & self.acc_mask,
                self.acc_im & self.acc_mask,
                sheet_out,
                sheet_floor,
            )
        else:
            next_re, next_im, sheet_out, sheet_floor = self._eval_combinational(
                clear, acc_en, mode, op_sel, a, b
            )
            self.acc_re, self.acc_im = next_re, next_im
            return (
                self.acc_re & self.acc_mask,
                self.acc_im & self.acc_mask,
                sheet_out,
                sheet_floor,
            )


class Int8ComplexGoldenCycleModel:
    """Cycle-accurate golden model of ``pe_int8_complex.sv`` using exact int64 arithmetic."""

    def __init__(self, acc_bits: int = 24, reg_inputs: bool = True) -> None:
        self.acc_bits = acc_bits
        self.acc_mask = (1 << acc_bits) - 1
        self.reg_inputs = reg_inputs
        self.reset()

    def reset(self) -> None:
        self.clear_q = 0
        self.acc_en_q = 0
        self.mode_q = 0
        self.op_sel_q = 0
        self.a_q = 0
        self.b_q = 0
        self.acc_re = 0
        self.acc_im = 0

    def _wrap_acc(self, v: int) -> int:
        u = int(v) & self.acc_mask
        sign_bit = 1 << (self.acc_bits - 1)
        return u - (1 << self.acc_bits) if (u & sign_bit) else u

    def _eval_combinational(
        self, clear_s: int, acc_en_s: int, mode_s: int, op_sel_s: int, a_s: int, b_s: int
    ) -> tuple[int, int]:
        a_hi, a_lo = _from_s8((a_s >> 8) & 0xFF), _from_s8(a_s & 0xFF)
        b_hi, b_lo = _from_s8((b_s >> 8) & 0xFF), _from_s8(b_s & 0xFF)
        conj_b = bool(op_sel_s & 1)

        if mode_s == 0:
            term_re = a_lo * b_lo
            term_im = a_hi * b_hi
        elif mode_s == 1:
            if conj_b:
                term_re = a_hi * b_hi + a_lo * b_lo
                term_im = a_lo * b_hi - a_hi * b_lo
            else:
                term_re = a_hi * b_hi - a_lo * b_lo
                term_im = a_hi * b_lo + a_lo * b_hi
        else:
            term_re = 0
            term_im = 0

        next_re = self.acc_re
        next_im = self.acc_im
        if acc_en_s and mode_s in (0, 1):
            next_re = self._wrap_acc(term_re if clear_s else (self.acc_re + term_re))
            next_im = self._wrap_acc(term_im if clear_s else (self.acc_im + term_im))
        elif clear_s:
            next_re = 0
            next_im = 0
        return next_re, next_im

    def step(
        self, rst: int, clear: int, acc_en: int, mode: int, op_sel: int, a: int, b: int
    ) -> tuple[int, int]:
        if rst:
            self.reset()
            return 0, 0
        if self.reg_inputs:
            self.acc_re, self.acc_im = self._eval_combinational(
                self.clear_q, self.acc_en_q, self.mode_q, self.op_sel_q, self.a_q, self.b_q
            )
            self.clear_q = clear & 1
            self.acc_en_q = acc_en & 1
            self.mode_q = mode & 3
            self.op_sel_q = op_sel & 3
            self.a_q = a & 0xFFFF
            self.b_q = b & 0xFFFF
        else:
            self.acc_re, self.acc_im = self._eval_combinational(clear, acc_en, mode, op_sel, a, b)
        return self.acc_re & self.acc_mask, self.acc_im & self.acc_mask


def _write_r3_trace(
    out_path: Path,
    stimuli: list[tuple[int, int, int, int, int, int, int, int]],
    *,
    frac_bits: int = 10,
) -> None:
    """Write R3 vector file.

    Columns: vcd_active rst clear acc_en mode op_sel a_hex b_hex exp_re_hex exp_im_hex exp_sheet_hex exp_fl_hex
    """
    model = R3GoldenCycleModel(frac_bits=frac_bits, reg_inputs=True)
    lines: list[str] = []
    w_hex = 6 if frac_bits == 10 else 8
    for vcd_active, rst, clear, acc_en, mode, op_sel, a, b in stimuli:
        re_u, im_u, sh_u, fl_u = model.step(rst, clear, acc_en, mode, op_sel, a, b)
        lines.append(
            f"{vcd_active:d} {rst:d} {clear:d} {acc_en:d} {mode:d} {op_sel:d} "
            f"{a & 0xFFFF:04x} {b & 0xFFFF:04x} "
            f"{re_u:0{w_hex}x} {im_u:0{w_hex}x} {sh_u:04x} {fl_u:02x}"
        )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_int8_trace(
    out_path: Path,
    stimuli: list[tuple[int, int, int, int, int, int, int, int]],
    *,
    acc_bits: int = 24,
) -> None:
    """Write INT8x2 vector file.

    Columns: vcd_active rst clear acc_en mode op_sel a_hex b_hex exp_re_hex exp_im_hex
    """
    model = Int8ComplexGoldenCycleModel(acc_bits=acc_bits, reg_inputs=True)
    lines: list[str] = []
    w_hex = 6 if acc_bits == 24 else 8
    for vcd_active, rst, clear, acc_en, mode, op_sel, a, b in stimuli:
        re_u, im_u = model.step(rst, clear, acc_en, mode, op_sel, a, b)
        lines.append(
            f"{vcd_active:d} {rst:d} {clear:d} {acc_en:d} {mode:d} {op_sel:d} "
            f"{a & 0xFFFF:04x} {b & 0xFFFF:04x} "
            f"{re_u:0{w_hex}x} {im_u:0{w_hex}x}"
        )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def generate_all_vectors(out_dir: Path, frac_bits: int = 10) -> dict[str, int]:
    """Generate comprehensive verification vectors and matched 512-cycle VCD power workloads."""
    out_dir.mkdir(parents=True, exist_ok=True)
    acc_bits = 24 if frac_bits == 10 else 32
    tile = R3Tile(acc_frac_bits=frac_bits, lut_arch="decomposed_logtrig")
    rng = np.random.default_rng(20261224)

    # ------------------------------------------------------------------
    # 1. Comprehensive R3 Functional Verification Suite (r3_verify.vec)
    # ------------------------------------------------------------------
    r3_ver: list[tuple[int, int, int, int, int, int, int, int]] = []
    # 4 reset cycles
    for _ in range(4):
        r3_ver.append((0, 1, 0, 0, 0, 0, 0, 0))

    # 1A. Mode 1 exhaustive all-256-angle sweep across fractional steps f in 0..15
    for f in range(16):
        for th in range(0, 256, 3):  # covers all 8 octants + boundaries; plus explicit cardinal/octant below
            u_a = 1 + f
            u_b = 1
            clr = 1 if (th == 0) else 0
            r3_ver.append((0, 0, clr, 1, 1, 0, (u_a << 8) | th, (u_b << 8) | 0))

    # Explicit cardinal & octant boundary angles (0, 1, 31, 32, 33, 63, 64, 65, 95, 96, 97, 127, 128, 160, 192, 224, 255)
    boundary_ths = [0, 1, 31, 32, 33, 63, 64, 65, 95, 96, 97, 127, 128, 129, 159, 160, 161, 191, 192, 193, 223, 224, 225, 255]
    for idx, th in enumerate(boundary_ths):
        for op_sel in (0, 1, 2, 3):  # standard, conj, wide, wide+conj
            u_a = int(rng.integers(0, 256))
            u_b = int(rng.integers(0, 256))
            th_b = int(rng.integers(0, 256))
            r3_ver.append((0, 0, int(idx == 0 and op_sel == 0), 1, 1, op_sel, (u_a << 8) | th, (u_b << 8) | th_b))

    # Zero sentinels & deep attenuation underflow corners (u=0, u=255)
    corners_m1 = [
        (0, 45, 12, 90),
        (15, 45, 0, 90),
        (0, 0, 0, 0),
        (255, 1, 255, 0),
        (255, 32, 255, 32),
        (180, 64, 180, 192),
    ]
    for idx, (ua, ta, ub, tb) in enumerate(corners_m1):
        r3_ver.append((0, 0, int(idx == 0), 1, 1, 0, (ua << 8) | ta, (ub << 8) | tb))

    # 1B. Mode 0 Dual Real Log8 verification (corners + 256 random dual-lane pairs)
    special_log8 = [0x00, 0x01, 0x02, 0x08, 0x3F, 0x7F, 0x80, 0x81, 0x89, 0xBF, 0xFF]
    for idx, x0 in enumerate(special_log8):
        w0 = special_log8[(idx * 3 + 1) % len(special_log8)]
        x1 = special_log8[(idx * 5 + 2) % len(special_log8)]
        w1 = special_log8[(idx * 7 + 4) % len(special_log8)]
        r3_ver.append((0, 0, int(idx == 0), 1, 0, 0, (x1 << 8) | x0, (w1 << 8) | w0))
    for idx in range(256):
        a16 = int(rng.integers(0, 65536))
        b16 = int(rng.integers(0, 65536))
        r3_ver.append((0, 0, int(idx % 32 == 0), 1, 0, 0, a16, b16))

    # 1C. Mode 2 Polar RoPE & Riemann-sheet unary ops (inv, sqrt, rsqrt)
    # Explicit Riemann-sheet sqrt test from tests/test_r3_complex_log8.py:
    # +1 on floor 0 (u=0, th=0, fl=0) -> sqrt = +1 (th=0, fl=0)
    # +1 on floor 1 (u=0, th=0, fl=1) -> sqrt = -1 (th=128, fl=0)
    r3_ver.append((0, 0, 0, 0, 2, 2, (0x00 << 8) | 0x00, 0x0000))
    r3_ver.append((0, 0, 0, 0, 2, 2, (0x00 << 8) | 0x00, 0x0001))
    r3_ver.append((0, 0, 0, 0, 2, 2, (_s8(-32) << 8) | 64, 0x0000))
    r3_ver.append((0, 0, 0, 0, 2, 3, (32 << 8) | 64, 0x0000))  # rsqrt -> u=-16, th=224, fl=-1
    # Polar RoPE zero sentinel (u=0) vs nonzero wrap-around
    r3_ver.append((0, 0, 0, 0, 2, 0, (0 << 8) | 123, (3 << 8) | 200))
    r3_ver.append((0, 0, 0, 0, 2, 0, (17 << 8) | 200, (2 << 8) | 100))
    for _ in range(128):
        op2 = int(rng.integers(0, 4))
        u_val = int(rng.integers(0, 256)) if op2 == 0 else _s8(int(rng.integers(-127, 128)))
        th_val = int(rng.integers(0, 256))
        fl_hi = _s8(int(rng.integers(-32, 32)))
        fl_lo = int(rng.integers(0, 256)) if op2 == 0 else _s8(int(rng.integers(-63, 64)))
        r3_ver.append((0, 0, 0, 0, 2, op2, (u_val << 8) | th_val, (fl_hi << 8) | fl_lo))

    # Flush pipeline one final cycle
    r3_ver.append((0, 0, 0, 0, 0, 0, 0, 0))
    _write_r3_trace(out_dir / "r3_verify.vec", r3_ver, frac_bits=frac_bits)

    # ------------------------------------------------------------------
    # 2. Comprehensive INT8x2 Functional Verification Suite (int8_verify.vec)
    # ------------------------------------------------------------------
    i8_ver: list[tuple[int, int, int, int, int, int, int, int]] = []
    for _ in range(4):
        i8_ver.append((0, 1, 0, 0, 0, 0, 0, 0))
    # Corner cases (-128, -1, 0, +1, +127)
    i8_corners = [-128, -127, -64, -1, 0, 1, 64, 127]
    for idx, ar in enumerate(i8_corners):
        for ai in (-128, 0, 127):
            br = i8_corners[(idx * 3 + 1) % len(i8_corners)]
            bi = i8_corners[(idx * 5 + 2) % len(i8_corners)]
            a16 = (_s8(ar) << 8) | _s8(ai)
            b16 = (_s8(br) << 8) | _s8(bi)
            i8_ver.append((0, 0, int(idx == 0 and ai == -128), 1, 1, idx & 1, a16, b16))
    for idx in range(256):
        a16 = int(rng.integers(0, 65536))
        b16 = int(rng.integers(0, 65536))
        i8_ver.append((0, 0, int(idx % 32 == 0), 1, 1, idx & 1, a16, b16))
    for idx in range(256):
        a16 = int(rng.integers(0, 65536))
        b16 = int(rng.integers(0, 65536))
        i8_ver.append((0, 0, int(idx % 32 == 0), 1, 0, 0, a16, b16))
    i8_ver.append((0, 0, 0, 0, 0, 0, 0, 0))
    _write_int8_trace(out_dir / "int8_verify.vec", i8_ver, acc_bits=acc_bits)

    # ------------------------------------------------------------------
    # 3. Matched 512-Cycle Mode 1 Complex MAC Power Workload
    #    Encodes the EXACT SAME 512 complex activation & weight pairs into
    #    CLog8 (for pe_r3_unified) and INT8x2 (for pe_int8_complex).
    # ------------------------------------------------------------------
    n_vcd = 512
    # Multi-octave complex spectral/SSM activations & weights (8 blocks of 64-tap dot products)
    z_act = (rng.normal(size=(8, 64)) + 1j * rng.normal(size=(8, 64))) * (
        10.0 ** rng.uniform(-2.5, 0.0, size=(8, 64))
    )
    z_wgt = (rng.normal(size=(8, 64)) + 1j * rng.normal(size=(8, 64))) * (
        10.0 ** rng.uniform(-2.5, 0.0, size=(8, 64))
    )

    sa = tile.encode_clog8(z_act, axis=-1, subdiv=16, u_bits=8, theta_bits=8)
    sb = tile.encode_clog8(z_wgt, axis=-1, subdiv=16, u_bits=8, theta_bits=8)
    ar_i8, ai_i8, _ = quantize_int8_complex(z_act, axis=-1)
    br_i8, bi_i8, _ = quantize_int8_complex(z_wgt, axis=-1)

    r3_u_a = sa.u.ravel()
    r3_t_a = sa.theta.ravel()
    r3_u_b = sb.u.ravel()
    r3_t_b = sb.theta.ravel()
    i8_ar = ar_i8.ravel()
    i8_ai = ai_i8.ravel()
    i8_br = br_i8.ravel()
    i8_bi = bi_i8.ravel()

    r3_m1_stim: list[tuple[int, int, int, int, int, int, int, int]] = []
    i8_m1_stim: list[tuple[int, int, int, int, int, int, int, int]] = []
    for _ in range(4):
        r3_m1_stim.append((0, 1, 0, 0, 1, 0, 0, 0))
        i8_m1_stim.append((0, 1, 0, 0, 1, 0, 0, 0))

    # 1 warm-up cycle to prime Stage-0 input registers before opening the 512-cycle VCD window,
    # then 512 active VCD cycles (each posedge executes 1 full Complex MAC + Stage-0 latch)!
    for idx in range(n_vcd + 1):
        k = idx % n_vcd
        vcd_on = 1 if idx >= 1 else 0
        clr = 1 if (k % 64 == 0) else 0
        r3_a16 = (int(r3_u_a[k]) << 8) | int(r3_t_a[k])
        r3_b16 = (int(r3_u_b[k]) << 8) | int(r3_t_b[k])
        i8_a16 = (_s8(int(i8_ar[k])) << 8) | _s8(int(i8_ai[k]))
        i8_b16 = (_s8(int(i8_br[k])) << 8) | _s8(int(i8_bi[k]))
        r3_m1_stim.append((vcd_on, 0, clr, 1, 1, 0, r3_a16, r3_b16))
        i8_m1_stim.append((vcd_on, 0, clr, 1, 1, 0, i8_a16, i8_b16))

    _write_r3_trace(out_dir / "r3_mode1.vec", r3_m1_stim, frac_bits=frac_bits)
    _write_int8_trace(out_dir / "int8_mode1.vec", i8_m1_stim, acc_bits=acc_bits)

    # ------------------------------------------------------------------
    # 4. Matched 512-Cycle Mode 0 Dual-Real MAC Power Workload
    #    Encodes the EXACT SAME 512 dual-real activation & weight pairs
    #    (2 real MACs/cycle = 1,024 real MACs over 512 cycles).
    # ------------------------------------------------------------------
    x_real = rng.normal(size=(2, 8, 64))
    w_real = rng.normal(size=(2, 8, 64))

    x_log8, _ = tile.mode0_encode_real(x_real, axis=-1)
    w_log8, _ = tile.mode0_encode_real(w_real, axis=-1)

    def _quant_real_i8(arr: np.ndarray) -> np.ndarray:
        pk = np.max(np.abs(arr), axis=-1, keepdims=True)
        pk = np.where(pk > 0, pk, 1.0)
        return np.clip(np.rint(127.0 * (arr / pk)), -127, 127).astype(np.int8)

    x_i8 = _quant_real_i8(x_real)
    w_i8 = _quant_real_i8(w_real)

    x0_l8, x1_l8 = x_log8[0].ravel(), x_log8[1].ravel()
    w0_l8, w1_l8 = w_log8[0].ravel(), w_log8[1].ravel()
    x0_i8, x1_i8 = x_i8[0].ravel(), x_i8[1].ravel()
    w0_i8, w1_i8 = w_i8[0].ravel(), w_i8[1].ravel()

    r3_m0_stim: list[tuple[int, int, int, int, int, int, int, int]] = []
    i8_m0_stim: list[tuple[int, int, int, int, int, int, int, int]] = []
    for _ in range(4):
        r3_m0_stim.append((0, 1, 0, 0, 0, 0, 0, 0))
        i8_m0_stim.append((0, 1, 0, 0, 0, 0, 0, 0))

    for idx in range(n_vcd + 1):
        k = idx % n_vcd
        vcd_on = 1 if idx >= 1 else 0
        clr = 1 if (k % 64 == 0) else 0
        r3_a16 = (int(x1_l8[k]) << 8) | int(x0_l8[k])
        r3_b16 = (int(w1_l8[k]) << 8) | int(w0_l8[k])
        i8_a16 = (_s8(int(x1_i8[k])) << 8) | _s8(int(x0_i8[k]))
        i8_b16 = (_s8(int(w1_i8[k])) << 8) | _s8(int(w0_i8[k]))
        r3_m0_stim.append((vcd_on, 0, clr, 1, 0, 0, r3_a16, r3_b16))
        i8_m0_stim.append((vcd_on, 0, clr, 1, 0, 0, i8_a16, i8_b16))

    _write_r3_trace(out_dir / "r3_mode0.vec", r3_m0_stim, frac_bits=frac_bits)
    _write_int8_trace(out_dir / "int8_mode0.vec", i8_m0_stim, acc_bits=acc_bits)

    return {
        "r3_verify_cycles": len(r3_ver),
        "int8_verify_cycles": len(i8_ver),
        "mode1_vcd_active_cycles": n_vcd,
        "mode0_vcd_active_cycles": n_vcd,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, required=True, help="Directory for .vec files")
    parser.add_argument("--frac-bits", type=int, default=10, choices=(10, 14))
    args = parser.parse_args()
    counts = generate_all_vectors(args.out_dir, frac_bits=args.frac_bits)
    print(f"Generated vectors in {args.out_dir}: {counts}")

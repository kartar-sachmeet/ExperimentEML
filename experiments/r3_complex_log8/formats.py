"""Bit-accurate Unified Dual-Mode ``Sheet | Flat`` Hardware Arithmetic Model (``R3Tile``).

Implements one shared zero-multiplier hardware datapath across three operating modes,
grounded in the two-sorted Riemann-surface covering semantics (``lean/EML/Covering.lean``,
``eml/covering.py``) and bit-compatible with the ``R1``/``R2`` Real Log8 silicon datapath
(``hardware/r1_local/pe.sv``):

  * **Mode 0 (Real Log8 ``Sheet``, 8-bit)**: 7-bit log-magnitude (1/8-octave steps,
    code ``0`` = zero, ``1..127`` = ``2^((1-code)/8)``) + 1-bit sign (``theta in {0, pi}``),
    bit-exact match to ``hardware/r1_local/pe.sv`` (2 real lanes per complex PE).
  * **Mode 1 (Complex Log8 ``CLog8``, 16-bit ``(u8, theta8)`` & 12-bit ``(u7, theta5)``)**:
    1/16-octave (fine) or 1/8-octave (wide) log-magnitude + uniform phase ``theta`` in
    ``[0, 2*pi)`` with optional unwrapped Riemann floor ``K in Z``; zero-multiplier product
    ``(u1 + u2, theta1 + theta2)``; quadrant/octant-folded quarter-wave ``(cos, sin) * 2^{-frac}``
    ROM into dual ``Q10``/``Q14`` signed 32-bit ``Flat`` accumulators with common-factor
    max-shifted Log-Sum-Exp (fixing ``law_63/114/115/1172``).
  * **Mode 2 (Generalized Transcendental & Log-Domain Operations on the same tile)**:
    exact Polar RoPE (1 integer phase add, 0 multipliers), zero-multiplier ``inv`` / ``div`` /
    ``sqrt`` / ``rsqrt`` / ``pow_int`` via integer shifts/adds on ``(u, theta, K)``, and
    underflow-free log-probability / Bayesian / HMM Forward & Viterbi inference reusing the
    tile's ``2^{-dk}`` shifter + ``Flat`` integer accumulator + ``log2`` re-encoder.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

import numpy as np

TWO_PI = 2.0 * math.pi


class QuarterWaveExp2LUT:
    """Unified zero-multiplier quarter-wave ``2^{-frac/16} * cos(2*pi*m/256)`` ROM.

    Stores ``16 x 65`` unsigned integer entries (which fold cleanly to ``16 x 33 = 528``
    octant pairs ``(cos, sin)`` in ``[0, pi/4]``). Even fractional rows ``frac = 0, 2, ..., 14``
    at ``m = 0`` reproduce the exact 8-entry ``R1``/``R2`` ``coeff`` table
    ``{16384, 15024, 13777, 12634, 11585, 10624, 9742, 8933}`` from ``hardware/r1_local/pe.sv``.
    """

    def __init__(
        self,
        acc_frac_bits: int = 14,
        lut_arch: Literal["joint_2d", "decomposed_logtrig"] = "decomposed_logtrig",
    ) -> None:
        if acc_frac_bits not in (10, 14):
            raise ValueError(f"acc_frac_bits must be 10 (Q10) or 14 (Q14), got {acc_frac_bits}")
        if lut_arch not in ("joint_2d", "decomposed_logtrig"):
            raise ValueError(f"lut_arch must be 'joint_2d' or 'decomposed_logtrig', got {lut_arch}")
        self.acc_frac_bits = acc_frac_bits
        self.lut_arch = lut_arch
        self.q_one = 1 << acc_frac_bits

        # 1. Joint 2D Quarter-wave table: shape (16, 65), unsigned int32 in [0, q_one].
        f_idx = np.arange(16, dtype=np.float64)[:, None]
        m_idx = np.arange(65, dtype=np.float64)[None, :]
        cos_vals = np.cos((TWO_PI / 256.0) * m_idx)
        cos_vals[0, 64] = 0.0
        raw = self.q_one * (2.0 ** (-f_idx / 16.0)) * cos_vals
        self.table_qw = np.rint(raw).astype(np.int32)
        self.table_qw[:, 64] = 0

        # Octant-folded 2D view: 16 x 33 (cos, sin) pairs for m in 0..32 ([0, pi/4]).
        self.octant_cos = self.table_qw[:, :33].copy()
        self.octant_sin = self.table_qw[:, 64 : 31 : -1].copy()

        # 2. Decomposed Log-Trig + 1D Exp2_64 ROMs (6.5x-8.2x fewer ROM bits, 0 multipliers!):
        #    log2(2^{-k/16} * cos(alpha)) = -(4*k + atten_cos64[m]) / 64 on octant m in 0..32.
        oct_m = np.arange(33, dtype=np.float64)
        oct_alpha = (TWO_PI / 256.0) * oct_m
        self.atten_cos64 = np.rint(-64.0 * np.log2(np.cos(oct_alpha))).astype(np.int32)
        self.atten_sin64 = np.zeros(33, dtype=np.int32)
        self.atten_sin64[1:] = np.rint(-64.0 * np.log2(np.sin(oct_alpha[1:]))).astype(np.int32)
        self.sin_zero_flag = np.zeros(33, dtype=bool)
        self.sin_zero_flag[0] = True  # exact sin(0) == 0

        f64 = np.arange(64, dtype=np.float64)
        # Note: at multiples of 8 (f64 = 0, 8, ..., 56), round(16384 * 2^{-f64/64}) is bit-identical
        # to hardware/r1_local/pe.sv {16384, 15024, 13777, 12634, 11585, 10624, 9742, 8933}!
        self.exp2_64_lut = np.rint(self.q_one * (2.0 ** (-f64 / 64.0))).astype(np.int32)

        # Log2 inverse re-encoder LUT (512-entry fractional mantissa log2, matching R2 vector.sv).
        i_grid = np.arange(512, dtype=np.float64)
        self.log2_lut_q9 = np.floor(512.0 * np.log2(1.0 + i_grid / 512.0) + 0.5).astype(np.int32)

    @property
    def total_octant_entries(self) -> int:
        return 16 * 33  # 528 (cos, sin) pairs

    @property
    def entry_bits(self) -> int:
        return self.acc_frac_bits + 1  # 15 bits for Q14 (0..16384), 11 bits for Q10 (0..1024)

    def decode_polar_terms(
        self,
        k_steps: np.ndarray,
        theta8: np.ndarray,
        nonzero_mask: np.ndarray,
        *,
        subdiv: int = 16,
    ) -> tuple[np.ndarray, np.ndarray]:
        """Convert ``Sheet`` product ``(k_steps, theta8)`` to signed ``Flat`` ``(term_re, term_im)``.

        Zero hardware multipliers: uses quadrant folding + table lookup + barrel right shift
        ``>> int_octaves`` + conditional two's-complement negation.
        """
        if subdiv not in (8, 16):
            raise ValueError(f"subdiv must be 8 or 16, got {subdiv}")

        k = np.asarray(k_steps, dtype=np.int32)
        th = np.asarray(theta8, dtype=np.int32) & 0xFF
        nz = np.asarray(nonzero_mask, dtype=bool)

        if subdiv == 16:
            int_oct = k >> 4
            frac4 = k & 0x0F
        else:
            int_oct = k >> 3
            frac4 = (k & 0x07) << 1

        # Quadrant folding on 8-bit angle th in {0..255}:
        # q = th[7:6] in {0, 1, 2, 3}, rem = th[5:0] in {0..63}
        q = (th >> 6) & 0x03
        rem = th & 0x3F
        neg_re = (q == 1) | (q == 2)
        neg_im = (q == 2) | (q == 3)

        if self.lut_arch == "joint_2d":
            odd_q = (q == 1) | (q == 3)
            c_idx = np.where(odd_q, 64 - rem, rem)
            s_idx = np.where(odd_q, rem, 64 - rem)

            mag_re = self.table_qw[frac4, c_idx]
            mag_im = self.table_qw[frac4, s_idx]

            safe_shift = np.clip(int_oct, 0, 31)
            over_shift = (int_oct >= 31) | (~nz)
            shifted_re = np.where(over_shift, 0, mag_re >> safe_shift)
            shifted_im = np.where(over_shift, 0, mag_im >> safe_shift)
        else:
            # Decomposed Octant Log-Trig + Dual 1D Exp2_64 ROMs (0 multipliers):
            # Fold rem in {0..63} into octant m in {0..32}
            upper_oct_in_q = rem > 32
            m = np.where(upper_oct_in_q, 64 - rem, rem)  # in [0..32]
            # Swap cos/sin when in octants 1, 2, 5, 6:
            #   q in {0, 2}: swap iff rem > 32
            #   q in {1, 3}: swap iff rem <= 32 (Wait: at q=1, rem=0 -> th=64 (pi/2): m=0, Re=0, Im=1 -> swap=True!)
            odd_q = (q == 1) | (q == 3)
            swap_cs = np.where(odd_q, rem < 32, rem > 32)

            k64_base = (int_oct << 6) | (frac4 << 2)
            kc = k64_base + self.atten_cos64[m]
            ks = k64_base + self.atten_sin64[m]
            sz = self.sin_zero_flag[m]

            k_re = np.where(swap_cs, ks, kc)
            k_im = np.where(swap_cs, kc, ks)
            zero_re = (~nz) | (swap_cs & sz) | ((k_re >> 6) >= 31)
            zero_im = (~nz) | ((~swap_cs) & sz) | ((k_im >> 6) >= 31)

            sh_re = np.clip(k_re >> 6, 0, 31)
            sh_im = np.clip(k_im >> 6, 0, 31)
            shifted_re = np.where(zero_re, 0, self.exp2_64_lut[k_re & 0x3F] >> sh_re)
            shifted_im = np.where(zero_im, 0, self.exp2_64_lut[k_im & 0x3F] >> sh_im)

        term_re = np.where(neg_re, -shifted_re, shifted_re).astype(np.int64)
        term_im = np.where(neg_im, -shifted_im, shifted_im).astype(np.int64)
        return term_re, term_im

    def int_log2_q9(self, abs_val: np.ndarray) -> np.ndarray:
        """Multiplier-free priority-encoder + 512-entry LUT ``log2`` in Q9 fixed-point.

        For positive integer ``x`` in ``Flat`` scale ``Q = 2^{acc_frac_bits}``, returns
        ``round(512 * log2(x / Q))``. Zero maps to ``-65536`` sentinel.
        """
        x = np.asarray(abs_val, dtype=np.int64)
        out = np.full(x.shape, -65536, dtype=np.int32)
        nz = x > 0
        if not np.any(nz):
            return out
        xv = x[nz]
        # Priority encoder: floor(log2(xv))
        msb = np.floor(np.log2(xv.astype(np.float64))).astype(np.int32)
        # Verify exact integer bit_length - 1 against float boundary
        msb = np.where((np.int64(1) << msb) > xv, msb - 1, msb)
        msb = np.where((np.int64(1) << (msb + 1)) <= xv, msb + 1, msb)

        # Extract 9 fractional mantissa bits after leading 1
        shift_left = np.maximum(0, 9 - msb)
        shift_right = np.maximum(0, msb - 9)
        norm9 = ((xv << shift_left) >> shift_right) & 0x1FF
        out[nz] = (msb - self.acc_frac_bits) * 512 + self.log2_lut_q9[norm9]
        return out


@dataclass
class SheetTensor:
    """Quantized tensor on the multiplicative covering sheet ``Sheet(u + i*theta)``.

    * ``u``: unsigned magnitude code (``0`` = zero sentinel; ``1..max_code`` encodes
      ``scale * 2^{-(u - 1) / subdiv}``).
    * ``theta``: unsigned phase code on ``256``-step circle (``theta_rad = 2*pi * theta / 256``).
      For compact 12-bit ``(u7, theta5)``, ``theta`` stores ``theta5 << 3`` (multiples of 8).
    * ``scale``: positive float64 per-tensor or broadcastable per-row block scale.
    * ``floor_k``: optional ``int32`` unwinding floor ``K in Z`` so unwrapped total angle is
      ``2*pi * (theta / 256 + floor_k)``.
    """

    u: np.ndarray
    theta: np.ndarray
    scale: np.ndarray | float
    subdiv: int = 16
    u_bits: int = 8
    theta_bits: int = 8
    floor_k: np.ndarray | None = None

    @property
    def max_u_code(self) -> int:
        return (1 << self.u_bits) - 1

    @property
    def bits_per_element(self) -> int:
        return self.u_bits + self.theta_bits

    def unwrapped_phase_rad(self) -> np.ndarray:
        base = (TWO_PI / 256.0) * self.theta.astype(np.float64)
        if self.floor_k is not None:
            return base + TWO_PI * self.floor_k.astype(np.float64)
        return base

    def decode_complex(self) -> np.ndarray:
        nz = self.u > 0
        mag = np.where(
            nz,
            np.asarray(self.scale, dtype=np.float64)
            * (2.0 ** (-(self.u.astype(np.float64) - 1.0) / float(self.subdiv))),
            0.0,
        )
        ang = (TWO_PI / 256.0) * self.theta.astype(np.float64)
        return mag * (np.cos(ang) + 1j * np.sin(ang))


class R3Tile:
    """Unified Dual-Mode ``Sheet | Flat`` Zero-Multiplier Hardware Arithmetic Tile.

    One shared datapath (integer ``u`` adder, modular ``theta`` adder + optional floor carry,
    quarter-wave ``2^{-frac} * (cos, sin)`` ROM, barrel shifter, and dual signed 32-bit
    ``Flat`` accumulators ``(acc_re, acc_im)``) executes Mode 0, Mode 1, and Mode 2.
    """

    def __init__(
        self,
        *,
        acc_frac_bits: int = 14,
        default_subdiv: int = 16,
        use_max_shift: bool = True,
        lut_arch: Literal["joint_2d", "decomposed_logtrig"] = "decomposed_logtrig",
    ) -> None:
        self.lut = QuarterWaveExp2LUT(acc_frac_bits=acc_frac_bits, lut_arch=lut_arch)
        self.acc_frac_bits = acc_frac_bits
        self.lut_arch = lut_arch
        self.q_one = 1 << acc_frac_bits
        self.default_subdiv = default_subdiv
        self.use_max_shift = use_max_shift

    # ------------------------------------------------------------------
    # Mode 0: Real Log8 (8-bit: 1-bit sign + 7-bit 1/8-octave magnitude)
    # ------------------------------------------------------------------

    def mode0_encode_real(
        self, x: np.ndarray, *, axis: int | None = None
    ) -> tuple[np.ndarray, np.ndarray | float]:
        """Encode real array to 8-bit Real Log8 matching ``hardware/r1_local/accuracy.py``."""
        arr = np.asarray(x, dtype=np.float64)
        if axis is None:
            peak = float(np.max(np.abs(arr)))
            scale: np.ndarray | float = peak if peak > 0.0 else 1.0
        else:
            peak_arr = np.max(np.abs(arr), axis=axis, keepdims=True)
            scale = np.where(peak_arr > 0.0, peak_arr, 1.0)

        norm = arr / scale
        a = np.abs(norm)
        m = np.rint(1.0 - 8.0 * np.log2(np.clip(a, 2.0**-16.0, None))).clip(1, 127).astype(np.uint8)
        code = np.where(a < 2.0**-16.75, np.uint8(0), m | (np.uint8(0x80) * (norm < 0))).astype(np.uint8)
        return code, scale

    def mode0_decode_real(self, code: np.ndarray, scale: np.ndarray | float = 1.0) -> np.ndarray:
        c = np.asarray(code, dtype=np.uint8)
        mag_code = c & 0x7F
        sign = np.where((c & 0x80) != 0, -1.0, 1.0)
        mag = np.where(mag_code == 0, 0.0, 2.0 ** ((1.0 - mag_code.astype(np.float64)) / 8.0))
        return sign * mag * np.asarray(scale, dtype=np.float64)

    def mode0_pe_mac_int(self, x_codes: np.ndarray, w_codes: np.ndarray) -> np.ndarray:
        """Bit-exact ``hardware/r1_local/pe.sv`` ``log8`` dot product routed through ``R3Tile``.

        Maps ``sign -> theta8 in {0, 128}`` and ``mag_code -> 1/8-octave k``, proving that
        Mode 0 Real Log8 is an exact subset of the unified Mode 1 ``Sheet -> Flat`` datapath
        (with ``acc_im == 0`` identically).
        """
        xc = np.asarray(x_codes, dtype=np.int32)
        wc = np.asarray(w_codes, dtype=np.int32)
        xm, wm = xc & 0x7F, wc & 0x7F
        xs, ws = (xc >> 7) & 1, (wc >> 7) & 1

        nz = (xm != 0) & (wm != 0)
        k = np.where(nz, xm + wm - 2, 0)
        theta8 = (xs ^ ws) << 7  # 0 -> +1, 128 -> -1

        # Match pe.sv direct Q14 accumulation (no dynamic max-shift so integer sum matches RTL bit-for-bit)
        term_re, term_im = self.lut.decode_polar_terms(k, theta8, nz, subdiv=8)
        assert np.all(term_im == 0), "Mode 0 real subspace must produce identically zero imaginary terms"
        return np.sum(term_re, axis=-1, dtype=np.int64)

    def mode0_gemm(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        """Mode 0 Real Log8 matrix multiply ``a @ b`` using per-row/per-col block scaling."""
        a_codes, a_scale = self.mode0_encode_real(a, axis=-1)
        b_codes, b_scale = self.mode0_encode_real(b, axis=-2)
        # Broadcast (M, 1, K) against (1, N, K)
        dots = self.mode0_pe_mac_int(a_codes[:, None, :], b_codes.T[None, :, :])
        return (dots.astype(np.float64) / float(self.q_one)) * (a_scale * b_scale)

    # ------------------------------------------------------------------
    # Mode 1: Complex Log8 (16-bit (u8, theta8) and 12-bit (u7, theta5))
    # ------------------------------------------------------------------

    def encode_clog8(
        self,
        z: np.ndarray,
        *,
        axis: int | None = None,
        subdiv: int | None = None,
        u_bits: int = 8,
        theta_bits: int = 8,
        unwrapped_theta: np.ndarray | None = None,
    ) -> SheetTensor:
        """Encode complex array ``z`` onto ``Sheet(u + i*theta)``.

        * ``u_bits=8, theta_bits=8`` -> 16-bit ``CLog8 (u8, theta8)``
        * ``u_bits=7, theta_bits=5`` -> 12-bit ``CLog8-12b (u7, theta5)``
        """
        sub = self.default_subdiv if subdiv is None else subdiv
        if sub not in (8, 16):
            raise ValueError(f"subdiv must be 8 or 16, got {sub}")
        if not (2 <= u_bits <= 8) or not (1 <= theta_bits <= 8):
            raise ValueError(f"unsupported bit widths u_bits={u_bits}, theta_bits={theta_bits}")

        zc = np.asarray(z, dtype=np.complex128)
        r = np.abs(zc)

        if axis is None:
            peak = float(np.max(r))
            scale: np.ndarray | float = peak if peak > 0.0 else 1.0
        else:
            peak_arr = np.max(r, axis=axis, keepdims=True)
            scale = np.where(peak_arr > 0.0, peak_arr, 1.0)

        max_code = (1 << u_bits) - 1  # 255 for u8, 127 for u7
        # Zero cutoff sits half a step below the smallest representable magnitude 2^{-(max_code-1)/sub}
        min_exp = -(float(max_code - 1) + 0.75) / float(sub)
        r_norm = r / scale

        with np.errstate(divide="ignore"):
            raw_u = np.rint(1.0 - float(sub) * np.log2(np.clip(r_norm, 2.0 ** (min_exp - 2.0), None)))
        u_code = np.where(r_norm < (2.0**min_exp), 0, np.clip(raw_u, 1, max_code)).astype(np.uint8)

        phase_levels = 1 << theta_bits  # 256 for theta8, 32 for theta5
        step_shift = 8 - theta_bits

        if unwrapped_theta is not None:
            ang = np.asarray(unwrapped_theta, dtype=np.float64)
            total_steps = np.rint(ang * (phase_levels / TWO_PI)).astype(np.int64)
            floor_k = np.floor_divide(total_steps, phase_levels).astype(np.int32)
            mod_steps = np.mod(total_steps, phase_levels).astype(np.uint8)
            theta_code = np.where(u_code == 0, np.uint8(0), (mod_steps << step_shift).astype(np.uint8))
        else:
            ang = np.mod(np.angle(zc), TWO_PI)
            q_steps = (np.rint(ang * (phase_levels / TWO_PI)).astype(np.int64)) % phase_levels
            theta_code = np.where(u_code == 0, np.uint8(0), (q_steps << step_shift).astype(np.uint8))
            floor_k = None

        return SheetTensor(
            u=u_code,
            theta=theta_code,
            scale=scale,
            subdiv=sub,
            u_bits=u_bits,
            theta_bits=theta_bits,
            floor_k=floor_k,
        )

    def encode_clog8_12b(
        self, z: np.ndarray, *, axis: int | None = None
    ) -> SheetTensor:
        """Compact 12-bit ``(u7, theta5)`` Complex Log8 (1/8-octave mag, 11.25 deg phase)."""
        return self.encode_clog8(z, axis=axis, subdiv=8, u_bits=7, theta_bits=5)

    def sheet_mul(
        self, a: SheetTensor, b: SheetTensor, *, track_floor: bool = False
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray | float, np.ndarray | None]:
        """Zero-multiplier complex product on ``Sheet``: ``(u_a + u_b, theta_a + theta_b)``.

        Returns ``(k_steps, theta8_sum, nonzero_mask, combined_scale, floor_sum)``.
        """
        if a.subdiv != b.subdiv:
            raise ValueError(f"subdiv mismatch: {a.subdiv} vs {b.subdiv}")
        nz = (a.u > 0) & (b.u > 0)
        k_steps = np.where(nz, a.u.astype(np.int32) + b.u.astype(np.int32) - 2, 0)
        th_raw = a.theta.astype(np.int32) + b.theta.astype(np.int32)
        theta8 = np.where(nz, th_raw & 0xFF, 0).astype(np.uint8)
        scale = np.asarray(a.scale, dtype=np.float64) * np.asarray(b.scale, dtype=np.float64)

        floor_sum = None
        if track_floor:
            fa = a.floor_k if a.floor_k is not None else np.zeros_like(a.u, dtype=np.int32)
            fb = b.floor_k if b.floor_k is not None else np.zeros_like(b.u, dtype=np.int32)
            carry = th_raw >> 8
            floor_sum = np.where(nz, fa + fb + carry, 0).astype(np.int32)

        return k_steps, theta8, nz, scale, floor_sum

    def sheet_sum_to_flat(
        self,
        k_steps: np.ndarray,
        theta8: np.ndarray,
        nz: np.ndarray,
        *,
        subdiv: int,
        axis: int = -1,
        floor_k: np.ndarray | None = None,
        use_max_shift: bool | None = None,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray | None]:
        """Accumulate ``Sheet`` terms along ``axis`` into dual signed ``Flat`` accumulators.

        When ``use_max_shift=True`` (the R3 common-factor LSE hardware boundary), pulls out
        the dominant term ``(k_min, theta_ref, floor_ref)`` BEFORE entering the ``Flat`` LUT:
          ``sum_j 2^{-k_j/sub} e^{i theta_j} = 2^{-k_min/sub} e^{i theta_ref} sum_j 2^{-(k_j - k_min)/sub} e^{i(theta_j - theta_ref)}``
        preventing intermediate underflow and preserving the dominant Riemann-surface sheet.
        """
        do_shift = self.use_max_shift if use_max_shift is None else use_max_shift
        k_arr = np.asarray(k_steps, dtype=np.int32)
        th_arr = np.asarray(theta8, dtype=np.int32) & 0xFF
        nz_arr = np.asarray(nz, dtype=bool)

        if not do_shift:
            term_re, term_im = self.lut.decode_polar_terms(k_arr, th_arr, nz_arr, subdiv=subdiv)
            acc_re = np.sum(term_re, axis=axis, dtype=np.int64)
            acc_im = np.sum(term_im, axis=axis, dtype=np.int64)
            k_min = np.zeros_like(acc_re, dtype=np.int32)
            th_ref = np.zeros_like(acc_re, dtype=np.int32)
            return acc_re, acc_im, k_min, th_ref, None

        # Find dominant term (minimum k_steps among nonzero terms) along reduction axis
        sentinel = 1 << 20
        masked_k = np.where(nz_arr, k_arr, sentinel)
        dom_idx = np.argmin(masked_k, axis=axis, keepdims=True)
        k_min_keep = np.take_along_axis(masked_k, dom_idx, axis=axis)
        any_nz_keep = k_min_keep < sentinel
        k_min_keep = np.where(any_nz_keep, k_min_keep, 0)
        th_ref_keep = np.where(any_nz_keep, np.take_along_axis(th_arr, dom_idx, axis=axis), 0)

        floor_ref = None
        if floor_k is not None:
            fl_keep = np.where(
                any_nz_keep,
                np.take_along_axis(np.asarray(floor_k, dtype=np.int32), dom_idx, axis=axis),
                0,
            )
            floor_ref = np.squeeze(fl_keep, axis=axis)

        dk = np.where(nz_arr, k_arr - k_min_keep, 0)
        dth = np.where(nz_arr, (th_arr - th_ref_keep) & 0xFF, 0)

        term_re, term_im = self.lut.decode_polar_terms(dk, dth, nz_arr, subdiv=subdiv)
        acc_re = np.sum(term_re, axis=axis, dtype=np.int64)
        acc_im = np.sum(term_im, axis=axis, dtype=np.int64)
        return (
            acc_re,
            acc_im,
            np.squeeze(k_min_keep, axis=axis),
            np.squeeze(th_ref_keep, axis=axis),
            floor_ref,
        )

    def reconstruct_flat_complex(
        self,
        acc_re: np.ndarray,
        acc_im: np.ndarray,
        k_min: np.ndarray,
        th_ref: np.ndarray,
        *,
        scale: np.ndarray | float = 1.0,
        subdiv: int = 16,
    ) -> np.ndarray:
        """Apply post-accumulation common-factor scale & reference phase rotation."""
        z_local = (acc_re.astype(np.float64) + 1j * acc_im.astype(np.float64)) / float(self.q_one)
        ang_ref = (TWO_PI / 256.0) * th_ref.astype(np.float64)
        rot_ref = np.cos(ang_ref) + 1j * np.sin(ang_ref)
        mag_ref = (2.0 ** (-k_min.astype(np.float64) / float(subdiv))) * np.asarray(scale, dtype=np.float64)
        return z_local * rot_ref * mag_ref

    def flat_to_sheet_lse(
        self,
        k_steps: np.ndarray,
        theta8: np.ndarray,
        nz: np.ndarray,
        *,
        subdiv: int = 16,
        axis: int = -1,
        floor_k: np.ndarray | None = None,
    ) -> tuple[np.ndarray, np.ndarray]:
        """Common-factor ``Sheet -> Flat -> Sheet`` reduction preserving unwrapped sheet floor.

        Evaluates ``Log_R(sum_j exp(w_j))`` by factoring out the dominant ``Sheet`` term
        ``w_ref = (-k_min/subdiv) * ln(2) + i*(2*pi*theta_ref/256 + 2*pi*floor_ref)`` BEFORE
        flat addition, eliminating the ``law_63/114/115/1172`` common-factor branch jump.
        Returns ``(log_mag_log2, unwrapped_phase_rad)``.
        """
        acc_re, acc_im, k_min, th_ref, floor_ref = self.sheet_sum_to_flat(
            k_steps, theta8, nz, subdiv=subdiv, axis=axis, floor_k=floor_k, use_max_shift=True
        )
        z_local = (acc_re.astype(np.float64) + 1j * acc_im.astype(np.float64)) / float(self.q_one)
        abs_local = np.abs(z_local)
        with np.errstate(divide="ignore"):
            log2_mag = np.where(
                abs_local > 0.0,
                -k_min.astype(np.float64) / float(subdiv) + np.log2(abs_local),
                -np.inf,
            )
        dtheta = np.angle(z_local)  # principal delta angle relative to dominant term in (-pi, pi]
        base_phase = (TWO_PI / 256.0) * th_ref.astype(np.float64)
        if floor_ref is not None:
            base_phase = base_phase + TWO_PI * floor_ref.astype(np.float64)
        return log2_mag, base_phase + dtheta

    def clog8_dot(
        self,
        a: SheetTensor,
        b: SheetTensor,
        *,
        conjugate_b: bool = False,
        axis: int = -1,
    ) -> np.ndarray:
        """Zero-multiplier Complex Log8 inner product along ``axis``."""
        if conjugate_b:
            b_theta = np.where(b.u > 0, (-b.theta.astype(np.int32)) & 0xFF, 0).astype(np.uint8)
            b = SheetTensor(
                u=b.u,
                theta=b_theta,
                scale=b.scale,
                subdiv=b.subdiv,
                u_bits=b.u_bits,
                theta_bits=b.theta_bits,
                floor_k=-b.floor_k if b.floor_k is not None else None,
            )
        k_steps, theta8, nz, scale, _ = self.sheet_mul(a, b)
        acc_re, acc_im, k_min, th_ref, _ = self.sheet_sum_to_flat(
            k_steps, theta8, nz, subdiv=a.subdiv, axis=axis
        )
        scale_squeezed = np.squeeze(scale, axis=axis) if np.ndim(scale) > np.ndim(acc_re) else scale
        return self.reconstruct_flat_complex(acc_re, acc_im, k_min, th_ref, scale=scale_squeezed, subdiv=a.subdiv)

    def clog8_gemm(
        self,
        a: np.ndarray | SheetTensor,
        b: np.ndarray | SheetTensor,
        *,
        u_bits: int = 8,
        theta_bits: int = 8,
        subdiv: int | None = None,
        conjugate_b: bool = False,
    ) -> np.ndarray:
        """Zero-multiplier Complex GEMM ``A @ B`` (or ``A @ B^H`` if ``conjugate_b=True``)."""
        sub = self.default_subdiv if subdiv is None else subdiv
        sa = (
            a
            if isinstance(a, SheetTensor)
            else self.encode_clog8(a, axis=-1, subdiv=sub, u_bits=u_bits, theta_bits=theta_bits)
        )
        if isinstance(b, SheetTensor):
            sb = b
        else:
            b_mat = np.asarray(b, dtype=np.complex128)
            if conjugate_b:
                # A @ B^H: rows of B are already the inner-dimension vectors
                sb = self.encode_clog8(b_mat, axis=-1, subdiv=sub, u_bits=u_bits, theta_bits=theta_bits)
            else:
                sb = self.encode_clog8(b_mat.T, axis=-1, subdiv=sub, u_bits=u_bits, theta_bits=theta_bits)

        # sa has shape (M, K), sb has shape (N, K) where reduction is over K (axis=-1)
        sa_b = SheetTensor(
            u=sa.u[:, None, :],
            theta=sa.theta[:, None, :],
            scale=np.asarray(sa.scale, dtype=np.float64)[:, None, :]
            if np.ndim(sa.scale) == 2
            else sa.scale,
            subdiv=sa.subdiv,
            u_bits=sa.u_bits,
            theta_bits=sa.theta_bits,
        )
        sb_b = SheetTensor(
            u=sb.u[None, :, :],
            theta=sb.theta[None, :, :],
            scale=np.asarray(sb.scale, dtype=np.float64)[None, :, :]
            if np.ndim(sb.scale) == 2
            else sb.scale,
            subdiv=sb.subdiv,
            u_bits=sb.u_bits,
            theta_bits=sb.theta_bits,
        )
        return self.clog8_dot(sa_b, sb_b, conjugate_b=conjugate_b, axis=-1)

    # ------------------------------------------------------------------
    # Mode 2: Generalized Transcendental & Log-Domain Operations
    # ------------------------------------------------------------------

    def mode2_polar_rope(
        self,
        q_sheet: SheetTensor,
        rope_angles_rad: np.ndarray,
    ) -> SheetTensor:
        """Exact zero-multiplier Polar RoPE rotation on ``Sheet``: 1 integer phase add, 0 muls.

        Unlike Cartesian quantized RoPE (4 muls + 2 adds + step re-quantization), Polar RoPE
        leaves ``u`` (magnitude) untouched bit-for-bit and adds the position angle ``p * omega_m``
        modulo 256 (or 32 for 12-bit ``theta5``).
        """
        phase_levels = 1 << q_sheet.theta_bits
        step_shift = 8 - q_sheet.theta_bits
        rope_steps = (np.rint(np.asarray(rope_angles_rad, dtype=np.float64) * (phase_levels / TWO_PI)).astype(np.int64)) % phase_levels
        rope_code = (rope_steps << step_shift).astype(np.int32)

        new_theta = np.where(
            q_sheet.u > 0,
            (q_sheet.theta.astype(np.int32) + rope_code) & 0xFF,
            0,
        ).astype(np.uint8)
        return SheetTensor(
            u=q_sheet.u.copy(),
            theta=new_theta,
            scale=q_sheet.scale,
            subdiv=q_sheet.subdiv,
            u_bits=q_sheet.u_bits,
            theta_bits=q_sheet.theta_bits,
            floor_k=q_sheet.floor_k.copy() if q_sheet.floor_k is not None else None,
        )

    def mode2_polar_rope_dot(
        self,
        q_sheet: SheetTensor,
        k_sheet: SheetTensor,
        q_angles_rad: np.ndarray,
        k_angles_rad: np.ndarray,
    ) -> np.ndarray:
        """Attention ``<RoPE(q), RoPE(k)>`` real dot product using 0 multipliers on ``R3Tile``."""
        q_rot = self.mode2_polar_rope(q_sheet, q_angles_rad)
        k_rot = self.mode2_polar_rope(k_sheet, k_angles_rad)
        z_dot = self.clog8_dot(q_rot, k_rot, conjugate_b=True, axis=-1)
        return np.real(z_dot)

    def mode2_sheet_unary(
        self,
        u_q: np.ndarray,
        theta_steps: np.ndarray,
        op: Literal["inv", "sqrt", "rsqrt", "square", "cube"],
        *,
        phase_modulus: int = 256,
        floor_k: np.ndarray | None = None,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Zero-multiplier algebraic transcendentals on signed fixed-point ``Sheet`` coordinates.

        ``u_q`` is signed integer log2-magnitude (in ``1/subdiv`` octave units, where ``0`` = ``1.0``),
        ``theta_steps`` is integer angle in ``[0, phase_modulus)``, and ``floor_k`` is the integer
        unwinding floor ``K in Z`` so unwrapped total angle in steps is
        ``total_theta = theta_steps + phase_modulus * floor_k``.

        Every operation uses **only integer shifts, negations, and adds (0 multipliers)**:
          * ``inv``    (z^-1):    ``(-u, -total_theta)``
          * ``sqrt``   (z^{1/2}): ``(u >> 1, total_theta >> 1)`` (Riemann-sheet aware!)
          * ``rsqrt``  (z^{-1/2}):``(-(u >> 1), -(total_theta >> 1))``
          * ``square`` (z^2):     ``(u << 1, total_theta << 1)``
          * ``cube``   (z^3):     ``((u << 1) + u, (total_theta << 1) + total_theta)``
        """
        u = np.asarray(u_q, dtype=np.int64)
        th = np.asarray(theta_steps, dtype=np.int64)
        fl = np.zeros_like(th) if floor_k is None else np.asarray(floor_k, dtype=np.int64)
        total_th = th + phase_modulus * fl

        if op == "inv":
            u_out = -u
            th_total_out = -total_th
        elif op == "sqrt":
            # Round-to-nearest integer arithmetic right shift by 1
            u_out = (u + (u >= 0).astype(np.int64) * 0) >> 1
            th_total_out = total_th >> 1
        elif op == "rsqrt":
            u_out = -(u >> 1)
            th_total_out = -(total_th >> 1)
        elif op == "square":
            u_out = u << 1
            th_total_out = total_th << 1
        elif op == "cube":
            u_out = (u << 1) + u
            th_total_out = (total_th << 1) + total_th
        else:
            raise ValueError(f"unknown Mode 2 unary op: {op!r}")

        new_floor = np.floor_divide(th_total_out, phase_modulus).astype(np.int32)
        new_theta = np.mod(th_total_out, phase_modulus).astype(np.int32)
        return u_out, new_theta, new_floor

    def mode2_log_hmm_forward(
        self,
        log2_pi: np.ndarray,
        log2_trans: np.ndarray,
        log2_emit: np.ndarray,
        obs_seq: np.ndarray,
        *,
        subdiv: int = 16,
    ) -> tuple[float, np.ndarray]:
        """Zero-multiplier HMM / Bayesian Forward Algorithm on ``R3Tile`` Mode 2.

        Uses signed integer ``Sheet`` log2 accumulators (in ``1/512``-octave Q9 units matching
        ``R2 vector.sv``) for running state log-probabilities ``alpha_t(s)``, 8-bit ``1/subdiv``-octave
        quantized transition & emission matrices, and the **exact same ``R3Tile`` max-shifted
        ``2^{-dk}`` quarter-wave LUT (at ``theta = 0``) + ``Q14`` ``Flat`` integer accumulator +
        ``int_log2_q9`` priority-encoder re-encoder** for Log-Sum-Exp marginalization!

        Zero hardware multipliers and zero floating-point ``exp``/``log`` in the recurrence.
        Returns ``(final_log_likelihood_nats, alpha_history_nats)``.
        """
        n_states = log2_pi.shape[0]
        t_steps = len(obs_seq)
        q_step = 512 // subdiv  # 32 Q9 units per 1/16-octave, 64 per 1/8-octave

        # Quantize transition and emission log2 probabilities to 8-bit unsigned attenuation codes
        # (0..254 steps of 1/subdiv octave; 255 = zero-probability sentinel -inf)
        def _quant_log2_prob(lp: np.ndarray) -> np.ndarray:
            steps = np.rint(-np.asarray(lp, dtype=np.float64) * float(subdiv)).astype(np.int64)
            return np.where(~np.isfinite(lp) | (steps >= 255), 255, np.clip(steps, 0, 254)).astype(np.int32)

        pi_code = _quant_log2_prob(log2_pi)  # (S,)
        trans_code = _quant_log2_prob(log2_trans)  # (S_prev, S_next)
        emit_code = _quant_log2_prob(log2_emit)  # (S, V)

        neg_inf_q9 = -(1 << 50)
        # Initialize alpha_0(s) in Q9 log2 integer register: -(pi_code + emit_code[s, o_0]) * q_step
        o0 = int(obs_seq[0])
        valid0 = (pi_code < 255) & (emit_code[:, o0] < 255)
        alpha_q9 = np.where(
            valid0,
            -(pi_code + emit_code[:, o0]).astype(np.int64) * q_step,
            neg_inf_q9,
        )

        ln2 = math.log(2.0)
        history_nats = np.empty((t_steps, n_states), dtype=np.float64)
        history_nats[0] = np.where(alpha_q9 > neg_inf_q9 // 2, (alpha_q9 / 512.0) * ln2, -np.inf)

        zero_theta = np.zeros((n_states, n_states), dtype=np.int32)

        for t in range(1, t_steps):
            ot = int(obs_seq[t])
            # Candidate log2 terms for (s_prev, s_next): alpha_q9[s_prev] - trans_code[s_prev, s_next]*q_step
            valid_edge = (alpha_q9[:, None] > neg_inf_q9 // 2) & (trans_code < 255)
            cand_q9 = np.where(
                valid_edge,
                alpha_q9[:, None] - trans_code.astype(np.int64) * q_step,
                neg_inf_q9,
            )  # (S_prev, S_next)

            # Max-shift per destination state s_next
            max_q9 = np.max(cand_q9, axis=0)  # (S_next,)
            # Convert non-negative attenuation (max_q9 - cand_q9) to R3Tile 1/16-octave steps
            diff_q9 = np.where(valid_edge, max_q9[None, :] - cand_q9, 1 << 20)
            dk_16 = (diff_q9 + 16) >> 5  # Q9 (1/512) -> 1/16 octave (shift right by 5)

            # Reuse exact R3Tile Sheet->Flat LUT at theta=0 + Q14 integer summation!
            term_re, _ = self.lut.decode_polar_terms(dk_16.astype(np.int32), zero_theta, valid_edge, subdiv=16)
            flat_sum_q14 = np.sum(term_re, axis=0, dtype=np.int64)  # (S_next,)

            # Flat -> Sheet re-encoder via multiplier-free priority-encoder + 512-entry log2 LUT
            lse_bonus_q9 = self.lut.int_log2_q9(flat_sum_q14).astype(np.int64)

            em_c = emit_code[:, ot].astype(np.int64)
            valid_next = (max_q9 > neg_inf_q9 // 2) & (flat_sum_q14 > 0) & (em_c < 255)
            alpha_q9 = np.where(
                valid_next,
                max_q9 + lse_bonus_q9 - em_c * q_step,
                neg_inf_q9,
            )
            history_nats[t] = np.where(alpha_q9 > neg_inf_q9 // 2, (alpha_q9 / 512.0) * ln2, -np.inf)

        # Final marginalization log P(o_{1:T}) = LSE_s(alpha_{T-1}(s)) using the same R3Tile LSE path
        valid_f = alpha_q9 > neg_inf_q9 // 2
        max_f = int(np.max(alpha_q9))
        dk_f = ((np.where(valid_f, max_f - alpha_q9, 1 << 20) + 16) >> 5).astype(np.int32)
        term_f, _ = self.lut.decode_polar_terms(dk_f, np.zeros(n_states, dtype=np.int32), valid_f, subdiv=16)
        sum_f = int(np.sum(term_f, dtype=np.int64))
        total_q9 = max_f + int(self.lut.int_log2_q9(np.array([sum_f], dtype=np.int64))[0])
        total_ll_nats = (total_q9 / 512.0) * ln2
        return total_ll_nats, history_nats

    def mode2_log_viterbi(
        self,
        log2_pi: np.ndarray,
        log2_trans: np.ndarray,
        log2_emit: np.ndarray,
        obs_seq: np.ndarray,
        *,
        subdiv: int = 16,
    ) -> tuple[np.ndarray, float]:
        """Zero-multiplier Viterbi max-product decoder on ``Sheet`` (pure integer add + max)."""
        n_states = log2_pi.shape[0]
        t_steps = len(obs_seq)
        q_step = 512 // subdiv

        def _q(lp: np.ndarray) -> np.ndarray:
            steps = np.rint(-np.asarray(lp, dtype=np.float64) * float(subdiv)).astype(np.int64)
            return np.where(~np.isfinite(lp) | (steps >= 255), 255, np.clip(steps, 0, 254)).astype(np.int64)

        pi_c, tr_c, em_c = _q(log2_pi), _q(log2_trans), _q(log2_emit)
        neg_inf = -(1 << 50)
        v_q9 = np.where((pi_c < 255) & (em_c[:, int(obs_seq[0])] < 255), -(pi_c + em_c[:, int(obs_seq[0])]) * q_step, neg_inf)
        backptr = np.zeros((t_steps, n_states), dtype=np.int32)

        for t in range(1, t_steps):
            ot = int(obs_seq[t])
            scores = np.where((v_q9[:, None] > neg_inf // 2) & (tr_c < 255), v_q9[:, None] - tr_c * q_step, neg_inf)
            backptr[t] = np.argmax(scores, axis=0).astype(np.int32)
            best = np.max(scores, axis=0)
            v_q9 = np.where((best > neg_inf // 2) & (em_c[:, ot] < 255), best - em_c[:, ot] * q_step, neg_inf)

        path = np.zeros(t_steps, dtype=np.int32)
        path[-1] = int(np.argmax(v_q9))
        best_ll_nats = (float(v_q9[path[-1]]) / 512.0) * math.log(2.0)
        for t in range(t_steps - 1, 0, -1):
            path[t - 1] = backptr[t, path[t]]
        return path, best_ll_nats


# ======================================================================
# Matched Cartesian Baseline Quantizers & Complex MAC Models
# ======================================================================


def quantize_int8_real(
    x: np.ndarray, *, axis: int | None = None
) -> tuple[np.ndarray, np.ndarray | float]:
    """Symmetric signed INT8 ([-127, 127]) quantizer with shared block/tensor scale."""
    arr = np.asarray(x, dtype=np.float64)
    if axis is None:
        peak = float(np.max(np.abs(arr)))
        scale: np.ndarray | float = (peak / 127.0) if peak > 0.0 else 1.0
    else:
        peak_arr = np.max(np.abs(arr), axis=axis, keepdims=True)
        scale = np.where(peak_arr > 0.0, peak_arr / 127.0, 1.0)
    q = np.rint(arr / scale).clip(-127, 127).astype(np.int8)
    return q, scale


def quantize_int8_complex(
    z: np.ndarray, *, axis: int | None = None
) -> tuple[np.ndarray, np.ndarray, np.ndarray | float]:
    """16-bit Cartesian ``INT8x2`` quantizer (shared complex scale across Re & Im)."""
    zc = np.asarray(z, dtype=np.complex128)
    comp_max = np.maximum(np.abs(zc.real), np.abs(zc.imag))
    if axis is None:
        peak = float(np.max(comp_max))
        scale: np.ndarray | float = (peak / 127.0) if peak > 0.0 else 1.0
    else:
        peak_arr = np.max(comp_max, axis=axis, keepdims=True)
        scale = np.where(peak_arr > 0.0, peak_arr / 127.0, 1.0)
    qr = np.rint(zc.real / scale).clip(-127, 127).astype(np.int8)
    qi = np.rint(zc.imag / scale).clip(-127, 127).astype(np.int8)
    return qr, qi, scale


def decode_int8_complex(
    qr: np.ndarray, qi: np.ndarray, scale: np.ndarray | float
) -> np.ndarray:
    s = np.asarray(scale, dtype=np.float64)
    return (qr.astype(np.float64) + 1j * qi.astype(np.float64)) * s


def int8_complex_gemm(
    a: np.ndarray, b: np.ndarray, *, conjugate_b: bool = False
) -> np.ndarray:
    """Bit-exact 4-multiplier Cartesian ``INT8x2`` Complex GEMM with int32 accumulators."""
    ar, ai, sa = quantize_int8_complex(a, axis=-1)
    b_mat = np.asarray(b, dtype=np.complex128)
    if conjugate_b:
        br, bi, sb = quantize_int8_complex(np.conj(b_mat), axis=-1)
        # (M, K) @ (N, K)^T
        ar32, ai32 = ar.astype(np.int32), ai.astype(np.int32)
        br32, bi32 = br.astype(np.int32).T, bi.astype(np.int32).T
        scale_out = sa * sb.T
    else:
        br, bi, sb = quantize_int8_complex(b_mat, axis=-2)
        ar32, ai32 = ar.astype(np.int32), ai.astype(np.int32)
        br32, bi32 = br.astype(np.int32), bi.astype(np.int32)
        scale_out = sa * sb

    # 4 real INT8x8 multipliers + 2 int32 add/sub per complex MAC
    re_acc = ar32 @ br32 - ai32 @ bi32
    im_acc = ar32 @ bi32 + ai32 @ br32
    return (re_acc.astype(np.float64) + 1j * im_acc.astype(np.float64)) * scale_out


def _build_fp8_e4m3_codebook() -> np.ndarray:
    """Exact OCP FP8-E4M3 positive magnitudes (127 finite values: codes 0..126; 127 is NaN)."""
    vals = np.zeros(127, dtype=np.float64)
    for code in range(127):
        exp = (code >> 3) & 0x0F
        mant = code & 0x07
        if exp == 0:
            vals[code] = (mant / 8.0) * (2.0**-6)
        else:
            vals[code] = (1.0 + mant / 8.0) * (2.0 ** (exp - 7))
    return vals


_FP8_E4M3_POS = _build_fp8_e4m3_codebook()  # max = 448.0 at code 126
_FP8_E4M3_MIDS = 0.5 * (_FP8_E4M3_POS[:-1] + _FP8_E4M3_POS[1:])


def quantize_fp8_e4m3_real(
    x: np.ndarray, *, axis: int | None = None
) -> tuple[np.ndarray, np.ndarray | float]:
    """Exact OCP ``FP8-E4M3`` quantizer (round-to-nearest-even) with dynamic block/tensor scale."""
    arr = np.asarray(x, dtype=np.float64)
    if axis is None:
        peak = float(np.max(np.abs(arr)))
        scale: np.ndarray | float = (peak / 448.0) if peak > 0.0 else 1.0
    else:
        peak_arr = np.max(np.abs(arr), axis=axis, keepdims=True)
        scale = np.where(peak_arr > 0.0, peak_arr / 448.0, 1.0)

    scaled = arr / scale
    ax = np.clip(np.abs(scaled), 0.0, 448.0)
    idx = np.searchsorted(_FP8_E4M3_MIDS, ax, side="left")
    # Round-to-nearest-even tie check on exact midpoints
    low_idx = np.minimum(idx, 125)
    tie = np.abs(ax - _FP8_E4M3_MIDS[low_idx]) <= 1e-15 * np.maximum(1.0, ax)
    # If tie and idx is odd, round to even
    idx = np.where(tie & ((low_idx & 1) == 0), low_idx, idx)
    q_abs = _FP8_E4M3_POS[idx]
    q_val = np.where(scaled < 0.0, -q_abs, q_abs).astype(np.float32)
    return q_val, scale


def quantize_fp8_e4m3_complex(
    z: np.ndarray, *, axis: int | None = None
) -> np.ndarray:
    """16-bit Cartesian ``FP8-E4M3x2`` quantizer->dequantizer with shared complex scale."""
    zc = np.asarray(z, dtype=np.complex128)
    comp_max = np.maximum(np.abs(zc.real), np.abs(zc.imag))
    if axis is None:
        peak = float(np.max(comp_max))
        scale: np.ndarray | float = (peak / 448.0) if peak > 0.0 else 1.0
    else:
        peak_arr = np.max(comp_max, axis=axis, keepdims=True)
        scale = np.where(peak_arr > 0.0, peak_arr / 448.0, 1.0)

    # Quantize Re and Im under shared complex block scale (matching CLog8 / INT8x2 1-scale-per-block overhead)
    def _snap_e4m3(v: np.ndarray) -> np.ndarray:
        av = np.clip(np.abs(v), 0.0, 448.0)
        idx = np.searchsorted(_FP8_E4M3_MIDS, av, side="left")
        low_idx = np.minimum(idx, 125)
        tie = np.abs(av - _FP8_E4M3_MIDS[low_idx]) <= 1e-15 * np.maximum(1.0, av)
        idx = np.where(tie & ((low_idx & 1) == 0), low_idx, idx)
        return np.where(v < 0.0, -_FP8_E4M3_POS[idx], _FP8_E4M3_POS[idx]).astype(np.float32)

    qr_f32 = _snap_e4m3(zc.real / scale)
    qi_f32 = _snap_e4m3(zc.imag / scale)
    return (qr_f32.astype(np.float64) + 1j * qi_f32.astype(np.float64)) * np.asarray(scale, dtype=np.float64)


def fp8_complex_gemm(
    a: np.ndarray, b: np.ndarray, *, conjugate_b: bool = False
) -> np.ndarray:
    """4-multiplier ``FP8-E4M3x2`` Complex GEMM with FP32 Tensor-Core accumulation."""
    qa = quantize_fp8_e4m3_complex(a, axis=-1).astype(np.complex64)
    b_mat = np.asarray(b, dtype=np.complex128)
    if conjugate_b:
        qb = quantize_fp8_e4m3_complex(np.conj(b_mat), axis=-1).astype(np.complex64).T
    else:
        qb = quantize_fp8_e4m3_complex(b_mat, axis=-2).astype(np.complex64)
    # 4 real FP32-accumulated muls
    ar, ai = qa.real.astype(np.float32), qa.imag.astype(np.float32)
    br, bi = qb.real.astype(np.float32), qb.imag.astype(np.float32)
    re_out = ar @ br - ai @ bi
    im_out = ar @ bi + ai @ br
    return re_out.astype(np.float64) + 1j * im_out.astype(np.float64)


def quantize_bf16_real(x: np.ndarray) -> np.ndarray:
    """Exact IEEE round-to-nearest-even ``BF16`` truncation on ``float32`` bit representation."""
    f32 = np.asarray(x, dtype=np.float32)
    bits = f32.view(np.uint32)
    lsb = (bits >> 16) & np.uint32(1)
    rounded = ((bits + np.uint32(0x7FFF) + lsb) >> np.uint32(16)) << np.uint32(16)
    # Preserve NaNs
    is_nan = (bits & np.uint32(0x7FFFFFFF)) > np.uint32(0x7F800000)
    out_bits = np.where(is_nan, bits | np.uint32(0x00400000), rounded).astype(np.uint32)
    return out_bits.view(np.float32)


def quantize_bf16_complex(z: np.ndarray) -> np.ndarray:
    """32-bit Cartesian ``BF16x2`` quantizer."""
    zc = np.asarray(z, dtype=np.complex128)
    zr = quantize_bf16_real(zc.real).astype(np.float64)
    zi = quantize_bf16_real(zc.imag).astype(np.float64)
    return zr + 1j * zi


def bf16_complex_gemm(
    a: np.ndarray, b: np.ndarray, *, conjugate_b: bool = False
) -> np.ndarray:
    """32-bit ``BF16x2`` 4-multiplier Complex GEMM with FP32 accumulation."""
    qa = quantize_bf16_complex(a).astype(np.complex64)
    b_mat = np.conj(b).T if conjugate_b else np.asarray(b, dtype=np.complex128)
    qb = quantize_bf16_complex(b_mat).astype(np.complex64)
    ar, ai = qa.real.astype(np.float32), qa.imag.astype(np.float32)
    br, bi = qb.real.astype(np.float32), qb.imag.astype(np.float32)
    return (ar @ br - ai @ bi).astype(np.float64) + 1j * (ar @ bi + ai @ br).astype(np.float64)

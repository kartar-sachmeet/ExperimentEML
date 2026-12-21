"""Compact, dependency-free host encoder, independent Q14 mathematical oracle,
readback decoder, behavioral model, and KAT CLI for ``tt_um_r1_dot``.

Pin contract (Tiny Tapeout):
    ui_in[7:0]   : payload (start mode in ui_in[0], x byte, or w byte)
    uo_out[7:0]  : combinational readback (0 when ena == 0)
    uio_in[7:0]  : opcode in uio_in[3:0]; upper nibble uio_in[7:4] ignored
    uio_out/oe   : tied 0 (all uio pins input)
    ena, clk, rst_n : enable, clock, synchronous active-low reset

Offline only: performs no device communication.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from dataclasses import dataclass
import json
import math
import sys

DOT_TERMS = 16
Q_SHIFT = 14
Q_SCALE = 1 << Q_SHIFT  # 16384

MODE_LOG8 = 0
MODE_INT8 = 1
MODE_NAMES = {MODE_LOG8: "log8", MODE_INT8: "int8"}

OP_NOP = 0
OP_STATUS = 0
OP_START = 1
OP_LOAD_X = 2
OP_COMMIT_W = 3
OP_READ_SUM0, OP_READ_SUM1, OP_READ_SUM2, OP_READ_SUM3 = 4, 5, 6, 7
OP_READ_SUM = (OP_READ_SUM0, OP_READ_SUM1, OP_READ_SUM2, OP_READ_SUM3)
OP_READ_COUNT = 8

STATUS_MAGIC = 0xA0  # {4'b1010, 1'b0, mode, loaded, done}
STATUS_MAGIC_MASK = 0xF8
STATUS_MODE_BIT, STATUS_LOADED_BIT, STATUS_DONE_BIT = 0x04, 0x02, 0x01

INT32_MIN, INT32_MAX = -(1 << 31), (1 << 31) - 1


# ---------------------------------------------------------------------------
# Input validation
# ---------------------------------------------------------------------------


def _require_int(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be int (not bool), got {type(value).__name__}")
    return value


def validate_byte(value: int, name: str = "byte") -> int:
    v = _require_int(value, name)
    if not 0 <= v <= 0xFF:
        raise ValueError(f"{name} must be in 0..255, got {v}")
    return v


def validate_bit(value: int | bool, name: str = "bit") -> int:
    if isinstance(value, bool):
        return int(value)
    if not isinstance(value, int):
        raise TypeError(f"{name} must be 0, 1, or bool, got {type(value).__name__}")
    if value not in (0, 1):
        raise ValueError(f"{name} must be 0 or 1, got {value}")
    return value


def validate_nibble(value: int, name: str = "nibble") -> int:
    v = _require_int(value, name)
    if not 0 <= v <= 0x0F:
        raise ValueError(f"{name} must be in 0..15, got {v}")
    return v


def validate_opcode(opcode: int) -> int:
    return validate_nibble(opcode, "opcode")


def validate_mode(mode: int | str) -> int:
    if isinstance(mode, bool):
        raise TypeError("mode must be 0, 1, 'log8', or 'int8' (not bool)")
    if isinstance(mode, int):
        if mode in (MODE_LOG8, MODE_INT8):
            return mode
        raise ValueError(f"mode must be 0 (log8) or 1 (int8), got {mode}")
    if isinstance(mode, str):
        key = mode.strip().lower()
        if key == "log8":
            return MODE_LOG8
        if key == "int8":
            return MODE_INT8
        raise ValueError(f"unknown mode {mode!r}; expected 'log8' or 'int8'")
    raise TypeError(f"mode must be int or str, got {type(mode).__name__}")


def validate_byte_sequence(
    values: Sequence[int] | bytes | bytearray,
    name: str,
    *,
    exact_len: int | None = None,
) -> tuple[int, ...]:
    if isinstance(values, str) or not isinstance(values, (Sequence, bytes, bytearray)):
        raise TypeError(f"{name} must be a sequence of bytes, got {type(values).__name__}")
    if exact_len is not None and len(values) != exact_len:
        raise ValueError(f"{name} must have length {exact_len}, got {len(values)}")
    return tuple(validate_byte(v, f"{name}[{i}]") for i, v in enumerate(values))


def validate_pairs(
    xs: Sequence[int] | bytes | bytearray,
    ws: Sequence[int] | bytes | bytearray,
    *,
    exact_len: int | None = DOT_TERMS,
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    xv = validate_byte_sequence(xs, "xs", exact_len=exact_len)
    wv = validate_byte_sequence(ws, "ws", exact_len=exact_len)
    if len(xv) != len(wv):
        raise ValueError(f"xs and ws length mismatch: {len(xv)} != {len(wv)}")
    return xv, wv


# ---------------------------------------------------------------------------
# Independent signed mathematical oracle (Q14, exact pe.sv log8 / int8 math)
# ---------------------------------------------------------------------------


def signed8(byte: int) -> int:
    b = validate_byte(byte, "byte")
    return b - 256 if b & 0x80 else b


def encode_signed_int8(value: int) -> int:
    v = _require_int(value, "value")
    if not -128 <= v <= 127:
        raise ValueError(f"signed int8 value must be in -128..127, got {v}")
    return v & 0xFF


def _validate_unit_real(value: float, name: str = "value") -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be real, got {type(value).__name__}")
    f = float(value)
    if not math.isfinite(f) or abs(f) > 1.0:
        raise ValueError(f"{name} must be finite and in [-1.0, 1.0], got {value!r}")
    return f


def quantize_int8(value: float) -> int:
    """Quantize real value in [-1.0, 1.0] to raw INT8 byte."""
    return max(-128, min(127, round(128.0 * _validate_unit_real(value)))) & 0xFF


def quantize_log8(value: float) -> int:
    """Quantize real value in [-1.0, 1.0] to raw Log8 byte (1/8-octave steps)."""
    f = _validate_unit_real(value)
    a = abs(f)
    if a < 2.0 ** (-16.75):
        return 0
    mag = max(1, min(127, round(1.0 - 8.0 * math.log2(max(a, 2.0 ** -16)))))
    return mag | (0x80 if f < 0.0 else 0)


def decode_int8_real(byte: int) -> float:
    return signed8(byte) / 128.0


def decode_log8_real(byte: int) -> float:
    b = validate_byte(byte, "byte")
    mag = b & 0x7F
    if mag == 0:
        return 0.0
    val = 2.0 ** ((1 - mag) / 8.0)
    return -val if b & 0x80 else val


def int8_product_q14(x: int, w: int) -> int:
    """Exact signed Q14 INT8 product: signed8(x) * signed8(w)."""
    return signed8(validate_byte(x, "x")) * signed8(validate_byte(w, "w"))


def log8_product_q14(x: int, w: int) -> int:
    """Independent signed Q14 Log8 product: (-1)^(sx^sw) * (round(2^14 * 2^(-frac/8)) >> oct)."""
    xb, wb = validate_byte(x, "x"), validate_byte(w, "w")
    mx, mw = xb & 0x7F, wb & 0x7F
    if mx == 0 or mw == 0:
        return 0
    octave, frac = divmod(mx + mw - 2, 8)
    mag = round(Q_SCALE * (2.0 ** (-frac / 8.0))) >> octave
    return -mag if (xb ^ wb) & 0x80 else mag


def product_q14(mode: int | str, x: int, w: int) -> int:
    m = validate_mode(mode)
    return int8_product_q14(x, w) if m == MODE_INT8 else log8_product_q14(x, w)


def dot_oracle(
    mode: int | str,
    xs: Sequence[int] | bytes | bytearray,
    ws: Sequence[int] | bytes | bytearray,
    *,
    exact_len: int | None = DOT_TERMS,
) -> int:
    """Independent signed Q14 dot-product oracle for Log8 or INT8 operands."""
    m = validate_mode(mode)
    xv, wv = validate_pairs(xs, ws, exact_len=exact_len)
    total = sum(product_q14(m, x, w) for x, w in zip(xv, wv))
    if not INT32_MIN <= total <= INT32_MAX:
        raise OverflowError(f"Q14 sum {total} exceeds signed 32-bit range")
    return total


def q14_to_float(value: int) -> float:
    return _require_int(value, "value") / Q_SCALE


# ---------------------------------------------------------------------------
# Status, count, and 32-bit signed Q14 readback encoding/decoding
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Status:
    mode: int
    loaded: bool
    done: bool

    def __post_init__(self) -> None:
        validate_mode(self.mode)
        if not isinstance(self.loaded, bool) or not isinstance(self.done, bool):
            raise TypeError("loaded and done must be bool")

    @property
    def mode_name(self) -> str:
        return MODE_NAMES[self.mode]

    def to_byte(self) -> int:
        return STATUS_MAGIC | (self.mode << 2) | (int(self.loaded) << 1) | int(self.done)


def encode_status(mode: int | str, loaded: bool | int, done: bool | int) -> int:
    return Status(
        mode=validate_mode(mode),
        loaded=bool(validate_bit(loaded, "loaded")),
        done=bool(validate_bit(done, "done")),
    ).to_byte()


def decode_status(byte: int) -> Status:
    b = validate_byte(byte, "status")
    if (b & STATUS_MAGIC_MASK) != STATUS_MAGIC:
        raise ValueError(f"invalid status byte 0x{b:02x}: expected 0xA0..0xA7")
    return Status(
        mode=(b & STATUS_MODE_BIT) >> 2,
        loaded=bool(b & STATUS_LOADED_BIT),
        done=bool(b & STATUS_DONE_BIT),
    )


def decode_count(byte: int) -> int:
    b = validate_byte(byte, "count")
    if b > DOT_TERMS:
        raise ValueError(f"count byte must be in 0..{DOT_TERMS}, got {b}")
    return b


def encode_sum_bytes(value: int) -> tuple[int, int, int, int]:
    v = _require_int(value, "sum")
    if not INT32_MIN <= v <= INT32_MAX:
        raise ValueError(f"sum must fit in signed 32-bit int32, got {v}")
    b = v.to_bytes(4, "little", signed=True)
    return (b[0], b[1], b[2], b[3])


def decode_sum_bytes(readback: Sequence[int] | bytes | bytearray) -> int:
    bs = validate_byte_sequence(readback, "readback", exact_len=4)
    return int.from_bytes(bytes(bs), "little", signed=True)


# ---------------------------------------------------------------------------
# Host transaction encoder (Tiny Tapeout cycle-level pin stimulus)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Cycle:
    ui_in: int = 0
    uio_in: int = 0
    ena: int = 1
    rst_n: int = 1
    label: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "ui_in", validate_byte(self.ui_in, "ui_in"))
        object.__setattr__(self, "uio_in", validate_byte(self.uio_in, "uio_in"))
        object.__setattr__(self, "ena", validate_bit(self.ena, "ena"))
        object.__setattr__(self, "rst_n", validate_bit(self.rst_n, "rst_n"))
        if not isinstance(self.label, str):
            raise TypeError(f"label must be str, got {type(self.label).__name__}")

    @property
    def opcode(self) -> int:
        return self.uio_in & 0x0F

    def to_pins(self) -> tuple[int, int, int, int]:
        return (self.ena, self.rst_n, self.ui_in, self.uio_in)

    def to_dict(self) -> dict[str, int | str]:
        return {
            "ena": self.ena, "rst_n": self.rst_n, "ui_in": self.ui_in,
            "uio_in": self.uio_in, "opcode": self.opcode, "label": self.label,
        }


def _pack_uio(opcode: int, upper_nibble: int = 0) -> int:
    return (validate_nibble(upper_nibble, "upper_nibble") << 4) | validate_opcode(opcode)


def cmd_reset(*, ena: int | bool = 1, ui_in: int = 0, uio_in: int = 0, label: str = "reset") -> Cycle:
    return Cycle(ui_in=ui_in, uio_in=uio_in, ena=ena, rst_n=0, label=label)


def cmd_disabled(*, ui_in: int = 0, uio_in: int = 0, rst_n: int | bool = 1, label: str = "disabled") -> Cycle:
    return Cycle(ui_in=ui_in, uio_in=uio_in, ena=0, rst_n=rst_n, label=label)


def cmd_nop(*, upper_nibble: int = 0, ui_in: int = 0, label: str = "status") -> Cycle:
    return Cycle(ui_in=ui_in, uio_in=_pack_uio(OP_NOP, upper_nibble), label=label)


def cmd_start(mode: int | str, *, upper_nibble: int = 0, ui_upper: int = 0, label: str | None = None) -> Cycle:
    m = validate_mode(mode)
    hi = _require_int(ui_upper, "ui_upper")
    if not 0 <= hi <= 0x7F:
        raise ValueError(f"ui_upper must be in 0..127, got {hi}")
    return Cycle(
        ui_in=(hi << 1) | m,
        uio_in=_pack_uio(OP_START, upper_nibble),
        label=label if label is not None else f"start({MODE_NAMES[m]})",
    )


def cmd_load_x(x: int, *, upper_nibble: int = 0, label: str | None = None) -> Cycle:
    xb = validate_byte(x, "x")
    return Cycle(ui_in=xb, uio_in=_pack_uio(OP_LOAD_X, upper_nibble),
                 label=label if label is not None else f"load_x(0x{xb:02x})")


def cmd_commit_w(w: int, *, upper_nibble: int = 0, label: str | None = None) -> Cycle:
    wb = validate_byte(w, "w")
    return Cycle(ui_in=wb, uio_in=_pack_uio(OP_COMMIT_W, upper_nibble),
                 label=label if label is not None else f"commit_w(0x{wb:02x})")


def cmd_read_sum_byte(byte_index: int, *, upper_nibble: int = 0, ui_in: int = 0, label: str | None = None) -> Cycle:
    idx = _require_int(byte_index, "byte_index")
    if idx not in (0, 1, 2, 3):
        raise ValueError(f"byte_index must be in 0..3, got {idx}")
    return Cycle(ui_in=ui_in, uio_in=_pack_uio(OP_READ_SUM0 + idx, upper_nibble),
                 label=label if label is not None else f"read_sum[{idx}]")


def cmd_read_count(*, upper_nibble: int = 0, ui_in: int = 0, label: str = "read_count") -> Cycle:
    return Cycle(ui_in=ui_in, uio_in=_pack_uio(OP_READ_COUNT, upper_nibble), label=label)


def encode_dot_transaction(
    mode: int | str,
    xs: Sequence[int] | bytes | bytearray,
    ws: Sequence[int] | bytes | bytearray,
    *,
    reset: bool = False,
    check_status: bool = True,
    check_count: bool = False,
) -> list[Cycle]:
    """Encode a complete 16-term dot product plus 4-byte sum readback."""
    m = validate_mode(mode)
    xv, wv = validate_pairs(xs, ws, exact_len=DOT_TERMS)
    cycles: list[Cycle] = [cmd_reset()] if reset else []
    cycles.append(cmd_start(m))
    for i, (x, w) in enumerate(zip(xv, wv)):
        cycles.append(cmd_load_x(x, label=f"load_x[{i}]=0x{x:02x}"))
        cycles.append(cmd_commit_w(w, label=f"commit_w[{i}]=0x{w:02x}"))
    if check_status:
        cycles.append(cmd_nop(label="read_status"))
    if check_count:
        cycles.append(cmd_read_count(label="read_count"))
    cycles.extend(cmd_read_sum_byte(idx) for idx in range(4))
    return cycles


@dataclass(frozen=True)
class TransactionReadback:
    sum_q14: int
    raw_sum_bytes: tuple[int, int, int, int]
    status: Status | None = None
    count: int | None = None

    @property
    def sum_real(self) -> float:
        return q14_to_float(self.sum_q14)


def decode_transaction_readback(
    cycles: Sequence[Cycle],
    uo_outs: Sequence[int] | bytes | bytearray,
) -> TransactionReadback:
    """Require matching completion status before accepting the four sum bytes."""
    if not isinstance(cycles, Sequence):
        raise TypeError(f"cycles must be a sequence, got {type(cycles).__name__}")
    outs = validate_byte_sequence(uo_outs, "uo_outs")
    if len(cycles) != len(outs):
        raise ValueError(f"cycles/uo_outs length mismatch: {len(cycles)} != {len(outs)}")
    protocol = ReferenceChip()
    sum_bytes: dict[int, int] = {}
    last_status: Status | None = None
    last_count: int | None = None
    for i, (cyc, out) in enumerate(zip(cycles, outs)):
        if not isinstance(cyc, Cycle):
            raise TypeError(f"cycles[{i}] must be Cycle, got {type(cyc).__name__}")
        expected = protocol.step(cyc)
        if not cyc.rst_n or (cyc.ena and cyc.opcode == OP_START):
            sum_bytes.clear()
            last_status = last_count = None
        if cyc.ena == 0:
            if out != 0:
                raise ValueError(f"cycle {i}: ena=0 requires uo_out=0, got 0x{out:02x}")
            continue
        if cyc.rst_n == 0:
            continue
        op = cyc.opcode
        if not OP_READ_SUM0 <= op <= OP_READ_SUM3 and out != expected.uo_out:
            raise ValueError(f"cycle {i}: unexpected response {out:#04x}, expected {expected.uo_out:#04x}")
        if op == OP_STATUS:
            last_status = decode_status(out)
        elif op == OP_READ_COUNT:
            last_count = decode_count(out)
        elif OP_READ_SUM0 <= op <= OP_READ_SUM3:
            if not protocol.done:
                raise ValueError("sum read before completion")
            index = op - OP_READ_SUM0
            if index in sum_bytes and sum_bytes[index] != out:
                raise ValueError(f"conflicting sum byte {index}")
            sum_bytes[index] = out
    missing = [idx for idx in range(4) if idx not in sum_bytes]
    if missing:
        raise ValueError(f"incomplete sum readback; missing byte indices {missing}")
    if last_status is None or not last_status.done or last_status.loaded:
        raise ValueError("missing completed result status")
    ordered = (sum_bytes[0], sum_bytes[1], sum_bytes[2], sum_bytes[3])
    return TransactionReadback(decode_sum_bytes(ordered), ordered, last_status, last_count)


# ---------------------------------------------------------------------------
# Cycle-accurate behavioral reference model of tt_um_r1_dot
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PinOutput:
    uo_out: int
    uio_out: int = 0
    uio_oe: int = 0


class ReferenceChip:
    """Cycle-accurate offline behavioral model of tt_um_r1_dot."""

    def __init__(self, *, with_int8: bool = True) -> None:
        self.with_int8 = with_int8
        self._reset_state()

    def _reset_state(self) -> None:
        self.active = False
        self.mode = MODE_LOG8
        self.loaded = False
        self.done = False
        self.count = 0
        self.pending_x = 0
        self.acc = 0

    def peek(self, *, ena: int | bool = 1, uio_in: int = 0) -> PinOutput:
        en = validate_bit(ena, "ena")
        op = validate_byte(uio_in, "uio_in") & 0x0F
        if en == 0:
            return PinOutput(0, 0, 0)
        if op == OP_STATUS:
            return PinOutput(encode_status(self.mode, self.loaded, self.done))
        if OP_READ_SUM0 <= op <= OP_READ_SUM3:
            return PinOutput(encode_sum_bytes(self.acc)[op - OP_READ_SUM0] if self.done else 0)
        if op == OP_READ_COUNT:
            return PinOutput(self.count)
        return PinOutput(0)

    def step(self, cycle: Cycle) -> PinOutput:
        if not isinstance(cycle, Cycle):
            raise TypeError(f"cycle must be Cycle, got {type(cycle).__name__}")
        if cycle.rst_n == 0:
            self._reset_state()
        elif cycle.ena == 1:
            op = cycle.opcode
            if op == OP_START and (self.with_int8 or not cycle.ui_in & 1):
                self.active, self.mode = True, cycle.ui_in & 1
                self.loaded, self.done = False, False
                self.count, self.pending_x, self.acc = 0, 0, 0
            elif op == OP_LOAD_X and self.active and not self.done:
                self.pending_x, self.loaded = cycle.ui_in, True
            elif op == OP_COMMIT_W and self.active and not self.done and self.loaded:
                term = product_q14(self.mode, self.pending_x, cycle.ui_in)
                self.acc = term if self.count == 0 else self.acc + term
                self.loaded = False
                self.count += 1
                if self.count == DOT_TERMS:
                    self.done, self.active = True, False
        return self.peek(ena=cycle.ena, uio_in=cycle.uio_in)

    def run(self, cycles: Sequence[Cycle]) -> list[PinOutput]:
        return [self.step(c) for c in cycles]


# ---------------------------------------------------------------------------
# Known-answer vectors (KATs) and CLI
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class KnownAnswerVector:
    name: str
    mode: int
    xs: tuple[int, ...]
    ws: tuple[int, ...]
    expected_q14: int
    description: str

    def __post_init__(self) -> None:
        m = validate_mode(self.mode)
        xv, wv = validate_pairs(self.xs, self.ws, exact_len=DOT_TERMS)
        object.__setattr__(self, "mode", m)
        object.__setattr__(self, "xs", xv)
        object.__setattr__(self, "ws", wv)
        expected = _require_int(self.expected_q14, "expected_q14")
        oracle = dot_oracle(m, xv, wv)
        if expected != oracle:
            raise ValueError(f"KAT {self.name!r}: expected {expected} != oracle {oracle}")

    @property
    def mode_name(self) -> str:
        return MODE_NAMES[self.mode]

    @property
    def expected_bytes(self) -> tuple[int, int, int, int]:
        return encode_sum_bytes(self.expected_q14)

    @property
    def expected_status(self) -> int:
        return encode_status(self.mode, loaded=False, done=True)

    @property
    def expected_real(self) -> float:
        return q14_to_float(self.expected_q14)

    def encode(self, *, reset: bool = True, check_status: bool = True, check_count: bool = True) -> list[Cycle]:
        return encode_dot_transaction(
            self.mode, self.xs, self.ws,
            reset=reset, check_status=check_status, check_count=check_count,
        )

    def to_dict(self, *, include_cycles: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "name": self.name,
            "mode": self.mode,
            "mode_name": self.mode_name,
            "description": self.description,
            "xs": list(self.xs),
            "ws": list(self.ws),
            "expected_q14": self.expected_q14,
            "expected_real": self.expected_real,
            "expected_bytes": list(self.expected_bytes),
            "expected_bytes_hex": [f"0x{b:02x}" for b in self.expected_bytes],
            "expected_status": self.expected_status,
            "expected_status_hex": f"0x{self.expected_status:02x}",
            "expected_count": DOT_TERMS,
        }
        if include_cycles:
            data["cycles"] = [c.to_dict() for c in self.encode()]
        return data


def known_answer_vectors() -> tuple[KnownAnswerVector, ...]:
    """Return built-in known-answer vectors for both Log8 and INT8 modes."""
    return (
        KnownAnswerVector(
            name="log8_max_positive",
            mode=MODE_LOG8,
            xs=(0x01,) * DOT_TERMS,
            ws=(0x01,) * DOT_TERMS,
            expected_q14=262144,
            description="16 terms of (+1.0 * +1.0) in Log8 -> +262144 (+16.0 Q14)",
        ),
        KnownAnswerVector(
            name="log8_max_negative",
            mode=MODE_LOG8,
            xs=(0x81,) * DOT_TERMS,
            ws=(0x01,) * DOT_TERMS,
            expected_q14=-262144,
            description="16 terms of (-1.0 * +1.0) in Log8 -> -262144 (-16.0 Q14)",
        ),
        KnownAnswerVector(
            name="log8_lut_zeros_and_shifts",
            mode=MODE_LOG8,
            xs=(0x01, 0x01, 0x01, 0x01, 0x01, 0x01, 0x01, 0x01,
                0x81, 0x81, 0x00, 0x80, 0x01, 0x39, 0xB9, 0x7F),
            ws=(0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08,
                0x09, 0x89, 0x01, 0x81, 0x80, 0x39, 0x3A, 0xFF),
            expected_q14=98704,
            description="All 8 Log8 fractional steps, +/-0 codes, sign cancel, shift-to-1 and underflow",
        ),
        KnownAnswerVector(
            name="int8_min_times_min",
            mode=MODE_INT8,
            xs=(0x80,) * DOT_TERMS,
            ws=(0x80,) * DOT_TERMS,
            expected_q14=262144,
            description="16 terms of (-128 * -128) in INT8 -> +262144 (+16.0 Q14)",
        ),
        KnownAnswerVector(
            name="int8_min_times_max",
            mode=MODE_INT8,
            xs=(0x80,) * DOT_TERMS,
            ws=(0x7F,) * DOT_TERMS,
            expected_q14=-260096,
            description="16 terms of (-128 * +127) in INT8 -> -260096 (-15.875 Q14)",
        ),
        KnownAnswerVector(
            name="int8_signed_mixed",
            mode=MODE_INT8,
            xs=(0x7F, 0x80, 0xFF, 0x01, 0xC0, 0x40, 0x81, 0x7E,
                0x00, 0xFF, 0x10, 0xF0, 0x2A, 0xD6, 0x55, 0xAA),
            ws=(0x7F, 0x7F, 0xFF, 0x80, 0x40, 0xC0, 0x7F, 0x80,
                0x7F, 0x00, 0xF0, 0x10, 0xD6, 0x2A, 0xAA, 0x55),
            expected_q14=-59363,
            description="Mixed signed INT8 operands verifying signs and 32-bit sign extension",
        ),
    )


def verify_vector(vec: KnownAnswerVector) -> TransactionReadback:
    """Encode, replay on ReferenceChip, and verify decoded readback against KAT."""
    cycles = vec.encode(reset=True, check_status=True, check_count=True)
    outs = ReferenceChip().run(cycles)
    for i, pin in enumerate(outs):
        if pin.uio_out != 0 or pin.uio_oe != 0:
            raise AssertionError(f"cycle {i}: uio_out/uio_oe must be 0")
    rb = decode_transaction_readback(cycles, [p.uo_out for p in outs])
    if rb.sum_q14 != vec.expected_q14:
        raise AssertionError(f"{vec.name}: sum {rb.sum_q14} != {vec.expected_q14}")
    if rb.status is None or rb.status.to_byte() != vec.expected_status:
        raise AssertionError(f"{vec.name}: status {rb.status!r} != 0x{vec.expected_status:02x}")
    if rb.count != DOT_TERMS:
        raise AssertionError(f"{vec.name}: count {rb.count} != {DOT_TERMS}")
    return rb


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hardware.r1_chip.host",
        description="Offline host encoder, Q14 oracle, and known-answer vectors for tt_um_r1_dot.",
    )
    parser.add_argument("--mode", choices=("log8", "int8"), help="Filter vectors by mode.")
    parser.add_argument("--vector", help="Select one named known-answer vector.")
    parser.add_argument("--show-cycles", action="store_true", help="Show encoded pin cycles.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    vectors = list(known_answer_vectors())
    if args.mode is not None:
        m = validate_mode(args.mode)
        vectors = [v for v in vectors if v.mode == m]
    if args.vector is not None:
        vectors = [v for v in vectors if v.name == args.vector]
        if not vectors:
            print(f"unknown vector: {args.vector}", file=sys.stderr)
            return 2

    for vec in vectors:
        verify_vector(vec)

    if args.json:
        payload = {
            "top": "tt_um_r1_dot",
            "dot_terms": DOT_TERMS,
            "q_shift": Q_SHIFT,
            "vectors": [v.to_dict(include_cycles=args.show_cycles) for v in vectors],
        }
        print(json.dumps(payload, indent=2))
        return 0

    print(f"tt_um_r1_dot known-answer vectors ({len(vectors)} verified offline, Q14, 16 terms):")
    for vec in vectors:
        cycles = vec.encode()
        bhex = " ".join(f"{b:02x}" for b in vec.expected_bytes)
        print(
            f"  {vec.name:26s} mode={vec.mode_name:4s} "
            f"sum_q14={vec.expected_q14:8d} ({vec.expected_real:+9.5f}) "
            f"bytes=[{bhex}] status=0x{vec.expected_status:02x} cycles={len(cycles)}"
        )
        print(f"    {vec.description}")
        if args.show_cycles:
            print("    cyc  ena rst_n ui_in uio_in op  label")
            for idx, cyc in enumerate(cycles):
                print(
                    f"    {idx:3d}   {cyc.ena}    {cyc.rst_n}   "
                    f"0x{cyc.ui_in:02x}   0x{cyc.uio_in:02x}  {cyc.opcode:2d}  {cyc.label}"
                )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

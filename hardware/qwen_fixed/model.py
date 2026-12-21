"""Bit-exact reference for qf_pe.v. Integers only; see FORMAT.md for encodings."""

from pathlib import Path

HERE = Path(__file__).resolve().parent
MAX = (1 << 63) - 1
FRAC = 18


def load_rom(path):
    rows = [ln.strip() for ln in Path(path).read_text().split() if ln.strip()]
    assert len(rows) == 512 and all(len(r) == 16 for r in rows), path
    return [(int(r[:8], 16), int(r[8:], 16)) for r in rows]


class Model:
    def __init__(self, rom_dir=HERE):
        self.exp = load_rom(Path(rom_dir) / "exp.hex")
        self.log_rom = load_rom(Path(rom_dir) / "log.hex")

    @staticmethod
    def interp(rom, frac18):
        base, delta = rom[frac18 >> 9]
        return base + ((delta * (frac18 & 511) + 256) >> 9)

    @staticmethod
    def sat(v):
        if v > MAX:
            return MAX, 1
        if v < -MAX:
            return -MAX, 1
        return v, 0

    @staticmethod
    def mshift(mag, k):
        """mag << k, or (mag + 2^(-k-1)) >> -k; returns (magnitude, ovf)."""
        v = mag << k if k >= 0 else (mag + (1 << (-k - 1))) >> -k
        return (MAX, 1) if v > MAX else (v, 0)

    def log(self, raw):
        if raw == 0:
            return 0, 0, 1
        mag = abs(raw)
        p = mag.bit_length() - 1
        frac18 = ((mag << (63 - p)) >> 45) & 0x3FFFF
        m = self.interp(self.log_rom, frac18)
        return ((m + 2048) >> 12) + ((p - 32) << FRAC), int(raw < 0), 0

    def to_linear(self, L, s, z, F):
        if z:
            return 0, 0
        m = self.interp(self.exp, L & 0x3FFFF)
        mag, ovf = self.mshift(m, (L >> FRAC) + F - 30)
        return (-mag if s else mag), ovf

    def exp_op(self, L, s, z):
        return self.to_linear(L, s, z, 32)

    def add(self, a, b):
        return self.sat(a + b)

    def shift(self, a, k):
        mag, ovf = self.mshift(abs(a), k)
        return (-mag if a < 0 else mag), ovf

    def dot(self, F, terms):
        """terms: iterable of (La, sa, za, Lb, sb, zb). Returns (raw Q32.32, ovf)."""
        acc, ovf = 0, int(F > 100)
        for La, sa, za, Lb, sb, zb in terms:
            t, o = self.to_linear(La + Lb, sa ^ sb, za | zb, F)
            acc, o2 = self.sat(acc + t)
            ovf |= o | o2
        mag, o = self.mshift(abs(acc), 32 - F)
        return (-mag if acc < 0 else mag), ovf | o

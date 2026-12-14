"""Bit-level mirrors of the B2 RTL datapath, shared by the roofline and the tests.

blen() mirrors the burst-length function in eml_hbm2_pingpong_streamer.v. f_spill() and
f_step() mirror the stand-in consumer in eml_b2_channel.v (and bench_hbm2_cxxrtl.cc).
"""
M32 = 0xFFFFFFFF
BEAT_BYTES = 32


def blen(rem, addr, max_len_m1, beat_bytes=BEAT_BYTES):
    """Beats in the next burst: min(remaining, cap, beats to the next 4 KiB line)."""
    if addr < 0 or addr % beat_bytes or rem < 0 or not 0 <= max_len_m1 <= 127:
        raise ValueError("expected full-width aligned address, nonnegative count and valid AxLEN cap")
    cap = max_len_m1 + 1
    a = cap if rem > cap else rem
    b = (4096 - (addr & 4095)) // beat_bytes
    return b if a > b else a


def bursts(addr, beats, max_len_m1, beat_bytes=BEAT_BYTES):
    out = []
    while beats:
        n = blen(beats, addr, max_len_m1, beat_bytes)
        out.append((addr, n))
        addr += n * beat_bytes
        beats -= n
    return out


def _sra(x, s):
    x &= M32
    return ((x - (1 << 32)) if x >> 31 else x) >> s & M32


def f_spill(words):
    return [((w ^ (w >> 3)) + 0x9E3779B9) & M32 for w in words]


def f_step(words):
    out = []
    for r in range(len(words) // 4):
        w, m, v, g = words[4 * r:4 * r + 4]
        ag = (-g) & M32 if g >> 31 else g
        m1 = (m + _sra(g - m, 3)) & M32
        v1 = (v + _sra(ag - v, 4)) & M32
        w1 = (w - _sra(m1, 6) - _sra(w, 12)) & M32
        out += [w1, m1, v1, 0]
    return out

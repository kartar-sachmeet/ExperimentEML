"""Bit-exact check of every RTL primitive against lns_oracle (random + edge vectors)."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lns_oracle as O

HERE = Path(__file__).resolve().parent


def vectors(n=60000, seed=3):
    rng = np.random.default_rng(seed)
    def rnd_f36(k):
        E = rng.integers(0, 256, k); E = np.where(E == 255, 254, E)
        F = rng.integers(0, 1 << 27, k); s = rng.integers(0, 2, k)
        w = (s << 35) | (E << 27) | F
        return np.where(E == 0, 0, w)
    a = rnd_f36(n); b = rnd_f36(n)
    # near-equal / cancellation / tiny-gap cases
    k = n // 4
    b[:k] = (a[:k] ^ (rng.integers(0, 2, k) << 35)) + rng.integers(-3, 4, k)
    b[:k] = np.where(((b[:k] >> 27) & 255) == 255, a[:k], b[:k])
    b[k:2*k] = (a[k:2*k] & ~(np.int64(255) << 27)) | (np.clip(((a[k:2*k] >> 27) & 255) - rng.integers(0, 40, k), 0, 254) << 27)
    b = np.where(((b >> 27) & 255) == 0, 0, b) & ((1 << 36) - 1)
    a[:8] = [0, 0, O.f36_from_float(1.0), O.f36_from_float(-1.0), (254 << 27) | O.FMASK, (1 << 35) | (254 << 27) | O.FMASK, 1 << 27, O.f36_from_float(3.5)]
    b[:8] = [0, O.f36_from_float(2.0), O.f36_from_float(-1.0), O.f36_from_float(1.0), (254 << 27) | O.FMASK, (254 << 27) | O.FMASK, 1 << 27, O.f36_from_float(-3.5)]
    L = rng.integers(-(1 << 35), 1 << 35, n); L[n//2:] = rng.integers(-140 << 24, 140 << 24, n - n//2)
    q = rng.integers(-(1 << 33) + 1, 1 << 33, n); q[n//2:] = rng.integers(-(1 << 20), 1 << 20, n - n//2)
    x = rng.integers(-(1 << 35), 1 << 35, n)
    ly = rng.integers(-(1 << 31), 1 << 31, n)
    return a, b, L, q, x, ly


def main():
    a, b, L, q, x, ly = vectors()
    m64 = (1 << 64) - 1
    inp = "\n".join("%x %x %x %x %x %x" % (int(a[i]), int(b[i]), int(L[i]) & m64, int(q[i]) & m64, int(x[i]) & m64, int(ly[i]) & m64) for i in range(len(a)))
    out = subprocess.run([str(HERE / "prim_bench")], input=inp, capture_output=True, text=True, check=True).stdout.split("\n")
    rtl = np.array([[int(t, 16) for t in line.split()] for line in out if line.strip()], dtype=object)
    def sx(v, w):
        v = int(v); return v - (1 << w) if v >> (w - 1) else v
    res = {}
    ref_s = O.fadd(a, b)
    res["f36_add"] = int(sum(int(rtl[i, 0]) != int(ref_s[i]) for i in range(len(a))))
    La, sa, za = O.flog2(a)
    nz = za == 0
    res["lns_flog2"] = int(sum(1 for i in range(len(a)) if nz[i] and (sx(rtl[i, 1], 32) != int(La[i]) or int(rtl[i, 2]) != int(sa[i]))) + sum(int(rtl[i, 3]) != int(za[i]) for i in range(len(a))))
    y, ov, ud = O.fexp2(L)
    res["lns_fexp2"] = int(sum(1 for i in range(len(a)) if int(rtl[i, 4]) != int(y[i]) or int(rtl[i, 5]) != int(ov[i]) or int(rtl[i, 6]) != int(ud[i])))
    fq = O.fixed26_to_f36(q)
    res["lns_fix26_to_f36"] = int(sum(int(rtl[i, 7]) != int(fq[i]) for i in range(len(a))))
    cx = [(int(x[i]) * O.C_LOG2E + (1 << 35)) >> 36 for i in range(len(a))]
    cxo = O._mul_split(x, O.C_LOG2E, 36)
    res["lns_cmul_log2e"] = int(sum(sx(rtl[i, 8], 34) != cx[i] for i in range(len(a)))) + int(sum(int(cxo[i]) != cx[i] for i in range(len(a))))
    cl = [(int(ly[i]) * O.C_LN2 + (1 << 29)) >> 30 for i in range(len(a))]
    clo = O._mul_split(ly, O.C_LN2, 30)
    res["lns_cmul_ln2"] = int(sum(sx(rtl[i, 9], 34) != cl[i] for i in range(len(a)))) + int(sum(int(clo[i]) != cl[i] for i in range(len(a))))
    shr = np.array([int(O.fshr(np.array([a[i]]), int(b[i]) & 63)[0]) for i in range(len(a))])
    res["f36_shr"] = int(sum(int(rtl[i, 10]) != int(shr[i]) for i in range(len(a))))
    res["vectors"] = len(a)
    print(json.dumps(res))
    (HERE / "prim_check.json").write_text(json.dumps(res, indent=1) + "\n")
    return 0 if all(v == 0 for k, v in res.items() if k != "vectors") else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""ARCH_CLAUDE_LNS_SB: bit-exact golden model, ROM generator and program exporter.

Wire format (30 bits): [29] zero, [28] sign, [27:0] L = signed Q8.20 log2 magnitude.
Value = (-1)^sign * 2^(L / 2^20), or 0 when zero = 1.

One gate, eml(l, r) = exp(l) - ln(r), in integer arithmetic with no multiplications:
  x  = lin(l)                       2^L via POW2 ROM + CSD-slope interpolation + barrel shift (Q8.20)
  LA = cmul(x, log2 e)              exp(x) = 2^(x log2 e): a CSD shift-add constant multiply
  y  = cmul(Lr, ln 2)               ln r = L_r ln 2 (Q8.20 fixed point)
  LB = clz/log2(|y|)                fixed -> LNS: leading-one detector + LOG2 ROM
  out = A - B                       Gaussian logs: PHIP = log2(1+2^-d), PHIM = log2(1-2^-d);
                                    for d < 1/4, PHIM = log2(d) + C(d) with C = log2((1-2^-d)/d)
  gate0_trap = r.zero | r.sign      (ln of a non-positive argument)

Every ROM entry is (value, up to 4 CSD slope digits). Interpolation adds signed shifted copies of
delta: no '*' anywhere. The RTL (eml_lns_core.v) reproduces this model bit for bit; the CXXRTL
driver checks that on all three fixture programs.

Run:  .venv/bin/python hardware/eml_fpga/arch_claude_lns/lns_model.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE.parent / "fixtures" / "wavefront_programs.json"

FR = 20
ONE = 1 << FR
LBITS = 28
LMAX = (1 << (LBITS - 1)) - 1          # +128 - 2^-20 in log2
LMIN = -(1 << (LBITS - 1))
XMAX = (1 << 28) - 1                    # |x| saturation (256 in Q8.20)
NDIG = 4                                # CSD slope digits per ROM entry
SLOPE_TOP = 3                           # digit exponent e in 0..31 -> 2^(3-e)

# ---------------------------------------------------------------- CSD helpers
def csd_digits(c: float, n: int, top: int, lo: int):
    """Greedy signed-power-of-two expansion c ~ sum s_i 2^k_i, k in [lo, top]."""
    out, r = [], c
    for _ in range(n):
        if r == 0:
            break
        k = round(math.log2(abs(r)))
        k = max(lo, min(top, k))
        if abs(r) < 2.0 ** (lo - 1):
            break
        s = 1 if r > 0 else -1
        out.append((s, k))
        r -= s * 2.0 ** k
    return out


def const_digits(c: float, tol: float):
    """CSD digits of a constant to absolute tolerance tol (used for ln2 and log2 e)."""
    out, r = [], c
    while abs(r) > tol:
        k = round(math.log2(abs(r)))
        s = 1 if r > 0 else -1
        out.append((s, k))
        r -= s * 2.0 ** k
    return out


CPRE = 24                                # constant-multiply pre-shift


def cmul(v: int, digits) -> int:
    """sum_i s_i * ((v << CPRE) shifted by k_i) >>> CPRE   (k_i <= 1; arithmetic shifts)."""
    acc = 0
    w = v << CPRE
    for s, k in digits:
        t = (w << k) if k > 0 else (w >> (-k))
        acc += t if s > 0 else -t
    return acc >> CPRE


LN2_D = const_digits(math.log(2), 2.0 ** -32)
LOG2E_D = const_digits(1 / math.log(2), 2.0 ** -32)
assert all(k <= 1 for _, k in LN2_D + LOG2E_D)

# ---------------------------------------------------------------- ROM tables
class Rom:
    """Table of (value, CSD slope digits) on a uniform grid; delta in lsb units."""

    def __init__(self, name, n, idx_shift, f, df):
        self.name, self.n, self.idx_shift = name, n, idx_shift
        self.val, self.dig = [], []
        for i in range(n):
            self.val.append(int(math.floor(f(i) * ONE + 0.5)))
            slope = df(i)                       # d(out lsb) / d(in lsb)
            self.dig.append(csd_digits(slope, NDIG, SLOPE_TOP, SLOPE_TOP - 31))

    def lookup(self, idx, delta):
        acc = 0
        w = delta << 11
        for s, k in self.dig[idx]:
            t = w >> (SLOPE_TOP - k)            # digit 2^k: (delta<<11) >> (3-k) >> 8 == delta*2^k
            acc += t if s > 0 else -t
        return self.val[idx] + (acc >> 8)

    def word(self, i):
        """[25:0] value (two's complement), then 4 x {sign2, exp5} digits from bit 26."""
        v = self.val[i] & ((1 << 26) - 1)
        for j in range(NDIG):
            if j < len(self.dig[i]):
                s, k = self.dig[i][j]
                code = (0b01 if s > 0 else 0b11) << 5 | (SLOPE_TOP - k)
            else:
                code = 0
            v |= code << (26 + 7 * j)
        return v

    def write_hex(self, path):
        with open(path, "w") as fh:
            for i in range(self.n):
                fh.write(f"{self.word(i):014x}\n")
        # 1K-entry banks for the RTL (one 1Kx18 x3 block-RAM group each, no depth-cascade mux)
        for b in range(self.n // 1024):
            with open(path.with_name(f"rom_{self.name}_{chr(97 + b)}.hex"), "w") as fh:
                for i in range(b * 1024, (b + 1) * 1024):
                    fh.write(f"{self.word(i):014x}\n")


LN2 = math.log(2)
# POW2: f in [0,1) -> 2^f, Q1.20; 4096 entries, delta = 8 bits
POW2 = Rom("pow2", 4096, 8, lambda i: 2 ** (i / 4096), lambda i: LN2 * 2 ** (i / 4096))
# LOG2: m in [0,1) -> log2(1+m); 4096 entries, delta = 8 bits
LOG2 = Rom("log2", 4096, 8, lambda i: math.log2(1 + i / 4096), lambda i: 1 / ((1 + i / 4096) * LN2))
# PHIP: d in [0,32) step 2^-9 -> log2(1+2^-d); 16384 entries, delta = 11 bits
PHIP = Rom("phip", 16384, 11, lambda i: math.log2(1 + 2 ** -(i / 512)),
           lambda i: -(2 ** -(i / 512)) / (1 + 2 ** -(i / 512)))
# PHIM: d in [1/4,32) step 2^-9 -> log2(1-2^-d); 16256 entries (padded to 16384)
_dm = lambda i: 0.25 + i / 512
PHIM = Rom("phim", 16384, 11, lambda i: math.log2(1 - 2 ** -_dm(i)),
           lambda i: (2 ** -_dm(i)) / (1 - 2 ** -_dm(i)))
# CT: d in [0,1/4) step 2^-14 -> C(d) = log2((1-2^-d)/d); 4096 entries, delta = 6 bits
def _C(d):
    return math.log2(LN2) if d == 0 else math.log2((1 - 2 ** -d) / d)
def _dC(d):
    if d == 0:
        return -0.5
    h = 1e-7
    return (_C(d + h) - _C(max(0.0, d - h))) / (2 * h if d > h else d + h)
CT = Rom("ct", 4096, 6, lambda i: _C(i / 16384), lambda i: _dC(i / 16384) / 1.0)
ROMS = [POW2, LOG2, PHIP, PHIM, CT]

# ---------------------------------------------------------------- arithmetic
def to_signed(v, bits):
    v &= (1 << bits) - 1
    return v - (1 << bits) if v >> (bits - 1) else v


def lin(z, s, L):
    """LNS -> fixed Q8.20 (saturating)."""
    if z:
        return 0
    I = L >> FR
    F = L & (ONE - 1)
    if I >= 8:
        mag = XMAX
    elif I < -21:
        mag = 0
    else:
        m = POW2.lookup(F >> 8, F & 255)
        mag = (m << I) if I >= 0 else (m >> (-I))
        mag = min(mag, XMAX)
    return -mag if s else mag


def fix2lns(y):
    """Signed fixed Q.20 (|y| < 2^31) -> (zero, sign, L)."""
    if y == 0:
        return 1, 0, 0
    s = 1 if y < 0 else 0
    a = -y if s else y
    p = a.bit_length() - 1
    if p >= FR:
        m = (a >> (p - FR)) & (ONE - 1)
    else:
        m = (a << (FR - p)) & (ONE - 1)
    L = ((p - FR) << FR) + LOG2.lookup(m >> 8, m & 255)
    return 0, s, L


def sat_L(L):
    """Returns (zero, L, overflow)."""
    if L > LMAX:
        return 0, LMAX, 1
    if L < LMIN:
        return 1, 0, 0
    return 0, L, 0


def phip(d):
    if d >= (32 << FR):
        return 0
    return PHIP.lookup(d >> 11, d & 2047)


def phim(d):
    if d >= (32 << FR):
        return 0
    if d >= (1 << 18):
        e = d - (1 << 18)
        return PHIM.lookup(e >> 11, e & 2047)
    _, _, ld = fix2lns(d)
    return ld + CT.lookup(d >> 6, d & 63)


def eml_gate(lw, rw):
    """One gate on 30-bit words. Returns (word, gate0_trap, overflow)."""
    zl, sl, Ll = lw >> 29 & 1, lw >> 28 & 1, to_signed(lw, LBITS)
    zr, sr, Lr = rw >> 29 & 1, rw >> 28 & 1, to_signed(rw, LBITS)
    trap = zr | sr
    ovf = 0
    # A = exp(l)
    x = lin(zl, sl, Ll)
    zA, LA, o = sat_L(cmul(x, LOG2E_D))
    ovf |= o
    # B = ln(r) = L_r ln2 ; ln 0 -> -2^128 (largest negative)
    if zr:
        zB, sB, LB = 0, 1, LMAX
    else:
        zB, sB, LB = fix2lns(cmul(Lr, LN2_D))
    # C = -B ; out = A + C
    zC, sC, LC = zB, 1 - sB, LB
    if zC:
        z, s, L = zA, 0, LA
    elif zA:
        z, s, L = 0, sC, LC
    else:
        d = abs(LA - LC)
        Lm = max(LA, LC)
        if sC == 0:
            z, s = 0, 0
            L = Lm + phip(d)
        elif d == 0:
            z, s, L = 1, 0, 0
        else:
            z, s = 0, (0 if LA > LC else 1)
            L = Lm + phim(d)
        if not z:
            z, L, o = sat_L(L)
            ovf |= o
    if z:
        s, L = 0, 0
    return (z << 29) | (s << 28) | (L & ((1 << LBITS) - 1)), trap, ovf


def encode(v: float) -> int:
    if v == 0:
        return 1 << 29
    s = 1 if v < 0 else 0
    L = int(math.floor(math.log2(abs(v)) * ONE + 0.5))
    L = max(LMIN, min(LMAX, L))
    return (s << 28) | (L & ((1 << LBITS) - 1))


def decode(w: int) -> float:
    if w >> 29 & 1:
        return 0.0
    L = to_signed(w, LBITS)
    v = 2.0 ** (L / ONE)
    return -v if w >> 28 & 1 else v


# ---------------------------------------------------------------- programs
def run_program(p):
    regs = [encode(1.0)] + [encode(v) for v in p["sample_input"]]
    regs += [1 << 29] * (512 - len(regs))
    traps = ovfs = 0
    for lv in p["levels"]:
        outs = []
        for dst, l, r in lv:                       # level-parallel semantics: read all, then write
            w, t, o = eml_gate(regs[l], regs[r])
            outs.append((dst, w))
            traps += t
            ovfs += o
        for dst, w in outs:
            regs[dst] = w
    out = [regs[s] for s in p["output_slots"]]
    return out, traps, ovfs


def float_reference(p):
    """fp64 evaluation of the same slot program (checks the fixture's golden output)."""
    regs = [1.0] + list(p["sample_input"]) + [0.0] * 512
    minln = math.inf
    for lv in p["levels"]:
        outs = []
        for dst, l, r in lv:
            minln = min(minln, regs[r])
            outs.append((dst, math.exp(regs[l]) - math.log(regs[r]) if regs[r] > 0 else float("nan")))
        for dst, v in outs:
            regs[dst] = v
    return [regs[s] for s in p["output_slots"]], minln


def accuracy_sweep(n=200000, seed=1):
    """Random single-gate error vs exact math (relative, on non-trapping gates)."""
    import random
    rnd = random.Random(seed)
    errs = []
    for _ in range(n):
        a = rnd.uniform(-6, 4)
        b = math.exp(rnd.uniform(-8, 8))
        w, t, o = eml_gate(encode(a), encode(b))
        exact = math.exp(a) - math.log(b)
        got = decode(w)
        ref = max(abs(exact), abs(math.exp(a)), abs(math.log(b)))
        errs.append(abs(got - exact) / ref)
    errs.sort()
    return {"samples": n, "median_err_rel_to_operand_scale": errs[n // 2],
            "p99": errs[int(n * 0.99)], "max": errs[-1]}


def stress_program(seed=7, nv=200, levels=20, width=150):
    """Random wavefronts over wild values (zeros, negatives, huge, tiny) for RTL-vs-model checks."""
    import random
    rnd = random.Random(seed)
    vals = []
    for _ in range(nv):
        c = rnd.random()
        vals.append(0.0 if c < 0.05 else rnd.choice([-1, 1]) * 2.0 ** rnd.uniform(-60, 60) if c < 0.3
                    else rnd.uniform(-5, 5))
    lv_all = []
    for _ in range(levels):
        writes = rnd.sample(range(nv + 1, 512), width)
        ws = set(writes)
        pool = [i for i in range(512) if i not in ws]
        lv_all.append([[w, rnd.choice(pool), rnd.choice(pool)] for w in writes])
    return {"num_vars": nv, "sample_input": vals, "levels": lv_all, "output_slots": list(range(512)),
            "golden_fp64_output": [0.0] * 512}


RAW_LAT = 37          # issue -> consumer issue, 36-stage pipeline


def schedule(p, raw_lat=RAW_LAT):
    """Latency-aware list scheduling of the slot program (RAW/WAW: raw_lat, WAR: 1 cycle).

    Returns (order, predicted_cycles). Dataflow is unchanged; the RTL scoreboard still enforces
    RAW/WAW, and in-order issue enforces WAR."""
    import heapq
    ins = [tuple(g) for lv in p["levels"] for g in lv]
    n = len(ins)
    succ = [[] for _ in range(n)]
    npred = [0] * n
    last_w, readers = {}, {}
    for i, (d, l, r) in enumerate(ins):
        deps = {}
        for src in (l, r):
            if src in last_w:
                deps[last_w[src]] = max(deps.get(last_w[src], 0), raw_lat)
        if d in last_w:
            deps[last_w[d]] = max(deps.get(last_w[d], 0), raw_lat)
        for j in readers.get(d, ()):
            if j != i:
                deps[j] = max(deps.get(j, 0), 1)
        for j, lat in deps.items():
            succ[j].append((i, lat))
            npred[i] += 1
        for src in (l, r):
            readers.setdefault(src, []).append(i)
        last_w[d] = i
        readers[d] = []
    prio = [0] * n
    for i in range(n - 1, -1, -1):
        prio[i] = max([lat + prio[j] for j, lat in succ[i]], default=0)
    earliest = [0] * n
    pend = [(0, i) for i in range(n) if npred[i] == 0]
    heapq.heapify(pend)
    ready, order, cyc = [], [], 0
    while len(order) < n:
        while pend and pend[0][0] <= cyc:
            _, i = heapq.heappop(pend)
            heapq.heappush(ready, (-prio[i], i))
        if ready:
            _, i = heapq.heappop(ready)
            order.append(i)
            for j, lat in succ[i]:
                earliest[j] = max(earliest[j], cyc + lat)
                npred[j] -= 1
                if npred[j] == 0:
                    heapq.heappush(pend, (earliest[j], j))
        cyc += 1
    return [ins[i] for i in order], cyc


def export(name, p, out):
    gold = p["golden_fp64_output"]
    with open(HERE / f"prog_{name}.txt", "w") as fh:
        fh.write(f"{p['num_vars']} {sum(len(l) for l in p['levels'])} {len(p['output_slots'])}\n")
        fh.write(" ".join(f"{encode(v):08x}" for v in p["sample_input"]) + "\n")
        order, pred = schedule(p)
        p["_scheduled_cycles_predicted"] = pred
        for dst, l, r in order:
            fh.write(f"{dst} {l} {r} 0\n")
        fh.write(" ".join(str(s) for s in p["output_slots"]) + "\n")
        fh.write(" ".join(f"{w:08x}" for w in out) + "\n")
        fh.write(" ".join(repr(g) for g in gold) + "\n")


def batch_program(p, k):
    """k independent instances in disjoint slot ranges of the 512-slot file (stride = 512 // k)."""
    stride = 512 // k
    assert p["physical_slots_required"] <= stride
    nv = p["num_vars"]
    init = []                                   # words for slots 1 .. (k-1)*stride + nv
    for slot in range(1, (k - 1) * stride + nv + 1):
        c, s_ = divmod(slot, stride)
        init.append(1.0 if s_ == 0 else p["sample_input"][s_ - 1] if s_ <= nv else 0.0)
    levels = []
    for lv in p["levels"]:
        levels.append([[d + c * stride, l + c * stride, r + c * stride] for c in range(k) for d, l, r in lv])
    return {"num_vars": len(init), "sample_input": init, "levels": levels,
            "output_slots": [o + c * stride for c in range(k) for o in p["output_slots"]],
            "golden_fp64_output": p["golden_fp64_output"] * k, "physical_slots_required": 512}


def main():
    for r in ROMS:
        r.write_hex(HERE / f"rom_{r.name}.hex")
    progs = json.load(open(FIX))
    report = {"ln2_digits": len(LN2_D), "log2e_digits": len(LOG2E_D),
              "ln2_csd": LN2_D, "log2e_csd": LOG2E_D, "programs": {}}
    for name, p in progs.items():
        out, traps, ovfs = run_program(p)
        flt, minln = float_reference(p)
        dec = [decode(w) for w in out]
        gold = p["golden_fp64_output"]
        err = [abs(a - b) for a, b in zip(dec, gold)]
        report["programs"][name] = {
            "model_output_words": [f"{w:08x}" for w in out], "model_output": dec, "golden": gold,
            "fp64_replay_matches_golden": max(abs(a - b) for a, b in zip(flt, gold)),
            "fp64_min_ln_arg": minln,
            "mae": sum(err) / len(err), "max_abs_err": max(err), "gate0_traps": traps, "overflows": ovfs}
        export(name, p, out)
        report["programs"][name]["list_schedule_predicted_issue_cycles"] = p["_scheduled_cycles_predicted"]
    report["batched"] = {}
    for name, k in (("jepa_dim4", 8), ("transformer_s3", 4)):
        bp = batch_program(progs[name], k)
        bout, bt, bo = run_program(bp)
        export(f"{name}_x{k}", bp, bout)
        report["batched"][f"{name}_x{k}"] = {"instances": k, "gates": sum(len(l) for l in bp["levels"]),
                                             "list_schedule_predicted_issue_cycles": bp["_scheduled_cycles_predicted"]}
    sp = stress_program()
    sout, st, so = run_program(sp)
    export("stress", sp, sout)
    report["stress_program"] = {"gates": sum(len(l) for l in sp["levels"]), "gate0_traps": st, "overflows": so,
                                "zero_outputs": sum(1 for w in sout if w >> 29 & 1)}
    report["single_gate_accuracy"] = accuracy_sweep()
    (HERE / "model_report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k != "programs"}, indent=1))
    for k, v in report["programs"].items():
        print(k, {x: v[x] for x in ("mae", "max_abs_err", "gate0_traps", "overflows", "fp64_replay_matches_golden", "fp64_min_ln_arg")})


if __name__ == "__main__":
    sys.exit(main())

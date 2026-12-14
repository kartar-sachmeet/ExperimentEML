"""Adversarial forward/backward stress: random EML programs on 2 lanes x 24
contexts, compared word-for-word (every slot of every context after FWD and after
BWD) and flag-for-flag with lns_oracle.Machine.

Suites:
  traps     operands drawn from {+-0, tiny (E=1), huge (E=254), negative, |x| >= 89,
            y <= 0, y == 0}: gate0, exp overflow/underflow and backward saturation
  zeroadj   gz flags, zero bar values and SEED-zero: zero-adjoint safety
  rawchain  every instruction consumes the previous result (adjacent RAW, same
            context, 24 cycles apart) over 1300 instructions = all 8 tape banks
  random    unconstrained flags and operands
Writes stress_result.json."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

import lns_oracle as O

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NL, NC = 2, 24


def rand_f36(rng, n, kind):
    s = rng.integers(0, 2, n)
    E = rng.integers(1, 255, n)
    E = np.where(E == 255, 254, E)
    if kind == "moderate":
        E = rng.integers(122, 132, n)
    F = rng.integers(0, 1 << 27, n)
    w = (s << 35) | (E << 27) | F
    if kind == "traps":
        pick = rng.integers(0, 8, n)
        w = np.where(pick == 0, 0, w)                                               # zero
        w = np.where(pick == 1, (s << 35) | (1 << 27) | F, w)                       # tiny 2^-126
        w = np.where(pick == 2, (s << 35) | (254 << 27) | F, w)                     # huge
        w = np.where(pick == 3, (1 << 35) | (rng.integers(120, 133, n) << 27) | F, w)  # negative
        w = np.where(pick == 4, (rng.integers(133, 136, n) << 27) | F, w)           # x >= 64..256
    return w.astype(np.int64)


LAYER = ("clean", "gate0only", "ovfonly")


def make_prog(rng, suite, n, ns):
    prog = []
    prev = None
    if suite in LAYER:
        # one layer: operands from leaf slots 0..15, results to 16..ns-1, no compounding
        for pc in range(n):
            l, r = [int(v) for v in rng.choice(16, 2, replace=False)]
            d = int(rng.integers(16, ns))
            prog.append((1 << 28) | (1 << 27) | (1 << 30) | (1 << 29) | (d << 18) | (l << 9) | r)
        return prog
    for pc in range(n):
        op = 1 if (suite in ("zeroadj", "random") and rng.random() < 0.05) else 0
        while True:
            l, r = int(rng.integers(0, ns)), int(rng.integers(0, ns))
            if suite == "rawchain" and prev is not None:
                if rng.random() < 0.5:
                    l = prev
                else:
                    r = prev
            if l != r:
                break
        d = int(rng.integers(0, ns))
        gz = int(rng.random() < (0.4 if suite == "zeroadj" else 0.1))
        fl, fr = int(rng.integers(0, 2)), int(rng.integers(0, 2))
        wl, wr = int(rng.random() < 0.8), int(rng.random() < 0.8)
        if op == 1:
            l, r, fl, wl = d, d, 1, 1
        prog.append((op << 32) | (gz << 31) | (fl << 30) | (fr << 29) | (wl << 28) | (wr << 27) | (d << 18) | (l << 9) | r)
        prev = d
    return prog


def run_case(rng, suite, n, ns, bench):
    prog = make_prog(rng, suite, n, ns)
    kind = "traps" if suite == "traps" else "moderate" if suite == "rawchain" else "any"
    S = rand_f36(rng, NL * NC * ns, kind).reshape(NL * NC, ns)
    if suite in LAYER:
        mag = rng.uniform(0.25, 3.0, S.shape)
        if suite == "gate0only":
            mag = np.where(rng.random(S.shape) < 0.2, -mag, mag)
            mag[:, 0] = 0.0
        if suite == "ovfonly":
            mag[:, :4] = rng.uniform(89.0, 95.0, (S.shape[0], 4))
        S = np.vectorize(O.f36_from_float, otypes=[np.int64])(mag)
    if suite == "zeroadj":
        S = np.where(rng.random(S.shape) < 0.3, 0, S)
    seed = 0 if suite == "zeroadj" else O.f36_from_float(1.0)
    lines = ["cfg %d 0 3 10 14 1 0 0 %x 0 %d %d" % (n, seed, NL, NC), "prog %d" % n] + ["%x" % w for w in prog]
    lines.append("slots %d" % S.size)
    for smp in range(S.shape[0]):
        lane, ctx = divmod(smp, NC)
        lines += ["%d %d %d %x" % (lane, ctx, s, int(S[smp, s])) for s in range(ns)]
    lines.append("w 0")
    inp, outp = HERE / "stress_in.txt", HERE / "stress_out.txt"
    inp.write_text("\n".join(lines) + "\n")
    subprocess.run([bench, str(inp), str(outp), "fb", str(ns)], check=True, cwd=str(ROOT), timeout=600)
    rtl = {}
    cyc = {}
    for line in outp.read_text().split("\n"):
        t = line.split()
        if not t:
            continue
        if t[0] in ("FWD", "BWD"):
            tag = t[0]; rtl[tag] = dict(flags=int(t[2]), S=np.zeros_like(S))
        elif t[0] == "S":
            rtl[tag]["S"][int(t[1]) * NC + int(t[2])] = [int(x, 16) for x in t[3:]]
        elif t[0].endswith("_cycles"):
            cyc[t[0]] = int(t[1])
    m = O.Machine(NL, NC, ns, 0, None)
    m.slots = S.copy()
    m.forward(prog)
    fwd = m.slots.copy()
    ff = m.flags.copy()
    m.backward(prog, seed)
    fl = m.flags
    def code(f):
        return int(f["fwd_gate0"]) | (int(f["fwd_ovf"]) << 1) | (int(f["bwd_gate0"]) << 2) | (int(f["bwd_ovf"]) << 3)
    return dict(
        fwd_word_mismatch=int(np.sum(rtl["FWD"]["S"] != fwd)),
        bwd_word_mismatch=int(np.sum(rtl["BWD"]["S"] != m.slots)),
        fwd_flags_rtl=rtl["FWD"]["flags"], fwd_flags_ref=code(ff),
        bwd_flags_rtl=rtl["BWD"]["flags"], bwd_flags_ref=code(fl),
        words=int(2 * S.size), cycles=cyc, n=n)


def main():
    bench = str(HERE / "train_bench")
    rng = np.random.default_rng(2026)
    plan = [("clean", 200, 40), ("gate0only", 200, 40), ("ovfonly", 200, 40), ("traps", 300, 40), ("traps", 300, 40), ("zeroadj", 300, 40), ("zeroadj", 300, 40),
            ("rawchain", 1300, 32), ("random", 400, 64), ("random", 400, 64)]
    out = {}
    ok = True
    for i, (suite, n, ns) in enumerate(plan):
        r = run_case(rng, suite, n, ns, bench)
        out["%s_%d" % (suite, i)] = r
        good = (r["fwd_word_mismatch"] == 0 and r["bwd_word_mismatch"] == 0 and
                r["fwd_flags_rtl"] == r["fwd_flags_ref"] and r["bwd_flags_rtl"] == r["bwd_flags_ref"])
        ok &= good
        print(suite, n, ns, r, flush=True)
    out["all_pass"] = bool(ok)
    (HERE / "stress_result.json").write_text(json.dumps(out, indent=1) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

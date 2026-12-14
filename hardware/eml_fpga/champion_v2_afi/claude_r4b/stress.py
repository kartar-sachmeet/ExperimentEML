"""Adversarial CXXRTL stress test for champion_v2 (Claude, Stage 4B).

Usage (from the repository root):
  python -B hardware/eml_fpga/champion_v2_afi/claude_r4b/stress.py <bench binary> <tag>

Suites
  edge      special a and b values: zeros, subnormals, 2^-24..2^-22, exp
            overflow / underflow boundaries, b <= 0, huge and tiny b.
  random    5376 random in-contract pairs.
  ovsweep   a from 88.0 to 140 with b = 1: saturation must be monotone.
  rawchain  18346-instruction program, 180 dependent steps placed at PC
            0..29, around every 4K program-bank boundary and at 18316..18345,
            alternating left-port and right-port RAW, all 96 tokens distinct,
            sentinel preloads, two back-to-back starts (PC wrap).

Reference: the integer-domain cell() of champion_v2_afi/vectors.py (GPT's own
bit-exact oracle), applied to flush-to-zero inputs as the interface states.
Expected flags: gate0 iff the FTZ b <= 0; ovf iff ze > 127 or the rounded
result overflows; udf iff ze < -126.
"""
import json, math, struct, subprocess, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
D = HERE.parent
src = (D / 'vectors.py').read_text()
ns = {}
exec(src[:src.index('def run(')].replace("D=Path(__file__).parent", f"D=Path({str(D)!r})"), ns)
cell = ns['cell']
converts, sign = ns['converts'], ns['sign']
C, LANES = 24, 4
TOK = C * LANES
FLT_MAX = np.float32(3.4028234663852886e38)
BUSY_CHECKS = []


def f2w(x):
    return struct.unpack('<I', struct.pack('<f', np.float32(x)))[0]


def w2f(w):
    return struct.unpack('<f', struct.pack('<I', int(w)))[0]


def ftz(x):
    x = np.asarray(x, dtype=np.float64)
    return np.where(np.abs(x) < 2.0 ** -126, np.copysign(0.0, x), x)


def ze_of(a):
    fixed = np.trunc(np.where(np.abs(a) >= 128, 96, np.abs(a)) * 2 ** 24).astype(np.int64) * np.where(a < 0, -1, 1)
    z = sign(sum(t[(fixed >> (8 * i)) % 256] for i, t in enumerate(converts)) % 2 ** 36, 36)
    return z >> 26


def reference(a, b):
    """Word, gate0, ovf, udf expected from the vectors.py oracle on FTZ inputs."""
    a = ftz(a); b = ftz(b)
    with np.errstate(all='ignore'):
        v = cell(a, b)
    ze = ze_of(a)
    inf = ~np.isfinite(v)
    v = np.where(inf, np.sign(v) * float(FLT_MAX), v)
    words = np.array([f2w(x) for x in v], dtype=np.uint32)
    return words, (b <= 0), (ze > 127) | inf, (ze < -126)


def run_bench(binary, prog, runs, tag):
    stim = HERE / f'stim_{tag}.txt'
    outp = HERE / f'out_{tag}.json'
    with stim.open('w') as f:
        print(len(prog), file=f)
        for g in prog: print(*g, file=f)
        print(len(runs), file=f)
        for loads, reads, rep in runs:
            print(len(loads), file=f)
            for t, s, w in loads: print(t, s, '%08x' % w, file=f)
            print(len(reads), file=f)
            for t, s in reads: print(t, s, file=f)
            print(rep, file=f)
    subprocess.run([str(binary), str(stim), str(outp)], check=True)
    res = json.loads(outp.read_text())
    BUSY_CHECKS.append(res.get('busy_equivalence_checks', 0))
    stim.unlink(); outp.unlink()
    return res


def pair_suite(binary, pairs, tag, label):
    """Evaluate pairs (a, b) with a 56-gate program: dst 200+j = eml(slot 1+2j, slot 2+2j)."""
    P = 56
    prog = [(200 + j, 1 + 2 * j, 2 + 2 * j) for j in range(P)]
    a_all = np.array([p[0] for p in pairs], dtype=np.float32).astype(np.float64)
    b_all = np.array([p[1] for p in pairs], dtype=np.float32).astype(np.float64)
    per_run = P * TOK
    runs, meta = [], []
    for start in range(0, len(pairs), per_run):
        idx = list(range(start, min(start + per_run, len(pairs))))
        loads, reads, m = [], [], []
        for k, i in enumerate(idx):
            t, j = k % TOK, k // TOK
            loads += [(t, 1 + 2 * j, f2w(a_all[i])), (t, 2 + 2 * j, f2w(b_all[i]))]
            reads.append((t, 200 + j)); m.append((i, t, j))
        # Unused gates still execute: give them a = 0, b = 1.
        used = {(t, j) for _, t, j in m}
        for t in range(TOK):
            for j in range(P):
                if (t, j) not in used:
                    loads += [(t, 1 + 2 * j, f2w(0.0)), (t, 2 + 2 * j, f2w(1.0))]
        runs.append((loads, reads, 1)); meta.append(m)
    res = run_bench(binary, prog, runs, tag + '_' + label)
    words, g0, ov, un = reference(a_all, b_all)
    hw = np.zeros(len(pairs), dtype=np.uint32)
    hwg = np.zeros(len(pairs), bool); hwo = hwg.copy(); hwu = hwg.copy()
    cycles = []
    for r, m in zip(res['runs'], meta):
        st = r['starts'][0]; cycles.append(st['cycles'])
        ev = {(pc, ctx): (g, o, u) for pc, ctx, g, o, u in st['events']}
        for (i, t, j), w in zip(m, r['words']):
            hw[i] = w
            g, o, u = ev.get((j, t % C), (0, 0, 0))
            lane = t // C
            hwg[i], hwo[i], hwu[i] = (g >> lane) & 1, (o >> lane) & 1, (u >> lane) & 1
    return a_all, b_all, hw, words, (hwg, hwo, hwu), (g0, ov, un), cycles


def summarize(label, a, b, hw, words, hflags, rflags, extra=None):
    mism = np.flatnonzero(hw != words)
    fl = [np.flatnonzero(h != r) for h, r in zip(hflags, rflags)]
    hv = np.array([w2f(w) for w in hw])
    with np.errstate(all='ignore'):
        exact = np.exp(a) - np.log(np.where(b > 0, b, np.nan))
    flagged = hflags[0] | hflags[1] | hflags[2]
    ok = np.isfinite(exact) & ~flagged & (np.abs(a) < 88) & (np.abs(b) >= 2.0 ** -126)
    # Error scaled by |exp(a)| + |ln b|: the conditioning of the subtraction.
    # Floor of 1: ln is evaluated in absolute Q.31 fixed point, so near b = 1
    # its error is absolute (~7e-9), not relative.
    scale = np.maximum(1.0, np.exp(a[ok]) + np.abs(np.log(np.abs(b[ok]))))
    rel = np.abs(hv[ok] - exact[ok]) / scale
    absd = np.abs(hv[ok] - exact[ok])
    out = dict(pairs=int(len(a)), word_mismatches_vs_vectors_py=int(len(mism)),
               gate0_mismatches=int(len(fl[0])), ovf_mismatches=int(len(fl[1])), udf_mismatches=int(len(fl[2])),
               gate0_events=int(hflags[0].sum()), ovf_events=int(hflags[1].sum()), udf_events=int(hflags[2].sum()),
               in_range_pairs=int(ok.sum()),
               max_abs_err_vs_fp64=float(absd.max()) if ok.any() else None,
               max_err_scaled_by_max_1_exp_a_plus_abs_ln_b=float(rel.max()) if ok.any() else None,
               max_abs_err_vs_fp64_where_result_abs_le_100=float(absd[np.abs(exact[ok]) <= 100].max()) if ok.any() else None)
    wit = []
    for i in list(mism[:6]):
        wit.append(dict(a=float(a[i]), b=float(b[i]), a_hex='%08x' % f2w(a[i]), b_hex='%08x' % f2w(b[i]),
                        rtl='%08x' % hw[i], rtl_value=w2f(hw[i]), oracle='%08x' % words[i], oracle_value=w2f(words[i])))
    for k, name in enumerate(('gate0', 'ovf', 'udf')):
        for i in list(fl[k][:3]):
            wit.append(dict(flag=name, a=float(a[i]), b=float(b[i]), rtl=bool(hflags[k][i]), expected=bool(rflags[k][i])))
    out['witnesses'] = wit
    if extra: out.update(extra)
    print(label, json.dumps({k: v for k, v in out.items() if k != 'witnesses'}), flush=True)
    return out


def edge_pairs():
    sub = [2.0 ** -149, 2.0 ** -127, 2.0 ** -126 * (1 - 2 ** -23)]
    A = [0.0, -0.0, 2.0 ** -126, 1.0, -1.0, 0.5, 2.0 ** -24, 1.5 * 2.0 ** -24, 1.999 * 2.0 ** -24,
         2.0 ** -23, 2.0 ** -22, 2.0 ** -25, 87.0, 88.0, 88.5, 88.72, 88.7228, 88.73, 89.0, 95.0, 100.0,
         127.9, 128.0, 129.0, 1e10, 1e30, -86.0, -87.3, -87.34, -87.4, -88.0, -100.0, -103.0, -104.0,
         -127.9, -128.0, -1e30] + sub + [-s for s in sub]
    B = [0.0, -0.0, -1.0, -1e-30, -3e38, 2.0 ** -126, 1.0, math.e, 2.0, 0.5, 1e-38, 1e-30, 3.4e38,
         1.0 + 2 ** -23, 1.0 - 2 ** -24, 1e30, 7.0] + sub + [-s for s in sub]
    return [(x, y) for x in A for y in B]


def chain_program():
    n = 18346
    pcs = list(range(0, 30))
    for e in (4096, 8192, 12288, 16384):
        pcs += list(range(e - 15, e + 15))
    pcs += list(range(n - 30, n))
    assert len(pcs) == len(set(pcs)) == 180
    prog = [(330, 0, 302)] * n
    steps = []
    for i, pc in enumerate(pcs):
        prev = 10 + (i - 1) % 180
        const = 200 + i % 100
        prog[pc] = (10 + i, prev, const) if i % 2 == 0 else (10 + i, const, prev)
        steps.append((pc, 10 + i, prev, const, i % 2 == 0))
    return prog, steps


def rawchain(binary, tag):
    prog, steps = chain_program()
    rng = np.random.default_rng(4242)
    cl = rng.uniform(0.3, 1.6, (TOK, 100)).astype(np.float32)   # right constants (ln argument)
    ck = rng.uniform(-0.6, 0.6, (TOK, 100)).astype(np.float32)  # left constants (exp argument)
    x0 = rng.uniform(0.5, 2.5, TOK).astype(np.float32)
    sentinel = np.float32(7.25)
    loads = []
    for t in range(TOK):
        loads += [(t, 0, f2w(0.0)), (t, 302, f2w(1.0)), (t, 330, f2w(0.0))]
        for i in range(180): loads.append((t, 10 + i, f2w(sentinel)))
        loads[-1] = (t, 189, f2w(x0[t]))
        for c in range(100):
            loads.append((t, 200 + c, f2w(cl[t, c] if c % 2 == 0 else ck[t, c])))
    reads = [(t, 10 + i) for t in range(TOK) for i in range(180)]
    res = run_bench(binary, prog, [(loads, reads, 2)], tag + '_raw')
    # Reference: two passes, the first step of pass 2 reads pass 1's last value.
    const = np.array([[cl[t, c] if c % 2 == 0 else ck[t, c] for c in range(100)] for t in range(TOK)], dtype=np.float64)
    x = x0.astype(np.float64)
    events = []
    for p in range(2):
        vals = np.zeros((TOK, 180))
        for i, (pc, dst, prev, c, left) in enumerate(steps):
            k = const[:, c - 200]
            a, b = (x, k) if left else (k, x)
            w, g0, ov, un = reference(a, b)
            x = np.array([w2f(v) for v in w], dtype=np.float64)
            vals[:, i] = x
            for t in np.flatnonzero(g0 | ov | un): events.append((p, pc, t))
    hw = np.array(res['runs'][0]['words'], dtype=np.uint32).reshape(TOK, 180)
    ref = np.array([[f2w(v) for v in row] for row in vals], dtype=np.uint32)
    st = res['runs'][0]['starts']
    hw_ev = set()
    for p_, s_ in enumerate(st):
        for pc, ctx, g, o, u in s_['events']:
            for lane in range(LANES):
                if ((g | o | u) >> lane) & 1: hw_ev.add((p_, pc, lane * C + ctx))
    ref_ev = set(events)
    stale = np.argwhere(hw == f2w(sentinel))
    out = dict(program_length=len(prog), dependent_steps=180, tokens=TOK, starts=2,
               step_pcs='0..29, 4081..4110, 8177..8206, 12273..12302, 16369..16398, 18316..18345',
               word_mismatches=int((hw != ref).sum()), sentinel_reads=int(len(stale)),
               flag_token_events_rtl=len(hw_ev), flag_token_events_ref=len(ref_ev), flag_event_set_equal=hw_ev == ref_ev,
               value_range=[float(vals.min()), float(vals.max())],
               cycles=[s['cycles'] for s in st], first_commit=[s['first_commit'] for s in st],
               last_commit=[s['last_commit'] for s in st])
    print('rawchain', json.dumps(out), flush=True)
    return out


def slot_alias(binary, tag):
    """Instruction slot fields are 9 bits but only 0..335 exist. dst = 342 in
    context c writes bank index (12*342 + c//2) mod 4096 = 8 + c//2, which is
    slot 0 of context 16 + c (bank parity c % 2)."""
    prog = [(342, 1, 2)]
    loads = []
    for t in range(TOK):
        loads += [(t, 0, f2w(5.0)), (t, 1, f2w(0.0)), (t, 2, f2w(1.0))]
    reads = [(t, 0) for t in range(TOK)]
    res = run_bench(binary, prog, [(loads, reads, 1)], tag + '_alias')
    words = res['runs'][0]['words']
    hit = [dict(lane=t // C, ctx=t % C, slot0=w2f(w)) for t, w in enumerate(words) if w != f2w(5.0)]
    out = dict(program='single gate dst=342 (out of range, accepted by iw)', preload_slot0=5.0,
               clobbered_slot0_tokens=len(hit), examples=hit[:4])
    print('slot_alias', json.dumps(out), flush=True)
    return out


def main():
    binary, tag = Path(sys.argv[1]).resolve(), sys.argv[2]
    rng = np.random.default_rng(7)
    report = {}
    a, b, hw, w, hf, rf, cyc = pair_suite(binary, edge_pairs(), tag, 'edge')
    report['edge'] = summarize('edge', a, b, hw, w, hf, rf)
    n = 2 * 56 * TOK
    ra = rng.uniform(-80, 80, n)
    rb = np.exp(rng.uniform(-80, 80, n))
    rb[::17] *= -1
    pairs = list(zip(ra, rb))
    a, b, hw, w, hf, rf, cyc = pair_suite(binary, pairs, tag, 'random')
    report['random'] = summarize('random', a, b, hw, w, hf, rf)
    sweep = np.float32(np.linspace(88.0, 140.0, 56 * TOK))
    a, b, hw, w, hf, rf, cyc = pair_suite(binary, [(x, 1.0) for x in sweep], tag, 'ovsweep')
    hv = np.array([w2f(x) for x in hw])
    drops = np.flatnonzero(np.diff(hv) < 0)
    sat = hv[hf[1].astype(bool)]
    report['ovsweep'] = summarize('ovsweep', a, b, hw, w, hf, rf, dict(
        monotone_decreases=int(len(drops)),
        first_decreases=[dict(a_lo=float(a[i]), a_hi=float(a[i + 1]), out_lo=float(hv[i]), out_hi=float(hv[i + 1])) for i in drops[:4]],
        ovf_flagged=int(hf[1].sum()),
        ovf_flagged_outputs_min=float(sat.min()) if len(sat) else None,
        ovf_flagged_outputs_not_FLT_MAX=int((sat != float(FLT_MAX)).sum())))
    report['rawchain'] = rawchain(binary, tag)
    report['slot_alias'] = slot_alias(binary, tag)
    report['registered_busy_equivalence_cycles_checked'] = int(sum(BUSY_CHECKS))
    (HERE / f'stress_{tag}.json').write_text(json.dumps(report, indent=1) + '\n')


if __name__ == '__main__':
    main()

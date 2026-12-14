"""Bit-exact integer model of the ARCH_CHAMPION_V2_TRAPFREE45 eml cell.

Word: [44] sign, [43:36] excess-127 exponent (0 = zero, subnormals flush), [35:0] fraction.
eml(a, b) = exp(a) - ln(b), computed with no multiplier operators in the RTL: every
product below is an exact integer product that trapfree45_cell.v forms from
shifted partial products, and every truncation is a floor shift that the RTL
copies bit for bit.

  python model45.py tables     write the ROM hex files used by the RTL
  python model45.py accuracy N  N random + boundary samples vs mpmath (60 digits)
  python model45.py fixtures    run the 3 fixture programs, write expected.txt for the CXXRTL bench
"""
import json, math, os, random, sys, time
from multiprocessing import Pool

import mpmath

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
MP = mpmath.mp
MP.dps = 60

FRAC = 36
MASK36 = (1 << FRAC) - 1
SAT = (0xFE << 36) | MASK36          # largest finite word, used on overflow
NCTX = 24


# ----------------------------------------------------------------- tables
def build_tables():
    with mpmath.workdps(60):
        ln2 = mpmath.log(2)
        NL = [int(mpmath.nint(k * ln2 * 2**48)) for k in range(256)]
        T1 = [int(mpmath.nint(mpmath.exp(mpmath.mpf(i) / 1024 - mpmath.mpf(1) / 2) * 2**46)) for i in range(1024)]
        T2 = [int(mpmath.nint((mpmath.exp(mpmath.mpf(j) / 2**20) - 1) * 2**56)) for j in range(1024)]
        C1, L1 = [], []
        for a in range(256):
            idx1 = a + 192
            c = int(mpmath.nint(mpmath.mpf(262144) / idx1)) if idx1 <= 384 else 1024
            C1.append(c)
            L1.append(int(mpmath.nint(-mpmath.log(mpmath.mpf(c) / 1024) * 2**56)))
        D2, L2 = [], []
        for u in range(512):
            idx2 = u - 512 if u >= 256 else u
            c2 = int(mpmath.nint(mpmath.mpf(2) ** 36 / (65536 + idx2)))
            D2.append((1 << 20) - c2)
            L2.append(int(mpmath.nint(-mpmath.log(mpmath.mpf(c2) / 2**20) * 2**64)))
    return dict(NL=NL, T1=T1, T2=T2, C1=C1, L1=L1, D2=D2, L2=L2)


TAB = build_tables()


def tc(v, w):
    """two's complement encoding of v in w bits"""
    assert -(1 << (w - 1)) <= v < (1 << (w - 1)), (v, w)
    return v & ((1 << w) - 1)


def write_tables():
    t = TAB
    files = {
        "nl.hex": (56, [tc(v, 57) & ((1 << 56) - 1) for v in t["NL"]]),
        "t1.hex": (47, t["T1"]),
        "t2.hex": (47, t["T2"]),
        "rom1.hex": (68, [(c << 57) | tc(l, 57) for c, l in zip(t["C1"], t["L1"])]),
        "rom2.hex": (72, [(tc(d, 14) << 58) | tc(l, 58) for d, l in zip(t["D2"], t["L2"])]),
    }
    for name, (w, vals) in files.items():
        assert all(0 <= v < (1 << w) for v in vals), name
        with open(os.path.join(HERE, name), "w") as f:
            for v in vals:
                f.write(f"{v:0{(w + 3) // 4}x}\n")
    return {k: dict(width=w, depth=len(v)) for k, (w, v) in files.items()}


# ----------------------------------------------------------------- word helpers
def to45(x):
    """round a real (float or mpf) to the 45-bit word, RNE; flush tiny to zero"""
    x = mpmath.mpf(x)
    if x == 0:
        return 0
    s = 1 if x < 0 else 0
    m, e = mpmath.frexp(abs(x))          # |x| = m 2^e, m in [0.5, 1)
    q = int(mpmath.nint(m * 2**37))      # 37-bit significand, nint = RNE
    if q == 1 << 37:
        q >>= 1
        e += 1
    be = e - 1 + 127
    if be >= 255:
        return (s << 44) | SAT
    if be <= 0:
        return s << 44
    return (s << 44) | (be << 36) | (q & MASK36)


def from45(w):
    s, be, f = w >> 44, (w >> 36) & 0xFF, w & MASK36
    if be == 0:
        return -0.0 if s else 0.0
    v = math.ldexp((1 << 36) | f, be - 127 - 36)
    return -v if s else v


def mp45(w):
    s, be, f = w >> 44, (w >> 36) & 0xFF, w & MASK36
    if be == 0:
        return mpmath.mpf(0)
    v = mpmath.ldexp((1 << 36) | f, be - 127 - 36)
    return -v if s else v


# ----------------------------------------------------------------- datapath
def exp_part(a):
    """returns (mE, eE, big, sa): exp(a) ~= mE 2^(eE-46), mE in [2^46, 2^47)"""
    sa, ea, fa = a >> 44, (a >> 36) & 0xFF, a & MASK36
    big = ea >= 134
    if ea == 0 or big:
        xabs = 0
    else:
        m = (1 << 36) | fa
        sh = ea - 115
        xabs = m << sh if sh >= 0 else (m >> -sh if -sh < 64 else 0)
    xh = xabs >> 42
    t = (xh << 10) + (xh << 9) - (xh << 6) + (xh << 2) + xh
    n_abs = (t + (1 << 15)) >> 16
    nl = TAB["NL"][n_abs]
    r = nl - xabs if sa else xabs - nl
    n = -n_abs if sa else n_abs
    v = (r + (1 << 47)) & ((1 << 48) - 1)
    assert 0 <= r + (1 << 47) < (1 << 48)
    i1, rho = v >> 38, v & ((1 << 38) - 1)
    i2, sig = rho >> 28, rho & ((1 << 28) - 1)
    t1, t2 = TAB["T1"][i1], TAB["T2"][i2]
    sq = ((sig >> 18) * (sig >> 18)) >> 5
    ts = ((t2 >> 26) * (sig >> 8)) >> 14
    w = t2 + (sig << 8) + sq + ts
    em = ((t1 << 36) + (t1 >> 10) * (w >> 10)) >> 36
    assert (1 << 45) <= em < (1 << 47), em
    if em >> 46:
        return em, n, big, sa
    return em << 1, n - 1, big, sa


def ln_part(b):
    """returns (nls, lny, domain, lzero): ln|b| ~= (nls + lny) 2^-80"""
    sb, eb, fb = b >> 44, (b >> 36) & 0xFF, b & MASK36
    domain = sb == 1 or eb == 0
    if eb == 0:
        eb, fb = 1, 0
    lzero = eb == 127 and fb == 0          # |b| == 1 exactly: ln|b| == 0 (also on the domain path)
    hi = fb >> 35
    m = (1 << 36) | fb
    y = m if hi else m << 1
    ep = eb - 127 + hi
    a1 = ((y + (1 << 28)) >> 29) - 192
    assert 0 <= a1 <= 192
    c1, l1 = TAB["C1"][a1], TAB["L1"][a1]
    r1 = y * c1 - (1 << 47)
    idx2 = (r1 + (1 << 30)) >> 31
    assert -256 <= idx2 < 256, idx2
    d2, l2 = TAB["D2"][idx2 & 511], TAB["L2"][idx2 & 511]
    r2 = (r1 << 20) - (d2 << 47) - r1 * d2
    rt = r2 >> 24
    sq = rt * rt
    h = r2 >> 37
    h3 = h * h * h
    c3 = (h3 * 21845) >> 26
    lny = (l1 << 24) + (l2 << 16) + (r2 << 13) - (sq >> 7) + c3
    nl = TAB["NL"][abs(ep)] << 32
    nls = -nl if ep < 0 else nl
    return nls, lny, domain, lzero, dict(r1=r1, r2=r2, idx2=idx2, a1=a1)


def eml45(a, b, trace=False):
    me, ee, big, sa = exp_part(a)
    nls, lny, domain, lzero, _ = ln_part(b)
    ezero = big and sa
    eover = big and not sa
    if ezero:
        ew, sl, lsb = 0, 0, -80
    elif lzero or ee >= 7:
        ew, sl, lsb = me << 41, max(ee - 7, 0), ee - 87
    else:
        se = ee + 34
        ew = me << se if se >= 0 else me >> min(-se, 127)
        sl, lsb = 0, -80
    lw = 0 if lzero else (nls >> sl) + (lny >> sl)
    r = ew - lw
    neg = r < 0
    mr = -r if neg else r
    gate0 = 1 if domain else 0
    if eover:
        return SAT, gate0, 1, 0
    if mr == 0:
        return 0, gate0, 0, 1 if (ezero and lzero) else 0
    p = mr.bit_length() - 1
    nrm = mr << (89 - p)
    q, guard, sticky = nrm >> 53, (nrm >> 52) & 1, (nrm & ((1 << 52) - 1)) != 0
    q += 1 if guard and (sticky or (q & 1)) else 0
    be = p + lsb + 127
    if q >> 37:
        q >>= 1
        be += 1
    if be >= 255:
        return (int(neg) << 44) | SAT, gate0, 1, 0
    if be <= 0:
        return 0, gate0, 0, 1
    return (int(neg) << 44) | (be << 36) | (q & MASK36), gate0, 0, 0


# ----------------------------------------------------------------- accuracy sweep
def _rand_word(rng):
    k = rng.random()
    s = rng.getrandbits(1)
    f = rng.getrandbits(36)
    if k < 0.40:
        e = rng.randint(127 - 30, 127 + 6)
    elif k < 0.55:
        e = rng.randint(1, 254)
    elif k < 0.70:          # near 1 (b) / near 0 (a)
        e = rng.choice([126, 127])
        f = rng.choice([rng.getrandbits(rng.randint(1, 36)), MASK36 - rng.getrandbits(rng.randint(1, 36))])
    else:
        e = rng.randint(100, 133)
    return (s << 44) | (e << 36) | f


def boundary_words():
    ws = set()
    one = 127 << 36
    for k in range(0, 2000):
        ws.add(one + k)                                  # 1 + k ulp
        ws.add(((126 << 36) | (MASK36 - k)))             # 1 - (k+1)/2 ulp
    for e in range(1, 255):
        ws.update({(e << 36), (e << 36) | MASK36, (1 << 44) | (e << 36), (e << 36) | (1 << 35), (e << 36) | ((1 << 35) - 1)})
    for idx1 in range(192, 385):                         # step-1 bucket edges
        for frac in (-1, 0, 1):
            y = mpmath.mpf(2 * idx1 - 1) / 512
            ws.add(to45(y + frac * mpmath.mpf(2) ** -37))
            ws.add(to45(2 * (y + frac * mpmath.mpf(2) ** -37)))
    for x in (88.72, 88.7228391, 87.33, 87.3365447, 89.0, 100.0, 127.99, 128.0, 1e-12, 2**-40, 2**-49, 0.5 * math.log(2), 0.34657359, 0.3466, 0.39):
        ws.update({to45(x), to45(-x)})
    return sorted(ws)


def _check(pair):
    a, b = pair
    res, g0, ov, un = eml45(a, b)
    me, ee, big, sa = exp_part(a)
    nls, lny, domain, lzero, _ = ln_part(b)
    A, B = mp45(a), mp45(b)
    out = {"g0": g0, "ov": ov, "un": un}
    if not big:
        Ex = mpmath.exp(A)
        Eh = mpmath.ldexp(me, ee - 46)
        out["exp_rel"] = float(abs(Eh / Ex - 1))
    if not domain:
        Lx = mpmath.log(B)
        Lh = mpmath.ldexp(nls + lny, -80)
        out["ln_rel"] = float(abs(Lh - Lx) / abs(Lx)) if Lx != 0 else (0.0 if Lh == 0 else 1.0)
        if not big:
            X = Ex - Lx
            if X != 0 and not ov and not un and abs(X) < mpmath.mpf(2) ** 127:
                got = mp45(res)
                ulp_res = mpmath.ldexp(1, int(mpmath.floor(mpmath.log(abs(X), 2))) - 36)
                big_term = max(abs(Ex), abs(Lx))
                ulp_term = mpmath.ldexp(1, int(mpmath.floor(mpmath.log(big_term, 2))) - 36)
                err = abs(got - X)
                out["ulp_res"] = float(err / ulp_res)
                out["ulp_term"] = float(err / ulp_term)
                out["cancel"] = float(abs(X) / big_term)
                out["sign_ok"] = (got > 0) == (X > 0) or got == 0
    return out


def accuracy(n, seed=45):
    rng = random.Random(seed)
    pairs = [(_rand_word(rng) & ~(1 << 44) if False else _rand_word(rng), _rand_word(rng) & ((1 << 44) - 1)) for _ in range(n)]
    bw = boundary_words()
    pos_b = [w for w in bw if not w >> 44 and (w >> 36) & 0xFF]
    pairs += [(w, to45(1)) for w in bw] + [(to45(0), w) for w in pos_b] + [(rng.choice(bw), w) for w in pos_b]
    pairs += [(_rand_word(rng), w) for w in bw]        # includes negative/zero b: domain path
    t0 = time.time()
    with Pool(16) as pool:
        rows = pool.map(_check, pairs, chunksize=2000)
    agg = dict(samples=len(pairs), random=n, boundary_and_directed=len(pairs) - n, seconds=round(time.time() - t0, 1))
    er = [r["exp_rel"] for r in rows if "exp_rel" in r]
    lr = [r["ln_rel"] for r in rows if "ln_rel" in r]
    agg["exp_max_rel_err"] = max(er)
    agg["exp_bits"] = -math.log2(max(er)) if max(er) else 99
    agg["ln_max_rel_err"] = max(lr)
    agg["ln_bits"] = -math.log2(max(lr)) if max(lr) else 99
    full = [r for r in rows if "ulp_res" in r]
    nc = [r for r in full if r["cancel"] >= 0.5]
    agg["eml_checked"] = len(full)
    agg["eml_no_cancellation_max_ulp36_of_result"] = max(r["ulp_res"] for r in nc)
    agg["eml_no_cancellation_count"] = len(nc)
    agg["eml_all_max_err_in_ulp36_of_larger_term"] = max(r["ulp_term"] for r in full)
    agg["eml_sign_errors"] = sum(1 for r in full if not r["sign_ok"])
    hist = {}
    for r in nc:
        k = "<=0.5" if r["ulp_res"] <= 0.5 else "<=0.51" if r["ulp_res"] <= 0.51 else "<=1" if r["ulp_res"] <= 1 else ">1"
        hist[k] = hist.get(k, 0) + 1
    agg["eml_no_cancellation_ulp36_histogram"] = hist
    agg["domain_flagged"] = sum(r["g0"] for r in rows)
    return agg


# ----------------------------------------------------------------- fixtures
FIX = json.load(open(os.path.join(ROOT, "hardware/eml_fpga/fixtures/wavefront_programs.json")))
PROGS = ["jepa_dim4", "transformer_s3", "rtx_spheres5"]


def vectors(name, count):
    p = FIX[name]
    base = [1.0] + list(map(float, json.loads(p["sample_input"]) if isinstance(p["sample_input"], str) else p["sample_input"]))
    out = []
    for vid in range(count):
        x = list(base)
        x[1] = x[1] + (vid - count // 2) * 1e-4
        out.append(x)
    return out


def prog_of(name):
    p = FIX[name]
    lv = json.loads(p["levels"]) if isinstance(p["levels"], str) else p["levels"]
    return [tuple(g) for level in lv for g in level], (json.loads(p["output_slots"]) if isinstance(p["output_slots"], str) else p["output_slots"])


def run_model(name, x):
    gates, outs = prog_of(name)
    v = [0] * 512
    for i, xi in enumerate(x):
        v[i] = to45(xi)
    traps = ov = un = 0
    rhs_words = []
    for d, l, r in gates:
        rhs_words.append(v[r])
        res, g, o, u = eml45(v[l], v[r])
        traps += g; ov += o; un += u
        v[d] = res
    return [v[s] for s in outs], traps, ov, un, rhs_words


def run_ref(name, x, mp=False):
    gates, outs = prog_of(name)
    if mp:
        v = [mpmath.mpf(0)] * 512
        for i, xi in enumerate(x):
            v[i] = mp45(to45(xi))
        rhs = []
        for d, l, r in gates:
            rhs.append(v[r])
            v[d] = mpmath.exp(v[l]) - (mpmath.log(v[r]) if v[r] > 0 else mpmath.mpf("nan"))
        return [v[s] for s in outs], rhs
    v = [0.0] * 512
    for i, xi in enumerate(x):
        v[i] = from45(to45(xi))
    rhs = []
    for d, l, r in gates:
        rhs.append(v[r])
        v[d] = math.exp(v[l]) - (math.log(v[r]) if v[r] > 0 else float("nan"))
    return [v[s] for s in outs], rhs


def _fixture_job(args):
    name, vid, x = args
    outw, traps, ov, un, rhs_words = run_model(name, x)
    ref64, rhs64 = run_ref(name, x)
    refmp, rhsmp = run_ref(name, x, mp=True)
    got = [from45(w) for w in outw]
    hw_nonpos = [i for i, w in enumerate(rhs_words) if (w >> 44) or not ((w >> 36) & 0xFF)]
    true_nonpos = [i for i, r in enumerate(rhsmp) if not r > 0]
    fp64_nonpos = [i for i, r in enumerate(rhs64) if not r > 0]
    return dict(name=name, vid=vid, out_words=outw, traps=traps, ov=ov, un=un,
                err_fp64=max(abs(g - r) for g, r in zip(got, ref64)),
                err_mp60=float(max(abs(mpmath.mpf(g) - r) for g, r in zip(got, refmp))),
                fp64_err_mp60=float(max(abs(mpmath.mpf(g) - r) for g, r in zip(ref64, refmp))),
                spurious=len(set(hw_nonpos) - set(true_nonpos)), genuine=len(true_nonpos), fp64_spurious=len(set(fp64_nonpos) - set(true_nonpos)),
                min_true_rhs=float(min(r for r in rhsmp if r > 0)))


def fixtures(lanes=2):
    count = lanes * NCTX
    jobs = [(n, vid, x) for n in PROGS for vid, x in enumerate(vectors(n, count))]
    t0 = time.time()
    with Pool(16) as pool:
        rows = pool.map(_fixture_job, jobs, chunksize=1)
    rep = {}
    with open(os.path.join(HERE, "expected.txt"), "w") as f:
        f.write(f"{lanes} {NCTX}\n")
        for n in PROGS:
            rs = [r for r in rows if r["name"] == n]
            gates, outs = prog_of(n)
            xs = vectors(n, count)
            f.write(f"{n} {len(xs[0])} {len(outs)} {len(gates)}\n")
            f.write(" ".join(map(str, outs)) + "\n")
            for d, l, r in gates:
                f.write(f"{d} {l} {r}\n")
            for r, x in zip(rs, xs):
                f.write(" ".join(f"{to45(v):x}" for v in x) + "\n")
                f.write(" ".join(f"{w:x}" for w in r["out_words"]) + f" {r['traps']} {r['ov']} {r['un']}\n")
                f.write(" ".join(repr(v) for v in run_ref(n, x)[0]) + "\n")
            rep[n] = dict(vectors=len(rs), gates=len(gates),
                          gate0_trap_count=sum(r["traps"] for r in rs), spurious_traps=sum(r["spurious"] for r in rs),
                          genuine_nonpositive_ln_args_mp60=sum(r["genuine"] for r in rs),
                          fp64_spurious_traps=sum(r["fp64_spurious"] for r in rs),
                          overflows=sum(r["ov"] for r in rs), underflows=sum(r["un"] for r in rs),
                          max_abs_err_vs_fp64=max(r["err_fp64"] for r in rs), max_abs_err_vs_mp60=max(r["err_mp60"] for r in rs),
                          fp64_max_abs_err_vs_mp60=max(r["fp64_err_mp60"] for r in rs),
                          min_true_ln_argument_mp60=min(r["min_true_rhs"] for r in rs))
    rep["seconds"] = round(time.time() - t0, 1)
    return rep


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    out_path = os.path.join(HERE, "model45_report.json")
    report = json.load(open(out_path)) if os.path.exists(out_path) else {}
    if cmd in ("tables", "all"):
        report["tables"] = write_tables()
    if cmd in ("accuracy", "all"):
        report["accuracy_vs_mpmath60"] = accuracy(int(sys.argv[2]) if len(sys.argv) > 2 else 1_000_000)
    if cmd in ("fixtures", "all"):
        report["fixtures_model"] = fixtures(int(sys.argv[2]) if cmd == "fixtures" and len(sys.argv) > 2 else 2)
    json.dump(report, open(out_path, "w"), indent=1)
    print(json.dumps(report, indent=1))

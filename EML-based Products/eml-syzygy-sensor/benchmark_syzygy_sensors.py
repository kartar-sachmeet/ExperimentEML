"""Benchmark driver: mine, certify, emit C99, differential-test, and run the three verticals.

Writes syzygy_sensor_report.json, hardware_profile.json and eml_syzygy_sensor.h.
Run:  .venv/bin/python "EML-based Products/eml-syzygy-sensor/benchmark_syzygy_sensors.py" [--quick]
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import syzygy_miner as sm  # noqa: E402

BUILD = HERE / "build"
CFLAGS = ["-O2", "-std=c99", "-Wall", "-Wextra", "-Werror", "-pedantic"]
FRAMES = 50_000
FLOOR = 1e-9
TE = np.array([0.02, 0.04, 0.06, 0.12])        # TE_a, 2TE_a, TE_b, 2TE_b (s)
NDT_FLOOR = 1e-15                              # below every physical NDT channel value in the box


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.floating, float)):
        v = float(o)
        return v if math.isfinite(v) else str(v)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if hasattr(o, "numerator") and hasattr(o, "denominator") and not isinstance(o, (int, bool)):
        return str(o)
    return o


# --------------------------------------------------------------------------- forward simulators
def reflect_walk(n, start, step, lo, hi, rng):
    x = np.empty(n)
    v = start
    for i in range(n):
        v += rng.normal(0.0, step)
        if v < lo:
            v = 2 * lo - v
        if v > hi:
            v = 2 * hi - v
        x[i] = v
    return x


def mri_clean(R2, Ga, Gb, rho, b, te=TE):
    s = np.sin(np.pi * b / 2)
    return np.column_stack([Ga * rho * s ** 3 * np.exp(-te[0] * R2), Ga * rho * s ** 5 * np.exp(-te[1] * R2),
                            Gb * rho * s ** 3 * np.exp(-te[2] * R2), Gb * rho * s ** 5 * np.exp(-te[3] * R2)])


def rician(clean, sigma, rng):
    sig = np.asarray(sigma)[..., None] if np.ndim(sigma) else sigma
    return np.abs(clean + sig * (rng.standard_normal(clean.shape) + 1j * rng.standard_normal(clean.shape)))


NDT = dict(fa=5.0, x=0.02, A0=1e-8, A0b=1e-8, c0=5920.0, dcdT=-0.55, a0_ref=0.4, da0dT=0.004)


def ndt_clean(beta, gamma, dT):
    c = NDT["c0"] + NDT["dcdT"] * dT
    a0 = NDT["a0_ref"] * (1 + NDT["da0dT"] * dT)
    fa, x, A0, A0b = NDT["fa"], NDT["x"], NDT["A0"], NDT["A0b"]
    k = 2 * np.pi * fa * 1e6 / c
    y1 = gamma ** 2 * A0 * np.exp(-a0 * fa * x)
    y2 = gamma ** 3 * beta / 8 * k ** 2 * x * A0 ** 2 * np.exp(-2 * a0 * fa * x)
    y3 = x / c
    y4 = gamma ** 2 * A0b * np.exp(-a0 * 2 * fa * x)
    return np.column_stack([y1, y2, np.broadcast_to(y3, np.shape(y1)), y4])


def ndt_noisy(clean, rng, snr_fund_db=50.0, snr_harm_db=30.0, tof_jitter=0.5e-9):
    y = clean.copy()
    nom = ndt_clean(np.array([5.0]), np.array([0.5]), np.array([0.0]))[0]
    y[:, 0] += rng.standard_normal(len(y)) * nom[0] * 10 ** (-snr_fund_db / 20)
    y[:, 3] += rng.standard_normal(len(y)) * nom[3] * 10 ** (-snr_fund_db / 20)
    y[:, 1] += rng.standard_normal(len(y)) * nom[1] * 10 ** (-snr_harm_db / 20)
    y[:, 2] += rng.standard_normal(len(y)) * tof_jitter
    return y


def berti_np(B, mode, chi, kind):
    a, b, c = (B[f"{mode}_{kind}{i}"] for i in (1, 2, 3))
    return a + b * (1 - chi) ** c


def gw_clean(B, chi, Mz, bM=0.0):
    """Kerr fits; black-bounce ansatz scales 1/tau by sqrt(1 - (b/M)^2/9) (static eikonal ratio)."""
    s = np.sqrt(1 - np.asarray(bM) ** 2 / 9)
    w220 = berti_np(B, "220", chi, "f") / Mz
    w330 = berti_np(B, "330", chi, "f") / Mz
    inv_tau = w220 / (2 * berti_np(B, "220", chi, "q")) * s
    q330 = berti_np(B, "330", chi, "q") / s
    return w220, inv_tau, w330, q330


def gw_noisy(B, chi, Mz, bM, snr, rng, amp330=0.25):
    """Assumed leading-order single-mode scalings: sigma_w/w = 1/(sqrt2 Q rho), sigma_tau/tau = 2/rho."""
    w220, inv_tau, w330, q330 = gw_clean(B, chi, Mz, bM)
    q220 = w220 / (2 * inv_tau)
    snr = np.asarray(snr, float)
    w220n = w220 * (1 + rng.standard_normal(np.shape(w220)) / (np.sqrt(2) * q220 * snr))
    tau = (1 / inv_tau) * (1 + rng.standard_normal(np.shape(w220)) * 2 / snr)
    w330n = w330 * (1 + rng.standard_normal(np.shape(w220)) / (np.sqrt(2) * q330 * snr * amp330))
    return w220n, 1 / tau, w330n


def gw_residual_np(B, w220, inv_tau, w330):
    P = inv_tau / w220
    R1 = w330 / w220
    Q = 0.5 / P
    u = (Q - B["220_q1"]) / B["220_q2"]
    with np.errstate(invalid="ignore", divide="ignore"):
        t = np.power(u, 1.0 / B["220_q3"])
        r1k = (B["330_f1"] + B["330_f2"] * np.power(t, B["330_f3"])) / (B["220_f1"] + B["220_f2"] * np.power(t, B["220_f3"]))
    return R1 - r1k, 1 - t, Q, R1


# --------------------------------------------------------------------------- frame generation (drifting + corrupted)
def corrupt(X, cols, rng, frac=0.02, kinds=("zero", "neg", "nan", "inf", "tiny")):
    n = len(X)
    idx = rng.choice(n, int(frac * n), replace=False)
    tags = np.array([""] * n, dtype=object)
    for i in idx:
        kind = kinds[rng.integers(len(kinds))]
        j = cols[rng.integers(len(cols))]
        X[i, j] = {"zero": 0.0, "neg": -abs(X[i, j]) - 1e-3, "nan": np.nan, "inf": np.inf, "tiny": 1e-20}[kind]
        tags[i] = kind
    return X, tags


def mri_frames(n, rng):
    R2 = rng.uniform(5, 25, n)
    Ga = reflect_walk(n, 1.0, 0.02, 0.5, 1.5, rng)
    Gb = reflect_walk(n, 1.0, 0.02, 0.5, 1.5, rng)
    b = reflect_walk(n, 1.0, 0.005, 0.75, 1.25, rng)
    rho = rng.uniform(0.6, 1.0, n)
    clean = mri_clean(R2, Ga, Gb, rho, b)
    snr = rng.uniform(15, 40, n)
    s = rician(clean, clean[:, 0] / 10 ** (snr / 20), rng)
    X = np.column_stack([s, np.tile(TE, (n, 1)), np.full(n, FLOOR)])
    X, tags = corrupt(X, [0, 1, 2, 3], rng)
    deg = rng.choice(n, n // 200, replace=False)            # degenerate protocol: TE_b -> TE_a
    X[deg, 6] = X[deg, 4] + 1e-5
    X[deg, 7] = 2 * X[deg, 6]
    return X, dict(R2=R2)


def ndt_frames(n, rng):
    beta = rng.uniform(3, 12, n)
    gamma = reflect_walk(n, 0.5, 0.01, 0.3, 0.7, rng)
    dT = reflect_walk(n, 150.0, 3.0, 0.0, 300.0, rng)
    y = ndt_noisy(ndt_clean(beta, gamma, dT), rng)
    y = np.abs(y)
    X = np.column_stack([y, np.full(n, NDT_FLOOR)])
    X, _ = corrupt(X, [0, 1, 2, 3], rng)
    return X, dict(beta=beta)


def gw_frames(n, rng, B):
    chi = rng.uniform(0.1, 0.9, n)
    Mz = reflect_walk(n, 80.0, 2.0, 20.0, 200.0, rng) * sm.M_SUN_S
    bM = np.where(rng.random(n) < 0.3, rng.uniform(0, 1, n), 0.0)
    snr = rng.uniform(30, 300, n)
    w220, inv_tau, w330 = gw_noisy(B, chi, Mz, bM, snr, rng)
    X = np.column_stack([w220, inv_tau, w330])
    X, _ = corrupt(X, [0, 1, 2], rng)
    low = rng.choice(n, n // 200, replace=False)            # Q below Schwarzschild / below q1
    X[low, 1] = X[low, 0] / (2 * rng.uniform(0.3, 2.0, len(low)))
    return X, dict(chi=chi)


# --------------------------------------------------------------------------- C differential test
def compile_harness():
    BUILD.mkdir(exist_ok=True)
    exe = BUILD / "differential_harness"
    cmd = ["gcc", *CFLAGS, "-I", str(HERE), str(HERE / "c" / "differential_harness.c"), "-lm", "-o", str(exe)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return exe, dict(command=" ".join(cmd[:len(CFLAGS) + 1]) + " ...", returncode=proc.returncode,
                     stderr=proc.stderr.strip(), gcc=subprocess.run(["gcc", "--version"], capture_output=True,
                                                                    text=True).stdout.splitlines()[0])


def run_c(exe, kernel, X, nout, reps=20):
    BUILD.mkdir(exist_ok=True)
    fin, fout = BUILD / f"{kernel}_in.bin", BUILD / f"{kernel}_out.bin"
    with open(fin, "wb") as f:
        f.write(struct.pack("<qq", *X.shape))
        f.write(np.ascontiguousarray(X, dtype="<f8").tobytes())
    proc = subprocess.run([str(exe), kernel, str(fin), str(fout), str(reps)], capture_output=True, text=True, check=True)
    out = np.fromfile(fout, dtype="<f8").reshape(len(X), nout)
    return out, json.loads(proc.stdout)


def ulp_diff(a, b):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    ia = a.view(np.int64)
    ib = b.view(np.int64)
    ia = np.where(ia < 0, np.int64(-(2 ** 63)) - ia, ia)
    ib = np.where(ib < 0, np.int64(-(2 ** 63)) - ib, ib)
    return np.abs(ia - ib)


def arb_bound_check(kernel_fn, rows, u, c_vals, out_idx=None):
    """Per-frame rigorous check |C - exact| <= 2*rad(running-error enclosure)."""
    exact_ops, fp_ops = sm.ArbOps(0.0), sm.ArbOps(u)
    worst_err, worst_bound, worst_ratio, violations, worst_rel = 0.0, 0.0, 0.0, 0, 0.0
    for row, cv in zip(rows, c_vals):
        ex = kernel_fn(exact_ops, row)
        en = kernel_fn(fp_ops, row)
        if out_idx is not None:
            ex, en = ex[out_idx], en[out_idx]
        bound = 2 * float(en.rad())
        err = abs(float((sm.flint.arb(float(cv)) - ex).mid())) if math.isfinite(cv) else math.inf
        worst_err = max(worst_err, err)
        mag = abs(float(ex.mid()))
        worst_rel = max(worst_rel, err / mag if mag > 0 else 0.0)
        worst_bound = max(worst_bound, bound)
        worst_ratio = max(worst_ratio, err / bound if bound > 0 else (0.0 if err == 0 else math.inf))
        violations += err > bound
    return dict(frames=len(rows), max_abs_error=worst_err, max_rel_error=worst_rel, max_rigorous_bound=worst_bound,
                max_error_over_bound=worst_ratio, violations=int(violations))


def differential(plan, exe, n_frames, arb_frames, rng):
    out = {}
    # ---- MRI
    X, _ = mri_frames(n_frames, rng)
    c64, t64 = run_c(exe, "mri64", X, 2)
    c32, t32 = run_c(exe, "mri32", X, 2)
    ref = np.array([sm.ref_mri(plan, r[:4], r[4:8], r[8]) for r in X])
    valid = ref[:, 1] != sm.EML_SYZ_ERR_DOMAIN
    valid &= ref[:, 1] != sm.EML_SYZ_ERR_POLE
    ok_idx = np.where(valid)[0][:arb_frames]
    out["mri"] = dict(
        frames=n_frames, flags_identical=bool(np.all(c64[:, 1] == ref[:, 1])),
        guard_counts={str(k): int(np.sum(ref[:, 1] == k)) for k in (0, 1, 2, 4)},
        nan_on_error=bool(np.all(np.isnan(c64[~valid, 0]))),
        bit_identical=int(np.sum(ulp_diff(c64[valid, 0], ref[valid, 0]) == 0)), valid=int(valid.sum()),
        max_ulp=int(ulp_diff(c64[valid, 0], ref[valid, 0]).max()),
        fp64_arb=arb_bound_check(lambda o, r: sm.arb_mri(o, plan, r[:4], r[4:8]), X[ok_idx], sm.U64, c64[ok_idx, 0]),
        fp32_flags_identical=bool(np.all(c32[:, 1] == ref[:, 1])),
        fp32_arb=arb_bound_check(lambda o, r: sm.arb_mri(o, plan, [float(np.float32(v)) for v in r[:4]],
                                                       [float(np.float32(v)) for v in r[4:8]]),
                                 X[ok_idx], sm.U32, c32[ok_idx, 0]),
        throughput=dict(fp64=t64, fp32=t32))
    # ---- NDT
    X, _ = ndt_frames(n_frames, rng)
    c64, t64 = run_c(exe, "ndt64", X, 2)
    c32, t32 = run_c(exe, "ndt32", X, 2)
    ref = np.array([sm.ref_ndt(plan, r[:4], r[4]) for r in X])
    valid = (ref[:, 1] == 0)
    ok_idx = np.where(valid)[0][:arb_frames]
    out["ndt"] = dict(
        frames=n_frames, flags_identical=bool(np.all(c64[:, 1] == ref[:, 1])),
        guard_counts={str(k): int(np.sum(ref[:, 1] == k)) for k in (0, 1, 2, 4)},
        nan_on_error=bool(np.all(np.isnan(c64[~valid, 0]))),
        bit_identical=int(np.sum(ulp_diff(c64[valid, 0], ref[valid, 0]) == 0)), valid=int(valid.sum()),
        max_ulp=int(ulp_diff(c64[valid, 0], ref[valid, 0]).max()),
        fp64_arb=arb_bound_check(lambda o, r: sm.arb_ndt(o, plan, r[:4]), X[ok_idx], sm.U64, c64[ok_idx, 0]),
        fp32_flags_identical=bool(np.all(c32[:, 1] == ref[:, 1])),
        fp32_arb=arb_bound_check(lambda o, r: sm.arb_ndt(o, plan, [float(np.float32(v)) for v in r[:4]]),
                                 X[ok_idx], sm.U32, c32[ok_idx, 0]),
        throughput=dict(fp64=t64, fp32=t32))
    # ---- GW
    B = plan["gw"]["berti"]
    X, _ = gw_frames(n_frames, rng, B)
    c64, t64 = run_c(exe, "gw64", X, 5)
    ref = np.array([list(v) + [f] for v, f in (sm.ref_gw(plan, *r) for r in X)])
    valid = ref[:, 4] == 0
    ok_idx = np.where(valid)[0][:arb_frames]
    both_nan = np.isnan(c64[:, :4]) & np.isnan(ref[:, :4])
    same = (c64[:, :4] == ref[:, :4]) | both_nan
    out["gw"] = dict(
        frames=n_frames, flags_identical=bool(np.all(c64[:, 4] == ref[:, 4])),
        guard_counts={str(k): int(np.sum(ref[:, 4] == k)) for k in (0, 1, 2, 4, 6)},
        nan_on_error=bool(np.all(np.isnan(c64[(ref[:, 4].astype(int) & 3) != 0, 2]))),
        bit_identical_all_outputs=int(np.sum(np.all(same, axis=1))), valid=int(valid.sum()),
        max_ulp=int(max(ulp_diff(c64[valid, j], ref[valid, j]).max() for j in range(4))),
        fp64_arb_residual=arb_bound_check(lambda o, r: sm.arb_gw(o, plan, *r), X[ok_idx], sm.U64, c64[ok_idx, 3], 3),
        fp64_arb_chi=arb_bound_check(lambda o, r: sm.arb_gw(o, plan, *r), X[ok_idx], sm.U64, c64[ok_idx, 2], 2),
        throughput=dict(fp64=t64))
    return out


def box_bound_validation(plan, exe, rng, n=5000):
    """Noise-free in-box frames: C error versus the a-priori whole-box rounding bounds."""
    model = sm.mri_model()
    res = {}
    R2, Ga, Gb = rng.uniform(5, 25, n), rng.uniform(0.5, 1.5, n), rng.uniform(0.5, 1.5, n)
    rho, b = rng.uniform(0.6, 1.0, n), rng.uniform(0.75, 1.25, n)
    X = np.column_stack([mri_clean(R2, Ga, Gb, rho, b), np.tile(TE, (n, 1)), np.full(n, FLOOR)])
    c64, _ = run_c(exe, "mri64", X, 2, reps=0)
    c32, _ = run_c(exe, "mri32", X, 2, reps=0)
    for tag, cv, u, conv in (("fp64", c64, sm.U64, float), ("fp32", c32, sm.U32, lambda v: float(np.float32(v)))):
        bound = sm.mri_box_fp_bound(model, plan, u)
        ex = sm.ArbOps(0.0)
        errs = [abs(float((sm.flint.arb(float(c)) - sm.arb_mri(ex, plan, [conv(v) for v in r[:4]],
                                                                [conv(v) for v in r[4:8]])).mid()))
                for r, c in zip(X[:1000], cv[:1000, 0])]
        res[f"mri_{tag}"] = dict(bound, frames_checked=1000, max_observed=max(errs),
                                 within=bool(max(errs) <= bound["abs_bound_R2"]))
    beta, gamma, dT = rng.uniform(3, 12, n), rng.uniform(0.3, 0.7, n), rng.uniform(0, 300, n)
    X = np.column_stack([ndt_clean(beta, gamma, dT), np.full(n, 0.0)])
    c64, _ = run_c(exe, "ndt64", X, 2, reps=0)
    c32, _ = run_c(exe, "ndt32", X, 2, reps=0)
    for tag, cv, u, conv in (("fp64", c64, sm.U64, float), ("fp32", c32, sm.U32, lambda v: float(np.float32(v)))):
        bound = sm.ndt_box_fp_bound(plan, u)
        ex = sm.ArbOps(0.0)
        rel = []
        for r, c in zip(X[:1000], cv[:1000, 0]):
            e = sm.arb_ndt(ex, plan, [conv(v) for v in r[:4]])
            rel.append(abs(float(((sm.flint.arb(float(c)) - e) / e).mid())))
        # the bound covers rounding of the formula given the (rounded) inputs; K's own rounding included
        res[f"ndt_{tag}"] = dict(bound, frames_checked=1000, max_observed_rel=max(rel),
                                 within=bool(max(rel) <= bound["rel_bound"]))
    return res


# --------------------------------------------------------------------------- vertical 1: MRI
def mri_estimators(s, Ga, Gb, rho, b, sigma, te=TE):
    L = np.log(np.maximum(s, 1e-300))
    syz = (L[:, 1] + L[:, 2] - L[:, 0] - L[:, 3]) / (te[2] - te[0])
    naive_train = (L[:, 0] - L[:, 1]) / te[0]                 # assumes perfect refocusing
    naive_cross = (L[:, 0] - L[:, 2]) / (te[2] - te[0])       # assumes G_a == G_b
    sn = np.sin(np.pi * b / 2)
    p = np.array([1, 2, 1, 2])
    G = np.column_stack([Ga, Ga, Gb, Gb])
    amp0 = G * rho[:, None] * sn[:, None] ** (1 + 2 * p)
    r2m = -(L - np.log(amp0)) / te
    w = (s ** 2) * te ** 2 / (sigma[:, None] ** 2)       # inverse variance of each single-echo estimate
    oracle = np.sum(w * r2m, axis=1) / np.sum(w, axis=1)
    return dict(syzygy=syz, naive_within_train=naive_train, naive_cross_scan=naive_cross, oracle_known_nuisance=oracle)


def mri_crlb(clean, sigma, b, te=TE):
    """High-SNR CRLB of R2 with every nuisance unknown (log-domain linear model).

    log s_m = -TE_m R2 + log g_scan(m) + p_m log kappa, var(log s_m) = sigma^2 / s_m^2.
    Unknowns (R2, log g_a, log g_b, log kappa): with four channels H is square, so the
    CRLB equals the delta-method variance of the syzygy estimator.
    """
    p = np.array([1, 2, 1, 2])
    H = np.column_stack([-te, [1, 1, 0, 0], [0, 0, 1, 1], p]).astype(float)
    W = clean ** 2 / sigma[:, None] ** 2
    F = np.einsum("mi,nm,mj->nij", H, W, H)
    crlb = np.linalg.inv(F)[:, 0, 0]
    c = np.array([-1.0, 1.0, 1.0, -1.0])
    syz = np.sum(c ** 2 / W, axis=1) / (te[2] - te[0]) ** 2
    return crlb, syz


def mri_protocol_search(snr0_db=30.0):
    """Choose (TE_a, TE_b) minimising the mean CRLB relative std over R2 in [5, 25] /s.

    SNR is defined on the TE = 0 amplitude with nominal gains and kappa = 1.
    """
    R2 = np.linspace(5, 25, 21)
    sigma = 10 ** (-snr0_db / 20)

    def score(tea, teb):
        te = np.array([tea, 2 * tea, teb, 2 * teb])
        clean = np.exp(-np.outer(R2, te))
        crlb, _ = mri_crlb(clean, np.full(len(R2), sigma), None, te)
        return float(np.mean(np.sqrt(crlb) / R2))
    grid = [(a, bb) for a in np.arange(0.010, 0.0401, 0.0025) for bb in np.arange(a + 0.005, 0.1501, 0.0025)]
    scores = [score(a, bb) for a, bb in grid]
    k = int(np.argmin(scores))
    ref = score(0.02, 0.06)
    return dict(snr_at_te0_db=snr0_db, grid_points=len(grid), constraint="TE_a >= 10 ms",
                best_TE_a_ms=round(grid[k][0] * 1000, 2), best_TE_b_ms=round(grid[k][1] * 1000, 2),
                best_mean_rel_std=scores[k], reference_TE_a_ms=20.0, reference_TE_b_ms=60.0,
                reference_mean_rel_std=ref, std_improvement_factor=ref / scores[k]), np.array(
                    [grid[k][0], 2 * grid[k][0], grid[k][1], 2 * grid[k][1]])


def bench_mri(rng, n=20000):
    snr_grid = [5, 10, 15, 20, 25, 30, 35, 40]
    curve = []
    for snr in snr_grid:
        R2 = rng.uniform(5, 25, n)
        Ga, Gb = rng.uniform(0.5, 1.5, n), rng.uniform(0.5, 1.5, n)
        rho, b = rng.uniform(0.6, 1.0, n), rng.uniform(0.75, 1.25, n)
        clean = mri_clean(R2, Ga, Gb, rho, b)
        sigma = clean[:, 0] / 10 ** (snr / 20)
        s = rician(clean, sigma, rng)
        est = mri_estimators(s, Ga, Gb, rho, b, sigma)
        row = dict(snr_db=snr)
        for k, v in est.items():
            rel = (v - R2) / R2
            row[k] = dict(mean_rel_bias=float(np.mean(rel)), rel_rmse=float(np.sqrt(np.mean(rel ** 2))),
                          rel_std=float(np.std(rel)))
        row["variance_inflation_vs_oracle"] = float(np.var(est["syzygy"] - R2) / np.var(est["oracle_known_nuisance"] - R2))
        crlb, syz_delta = mri_crlb(clean, sigma, b)
        row["crlb_unknown_nuisance_rel_std_median"] = float(np.median(np.sqrt(crlb) / R2))
        row["syzygy_delta_var_over_crlb_max_dev"] = float(np.max(np.abs(syz_delta / crlb - 1)))
        row["mc_mse_over_crlb"] = float(np.mean((est["syzygy"] - R2) ** 2) / np.mean(crlb))
        row["smallest_echo_snr_db_median"] = float(np.median(20 * np.log10(clean[:, 3] / sigma)))
        curve.append(row)
    # echo-smallness: noise amplification as the 4th echo sinks into the noise (SNR 25 dB on A1)
    small = []
    for R2v in [5, 10, 15, 20, 25, 30, 40, 50, 60]:
        R2 = np.full(n, float(R2v))
        Ga, Gb = rng.uniform(0.5, 1.5, n), rng.uniform(0.5, 1.5, n)
        rho, b = rng.uniform(0.6, 1.0, n), rng.uniform(0.75, 1.25, n)
        clean = mri_clean(R2, Ga, Gb, rho, b)
        sigma = clean[:, 0] / 10 ** (25 / 20)
        s = rician(clean, sigma, rng)
        est = mri_estimators(s, Ga, Gb, rho, b, sigma)
        rel = (est["syzygy"] - R2) / R2
        small.append(dict(R2=R2v, T2_ms=1000.0 / R2v, B2_echo_snr_db_median=float(np.median(20 * np.log10(clean[:, 3] / sigma))),
                          syzygy_rel_bias=float(np.mean(rel)), syzygy_rel_std=float(np.std(rel)),
                          variance_inflation_vs_oracle=float(np.var(est["syzygy"] - R2) / np.var(est["oracle_known_nuisance"] - R2))))
    # drift sensitivity at 40 dB: bias against the nuisance that each naive estimator ignores
    R2 = np.full(n, 12.5)
    Ga, Gb = np.ones(n), rng.uniform(0.5, 1.5, n)
    rho, b = np.full(n, 0.8), rng.uniform(0.75, 1.25, n)
    clean = mri_clean(R2, Ga, Gb, rho, b)
    sigma = clean[:, 0] / 10 ** (40 / 20)
    est = mri_estimators(rician(clean, sigma, rng), Ga, Gb, rho, b, sigma)
    drift = {k: dict(rel_rmse=float(np.sqrt(np.mean(((v - R2) / R2) ** 2))),
                     corr_with_gain_ratio=float(np.corrcoef(v, np.log(Gb / Ga))[0, 1]),
                     corr_with_log_kappa=float(np.corrcoef(v, 2 * np.log(np.sin(np.pi * b / 2)))[0, 1]))
             for k, v in est.items()}
    proto, te_best = mri_protocol_search()
    val = {}
    for tag, te in (("reference", TE), ("optimized", te_best)):
        R2 = rng.uniform(5, 25, n)
        Ga, Gb = rng.uniform(0.5, 1.5, n), rng.uniform(0.5, 1.5, n)
        rho, b = rng.uniform(0.6, 1.0, n), rng.uniform(0.75, 1.25, n)
        clean = mri_clean(R2, Ga, Gb, rho, b, te)
        sigma = Ga * rho * np.sin(np.pi * b / 2) * 10 ** (-30 / 20)      # 30 dB at TE = 0
        s = rician(clean, sigma, rng)
        L = np.log(s)
        est = (L[:, 1] + L[:, 2] - L[:, 0] - L[:, 3]) / (te[2] - te[0])
        rel = (est - R2) / R2
        val[tag] = dict(TE_ms=[round(v * 1000, 2) for v in te], mc_rel_rmse=float(np.sqrt(np.mean(rel ** 2))),
                        mc_rel_bias=float(np.mean(rel)))
    proto["monte_carlo_validation_snr30_at_te0"] = val
    return dict(model="two-scan two-echo SE, first-order refocusing (no EPG); Rician magnitude noise",
                protocol_optimization=proto,
                protocol_s=dict(TE_a=0.02, TE_b=0.06), snr_curve=curve, echo_smallness_snr25=small,
                drift_sensitivity_snr40=drift)


# --------------------------------------------------------------------------- vertical 2: NDT
def auc(neg, pos):
    allv = np.concatenate([neg, pos])
    ranks = np.empty(len(allv))
    order = np.argsort(allv, kind="mergesort")
    ranks[order] = np.arange(1, len(allv) + 1)
    rp = ranks[len(neg):].sum()
    return float((rp - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def far_at_pod(neg, pos, pod=0.9):
    thr = np.quantile(pos, 1 - pod)
    return float(np.mean(neg >= thr))


def bench_ndt(plan, rng, n=20000, damage=0.25):
    out = []
    for drift in [0.0, 0.1, 0.2, 0.4]:
        rowset = {}
        beta_h = 5.0 * np.exp(0.03 * rng.standard_normal(n))
        beta_d = 5.0 * (1 + damage) * np.exp(0.03 * rng.standard_normal(n))
        scores = {}
        for tag, beta in (("healthy", beta_h), ("damaged", beta_d)):
            gamma = 0.5 * (1 + rng.uniform(-drift, drift, n))
            dT = rng.uniform(0, 300, n)
            y = ndt_noisy(ndt_clean(beta, gamma, dT), rng)
            y = np.abs(y)
            syz = plan["ndt"]["K"] * y[:, 1] / (y[:, 0] * np.sqrt(y[:, 3]) * y[:, 2] ** 2)
            scores[tag] = dict(syzygy=syz, conventional_A2_over_A1sq=y[:, 1] / y[:, 0] ** 2, raw_A2=y[:, 1])
            if tag == "healthy":
                rowset["syzygy_beta_rel_err_median"] = float(np.median(np.abs(syz / beta - 1)))
                rowset["syzygy_beta_rel_err_p99"] = float(np.quantile(np.abs(syz / beta - 1), 0.99))
        for k in scores["healthy"]:
            neg, pos = scores["healthy"][k], scores["damaged"][k]
            rowset[k] = dict(auc=auc(neg, pos), far_at_pod90=far_at_pod(neg, pos))
        out.append(dict(couplant_drift_pm=drift, temperature_dT_K=[0, 300], **rowset))
    return dict(model="through-transmission harmonic UT, shared couplant gamma, linear-in-f attenuation, "
                      "c(T) = 5920 - 0.55 dT m/s, alpha0(T) = 0.4 (1 + 0.004 dT) Np/(m MHz)",
                population=dict(healthy_beta="5 * LogNormal(0, 0.03)", damaged_beta=f"5 * {1 + damage} * LogNormal(0, 0.03)"),
                noise=dict(fundamental_snr_db=50, harmonic_snr_db=30, tof_jitter_ns=0.5), roc_vs_drift=out,
                not_modeled="eddy-current channel; independent transmit/receive couplants; pulse-echo free-surface harmonic cancellation")


# --------------------------------------------------------------------------- vertical 3: GW ringdown
def bench_gw(plan, rng, n=20000):
    B = plan["gw"]["berti"]
    # invariance under M_z and D_L (noise free)
    chi = rng.uniform(0.1, 0.9, 64)
    spread = 0.0
    kerr_zero = 0.0
    for c in chi:
        Mz = np.geomspace(20, 200, 32) * sm.M_SUN_S
        w220, inv_tau, w330, _ = gw_clean(B, np.full(32, c), Mz)
        res, chi_hat, Q, R1 = gw_residual_np(B, w220, inv_tau, w330)
        spread = max(spread, float(np.ptp(Q) / Q.mean()), float(np.ptp(R1) / R1.mean()))
        kerr_zero = max(kerr_zero, float(np.max(np.abs(res))), float(np.max(np.abs(chi_hat - c))))
    signal = []
    for bM in [0.25, 0.5, 0.75, 1.0]:
        chis = np.linspace(0.1, 0.9, 9)
        w220, inv_tau, w330, _ = gw_clean(B, chis, np.full(9, 60 * sm.M_SUN_S), bM)
        res, chi_hat, Q, R1 = gw_residual_np(B, w220, inv_tau, w330)
        signal.append(dict(b_over_M=bM, Q_shift_pct=float((1 / np.sqrt(1 - bM ** 2 / 9) - 1) * 100),
                           residual_noise_free=[float(v) for v in res], chi_bias=[float(v) for v in chi_hat - chis]))
    power = []
    for snr in [30, 100, 300, 1000, 3000]:
        chi = rng.uniform(0.1, 0.9, n)
        Mz = rng.uniform(20, 200, n) * sm.M_SUN_S
        null, _, _, _ = gw_residual_np(B, *gw_noisy(B, chi, Mz, 0.0, snr, rng))
        null = null[np.isfinite(null)]
        thr = np.quantile(np.abs(null), 0.95)
        row = dict(ringdown_snr=snr, null_finite_frac=float(len(null) / n), threshold_abs_residual=float(thr))
        for bM in [0.25, 0.5, 0.75, 1.0]:
            alt, _, _, _ = gw_residual_np(B, *gw_noisy(B, chi, Mz, bM, snr, rng))
            alt = np.where(np.isfinite(alt), alt, np.inf)
            row[f"power_b{bM}"] = float(np.mean(np.abs(alt) > thr))
        power.append(row)
    return dict(model="Berti-Cardoso-Will (2006) Kerr QNM fits; black-bounce = static Simpson-Visser eikonal "
                      "ansatz (omega_R unchanged, omega_I x sqrt(1-(b/M)^2/9)) applied to the rotating remnant",
                invariance=dict(max_rel_spread_Q_R1_over_Mz_10x=spread, kerr_noise_free_max_abs_residual_or_chi_error=kerr_zero,
                                distance_dependence="D_L enters only the amplitude channel; mined coefficient on it is 0"),
                black_bounce_signal=signal, power_at_far5=power,
                noise_model="assumed leading-order single-mode scalings sigma_w/w = 1/(sqrt2 Q rho), "
                            "sigma_tau/tau = 2/rho, rho_330 = 0.25 rho; not a Bayesian PE")


# --------------------------------------------------------------------------- hardware profile
def hardware_profile(plan, diff, mri, ndt):
    TEa, TEb = 0.02, 0.06
    # MRI voxel-domain echo dynamic range over the box: A1 max / B2 min
    corner = np.array(np.meshgrid([5, 25], [0.5, 1.5], [0.5, 1.5], [0.6, 1.0], [0.75, 1.0, 1.25])).reshape(5, -1)
    amps = mri_clean(*corner)
    echo_dr = 20 * np.log10(amps.max() / amps[:, 3].min())
    kspace_gain = 10 * np.log10(128 * 128)
    snr_target = 40.0
    headroom = 6.0
    larmor = 42.577478 * 0.064
    fs = 20.0
    proc_gain = 10 * np.log10(fs * 1e6 / 2 / 50e3)
    adc_margin = 10.0
    dr_adc = snr_target + kspace_gain + headroom + adc_margin - proc_gain
    enob_mri = (dr_adc - 1.76) / 6.02
    ns_mri = diff["mri"]["throughput"]["fp64"]["ns_per_frame"]
    sum_c_mri = sum(abs(c) for c in plan["mri"]["coeffs"])
    dS_ok = 0.02 * 10.0 * (TEb - TEa)
    conf_mri_db = dS_ok / sum_c_mri * 20 / math.log(10)
    # NDT
    g = np.linspace(0.3, 0.7, 5)
    grid = np.array(np.meshgrid([3, 12], g, [0, 300])).reshape(3, -1)
    y = ndt_clean(*grid)
    harm_db = 20 * np.log10(y[:, 1] / y[:, 0])
    t_min = (NDT["x"] / NDT["c0"])
    sum_c_ndt = float(sum(abs(float(e)) for e in plan["ndt"]["exponents"]))
    conf_ndt_db = 0.05 / sum_c_ndt * 20 / math.log(10)
    ns_ndt = diff["ndt"]["throughput"]["fp64"]["ns_per_frame"]
    ns_gw = diff["gw"]["throughput"]["fp64"]["ns_per_frame"]
    return {
        "grade": "DESIGN_ESTIMATE: numbers marked 'derived' are computed from the forward models and the measured C "
                 "kernels; numbers marked 'assumption' are engineering targets, not measurements",
        "architecture_thesis": {
            "proposal": "Proposal C: Mixed-Signal Analog Syzygy Pre-Filter + Digital Interval Guard DSP",
            "idea": "log-linear syzygies S = sum c_m log y_m map onto log-amplifier outputs summed by a resistor network; "
                    "a digital guard DSP checks the pole/domain conditions and the a-priori rounding bounds per frame",
            "verdict_from_this_round": {
                "mri": f"NOT RECOMMENDED for the analog log stage: a 2% R2 error at R2=10/s needs <= {conf_mri_db:.4f} dB "
                       "log conformance per channel (derived); commercial demodulating log amps are typically specified "
                       "at roughly +-0.1 to +-1 dB (assumption, datasheet range, not measured). Use ADC + digital log.",
                "ndt": f"MARGINAL: 5% beta error needs <= {conf_ndt_db:.3f} dB conformance per channel (derived); only "
                       "the best log amps approach this. Analog stage recommended for fundamental notch / dynamic-range "
                       "compression only; syzygy evaluated digitally.",
                "gw": "NOT APPLICABLE: ringdown observables come from strain-data parameter estimation, not an analog front-end.",
                "digital_guard_dsp": "RECOMMENDED: guards and per-frame bounds cost a few compares; kernel latency below.",
            },
        },
        "mri_low_field": {
            "field_T": 0.064, "larmor_MHz": round(larmor, 4),
            "echo_span_dB_informational": {"value": round(float(echo_dr), 2), "source": "derived (box corners, A1max/B2min); "
                                           "sets the smallest echo's SNR, not the ADC full scale"},
            "voxel_snr_target_dB": {"value": snr_target, "source": "assumption (top of benchmarked range)"},
            "kspace_coherent_gain_dB": {"value": round(kspace_gain, 2), "source": "derived (128x128 2D, peak-to-noise gain sqrt(N))"},
            "adc_sampling_MSPS": {"value": fs, "source": "assumption (direct RF sampling, >= 7x Larmor)"},
            "decimation_processing_gain_dB": {"value": round(proc_gain, 2), "source": "derived (20 MSPS -> 50 kHz readout BW)"},
            "adc_dynamic_range_dB": {"value": round(float(dr_adc), 2), "source": "derived = A1 voxel SNR + k-space gain + 6 dB headroom "
                                     "+ 10 dB ADC-below-thermal margin - processing gain"},
            "adc_enob_bits": {"value": round(float(enob_mri), 2), "source": "derived (DR - 1.76)/6.02"},
            "lna_noise_figure_dB": {"value": 0.5, "source": "assumption (preamp-noise-limited regime at 64 mT)"},
            "kernel_ns_per_voxel_fp64": {"value": ns_mri, "source": "measured (C harness, includes dispatch)"},
            "latency_128x128x32_ms": {"value": round(ns_mri * 128 * 128 * 32 / 1e6, 3), "source": "derived, single core"},
            "log_conformance_needed_dB_per_channel_for_2pct_R2": {"value": round(conf_mri_db, 5), "source": "derived"},
        },
        "ndt_harmonic_ut": {
            "frequencies_MHz": [5.0, 10.0],
            "harmonic_to_fundamental_dB_range": {"value": [round(float(harm_db.min()), 2), round(float(harm_db.max()), 2)], "source": "derived (box grid)"},
            "harmonic_snr_target_dB": {"value": 30, "source": "assumption (benchmark setting)"},
            "adc_dynamic_range_dB_without_notch": {"value": round(float(-harm_db.min() + 30 + 6), 2), "source": "derived"},
            "adc_dynamic_range_dB_with_40dB_fundamental_notch": {"value": round(float(-harm_db.min() + 30 + 6 - 40), 2), "source": "derived"},
            "adc_enob_bits_with_notch": {"value": round(float((-harm_db.min() + 36 - 40 - 1.76) / 6.02), 2), "source": "derived"},
            "adc_sampling_MSPS": {"value": 100, "source": "assumption (5x oversampling of the 10 MHz content)"},
            "tof_resolution_ns_for_1pct_beta": {"value": round(0.005 * t_min * 1e9, 2), "source": "derived (dbeta/beta = 2 dt/t)"},
            "lna_noise_figure_dB": {"value": 3.0, "source": "assumption (typical UT pulser-receiver class)"},
            "kernel_ns_per_ascan_fp64": {"value": ns_ndt, "source": "measured (C harness)"},
            "log_conformance_needed_dB_per_channel_for_5pct_beta": {"value": round(conf_ndt_db, 4), "source": "derived"},
        },
        "gw_ringdown": {
            "input": "QNM frequency and damping estimates from strain data (e.g. 16384 Hz detector streams)",
            "analog_front_end": "not applicable",
            "kernel_ns_per_event_fp64": {"value": ns_gw, "source": "measured (C harness)"},
        },
    }


# --------------------------------------------------------------------------- driver
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="smaller frame counts for CI")
    args = ap.parse_args(argv)
    n_frames = 5000 if args.quick else FRAMES
    arb_frames = 2000 if args.quick else 20000
    n_bench = 4000 if args.quick else 20000
    rng = np.random.default_rng(20261213)
    t0 = time.time()
    mined = sm.mine_all()
    plan = sm.plan_from_mining(mined)
    sm.emit_header(plan, HERE / "eml_syzygy_sensor.h")
    t_mine = time.time() - t0
    if shutil.which("gcc") is None:
        raise SystemExit("gcc not found")
    exe, comp = compile_harness()
    if comp["returncode"] != 0:
        raise SystemExit(f"gcc failed: {comp['stderr']}")
    diff = differential(plan, exe, n_frames, arb_frames, rng)
    boxb = box_bound_validation(plan, exe, rng)
    mri = bench_mri(rng, n_bench)
    ndt = bench_ndt(plan, rng, n_bench)
    gw = bench_gw(plan, rng, n_bench)
    hw = hardware_profile(plan, diff, mri, ndt)
    checks = {
        "symbolic_dS_dnu_zero_all": all(all(s["symbolic_dS_dnu_zero"].values()) for v in mined.values() if "syzygies" in v for s in v["syzygies"]),
        "arb_point_and_drift_certified_all": all(all(a.get("point_certified", a.get("certified")) for a in s["arb"].values())
                                                 for v in mined.values() for s in v["syzygies"]),
        "svd_gap_agrees_all": all(v["svd"]["agrees"] for v in mined.values()),
        "lattice_inside_nullspace_all": all(v["lattice"]["all_inside_exact_nullspace"] for v in mined.values()),
        "dagn_crosscheck_all": all(s["dagn"].get("available") and s["dagn"]["max_rel_dev_vs_numpy"] < 1e-12
                                   for v in mined.values() for s in v["syzygies"]),
        "gcc_werror_compiled": comp["returncode"] == 0,
        "c_flags_identical_all": all(diff[k]["flags_identical"] for k in ("mri", "ndt", "gw")),
        "c_within_arb_bounds_all": all(diff["mri"][k]["violations"] == 0 for k in ("fp64_arb", "fp32_arb"))
        and all(diff["ndt"][k]["violations"] == 0 for k in ("fp64_arb", "fp32_arb"))
        and diff["gw"]["fp64_arb_residual"]["violations"] == 0 and diff["gw"]["fp64_arb_chi"]["violations"] == 0,
        "box_bounds_hold_all": all(v["within"] for v in boxb.values()),
    }
    report = dict(
        product="eml-syzygy-sensor", version="0.1.0",
        trust_boundary="evidence first, claims second (../../TRUST_BOUNDARY.md)",
        grades={
            "syzygy_identities": "SYMBOLIC_EXACT_SYMPY (CAS, not Lean) + CERTIFIED_ARB_256B on 64 point balls and 64 finite-drift pairs per syzygy",
            "box_enclosures": "ARB_256B necessary condition only (enclosures contain 0 on every adaptive cell)",
            "fp_error_bounds": "CERTIFIED_ARB_256B per frame under the standard rounding model with libm log/pow <= 1 ulp (assumption)",
            "physics_benchmarks": "SYNTHETIC_FORWARD_MODEL_BENCHMARK (no measured scanner, specimen, or detector data)",
            "kerr_qnm": "EMPIRICAL_FIT (Berti-Cardoso-Will 2006, few-percent accuracy)",
        },
        environment=dict(python=platform.python_version(), platform=platform.platform(), frames=n_frames,
                         arb_frames=arb_frames, mining_seconds=round(t_mine, 2), total_seconds=None),
        checks=checks, mining=mined, kernel_plan=plan, compile=comp, differential=diff,
        box_fp_bounds=boxb, verticals=dict(mri=mri, ndt=ndt, gw=gw))
    report["environment"]["total_seconds"] = round(time.time() - t0, 2)
    (HERE / "syzygy_sensor_report.json").write_text(json.dumps(jsonable(report), indent=1))
    (HERE / "hardware_profile.json").write_text(json.dumps(jsonable(hw), indent=1))
    print(json.dumps(jsonable(checks), indent=1))
    print(f"total {report['environment']['total_seconds']} s")
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())

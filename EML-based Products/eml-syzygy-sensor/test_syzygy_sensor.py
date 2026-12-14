"""Tests for eml-syzygy-sensor: symbolic invariance, Arb certification, C99 accuracy, guards, robustness."""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import benchmark_syzygy_sensors as bench  # noqa: E402
import syzygy_miner as sm  # noqa: E402

needs_gcc = pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not installed")


@pytest.fixture(scope="module")
def mined():
    return sm.mine_all()


@pytest.fixture(scope="module")
def plan(mined):
    return sm.plan_from_mining(mined)


@pytest.fixture(scope="module")
def exe(plan, tmp_path_factory):
    if shutil.which("gcc") is None:
        pytest.skip("gcc not installed")
    sm.emit_header(plan, HERE / "eml_syzygy_sensor.h")
    path, comp = bench.compile_harness()
    assert comp["returncode"] == 0, comp["stderr"]
    return path


# ---------------------------------------------------------------- symbolic / exact mining
def test_symbolic_dS_dnu_identically_zero(mined):
    for key, res in mined.items():
        assert res["syzygies"], key
        for syz in res["syzygies"]:
            assert all(syz["symbolic_dS_dnu_zero"].values()), (key, syz["symbolic_dS_dnu_zero"])
            assert syz["nontrivial"], key                      # dS/dtarget is not identically zero
            assert syz["exact_rational_cancellation"], key


def test_exact_nullspace_agrees_with_svd_gap_and_lattice(mined):
    expected = {"mri": 1, "ndt": 1, "gw": 2}
    for key, res in mined.items():
        assert res["nullity"] == expected[key]
        assert res["svd"]["agrees"] and res["svd"]["gap_ratio"] > 1e10, res["svd"]
        assert res["lattice"]["invariant_monomials"] > 0
        assert res["lattice"]["all_inside_exact_nullspace"]


def test_mri_syzygy_cancels_gain_drift_and_b1(mined):
    syz = mined["mri"]["syzygies"][0]
    assert syz["coefficients"] == ["-1", "1", "1", "-1"]
    cal = mined["mri"]["calibration"]
    assert sp.simplify(sp.sympify(cal["denominator"]) - sp.sympify("TE_b - TE_a")) == 0
    assert cal["residual_after_linear_map"] == "0"            # S == (TE_b - TE_a) * R2 exactly


def test_ndt_half_exponent_syzygy_and_exact_calibration(mined):
    syz = mined["ndt"]["syzygies"][0]
    assert syz["coefficients"] == ["-1", "1", "-2", "-1/2"]
    K = sp.sympify(mined["ndt"]["calibration"]["K_exact"])
    assert sp.simplify(K - 1 / (62500000000 * sp.pi ** 2)) == 0
    ball = sm.arb_eval(K, {})
    assert float(ball.rad()) < 1e-80 and abs(float(ball.mid()) - mined["ndt"]["calibration"]["K_double"]) < 1e-27


def test_gw_invariants_are_mass_and_distance_free(mined):
    gw = mined["gw"]
    assert gw["preferred_basis"]["each_in_nullspace"] and gw["preferred_basis"]["spans_full_nullspace"]
    for syz in gw["syzygies"]:
        assert syz["coefficients"][3] == "0"                    # amplitude (the only D_L channel) never enters
    eik = gw["black_bounce_eikonal"]
    b, M = sp.symbols("b M", positive=True)
    assert sp.sympify(eik["omega_ratio"]) == 1
    assert sp.simplify(sp.sympify(eik["lyapunov_sq_ratio"], locals={"b": b, "M": M}) - (1 - b ** 2 / (9 * M ** 2))) == 0


# ---------------------------------------------------------------- Arb / DagArenaN
def test_arb_256bit_certification(mined):
    for key, res in mined.items():
        for syz in res["syzygies"]:
            for name, rep in syz["arb"].items():
                if name == "finite_drift":
                    assert rep["certified"] and rep["max_abs_enclosure"] < 1e-60, (key, rep)
                else:
                    assert rep["point_certified"], (key, name, rep)
                    assert rep["box_all_finite"] and rep["box_all_contain_zero"], (key, name, rep)


def test_dagn_log_eml_crosscheck(mined):
    for key, res in mined.items():
        for syz in res["syzygies"]:
            d = syz["dagn"]
            if not d.get("available"):
                pytest.skip(f"native DagArenaN unavailable: {d.get('reason')}")
            assert d["max_rel_dev_vs_numpy"] < 1e-12, (key, d)
            assert d["max_rel_spread_under_nuisance_drift"] < 1e-12, (key, d)


# ---------------------------------------------------------------- C99
@needs_gcc
def test_header_is_deterministic_and_compiles_with_werror(plan, tmp_path):
    out = sm.emit_header(plan, tmp_path / "eml_syzygy_sensor.h")
    assert Path(out).read_text() == (HERE / "eml_syzygy_sensor.h").read_text()
    src = tmp_path / "t.c"
    src.write_text('#include "eml_syzygy_sensor.h"\nint main(void){double r;const double s[4]={1,.5,.4,.1},'
                   'te[4]={.02,.04,.06,.12};return eml_mri_r2_syzygy(s,te,0.0,&r)==EML_SYZ_OK?0:1;}\n')
    proc = subprocess.run(["gcc", *bench.CFLAGS, "-I", str(tmp_path), str(src), "-lm", "-o", str(tmp_path / "t")],
                          capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    assert subprocess.run([str(tmp_path / "t")]).returncode == 0


@needs_gcc
def test_c99_bit_accuracy_differential(plan, exe):
    rng = np.random.default_rng(1)
    diff = bench.differential(plan, exe, 3000, 400, rng)
    for key in ("mri", "ndt", "gw"):
        d = diff[key]
        assert d["flags_identical"], key
        assert d["nan_on_error"], key
        assert d["max_ulp"] <= 1, (key, d["max_ulp"])
        for k, v in d.items():
            if "arb" in k:
                assert v["violations"] == 0, (key, k, v)
    assert diff["mri"]["fp32_flags_identical"] and diff["ndt"]["fp32_flags_identical"]


@needs_gcc
def test_box_wide_rounding_bounds_hold(plan, exe):
    res = bench.box_bound_validation(plan, exe, np.random.default_rng(2), n=1000)
    assert all(v["within"] for v in res.values()), res
    assert res["mri_fp64"]["abs_bound_R2"] < 1e-12 and res["ndt_fp64"]["rel_bound"] < 2e-15


@needs_gcc
def test_denominator_and_domain_guards(plan, exe):
    te = [0.02, 0.04, 0.06, 0.12]
    good = [1.0, 0.5, 0.4, 0.1]
    rows = [good + te + [1e-9],
            [0.0, 0.5, 0.4, 0.1] + te + [1e-9],                   # zero -> DOMAIN
            [1.0, -0.5, 0.4, 0.1] + te + [1e-9],                  # negative -> DOMAIN
            [1.0, math.nan, 0.4, 0.1] + te + [1e-9],              # NaN -> DOMAIN
            [1.0, 0.5, math.inf, 0.1] + te + [1e-9],              # inf -> DOMAIN
            [1.0, 0.5, 0.4, 1e-12] + te + [1e-9],                 # below noise floor -> POLE
            good + [0.02, 0.04, 0.02 + 1e-6, 0.04 + 2e-6] + [1e-9],   # TE_b -> TE_a -> POLE
            [1.0, 0.1, 0.1, 1.0] + te + [1e-9]]                   # negative R2 -> RANGE (value kept)
    out, _ = bench.run_c(exe, "mri64", np.array(rows), 2, reps=0)
    assert list(out[:, 1].astype(int)) == [0, 1, 1, 1, 1, 2, 2, 4]
    assert np.all(np.isnan(out[1:7, 0])) and np.isfinite(out[0, 0]) and out[7, 0] < 0
    for r, o in zip(rows, out):
        val, flag = sm.ref_mri(plan, r[:4], r[4:8], r[8])
        assert flag == int(o[1])
    nd = np.array([[2.5e-9, 1e-12, 3.4e-6, 2.4e-9, 1e-15], [2.5e-9, 1e-12, 1e-20, 2.4e-9, 1e-15],
                   [2.5e-9, 1e-12, 3.4e-6, -1.0, 1e-15]])
    out, _ = bench.run_c(exe, "ndt64", nd, 2, reps=0)
    assert list(out[:, 1].astype(int)) == [0, 2, 1] and np.all(np.isnan(out[1:, 0]))
    w = 0.53 / (60 * sm.M_SUN_S)
    gw = np.array([[w, w / 6.4, 1.59 * w], [w, 1e-20, 1.59 * w], [w, w / 1.0, 1.59 * w], [w, w / 3.0, 1.59 * w]])
    out, _ = bench.run_c(exe, "gw64", gw, 5, reps=0)
    flags = list(out[:, 4].astype(int))
    assert flags[0] == 0 and flags[1] == sm.EML_SYZ_ERR_POLE
    assert flags[2] == sm.EML_SYZ_ERR_POLE | sm.EML_SYZ_ERR_RANGE        # Q = 0.5 < q1: power pole
    assert flags[3] == sm.EML_SYZ_ERR_RANGE                               # Q = 1.5 < Schwarzschild: chi < 0
    assert np.isnan(out[1, 2]) and np.isnan(out[2, 2]) and out[3, 2] < 0


# ---------------------------------------------------------------- physics robustness
def test_mri_snr_robustness_curve():
    res = bench.bench_mri(np.random.default_rng(3), n=4000)
    rows = {r["snr_db"]: r for r in res["snr_curve"]}
    rmse = [rows[s]["syzygy"]["rel_rmse"] for s in (15, 20, 25, 30, 35, 40)]
    assert all(a > b for a, b in zip(rmse, rmse[1:])), rmse          # monotone improvement with SNR
    assert abs(rows[40]["syzygy"]["mean_rel_bias"]) < 0.02
    assert rows[5]["syzygy"]["mean_rel_bias"] < -0.2                    # documented Rician bias at low SNR
    for s in (30, 35, 40):
        assert rows[s]["syzygy_delta_var_over_crlb_max_dev"] < 1e-9    # syzygy == unknown-nuisance CRLB
    drift = res["drift_sensitivity_snr40"]
    assert abs(drift["syzygy"]["corr_with_gain_ratio"]) < 0.1 and abs(drift["syzygy"]["corr_with_log_kappa"]) < 0.1
    assert drift["naive_cross_scan"]["corr_with_gain_ratio"] < -0.9
    assert drift["naive_within_train"]["corr_with_log_kappa"] < -0.9
    assert res["protocol_optimization"]["std_improvement_factor"] > 1.0


def test_ndt_roc_under_40pct_couplant_drift(plan):
    res = bench.bench_ndt(plan, np.random.default_rng(4), n=4000)
    row = next(r for r in res["roc_vs_drift"] if r["couplant_drift_pm"] == 0.4)
    assert row["syzygy"]["auc"] > 0.97
    assert row["syzygy"]["auc"] > row["conventional_A2_over_A1sq"]["auc"] + 0.1
    assert row["syzygy"]["far_at_pod90"] < row["conventional_A2_over_A1sq"]["far_at_pod90"]


def test_gw_invariance_and_black_bounce_power(plan):
    res = bench.bench_gw(plan, np.random.default_rng(5), n=4000)
    assert res["invariance"]["max_rel_spread_Q_R1_over_Mz_10x"] < 1e-12
    assert res["invariance"]["kerr_noise_free_max_abs_residual_or_chi_error"] < 1e-12
    hi = next(r for r in res["power_at_far5"] if r["ringdown_snr"] == 3000)
    assert hi["power_b1.0"] > 0.9
    lo = next(r for r in res["power_at_far5"] if r["ringdown_snr"] == 30)
    assert lo["power_b1.0"] < 0.2                                       # documented weakness at realistic SNR


def test_published_report_is_green():
    path = HERE / "syzygy_sensor_report.json"
    if not path.exists():
        pytest.skip("run benchmark_syzygy_sensors.py first")
    rep = json.loads(path.read_text())
    assert all(rep["checks"].values()), rep["checks"]
    hw = json.loads((HERE / "hardware_profile.json").read_text())
    assert "Proposal C" in hw["architecture_thesis"]["proposal"]
    for key in ("adc_dynamic_range_dB", "adc_enob_bits", "adc_sampling_MSPS", "lna_noise_figure_dB"):
        assert key in hw["mri_low_field"]


# ---------------------------------------------------------------- Round 2 Cross-Model Adversarial Audit
class TestCrossModelAdversarialAudit:
    """Regression tests from Round 2 cross-model adversarial audit (neon-1 auditing claude-2)."""

    def test_spurious_constant_and_vanishing_sensitivity_syzygies_rejected(self):
        theta, nu = sp.symbols("theta nu", positive=True)
        # Pure constant syzygy: dS/dnu == 0 AND dS/dtheta == 0
        const_model = sm.SensorModel(
            "spurious_const",
            ["y1", "y2"],
            [nu * sp.exp(-theta), 2 * nu * sp.exp(-theta)],
            theta,
            [nu],
            {theta: (sm._F(1), sm._F(2)), nu: (sm._F(1), sm._F(2))},
        )
        res_c = sm.mine_model(const_model)
        assert res_c["syzygies"] == []
        assert len(res_c["rejected_trivial_syzygies"]) == 1
        assert res_c["rejected_trivial_syzygies"][0]["nontrivial"] is False

        # Vanishing target sensitivity below 1e-12 threshold
        weak_model = sm.SensorModel(
            "vanishing_sensitivity",
            ["y1", "y2"],
            [nu * sp.exp(-sp.Rational(1, 10 ** 18) * theta), nu],
            theta,
            [nu],
            {theta: (sm._F(1), sm._F(2)), nu: (sm._F(1), sm._F(2))},
        )
        res_w = sm.mine_model(weak_model)
        assert res_w["syzygies"] == []
        assert len(res_w["rejected_trivial_syzygies"]) == 1
        assert res_w["rejected_trivial_syzygies"][0]["target_sensitivity"]["min_abs_dS_dtarget"] <= 1e-12

    def test_rician_low_snr_gating_and_collapse_protection(self, plan):
        rng = np.random.default_rng(2026)
        R2_true = 20.0
        te = np.array([0.02, 0.04, 0.06, 0.12])
        s_ang = math.sin(math.pi * 0.9 / 2)
        clean = np.array([
            1.0 * 0.8 * s_ang ** 3 * math.exp(-te[0] * R2_true),
            1.0 * 0.8 * s_ang ** 5 * math.exp(-te[1] * R2_true),
            1.1 * 0.8 * s_ang ** 3 * math.exp(-te[2] * R2_true),
            1.1 * 0.8 * s_ang ** 5 * math.exp(-te[3] * R2_true),
        ])

        # At 12 dB A1 SNR, late echo B2 collapses below SNR=1 -> ungated raw syzygy has
        # >80% bias overall and >50% rel_rmse even on frames silently returning EML_SYZ_OK,
        # whereas ref_mri_rician flags >96% of frames with EML_SYZ_WARN_LOW_SNR!
        sigma_12 = clean[0] / (10.0 ** (12.0 / 20.0))
        flagged, rejected_nan, raw_all, raw_ok = 0, 0, [], []
        for _ in range(500):
            meas = np.abs(clean + sigma_12 * (rng.standard_normal(4) + 1j * rng.standard_normal(4)))
            r_raw, f_raw = sm.ref_mri(plan, meas, te, 0.0)
            r_ric, f_ric = sm.ref_mri_rician(plan, meas, te, sigma_12, snr_min=4.0)
            raw_all.append(r_raw)
            if f_raw == sm.EML_SYZ_OK:
                raw_ok.append(r_raw)
            if f_ric & sm.EML_SYZ_WARN_LOW_SNR:
                flagged += 1
            if (f_ric & sm.EML_SYZ_ERR_POLE) and math.isnan(r_ric):
                rejected_nan += 1
        raw_all_arr = np.asarray(raw_all)
        raw_ok_arr = np.asarray(raw_ok)
        assert abs(np.mean(raw_all_arr) - R2_true) / R2_true > 0.5  # severe overall Rician bias
        assert float(np.sqrt(np.mean((raw_ok_arr - R2_true) ** 2)) / R2_true) > 0.5  # huge RMSE on OK frames
        assert flagged > 480  # >96% of 12 dB collapsed frames are gated/warned
        assert rejected_nan > 250  # >50% hit pure noise-floor collapse (s <= sqrt(2)*sigma)

        # At high SNR (35 dB A1 -> B2 SNR ~ 8.2 > 4.0), frames pass EML_SYZ_OK with < 2% bias
        sigma_35 = clean[0] / (10.0 ** (35.0 / 20.0))
        ok_vals = []
        for _ in range(1000):
            meas = np.abs(clean + sigma_35 * (rng.standard_normal(4) + 1j * rng.standard_normal(4)))
            r_ric, f_ric = sm.ref_mri_rician(plan, meas, te, sigma_35, snr_min=4.0)
            if f_ric == sm.EML_SYZ_OK:
                ok_vals.append(r_ric)
        assert len(ok_vals) > 950
        assert abs(np.mean(ok_vals) - R2_true) / R2_true < 0.02

    @needs_gcc
    def test_c99_wpedantic_and_corner_case_guards(self, plan, tmp_path):
        hdr = sm.emit_header(plan, tmp_path / "eml_syzygy_sensor.h")
        src = tmp_path / "audit_c99.c"
        exe = tmp_path / "audit_c99"
        src.write_text(
            r'''
#include <assert.h>
#include <math.h>
#include "eml_syzygy_sensor.h"

int main(void) {
    double r2, beta, r1, q, chi, res;
    float betaf;
    const double s[4] = {1.0, 0.5, 0.4, 0.1};
    const double te_ok[4] = {0.02, 0.04, 0.06, 0.12};
    const double te_inf[4] = {INFINITY, 0.04, 0.06, 0.12};

    /* 1. Non-finite te[k] must fail DOMAIN, never return OK with 0.0 */
    assert(eml_mri_r2_syzygy(s, te_inf, 0.0, &r2) == EML_SYZ_ERR_DOMAIN);
    assert(isnan(r2));
    assert(eml_mri_r2_syzygy(s, te_ok, NAN, &r2) == EML_SYZ_ERR_DOMAIN);

    /* 2. Rician low-SNR warning & noise-floor collapse guard */
    int f_low = eml_mri_r2_syzygy_rician(s, te_ok, 0.04, 4.0, &r2);
    assert((f_low & EML_SYZ_WARN_LOW_SNR) != 0);
    int f_col = eml_mri_r2_syzygy_rician(s, te_ok, 0.10, 4.0, &r2);
    assert((f_col & (EML_SYZ_ERR_POLE | EML_SYZ_WARN_LOW_SNR)) == (EML_SYZ_ERR_POLE | EML_SYZ_WARN_LOW_SNR));
    assert(isnan(r2));

    /* 3. NDT fp32 denominator subnormal underflow must fail POLE, never return OK with inf */
    int f_uf = eml_ndt_beta_syzygy_f32(1e-13f, 1e-12f, 1e-10f, 1e-13f, 0.0f, &betaf);
    assert(f_uf == EML_SYZ_ERR_POLE);
    assert(isnan(betaf));
    assert(eml_ndt_beta_syzygy(2.5e-9, 1e-12, 3.4e-6, 2.4e-9, NAN, &beta) == EML_SYZ_ERR_DOMAIN);

    /* 4. GW hidden Berti f220(t) == 0 pole near Q = 1.1878299 must fail POLE|RANGE */
    double t_pole = pow(1.5251 / 1.1568, 1.0 / 0.1292);
    double u_pole = pow(t_pole, -0.499);
    double Q_pole = 0.7 + 1.4187 * u_pole;
    double w220 = 1000.0;
    double inv_tau = w220 / (2.0 * Q_pole);
    int f_gw = eml_gw_kerr_syzygy(w220, inv_tau, 1500.0, &r1, &q, &chi, &res);
    assert(f_gw == (EML_SYZ_ERR_POLE | EML_SYZ_ERR_RANGE));
    assert(isnan(chi) && isnan(res));
    return 0;
}
'''
        )
        comp = subprocess.run(
            ["gcc", "-O2", "-std=c99", "-Wall", "-Wextra", "-Werror", "-Wpedantic",
             "-I", str(Path(hdr).parent), str(src), "-lm", "-o", str(exe)],
            capture_output=True,
            text=True,
        )
        assert comp.returncode == 0, comp.stderr
        run = subprocess.run([str(exe)], capture_output=True, text=True)
        assert run.returncode == 0, run.stderr


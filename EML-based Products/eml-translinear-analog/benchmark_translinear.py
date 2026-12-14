"""Benchmark: compile 4 nonlinear EML workloads + depth cascades to translinear silicon,
simulate them with the device-level MNA solver, and run the ADC/DAC crossover kill-test.

Writes translinear_report.json, hardware_profile.json and netlists/*.cir.

Grades: ANALYTICAL_DEVICE_MNA_SIMULATION (compact-model DC MNA, no PDK, no silicon),
CERTIFIED_ARB_256B (ideal EML reference), ANALYTICAL_HARDWARE_MODEL (noise, bandwidth,
energy, ADC/DAC, digital CMOS). No tape-out or foundry measurement exists.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import translinear_compiler as tc  # noqa: E402

TEMPS_C = (25.0, 55.0, 85.0)
K = 273.15
SCENARIOS = {
    "untrimmed": dict(),                                   # sigma_IS 0.5 %, sigma_Vos 0.2 mV, sigma_R 0.1 %
    "auto_zeroed_opamps": dict(sigma_vos=5e-6),            # chopper/auto-zero offsets
    "mismatch_only_is": dict(sigma_vos=0.0, sigma_r=0.0),  # 0.5 % Pelgrom IS only
    # best case: large-area HBTs (0.1 % IS), auto-zeroed op-amps, laser-trimmed thin-film R
    "precision_large_area_trimmed": dict(sigma_is=0.001, sigma_vos=5e-6, sigma_r=2e-4),
}


def _f(x, nd=6):
    if x is None:
        return None
    if isinstance(x, (list, tuple, np.ndarray)):
        return [_f(v, nd) for v in x]
    x = float(x)
    if not math.isfinite(x):
        return None
    return float(f"{x:.{nd}g}")


def realizable_points(dag, X):
    """Input points on which every gate has a real exponent argument and a positive real
    log argument, i.e. where a real-current translinear circuit can exist at all."""
    W = tc.ideal_eval(dag, X)
    ok = np.ones(len(X), bool)
    for a, b in dag.gates:
        wa, wb = W[:, dag.wire(a)], W[:, dag.wire(b)]
        ok &= np.isfinite(wa) & np.isfinite(wb) & (np.abs(wa.imag) < 1e-12) & (np.abs(wb.imag) < 1e-12) & (wb.real > 0)
    return ok


SCAN_DOMAINS = {
    "sm_partition_lse": [(-3, 3), (-3, 3)],
    "bio_hill_switch": [(0.05, 20), (0.05, 20), (0.5, 6)],
    "bio_fitzhugh_nagumo": [(-2, 2), (-1, 2), (0, 1), (0.01, 0.2), (0.1, 1), (0.1, 1), (0.01, 0.2)],
    "sensor_ratio_frontend": [(0.05, 20), (0.05, 20)],
}


def domain_scan(dag, box, n=4000, seed=0):
    """Fraction of a wide input box where a real-current circuit exists, and gate census:
    gates whose log argument is <= 0 / complex on every, some or no samples."""
    rng = np.random.default_rng(seed)
    X = np.column_stack([rng.uniform(lo, hi, n) for lo, hi in box])
    W = tc.ideal_eval(dag, X)
    bad = np.zeros(dag.n_gates, int)
    for g, (a, b) in enumerate(dag.gates):
        wa, wb = W[:, dag.wire(a)], W[:, dag.wire(b)]
        bad[g] = int(np.sum(~np.isfinite(wb) | ~np.isfinite(wa) | (wb.real <= 0) |
                            (np.abs(wb.imag) > 1e-12) | (np.abs(wa.imag) > 1e-12)))
    ok = realizable_points(dag, X)
    return dict(box=box, samples=n, realizable_fraction=_f(ok.mean()),
                gates_always_tripped=int((bad == n).sum()), gates_sometimes_tripped=int(((bad > 0) & (bad < n)).sum()),
                gates_never_tripped=int((bad == 0).sum()))


def accuracy_block(comp, X, n_mc, seed=1, bits=10, extra=None):
    """Nominal (25/55/85 C, PTAT on/off) + Monte Carlo (0.5 % Pelgrom) accuracy and ENOB."""
    out = {"nominal": {}, "monte_carlo": {}}
    ref, rad, info = tc.arb_reference(comp.dag, X, return_info=True)
    out["arb_reference"] = dict(prec_bits=256, max_ball_radius=_f(rad, 3), cut_ambiguous=info["cut_ambiguous"])
    span = np.ptp(ref.real, axis=0)
    fs = np.maximum(np.maximum(span, np.abs(ref.real).max(axis=0)), 1e-12)  # FS = max(span, peak |out|)
    for tc_ in TEMPS_C:
        for ptat in (True, False):
            sim = tc.simulate_translinear_mna(comp, X, T=tc_ + K, ptat=ptat)
            err = sim["values"][0] - ref.real
            rms = np.sqrt(np.mean(err ** 2, axis=0))
            out["nominal"][f"{tc_:g}C_{'ptat' if ptat else 'uncompensated'}"] = dict(
                rms_error=_f(rms), max_abs_error=_f(np.abs(err).max(axis=0)),
                enob_static=_f([tc.enob_from_error(r, f) for r, f in zip(rms, fs)]),
                converged=_f(sim["converged"]), guard_dynamic_trips=sim["guard_dynamic_trips"],
                saturated_cells=sim["saturated_cells"])
    for scen, kw in SCENARIOS.items():
        for tc_ in (25.0, 85.0):
            r = tc.evaluate_accuracy(comp, X, T=tc_ + K, n_mc=n_mc, seed=seed, bits=bits, **kw)
            out["monte_carlo"][f"{scen}_{tc_:g}C"] = dict(
                rms_mismatch_plus_systematic=_f(r["rms_error"]), noise_rms=_f(r["noise_rms"]),
                rms_total=_f(r["rms_total"]), full_scale=_f(r["full_scale"]), enob=_f(r["enob"]),
                enob_min=_f(r["enob_min"]), converged=_f(r["converged"]), n_mc=n_mc,
                guard_dynamic_trips=r["guard_dynamic_trips"], saturated_cells=r["saturated_cells"])
    for prefix in ("untrimmed","auto_zeroed","precision"):
        scores = [v["enob_min"] for k,v in out["monte_carlo"].items() if k.startswith(prefix)]
        out["enob_worst_"+prefix] = min(scores) if scores and None not in scores else None
    return out


def cost_block(comp, X, n_in, n_out, native_ops, enob):
    costs = {}
    for b in (6, 8, 10, 12, 16):
        c = tc.analog_cost(comp, X, b)
        costs[f"{b}b"] = dict(latency_s=_f(c["latency_s"]), energy_J=_f(c["energy_J"]),
                              power_W=_f(c["power_W"]), noise_rms=_f(c["noise_rms"]))
    e_fn = lambda b: tc.analog_cost(comp, X, b)["energy_J"]  # noqa: E731
    cache = {}

    def e_cached(b):
        if b not in cache:
            cache[b] = e_fn(b)
        return cache[b]
    rows, cross = tc.crossover_table(n_in, n_out, comp.n_cells, enob if enob is not None else float("nan"),
                                     e_cached, native_ops=native_ops)
    return dict(analog_cost=costs, crossover=[{k: (_f(v) if isinstance(v, float) else v) for k, v in r.items()}
                                              for r in rows], crossover_summary=cross)


def run_workloads(report, fast):
    W = tc.standard_workloads()
    out = {}
    nd = HERE / "netlists"
    nd.mkdir(exist_ok=True)
    for name, w in W.items():
        t0 = time.time()
        dag, X = w["dag"], w["X"]
        if fast:
            X = X[:4]
        e = dict(description=w["description"], inputs=w["inputs"], outputs=w["outputs"],
                 native_ops=w["native_ops"])
        e["godel"] = tc.godel_roundtrip(dag)
        e["domain_scan"] = domain_scan(dag, SCAN_DOMAINS[name])
        full = tc.compile_translinear(dag, X)
        ok = realizable_points(dag, X)
        e["full_domain"] = dict(stats=full.stats, points=int(len(X)), realizable_points=int(ok.sum()),
                                realizable_fraction=_f(ok.mean()))
        sim_full = tc.simulate_translinear_mna(full, X)
        ref_full, _ = tc.arb_reference(dag, X)
        err_full = sim_full["values"][0] - ref_full.real
        e["full_domain"]["nominal_25C"] = dict(
            rms_error=_f(np.sqrt(np.mean(err_full ** 2, axis=0))),
            max_abs_error=_f(np.abs(err_full).max(axis=0)),
            guard_dynamic_trips=sim_full["guard_dynamic_trips"], saturated_cells=sim_full["saturated_cells"],
            converged=_f(sim_full["converged"]))
        e["shared_vs_unshared"] = dict(shared_cells=dag.n_gates, unshared_cells=dag.tree_size(),
                                       sharing_factor=_f(dag.tree_size() / max(1, dag.n_gates)),
                                       max_fanout=int(dag.fanout()[1 + dag.n_vars:].max()) if dag.n_gates else 0)
        if ok.sum() >= 2:
            Xr = X[ok]
            comp = tc.compile_translinear(dag, Xr)
            e["realizable_domain"] = dict(stats=comp.stats, points=int(len(Xr)))
            n_mc = 4 if (fast or dag.n_gates > 500) else 12
            e["accuracy"] = accuracy_block(comp, Xr, n_mc)
            enob = e["accuracy"]["enob_worst_untrimmed"]
            e["cost"] = cost_block(comp, Xr, w["inputs"], w["outputs"], w["native_ops"], enob)
            e["cost_auto_zeroed"] = cost_block(comp, Xr, w["inputs"], w["outputs"], w["native_ops"],
                                               e["accuracy"]["enob_worst_auto_zeroed"])["crossover_summary"]
            e["cost_precision"] = cost_block(comp, Xr, w["inputs"], w["outputs"], w["native_ops"],
                                             e["accuracy"]["enob_worst_precision"])["crossover_summary"]
            text = tc.emit_spice_netlist(comp, name, inputs=Xr[0])
            (nd / f"{name}.cir").write_text(text)
            chk = tc.check_netlist_connectivity(text)
            e["netlist"] = dict(path=f"netlists/{name}.cir", nodes=chk["nodes"], unknowns=chk["unknowns"],
                                devices=chk["devices"], dangling=chk["dangling"], ok=chk["ok"])
            if dag.n_gates <= 300 or not fast:
                tg = time.time()
                g = tc.simulate_netlist(text)
                lev = tc.simulate_translinear_mna(comp, Xr[:1])
                e["netlist"]["global_mna"] = dict(
                    converged=g["converged"], iterations=g["iterations"], seconds=_f(time.time() - tg, 3),
                    max_diff_vs_levelized=_f(np.abs(g["values"] - lev["values"][0, 0]).max(), 3))
            # unshared tree circuit (independent mismatch per duplicated cell)
            if dag.tree_size() <= 600 and dag.tree_size() > dag.n_gates:
                tree = tc.unshare(dag)
                ct = tc.compile_translinear(tree, Xr)
                rt = tc.evaluate_accuracy(ct, Xr, n_mc=n_mc, seed=1)
                rs = tc.evaluate_accuracy(comp, Xr, n_mc=n_mc, seed=1)
                e["shared_vs_unshared"].update(
                    shared_enob=_f(rs["enob_min"]), unshared_enob=_f(rt["enob_min"]),
                    shared_energy_J_10b=_f(rs["energy_J"]), unshared_energy_J_10b=_f(rt["energy_J"]),
                    shared_power_W=_f(rs["power_W"]), unshared_power_W=_f(rt["power_W"]))
            else:
                e["shared_vs_unshared"]["unshared_simulated"] = False
                e["shared_vs_unshared"]["unshared_power_W_estimate"] = None
                if dag.n_gates:
                    p = tc.analog_cost(comp, Xr, 10)["power_W"]
                    e["shared_vs_unshared"]["shared_power_W"] = _f(p)
                    e["shared_vs_unshared"]["unshared_power_W_estimate"] = _f(p * dag.tree_size() / dag.n_gates)
        else:
            e["realizable_domain"] = None
            e["verdict_note"] = "no realizable input points: every sample routes a negative/complex log argument"
        e["seconds"] = _f(time.time() - t0, 3)
        out[name] = e
        print(f"[workload] {name}: cells={dag.n_gates} depth={dag.depth} unshared={dag.tree_size()} "
              f"realizable={ok.sum()}/{len(X)} enob_untrimmed={e.get('accuracy', {}).get('enob_worst_untrimmed')} "
              f"enob_autozero={e.get('accuracy', {}).get('enob_worst_auto_zeroed')} "
              f"enob_precision={e.get('accuracy', {}).get('enob_worst_precision')} ({e['seconds']} s)", flush=True)
    report["workloads"] = out


def run_chains(report, fast):
    out = {}
    depths = range(1, 4) if fast else range(1, 7)
    for kind in ("log_chain", "exp_chain"):
        rows = []
        for d in depths:
            dag, X = tc.chain_workload(kind, d)
            comp = tc.compile_translinear(dag, X)
            acc = accuracy_block(comp, X, 8 if fast else 24)
            enob = acc["enob_worst_untrimmed"]
            cost = cost_block(comp, X, d + 1, 1, d, enob)
            costz = cost_block(comp, X, d + 1, 1, d, acc["enob_worst_auto_zeroed"])
            costp = cost_block(comp, X, d + 1, 1, d, acc["enob_worst_precision"])
            rows.append(dict(depth=d, cells=comp.n_cells, stats=comp.stats, accuracy=acc,
                             analog_cost=cost["analog_cost"], crossover_summary=cost["crossover_summary"],
                             crossover_summary_auto_zeroed=costz["crossover_summary"],
                             crossover_summary_precision=costp["crossover_summary"],
                             crossover=cost["crossover"]))
            nom = acc["nominal"]
            print(f"[chain] {kind} d={d}: enob untrimmed={enob} autozero={acc['enob_worst_auto_zeroed']} "
                  f"precision={acc['enob_worst_precision']} "
                  f"85C ptat rms={nom['85C_ptat']['rms_error']} uncomp rms={nom['85C_uncompensated']['rms_error']}",
                  flush=True)
        out[kind] = rows
    tower = []
    for d in range(1, 5):
        dag, X = tc.chain_workload("exp_tower", d)
        comp = tc.compile_translinear(dag, X)
        row = dict(depth=d, stats=comp.stats)
        W = tc.ideal_eval(dag, X)
        row["ideal_max_value"] = _f(np.nanmax(np.abs(W.real)) if np.isfinite(W).all() else float("inf"))
        if np.isfinite(W).all() and comp.stats["max_abs_value"] < 1e12:
            try:
                acc = tc.evaluate_accuracy(comp, X, n_mc=8, seed=2)
                row.update(enob_untrimmed=_f(acc["enob_min"]), saturated_cells=acc["saturated_cells"],
                           max_exp_current_A=_f(acc["cost"]["max_exp_current_A"]),
                           power_W=_f(acc["power_W"]))
            except Exception as exc:  # noqa: BLE001 - reported, not hidden
                row["simulation_error"] = repr(exc)
        else:
            row["simulation_error"] = "ideal value overflows float64 / >1e12: not representable in any analog range"
        tower.append(row)
        print(f"[chain] exp_tower d={d}: max|v|={row['ideal_max_value']} enob={row.get('enob_untrimmed')}", flush=True)
    out["exp_tower"] = tower
    report["cascades"] = out


def run_technology_compare(report, fast):
    out = {}
    for tech, P in (("bicmos_sige", tc.bicmos_sige()), ("subthreshold_ekv", tc.subthreshold_ekv())):
        rows = []
        for d in (1, 2, 3) if fast else (1, 2, 3, 4, 6):
            dag, X = tc.chain_workload("log_chain", d)
            comp = tc.compile_translinear(dag, X, P)
            r = tc.evaluate_accuracy(comp, X, n_mc=8 if fast else 24, seed=3)
            r85 = tc.evaluate_accuracy(comp, X, T=358.15, n_mc=8 if fast else 24, seed=3)
            rows.append(dict(depth=d, enob_25C=_f(r["enob_min"]), enob_85C=_f(r85["enob_min"]),
                             power_W=_f(r["power_W"]), latency_s_10b=_f(r["latency_s"]),
                             energy_J_10b=_f(r["energy_J"]), f_min_Hz=_f(r["f_min_Hz"]),
                             sigma_dI_over_I=_f(P.sigma_is_eff)))
        out[tech] = rows
        print(f"[tech] {tech}: " + ", ".join(f"d{r['depth']} enob={r['enob_25C']} E={r['energy_J_10b']}" for r in rows),
              flush=True)
    report["technology_compare"] = out


def run_pelgrom(report, fast):
    dag = tc.EmlDag(((-2, -3),), (0,), 2)
    X = np.array([[1.0, 2.0], [0.5, 0.5], [1.5, 3.0], [-0.5, 1.2]])
    ref = np.exp(X[:, 0]) - np.log(X[:, 1])
    rows = []
    for area in (1.0, 4.0, 16.0, 64.0):
        P = tc.TLParams(area=area, sigma_is=None, A_IS=0.01)
        comp = tc.compile_translinear(dag, X, P)
        sim = tc.simulate_translinear_mna(comp, X, n_mc=100 if fast else 400, seed=5, sigma_vos=0.0, sigma_r=0.0)
        rows.append(dict(area=area, sigma_is=_f(P.sigma_is_eff),
                         rms_error=_f(np.sqrt(np.mean((sim["values"][..., 0] - ref) ** 2)))))
    a = np.log([r["area"] for r in rows])
    e = np.log([r["rms_error"] for r in rows])
    slope = float(np.polyfit(a, e, 1)[0])
    report["pelgrom_scaling"] = dict(rows=rows, fitted_loglog_slope=_f(slope), ideal_slope=-0.5,
                                     A_IS="1 % * sqrt(area-unit)")
    print(f"[pelgrom] slope={slope:.3f} (ideal -0.5)", flush=True)


def run_error_budget(report, fast):
    dag, X = tc.chain_workload("log_chain", 3)
    comp = tc.compile_translinear(dag, X)
    ref, _ = tc.arb_reference(dag, X)
    n = 16 if fast else 48

    def rms(**kw):
        s = tc.simulate_translinear_mna(comp, X, **kw)
        return _f(np.sqrt(np.mean((s["values"][..., 0] - ref[None, :, 0].real) ** 2)))
    out = dict(
        workload="log_chain d=3",
        ideal_devices=rms(params_override=tc.ideal_device_params(comp.params)),
        nominal_systematic_25C=rms(),
        finite_beta_BF50=rms(params_override=comp.params.replace(BF=50.0)),
        emitter_resistance_RE40=rms(params_override=comp.params.replace(RE=40.0)),
        early_VA20=rms(params_override=comp.params.replace(VA=20.0)),
        opamp_gain_A0_1e3=rms(params_override=comp.params.replace(A0=1e3)),
        ptat_85C=rms(T=358.15, ptat=True),
        uncompensated_85C=rms(T=358.15, ptat=False),
        is_mismatch_0p5pct=rms(n_mc=n, seed=4, sigma_is=0.005, sigma_vos=0.0, sigma_r=0.0),
        opamp_offset_0p2mV=rms(n_mc=n, seed=4, sigma_is=0.0, sigma_vos=0.2e-3, sigma_r=0.0),
        resistor_mismatch_0p1pct=rms(n_mc=n, seed=4, sigma_is=0.0, sigma_vos=0.0, sigma_r=1e-3),
        noise_rms_10b=_f(tc.analog_cost(comp, X, 10)["noise_rms"][0]),
    )
    report["error_budget"] = out
    print("[budget] " + ", ".join(f"{k}={v}" for k, v in out.items() if k != "workload"), flush=True)


def hardware_profile(report):
    W = report["workloads"]
    ch = report["cascades"]

    def enob_curve(kind, key):
        return [dict(depth=r["depth"], enob=r["accuracy"][key]) for r in ch[kind]]

    def max_depth(kind, key, bits):
        good = [r["depth"] for r in ch[kind] if (r["accuracy"][key] or -99) >= bits]
        return max(good) if good else 0

    wl = {}
    for name, e in W.items():
        acc = e.get("accuracy") or {}
        cs = (e.get("cost") or {}).get("crossover_summary", {})
        wl[name] = dict(domain_scan=e["domain_scan"], cells=e["shared_vs_unshared"]["shared_cells"],
                        unshared_cells=e["shared_vs_unshared"]["unshared_cells"],
                        depth=e["full_domain"]["stats"]["depth"],
                        realizable_fraction=e["full_domain"]["realizable_fraction"],
                        static_guard_trips_full_domain=e["full_domain"]["stats"]["guard_static_trips"],
                        current_dynamic_range_dB=(e.get("realizable_domain") or {}).get("stats", {}).get("current_dynamic_range_dB"),
                        enob_untrimmed=acc.get("enob_worst_untrimmed"),
                        enob_auto_zeroed=acc.get("enob_worst_auto_zeroed"),
                        enob_precision=acc.get("enob_worst_precision"),
                        analog_win_bits_sensor_7nm_precision=(e.get("cost_precision") or {}).get("sensor_7nm_max_analog_win_bits"),
                        analog_win_bits_sensor_28nm=cs.get("sensor_28nm_max_analog_win_bits"),
                        analog_win_bits_sensor_7nm=cs.get("sensor_7nm_max_analog_win_bits"),
                        analog_win_bits_sensor_7nm_auto_zeroed=(e.get("cost_auto_zeroed") or {}).get("sensor_7nm_max_analog_win_bits"))
    prof = {
        "title": "Proposal A: BiCMOS/SiGe Log-Domain Translinear Analog Front-End",
        "round": 2,
        "audit": "codex-2: rail, leakage, nonlinear convergence, DC connectivity and converter-boundary checks",
        "author_family": "claude",
        "product": "eml-translinear-analog",
        "epistemic_grades": {
            "device_simulation": tc.GRADES["mna"],
            "ideal_reference": tc.GRADES["ref"],
            "energy_noise_adc_digital": tc.GRADES["hw"],
            "not_claimed": ["physical tape-out", "foundry PDK model cards", "silicon measurement",
                            "transient/AC SPICE analysis", "ngspice/Spectre cross-check (not installed)"],
        },
        "cell": {
            "name": "EML_TL_CELL",
            "function": "I_out = I_ref*exp(a) - (U_T/R_L)*ln(b/b_ref) at a KCL junction, TIA readout",
            "devices": {"SiGe HBT": 4, "op-amps": 5, "resistors": 5, "current refs": 3},
            "process_assumption": "SiGe BiCMOS 0.13-0.25 um class, +-1.65 V rails",
            "unit_current_A": tc.TLParams().I_U0, "unit_voltage_V": tc.TLParams().V_U0,
            "temperature_compensation": "PTAT unit current: V_U/U_T constant; residual 50 ppm/K",
            "gate0_guard": "I_guard = 1e-6 I_U added to log input; DOMAIN_GUARD_TRIPPED if b <= 0",
            "static_gain_staging": "per-wire s_w, per-cell exp/log current scales from range analysis",
        },
        "measured_regime": {
            "log_chain_enob_vs_depth_untrimmed": enob_curve("log_chain", "enob_worst_untrimmed"),
            "log_chain_enob_vs_depth_auto_zeroed": enob_curve("log_chain", "enob_worst_auto_zeroed"),
            "exp_chain_enob_vs_depth_untrimmed": enob_curve("exp_chain", "enob_worst_untrimmed"),
            "exp_chain_enob_vs_depth_auto_zeroed": enob_curve("exp_chain", "enob_worst_auto_zeroed"),
            "log_chain_enob_vs_depth_precision": enob_curve("log_chain", "enob_worst_precision"),
            "exp_chain_enob_vs_depth_precision": enob_curve("exp_chain", "enob_worst_precision"),
            "max_depth_at_8b_precision": {k: max_depth(k, "enob_worst_precision", 8) for k in ("log_chain", "exp_chain")},
            "max_depth_at_8b_untrimmed": {k: max_depth(k, "enob_worst_untrimmed", 8) for k in ("log_chain", "exp_chain")},
            "max_depth_at_8b_auto_zeroed": {k: max_depth(k, "enob_worst_auto_zeroed", 8) for k in ("log_chain", "exp_chain")},
            "max_depth_at_10b_auto_zeroed": {k: max_depth(k, "enob_worst_auto_zeroed", 10) for k in ("log_chain", "exp_chain")},
            "exp_tower": [dict(depth=r["depth"], max_value=r["ideal_max_value"], enob=r.get("enob_untrimmed"),
                               note=r.get("simulation_error")) for r in ch["exp_tower"]],
            "workloads": wl,
            "pelgrom_slope": report["pelgrom_scaling"]["fitted_loglog_slope"],
        },
        "thesis": None,
        "routing_table": None,
        "kill_test_verdicts": None,
    }
    # data-driven thesis and routing
    lc = ch["log_chain"]
    best_az = max((r["accuracy"]["enob_worst_auto_zeroed"] or -99) for r in lc)
    shallow_wins = [r["depth"] for r in lc if (r["crossover_summary_auto_zeroed"]["sensor_7nm_max_analog_win_bits"] or 0) >= 8]
    best_pr = max((r["accuracy"]["enob_worst_precision"] or -99) for r in lc)
    prec_wins = [r["depth"] for r in lc if (r["crossover_summary_precision"]["sensor_7nm_max_analog_win_bits"] or 0) >= 6]
    fhn = W["bio_fitzhugh_nagumo"]["domain_scan"]
    prof["core_physical_results"] = [
        ("Gate-0 domain scan: the literal EML lowering of the FitzHugh-Nagumo step has "
         f"{fhn['gates_always_tripped']} gates whose log argument is <= 0 or complex on every one of "
         f"{fhn['samples']} samples (realizable fraction {fhn['realizable_fraction']}); the sampled points fail the positive-current "
         "domain condition. The guard trips; nothing is silently clamped."),
        *(f"{k}: realizable fraction {v['domain_scan']['realizable_fraction']} on box {v['domain_scan']['box']}, "
          f"{v['domain_scan']['gates_always_tripped']} always-tripped / {v['domain_scan']['gates_sometimes_tripped']} "
          "sometimes-tripped gates" for k, v in wl.items() if k != "bio_fitzhugh_nagumo"),
        f"Best log-chain ENOB: untrimmed {max((r['accuracy']['enob_worst_untrimmed'] or -99) for r in lc):.1f} b, "
        f"auto-zeroed {best_az:.1f} b, precision/trimmed {best_pr:.1f} b (0.5 % IS + 0.2 mV offsets ~ U_T-referred).",
    ]
    # energy gap at the lowest resolution where analog is feasible (feasibility ignored for the ratio)
    gaps = []
    for kind in ("log_chain", "exp_chain"):
        for r in ch[kind]:
            for row in r["crossover"]:
                if row["bits"] in (4, 6, 8):
                    gaps.append(dict(kind=kind, depth=r["depth"], bits=row["bits"],
                                     analog_over_digital7nm=_f(row["analog_sensor_native_J"] /
                                                                row["digital_7nm_sensor_native_J"], 3),
                                     analog_feasible=row["analog_feasible"]))
    prof["energy_gap_analog_over_7nm_sensor_native"] = gaps
    eo = {}
    for kind in ("log_chain", "exp_chain"):
        for r in ch[kind]:
            cheaper = [row["bits"] for row in r["crossover"]
                       if row["analog_sensor_native_J"] < row["digital_7nm_sensor_native_J"]]
            eo[f"{kind}_d{r['depth']}"] = dict(min_bits_analog_cheaper=min(cheaper) if cheaper else None,
                                               measured_enob_untrimmed=r["accuracy"]["enob_worst_untrimmed"],
                                               measured_enob_precision=r["accuracy"]["enob_worst_precision"])
    prof["energy_only_crossover_vs_7nm"] = dict(
        note=("bits at which the analog chain would be cheaper than 2+ input ADCs + 7 nm digital if precision "
              "were free; the ADC thermal (Schreier) wall makes this happen near 16 b, far above measured ENOB"),
        rows=eo)
    gmin = min(g["analog_over_digital7nm"] for g in gaps)
    summaries = [
        row[key] for kind in ("log_chain", "exp_chain") for row in ch[kind]
        for key in ("crossover_summary", "crossover_summary_auto_zeroed", "crossover_summary_precision")
    ]
    for workload in W.values():
        summaries.extend([workload.get("cost", {}).get("crossover_summary", {}),
                          workload.get("cost_auto_zeroed", {}), workload.get("cost_precision", {})])
    any_win = any(bits is not None for summary in summaries for bits in summary.values())
    outcome = ("At least one tested corner favors analog." if any_win else
               "Digital wins at every tested crossover corner.")
    prof["thesis"] = (f"{outcome} The smallest sensor-native analog/7 nm digital energy ratio "
                      f"across tested cascades at 4–8 bits is {gmin:.1f}. "
                      "Reported energy includes converter costs at the signal boundary.")
    prof["routing_table"] = [
        {"regime": "sensor-native, shallow (depth <= 2), <= 6 b, real positive domain", "substrate": "analog only if ~100-1000x lower energy/cell (op-amp-free current mode); this cell loses",
         "evidence": f"log_chain depths winning >= 8 b vs 7 nm (auto-zeroed): {shallow_wins}; >= 6 b (precision): {prec_wins}"},
        {"regime": "ENOB >= 10 or depth beyond the measured 8-bit limit", "substrate": "digital CMOS (28/7 nm)",
         "evidence": "cascade ENOB curves; ADC energy is not the bottleneck at these depths"},
        {"regime": "any gate with b <= 0 or complex intermediate (Gate-0 trip)", "substrate": "digital (complex/principal-branch arithmetic)",
         "evidence": "static guard trips in full-domain compile of LSE / Hill / FHN"},
        {"regime": "nested exp(exp(.)) depth >= 3", "substrate": "none in analog: dynamic range > 1e5",
         "evidence": "exp_tower rows"},
    ]
    prof["kill_test_verdicts"] = {
        "analog_beats_digital_somewhere": any_win,
        "fhn_gate0_structurally_unrealizable": fhn["gates_always_tripped"] > 0 and fhn["realizable_fraction"] == 0,
        "literal_eml_workloads_win_untrimmed": {k: v["analog_win_bits_sensor_7nm"] for k, v in wl.items()},
        "ptat_compensation_effective": report["error_budget"]["uncompensated_85C"] > 10 * report["error_budget"]["ptat_85C"],
    }
    prof["round2_audit_hooks"] = [
        {"id": "CA-target-1", "claim": "levelized per-cell MNA == global netlist MNA",
         "executable_witness": "test_global_netlist_mna_equals_levelized_solver"},
        {"id": "CA-target-2", "claim": "PTAT compensation >10x lower error at 250/358/360 K",
         "executable_witness": "test_ptat_compensation_beats_uncompensated_vt"},
        {"id": "CA-target-3", "claim": "mismatch error scales 1/sqrt(area)",
         "executable_witness": "test_pelgrom_mismatch_scaling"},
        {"id": "CA-target-4", "claim": "ENOB/energy crossover numbers", "executable_witness": "benchmark_translinear.py",
         "known_weak_points": ["digital energy per EML gate is an assumed constant table",
                               "noise uses per-cell bandwidth and linear adjoint propagation",
                               "no transient settling simulation; latency is analytic"]},
    ]
    return prof


def regenerate_profile():
    """Rebuild hardware_profile.json from an existing translinear_report.json (no re-simulation)."""
    report = json.loads((HERE / "translinear_report.json").read_text())
    report["hardware_profile"] = hardware_profile(report)
    (HERE / "translinear_report.json").write_text(json.dumps(report, indent=1, default=_json_default))
    (HERE / "hardware_profile.json").write_text(json.dumps(report["hardware_profile"], indent=1, default=_json_default))
    return report["hardware_profile"]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    fast = "--fast" in argv
    if "--profile-only" in argv:
        prof = regenerate_profile()
        print(json.dumps(prof["kill_test_verdicts"], default=_json_default))
        return
    t0 = time.time()
    report = dict(
        product="eml-translinear-analog",
        grades=tc.GRADES,
        disclaimer=("Device-level DC MNA with compact Ebers-Moll/Gummel-Poon-lite and simplified EKV models; "
                    "ideal reference in 256-bit Arb. No PDK, no tape-out, no silicon measurement."),
        params_default=tc.TLParams().__dict__,
        params_ekv=tc.subthreshold_ekv().__dict__,
        models=dict(adc=f"E_ADC = max({tc.ADC_FOM_WALDEN:g} J * 2^ENOB, Schreier {tc.ADC_FOM_SCHREIER_DB} dB bound)",
                    dac="0.5 * E_ADC",
                    digital=f"E_gate(b) = E16 * (b/16)^2 + floor, E16={tc.DIGITAL_GATE_16B}, floor={tc.DIGITAL_FLOOR}; "
                            "native op = 0.5 E_gate",
                    enob="log2(FS / (sqrt(12) * rms_total)), FS = max(output span, peak |output|) over the input set"),
        fast=fast,
    )
    run_pelgrom(report, fast)
    run_error_budget(report, fast)
    run_chains(report, fast)
    run_technology_compare(report, fast)
    run_workloads(report, fast)
    report["hardware_profile"] = hardware_profile(report)
    report["seconds"] = _f(time.time() - t0, 4)
    (HERE / "translinear_report.json").write_text(json.dumps(report, indent=1, default=_json_default))
    (HERE / "hardware_profile.json").write_text(json.dumps(report["hardware_profile"], indent=1, default=_json_default))
    print(f"wrote translinear_report.json, hardware_profile.json ({report['seconds']} s)")
    print(json.dumps(report["hardware_profile"]["kill_test_verdicts"], default=_json_default))


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return _f(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return str(o)


if __name__ == "__main__":
    main()

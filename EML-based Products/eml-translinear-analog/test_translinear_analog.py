"""Tests for the EML translinear analog compiler and MNA solver.

Grades: ANALYTICAL_DEVICE_MNA_SIMULATION (device-level DC MNA) against a
CERTIFIED_ARB_256B ideal EML reference. No silicon measurement is involved.
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import mpmath
import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import mna_engine as M  # noqa: E402
import translinear_compiler as tc  # noqa: E402


def single_gate():
    return tc.EmlDag(((-2, -3),), (0,), 2)


@pytest.fixture(scope="module")
def lse():
    w = tc.standard_workloads()["sm_partition_lse"]
    rng = np.random.default_rng(3)
    # the EML lowering routes through ln(e - e^y): realizable for y < 1
    X = np.column_stack([rng.uniform(-2, 2, 6), rng.uniform(-2, 0.9, 6)])
    return w["dag"], X


# ---------------------------------------------------------------------------- engine

def test_mna_log_amplifier_matches_shockley():
    """Op-amp transdiode: V_out = -V_T ln(I/I_S) over five decades (Newton converges)."""
    I = np.array([1e-9, 1e-8, 1e-7, 1e-6, 1e-5, 1e-4])
    c = M.Circuit(T=300.15)
    c.add_I("0", "n", I)
    c.add_Q("n", "0", "e", dict(IS=1e-16, BF=1e9, BR=1e9, VA=1e9, RE=0))
    c.add_E("e", "0", "n", 1e6, 1.5, 0.0)
    r = M.solve_dc(c, len(I))
    assert r.converged.all()
    vt = M.thermal_voltage(300.15)
    np.testing.assert_allclose(r.v("e"), -vt * np.log(I / 1e-16 + 1), atol=2e-6)


def test_mna_kcl_and_branch_currents():
    c = M.Circuit()
    c.add_V("a", "0", 3.0)
    c.add_R("a", "b", 1e3)
    c.add_R("b", "0", 2e3)
    c.add_I("0", "b", 1e-3)
    r = M.solve_dc(c, 1)
    # node b: (3 - vb)/1k + 1m = vb/2k  -> vb = 8/3
    assert abs(r.v("b")[0] - 8 / 3) < 1e-8  # GMIN = 1e-12 S loading shifts ~2 nV


# ---------------------------------------------------------------------------- SPICE

def test_spice_netlist_syntax_and_connectivity(lse):
    dag, X = lse
    comp = tc.compile_translinear(dag, X)
    text = tc.emit_spice_netlist(comp, "lse", inputs=X[0])
    assert text.splitlines()[-1].strip().upper() == ".END"
    assert ".SUBCKT EML_TL_CELL" in text and ".ENDS EML_TL_CELL" in text
    assert re.search(r"\.MODEL QNPN NPN\(IS=\S+ BF=\S+ BR=\S+ VAF=\S+ RE=\S+ CJE=\S+ CJC=\S+", text)
    assert ".OP" in text and "VCC vcc 0" in text and "VEE vee 0" in text
    assert len(re.findall(r"^XG\d+ ", text, re.M)) == dag.n_gates
    chk = tc.check_netlist_connectivity(text)
    assert chk["ok"], chk["dangling"]
    assert chk["devices"]["Q"] == 4 * dag.n_gates
    assert chk["devices"]["B"] == 5 * dag.n_gates  # five op-amps per cell
    assert ".OP" in chk["analyses"]


def test_global_netlist_mna_equals_levelized_solver(lse):
    """Parse the emitted .cir, flatten, solve it as one sparse MNA system, and compare
    with the levelized batched per-cell solve and the Arb reference."""
    dag, X = lse
    comp = tc.compile_translinear(dag, X)
    x = X[1]
    glob = tc.simulate_netlist(tc.emit_spice_netlist(comp, "lse", inputs=x))
    lev = tc.simulate_translinear_mna(comp, x[None, :])
    assert glob["converged"]
    assert abs(glob["values"][0] - lev["values"][0, 0, 0]) < 1e-7
    ref, _ = tc.arb_reference(dag, x[None, :])
    assert abs(glob["values"][0] - ref[0, 0].real) < 5e-3


def test_ekv_netlist_roundtrip():
    dag = single_gate()
    X = np.array([[0.4, 1.5]])
    comp = tc.compile_translinear(dag, X, tc.subthreshold_ekv())
    text = tc.emit_spice_netlist(comp, "ekv", inputs=X[0])
    assert "NEKV NMOS" in text
    assert len(re.findall(r"^M\d \S+ \S+ \S+ vee NEKV W=", text, re.M)) == 4
    assert len(re.findall(r"^VDT\d ", text, re.M)) == 4  # VT mismatch as gate offset sources
    glob = tc.simulate_netlist(text)
    lev = tc.simulate_translinear_mna(comp, X)
    assert glob["converged"]
    assert abs(glob["values"][0] - lev["values"][0, 0, 0]) < 1e-6


# ---------------------------------------------------------------------------- accuracy

def test_mna_newton_converges_to_arb_and_mpmath_reference(lse):
    """With near-ideal devices the transistor-level MNA reproduces the EML DAG."""
    dag, X = lse
    comp = tc.compile_translinear(dag, X)
    sim = tc.simulate_translinear_mna(comp, X, params_override=tc.ideal_device_params(comp.params))
    assert sim["converged"] == 1.0
    ref, rad = tc.arb_reference(dag, X)
    assert rad < 1e-60
    mp = []
    mpmath.mp.dps = 60
    for x, y in X:
        mp.append(float(mpmath.log(mpmath.exp(x) + mpmath.exp(y))))
    np.testing.assert_allclose(ref[:, 0].real, mp, rtol=1e-14)
    np.testing.assert_allclose(sim["values"][0, :, 0], mp, rtol=2e-4)


def test_single_cell_nominal_bicmos_accuracy():
    dag = single_gate()
    X = np.array([[0.5, 2.0], [-1.0, 0.5], [1.2, 3.0], [0.0, 1.0]])
    comp = tc.compile_translinear(dag, X)
    sim = tc.simulate_translinear_mna(comp, X)
    ref = np.exp(X[:, 0]) - np.log(X[:, 1])
    # systematic error budget: emitter resistance (log conformity), Early effect, finite A0
    assert np.max(np.abs(sim["values"][0, :, 0] - ref) / np.abs(ref)) < 1e-2


def test_ptat_compensation_beats_uncompensated_vt():
    dag = single_gate()
    X = np.array([[0.8, 2.5], [-0.5, 0.4], [1.5, 1.2]])
    comp = tc.compile_translinear(dag, X)
    ref = np.exp(X[:, 0]) - np.log(X[:, 1])
    for T in (250.0, 358.15, 360.0):
        e_ptat = np.abs(tc.simulate_translinear_mna(comp, X, T=T, ptat=True)["values"][0, :, 0] - ref).max()
        e_unc = np.abs(tc.simulate_translinear_mna(comp, X, T=T, ptat=False)["values"][0, :, 0] - ref).max()
        assert e_ptat * 10 < e_unc, (T, e_ptat, e_unc)


def test_pelgrom_mismatch_scaling():
    """Output error from IS mismatch scales like 1/sqrt(emitter area)."""
    dag = single_gate()
    X = np.array([[1.0, 2.0], [0.5, 0.5], [1.5, 3.0]])
    ref = np.exp(X[:, 0]) - np.log(X[:, 1])
    rms = []
    areas = [1.0, 16.0]
    for area in areas:
        P = tc.TLParams(area=area, sigma_is=None, A_IS=0.02)
        comp = tc.compile_translinear(dag, X, P)
        sim = tc.simulate_translinear_mna(comp, X, n_mc=200, seed=11, sigma_vos=0.0, sigma_r=0.0)
        rms.append(np.sqrt(np.mean((sim["values"][..., 0] - ref) ** 2)))
    ratio = rms[0] / rms[1]
    assert 3.0 < ratio < 5.3, ratio  # ideal 4 = sqrt(16)


def test_gate0_negative_argument_clamp_trips():
    dag = single_gate()
    X = np.array([[0.3, 1.5], [0.3, -0.7]])
    comp = tc.compile_translinear(dag, X)
    assert comp.stats["guard_static_trips"] == 1
    text = tc.emit_spice_netlist(comp, "neg", inputs=X[1])
    assert "DOMAIN_GUARD_TRIPPED" in text
    sim = tc.simulate_translinear_mna(comp, X[1:])
    assert sim["guard_dynamic_trips"] == 1
    assert np.isfinite(sim["values"]).all()  # clamped, bounded, never NaN
    ok = tc.compile_translinear(dag, X[:1])
    assert ok.stats["guard_static_trips"] == 0
    assert tc.simulate_translinear_mna(ok, X[:1])["guard_dynamic_trips"] == 0


def test_adc_dac_energy_crossover():
    e = tc.adc_energy(np.arange(4, 19))
    assert np.all(np.diff(e) > 0)
    assert tc.adc_energy(8) == pytest.approx(5e-15 * 256)
    assert tc.adc_energy(18) > 4 ** 2 * tc.adc_energy(16) * 0.99  # thermal (Schreier) regime
    rows, cross = tc.crossover_table(4, 1, 20, enob_analog=9.0, analog_energy_fn=lambda b: 1e-13 * b)
    win = {r["bits"]: r["winner_sensor_28nm"] for r in rows}
    assert win[8] == "analog" and win[12] == "digital"  # infeasible above analog ENOB
    assert cross["sensor_28nm_max_analog_win_bits"] == 9


def test_godel_roundtrip_and_unshared_tree(lse):
    dag, _ = lse
    rt = tc.godel_roundtrip(dag)
    assert rt["roundtrip_equal"]
    w = tc.standard_workloads()["sensor_ratio_frontend"]
    tree = tc.unshare(w["dag"])
    assert tree.n_gates == w["dag"].tree_size() > w["dag"].n_gates
    X = w["X"][:3]
    np.testing.assert_allclose(tc.ideal_roots(tree, X), tc.ideal_roots(w["dag"], X), rtol=1e-12)


def test_exp_tower_dynamic_range_kill():
    dag, X = tc.chain_workload("exp_tower", 3)
    comp = tc.compile_translinear(dag, X)
    assert comp.stats["max_abs_value"] > 1e5
    assert comp.stats["max_exp_scale"] > 1e3


def test_fhn_gate0_domain_scan_structurally_unrealizable():
    """Core physical result: the literal EML lowering of the FitzHugh-Nagumo step routes some
    log arguments through b <= 0 / complex values on every sample, so no positive-current
    translinear circuit exists for it; the Gate-0 guard must trip (statically and in MNA)."""
    import benchmark_translinear as bt
    w = tc.standard_workloads()["bio_fitzhugh_nagumo"]
    scan = bt.domain_scan(w["dag"], bt.SCAN_DOMAINS["bio_fitzhugh_nagumo"], n=500)
    assert scan["realizable_fraction"] == 0.0
    assert scan["gates_always_tripped"] > 0
    comp = tc.compile_translinear(w["dag"], w["X"][:2])
    assert comp.stats["guard_static_trips"] > 0 and not comp.stats["realizable"]
    sim = tc.simulate_translinear_mna(comp, w["X"][:2])
    assert sim["guard_dynamic_trips"] > 0


class TestCrossModelAdversarialAudit:
    @pytest.mark.parametrize("depth", [4, 5])
    def test_tower_leakage(self, depth):
        dag, inputs = tc.chain_workload("exp_tower", depth)
        comp = tc.compile_translinear(dag, inputs)
        assert not comp.stats["realizable"]
        assert comp.stats["current_range_or_overflow_failure"]
        assert np.min(comp.design(tc.T0)["IREF2"]) >= comp.params.I_leak
        with pytest.raises(ValueError):
            tc.emit_spice_netlist(comp)
        with pytest.raises(ValueError):
            tc.simulate_translinear_mna(comp, inputs)

    def test_supply_rail(self):
        dag = tc.EmlDag(((-2, -1),), (0,), 1)
        p = tc.TLParams(V_rail=1.2, V_sat=1.5)
        comp = tc.compile_translinear(dag, [[0]], p)
        sim = tc.simulate_translinear_mna(comp, [[2.]])
        assert not sim["operating_point_valid"]
        flat = tc.simulate_netlist(tc.emit_spice_netlist(comp, inputs=[2.]))
        for result in [sim, flat]:
            assert result["converged"] == 1
            vout = result["values"].item() * p.V_U0 / comp.s_w[-1]
            assert abs(vout) <= p.V_rail + 1e-9

    def test_dc_island_and_port_counts(self):
        comp = tc.compile_translinear(single_gate(), [[0.5, 2.]])
        deck = tc.emit_spice_netlist(comp)
        assert tc.check_netlist_connectivity(deck)["ok"]
        island = deck.replace(".OP\n", "Ra a b 1k\nRb b a 2k\n.OP\n")
        assert tc.check_netlist_connectivity(island)["dangling"] == ["a", "b"]
        for device in ["OPAMP", "EML_TL_CELL"]:
            malformed = deck.replace(" vee " + device + " ", " " + device + " ")
            with pytest.raises(ValueError):
                tc.check_netlist_connectivity(malformed)
        decks = list((HERE / "netlists").glob("*.cir"))
        assert decks
        for path in decks:
            assert tc.check_netlist_connectivity(path.read_text())["ok"], path

    def test_inconsistent_voltage_sources(self):
        circuit = M.Circuit()
        for voltage in [1., 2.]:
            circuit.add_V("x", "0", voltage)
        result = M.solve_dc(circuit, backend="dense", max_iter=4, _fallback=False)
        assert not result.converged.any()

    def test_forward_junction_step(self):
        vt = np.array([M.thermal_voltage(300.15)])
        before = np.array([0.7])
        after = M._pnjlim(np.array([3.]), before, vt, np.array([0.6]))
        assert 0 < (after - before).item() <= 2 * vt.item() + 1e-15

    def test_nonideal_device_loading(self):
        inputs = [[0.5, 2.]]
        comp = tc.compile_translinear(single_gate(), inputs)
        def solve(params):
            result = tc.simulate_translinear_mna(comp, inputs, params_override=params)
            assert result["converged"] == 1
            return result["values"].item()
        nominal = solve(comp.params)
        assert nominal - solve(comp.params.replace(BF=5)) > 1e-4
        assert nominal - solve(comp.params.replace(VA=3)) > 1e-2

    def test_converter_boundary(self):
        rows, _ = tc.crossover_table(4, 1, 20, 9, lambda b: b * 1e-13, bits_range=(8,))
        row = rows[0]
        for field, expected in [("input_dac_total_J", 2.56e-12),
                                ("output_adc_total_J", 1.28e-12),
                                ("analog_sensor_native_J", 2.08e-12),
                                ("analog_digital_io_J", 4.64e-12)]:
            assert row[field] == pytest.approx(expected, abs=1e-25)

    def test_converged_below_leakage(self):
        comp = tc.compile_translinear(single_gate(), [[0, 1]], tc.TLParams(I_leak=1e-6))
        result = tc.simulate_translinear_mna(comp, [[0, 0.01]])
        assert result["converged"] == 1
        assert result["current_compliance_cells"] == 1
        assert not result["operating_point_valid"]

import json
from pathlib import Path

import numpy as np
import pytest
from flint import arb, ctx
import matter_phototherapy as m


@pytest.fixture(scope="module")
def report():
    return json.loads(Path(m.__file__).with_name("matter_phototherapy_report.json").read_text())


def test_arrhenius_ratio():
    for mat in m.ALLOYS:
        for barrier,ref in ((mat.vacancy_ev,.2),(mat.interstitial_ev,.9)):
            t1,t2 = 1090,1340
            assert m.mobility(m.T_REF,barrier,ref)==ref
            np.testing.assert_allclose(m.mobility(t2,barrier,ref)/m.mobility(t1,barrier,ref),
                np.exp(barrier/float(m.KB)*(1/t1-1/t2)),rtol=1e-14)


@pytest.mark.parametrize("mat",m.ALLOYS,ids=lambda x:x.name)
def test_arb_balance_and_stability(mat):
    with ctx.workprec(256):
        v,i,eig,res = m.fixed_point(1220,.005,mat)
        assert 0<v<1 and 0<i<1
        assert eig[0]<eig[1]<0
        assert all(x.contains(0) and abs(x)<arb("1e-55") for x in res)
        dv,di = m.mobility(1220,mat.vacancy_ev,.2),m.mobility(1220,mat.interstitial_ev,.9)
        np.testing.assert_allclose(float(v)*dv,float(i)*di,rtol=1e-14)


def test_zero_production():
    v,i,_,_ = m.fixed_point(1200,0,m.ALLOYS[0])
    assert v.is_zero() and i.is_zero()
    x = np.array([[0.,0.],[.06,.01]])
    parameters = np.tile([0.,.2,.9,2.2,.02],(2,1))
    path = m.tn.rollout_dagn(m.defects(),x,parameters,n_steps=8,backend="vulkan")
    assert np.max(abs(path[:,0]))<1e-12
    assert np.all(path[-1,1].real < x[1])


def test_sinks_suppress_vacancies():
    for t in (940,1200,1480):
        plain = m.fixed_point(t,.01,m.ALLOYS[0])[0]
        engineered = m.fixed_point(t,.01,m.ALLOYS[-1])[0]
        assert engineered<plain


def test_full_grid_and_windows(report):
    for alloy in report["alloys"]:
        rows = alloy["grid"]
        assert len(rows)==len({(r["T_K"],r["flux"]) for r in rows})==1024
        assert alloy["max_gpu_cpu"]<1e-11
        with ctx.workprec(256):
            for w in alloy["windows"]:
                ts = [r["T_K"] for r in rows if r["flux"]==w["flux"] and
                      arb(r["vacancy_steady"])<m.ball(m.THRESHOLD) and r["T_K"]<=w["T_max_creep_K"]]
                assert w["T_min_heal_K"]==(min(ts) if ts else None)
                if ts: assert ts==list(range(min(ts),max(ts)+1,20))


def test_independent_gpu_replay():
    t = np.array([945.,1250.,1350.])
    mat = m.ALLOYS[-1]
    np.testing.assert_allclose(m.rates_grid(mat,t,"cpu_soa"),m.rates_grid(mat,t,"vulkan"),atol=1e-11,rtol=0)
    args = (np.array([0.,4.,12.]),1.2,4.,.8,1.)
    g,k = m.pdt_gpu(*args,"vulkan")
    c,kc = m.pdt_gpu(*args,"cpu_soa")
    np.testing.assert_allclose(g,c,atol=1e-11,rtol=0)
    np.testing.assert_allclose(k,kc,atol=1e-11,rtol=0)
    o,d,f = m.pdt_exact(args[0],m.MU,*args[1:])
    np.testing.assert_allclose(g[-1],np.column_stack([o,d]),atol=1e-11,rtol=0)
    np.testing.assert_allclose(k[:,0],f,atol=1e-11,rtol=0)


def test_oxygen_quenching():
    # Same incident fluence; high irradiance lowers oxygen and reacted dose.
    low = m.pdt_exact(8,m.MU,.5,8,1.)
    high = m.pdt_exact(8,m.MU,2,2,1.)
    assert high[0]<low[0] and high[1]<low[1]
    # At fixed rate, actual dose also falls below the no-depletion integral.
    trans = np.exp(-m.MU*.8)
    light = 2*trans*(1+m.BETA*(1-trans))
    assert high[1]<2*light/(1+light)


def test_arb_covers_interior_optics():
    with ctx.workprec(256):
        for z in (0,4,7,12):
            bounds = m.sensitivity(z,2,6,.8)
            for j in range(31):
                mu = m.ball(m.MU)*(85+j)/100
                points = m.pdt_exact(z,mu,m.ball(2),m.ball(6),m.ball(.8))
                assert all(a.contains(b) for a,b in zip(bounds,points))


def test_window_optimizer(report):
    for curve in report["pdt"]["depth_results"]:
        with ctx.workprec(256):
            viable = []
            for row in curve["candidates"]:
                a,b,c = row["intervals"]
                valid = (arb(a["kill"])>=m.ball(.9) and arb(b["kill"])<=m.ball(.05)
                         and arb(c["kill"])<=m.ball(.05)
                         and all(arb(d["oxygen"])>=m.ball(.4) for d in (a,b,c)))
                assert bool(valid)==row["feasible"]
                if valid:
                    u = [m.ball(row[k]) for k in ("I0","t_exp","c_PS")]
                    score = m.pdt_exact(curve["depth_mm"],m.ball(m.MU)*m.ball(1.15),*u)[2]
                    viable.append((score,row))
            assert len(viable)==curve["feasible_count"]
            assert max(viable,key=lambda v:v[0])[1]==curve["optimum"]
    assert report["pdt"]["continuous_depth_window"]["feasible_count"]>0


def test_no_selectivity_no_window():
    r = m.inverse_search((4,),((2.,6.,1.),),healthy_uptake=1)
    assert r["continuous_depth_window"]["optimum_at_worst_depth"] is None
    assert r["depth_results"][0]["feasible_count"]==0


def test_shared_native_gates(report):
    sizes = m.sharing()
    assert sizes==report["circuit_sharing"]
    assert sizes["independent_output_gates"]>sum(sizes["shared_per_stage"])>sizes["disjoint_input_forest_gates"]>0


def test_hardware_profile(report):
    profile = json.loads(Path(m.__file__).with_name("hardware_profile.json").read_text())
    assert profile["detected"]==report["gpu"]
    assert report["gpu"]["fp64"] and report["gpu"]["vulkan_available"] and "NAVI14" in report["gpu"]["device_name"]
    assert profile["measured_end_to_end_seconds"]>0


class TestCrossModelAdversarialAudit:
    """Round-2 cross-model adversarial regression tests (eml-neon-2 auditing codex-2)."""

    def test_stiff_high_temperature_patankar_positivity_and_no_nan(self):
        """Extreme high-T (1800-2500 K) stiff Frenkel-defect rollout stays strictly positive and finite."""
        mat = m.ALLOYS[-1]  # WTaCrV-like engineered sinks
        for temp, dt in ((1800.0, 0.05), (2200.0, 0.05), (2500.0, 0.05)):
            rates = m.rates_grid(mat, np.array([temp]), "vulkan")
            assert np.all(np.isfinite(rates))
            params = np.column_stack([[0.005], rates.real, [dt]])
            start = np.array([[0.01, 0.005]])
            gpu = m.tn.rollout_dagn(m.defects(), start, params, n_steps=12, record_stride=1, backend="vulkan")
            cpu = m.tn.rollout_dagn(m.defects(), start, params, n_steps=12, record_stride=1, backend="cpu_soa")
            assert np.all(np.isfinite(gpu))
            assert float(np.min(gpu.real)) >= 0.0
            assert float(np.max(np.abs(gpu.imag))) < 1e-12
            np.testing.assert_allclose(gpu, cpu, atol=1e-11, rtol=0)

    def test_high_fluence_pdt_no_overflow_and_positive_oxygen(self):
        """Extreme fluence I0=1000 and I0=10000 in PDT never overflows optics() or drives [O2] < 0."""
        for fluence in (100.0, 1000.0, 10000.0):
            pg, kg = m.pdt_gpu(np.array([4.0]), fluence, 50.0, 10.0, 1.0, "vulkan")
            pc, kc = m.pdt_gpu(np.array([4.0]), fluence, 50.0, 10.0, 1.0, "cpu_soa")
            assert np.all(np.isfinite(pg)) and np.all(np.isfinite(kg))
            assert float(np.min(pg[:, :, 0].real)) > 0.0
            np.testing.assert_allclose(pg, pc, atol=1e-11, rtol=0)
            np.testing.assert_allclose(kg, kc, atol=1e-11, rtol=0)

    def test_pdt_robust_under_joint_mu_and_20pct_selectivity_drop(self, report):
        """Every feasible PDT setting spares healthy tissue (f_kill <= 0.05) across +-15% mu AND 20% selectivity drop."""
        u_worst = m.HEALTHY_UPTAKE / (1.0 - m.SELECTIVITY_DROP)
        with ctx.workprec(256):
            for dr in report["pdt"]["depth_results"]:
                depth = dr["depth_mm"]
                for cand in dr["candidates"]:
                    if not cand["feasible"]:
                        continue
                    for z_check in (0, depth):
                        worst_kill = m.pdt_exact(
                            z_check,
                            m.ball(m.MU) * m.ball(".85"),
                            m.ball(cand["I0"]),
                            m.ball(cand["t_exp"]),
                            m.ball(cand["c_PS"]),
                            m.ball(u_worst),
                        )[2]
                        assert worst_kill <= m.ball(".05"), (
                            f"depth={depth}mm z={z_check}mm setting ({cand['I0']},{cand['t_exp']},{cand['c_PS']}) "
                            f"violates healthy sparing under 20% selectivity drop: {worst_kill}"
                        )

    def test_2d_arb_sensitivity_box_covers_interior_grid(self):
        """2D sensitivity(mu_eff, uptake) Arb box contains all interior (mu, uptake) samples."""
        u_hi = m.HEALTHY_UPTAKE / 0.80
        with ctx.workprec(256):
            box = m.sensitivity(4, 2.0, 8.0, 1.2, m.HEALTHY_UPTAKE, u_hi)
            for mu_frac in (0.85, 0.92, 1.0, 1.08, 1.15):
                for u_frac in (0.0, 0.25, 0.5, 0.75, 1.0):
                    u_val = m.HEALTHY_UPTAKE + u_frac * (u_hi - m.HEALTHY_UPTAKE)
                    pts = m.pdt_exact(4, m.ball(m.MU) * m.ball(mu_frac), m.ball(2.0), m.ball(8.0), m.ball(1.2), m.ball(u_val))
                    assert all(b.contains(p) for b, p in zip(box, pts))

    def test_vulkan_gpu_parity_against_independent_arb(self):
        """Real Vulkan fp64 GPU rollout matches independent 256-bit Arb evaluation."""
        info = m.native.gpu_info()
        assert info["vulkan_available"] and info["fp64"]
        pg, kg = m.pdt_gpu(np.array([6.0]), 8.0, 8.0, 0.8, 1.0, "vulkan")
        with ctx.workprec(256):
            o_arb, d_arb, k_arb = m.pdt_exact(6.0, m.ball(m.MU), m.ball(8.0), m.ball(8.0), m.ball(0.8), m.ball(1.0))
            assert abs(float(pg[-1, 0, 0].real) - float(o_arb.mid())) < 1e-12
            assert abs(float(pg[-1, 0, 1].real) - float(d_arb.mid())) < 1e-12
            assert abs(float(kg[0, 0].real) - float(k_arb.mid())) < 1e-12

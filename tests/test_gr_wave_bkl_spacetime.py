"""Reconstruct the tensor reductions, exact fits, kernel manifest and Vulkan runs."""
from itertools import combinations
import json
import re

import numpy as np
import pytest
import sympy as sp

from experiments import run_gr_wave_bkl_discovery as track


@pytest.fixture(scope="module")
def report():
    return json.loads(track.OUT.read_text())


def test_brinkmann_all_components(report):
    wave = track.wave()
    assert wave == report["classical_geometry"]["wave"]
    raw = np.array(wave["mixed_riemann"],object).reshape((4,)*4)
    assert np.count_nonzero(raw!="0")==64
    assert wave["determinant"]==-1 and wave["null_norm"]==0
    assert all(wave[k]=="0" for k in ("scalar","ricci_squared","kretschmann","pontryagin"))
    assert all(name in wave["rotated_trefoil_R_x_t_x_t"] for name in ("__t","__x","__y","__z"))
    assert wave["laplacian"]=="2*rho"
    assert max(map(float,wave["residuals_110_digits"].values()))<1e-80


def test_weyl_energy_and_node(report):
    w = report["classical_geometry"]["wave"]
    a,c,b,d,x,y = sp.symbols("A_plus A_cross B3 rho x y")
    energy = sp.sympify(w["bel_robinson_0000"])
    assert sp.expand(energy-4*((a+b*x)**2+(c-b*y)**2))==0
    assert sp.simplify(energy.subs({x:-a/b,y:c/b}))==0
    assert d not in energy.free_symbols
    br = sp.Matrix(sp.sympify(w["electric"]))
    magnetic = sp.Matrix(sp.sympify(w["magnetic"]))
    assert sp.expand(sum(u*u for m in (br,magnetic) for u in m)-energy)==0


def test_exact_kasner_reconstruction(report):
    polys,kasner = track.kasner()
    stored = report["classical_geometry"]["kasner"]
    assert kasner["mixed_riemann"]==stored["mixed_riemann"]
    assert len(kasner["mixed_riemann"])==256
    assert sum(s!="0" for s in kasner["mixed_riemann"])==24
    p = track.P
    for (label,record),poly in zip(stored["syzygies"].items(),polys,strict=True):
        basis = list(map(sp.sympify,record["weighted_basis"]))
        assert record["rank"]==len(basis)<record["samples"]
        fit = sum(sp.Rational(c)*m for c,m in zip(record["coefficients"],basis,strict=True))
        e = (sum(p),sum(x*y for x,y in combinations(p,2)),sp.prod(p))
        assert sp.expand(fit.subs(dict(zip((track.E1,track.E2,track.E3),e)))-poly)==0
    assert stored["vacuum"]=={"t^2 R":"0","t^4 Ric2":"0","t^4 K":"-16*e3"}
    phi,e3 = sp.symbols("p_phi e3")
    assert sp.expand(sp.sympify(stored["stiff"]["t^4 K"])-(3*phi**4-16*e3))==0


@pytest.mark.parametrize("u",[-2,-1,0,sp.Rational(1,3),1,sp.Rational(13,5)])
def test_bkl_vacuum_and_flat_axes(u):
    def epoch(u):
        u = sp.Rational(u)
        d = 1+u+u*u
        assert d>0
        return -u/d,(1+u)/d,u*(1+u)/d
    p = epoch(u)
    assert sum(p)==sum(v*v for v in p)==1
    assert sum(epoch(u-1))==1
    if u:
        assert epoch(1/sp.Rational(u))==(p[0],p[2],p[1])
    K = track.kasner()[0][2].subs(dict(zip(track.P,p)))
    assert K==-16*sp.prod(p) and K>=0
    assert bool(K==0)==(sorted(p)==[0,0,1])


def test_native_wave_replay(report):
    r = track.rollout()
    assert r["backend"]=="vulkan" and "NAVI14" in r["device"] and r["fp64"]
    assert r["particles"]==1024 and r["steps"]>1
    assert max(r["max_gpu_reference"],r["max_gpu_cpu"])<1e-11
    assert r["transverse_displacement"]>.01
    assert r["circuit"]==report["wave_rollout"]["circuit"]
    assert r["circuit"]["arity"]==10 and r["circuit"]["gates_saved"]>0
    q = r["pure_quadrupole"]
    assert q["tidal_trace"]==0 and q["max_gpu_reference"]<1e-11
    assert abs(q["phase_space_determinant"]-1)<1e-12 and q["symplectic_defect"]<1e-12
    assert abs(q["projected_area_ratio"]-1)>.01


def test_native_bkl_epochs(report):
    r = track.bkl_rollout()
    epochs = r["epochs"]
    assert len(epochs)==4 and r["max_error"]<1e-11
    for j in (1,2):
        np.testing.assert_allclose(epochs[j]["u"],np.array(epochs[j-1]["u"])-1,atol=1e-12,rtol=0)
    np.testing.assert_allclose(epochs[-1]["u"],1/(np.array(epochs[-2]["u"])-1),atol=1e-12,rtol=0)
    assert max(e["max_sphere_residual"] for e in epochs)<1e-11
    assert r["circuit"]==report["bkl_rollout"]["circuit"] and r["circuit"]["gates_saved"]>0


def test_certification_manifest(report):
    text = track.LEAN.read_text()
    assert not re.search(r"\b(sorry|admit|axiom)\b",text)
    names = {"EML.GRWaveBKL."+n for n in re.findall(r"^theorem (\w+)",text,re.M)}
    assert len(names)==report["lean"]["theorem_count"]>=18
    assert names==set(re.findall(r"^#print axioms (\S+)",text,re.M))==report["lean"]["axioms"].keys()
    assert all(set(ax)<={"propext","Classical.choice","Quot.sound"} for ax in report["lean"]["axioms"].values())
    assert report["finite_precision"]["mpmath_digits"]==110
    assert max(map(float,report["finite_precision"]["max_absolute_errors"].values()))<1e-80

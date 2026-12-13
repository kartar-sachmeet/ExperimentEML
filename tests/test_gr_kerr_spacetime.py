"""Replay the symbolic, independent coordinate, hardware and kernel checks."""
import json
import re

import mpmath as mp
import numpy as np
import pytest
import sympy as sp

from experiments import run_gr_kerr_spacetime_discovery as k


@pytest.fixture(scope="module")
def replay():
    return k.run()


@pytest.mark.parametrize("bounce", [False, True])
def test_boyer_lindquist_metric(bounce):
    model = k.metric4d(bounce)
    _, radius, chi, _ = [v.expr for v in model.coordinates]
    g = sp.Matrix([[model.metric[i,j].expr for j in range(4)] for i in range(4)])
    U = sp.sqrt(radius**2+k.bounce_scale**2) if bounce else radius
    sigma = U**2 + (k.a*chi)**2
    assert sp.cancel(g.det() + sigma**2) == 0
    assert sp.cancel(g[0,3] + k.s*U*k.a*(1-chi**2)/sigma) == 0
    assert g[0,3] == g[3,0]
    assert sp.cancel(g[1,1]*(U**2-k.s*U+k.a**2)-sigma) == 0


def test_tensor_sign_and_cones():
    g = k.geometry()
    assert all(sp.cancel(v.subs(k.w,1)) == 0 for v in g["ricci"])
    assert all(sp.cancel(g[key].subs(k.w,1)) == 0 for key in ("R","Ric2"))
    z = k.a*k.c
    even,odd = sp.expand_complex((k.u+sp.I*z)**6).as_real_imag()
    for tag,poly in (("K",even),("P",odd)):
        assert sp.cancel(g[tag].subs(k.w,1)*(k.u**2+z**2)**6-12*k.s**2*poly) == 0
    for root in [1,-1,2+sp.sqrt(3),2-sp.sqrt(3),-2+sp.sqrt(3),-2-sp.sqrt(3)]:
        assert sp.simplify(even.subs(k.u, root*z)) == 0
    for root in [0,sp.sqrt(3),-sp.sqrt(3),1/sp.sqrt(3),-1/sp.sqrt(3)]:
        assert sp.simplify(odd.subs(k.u, root*z)) == 0
    assert sp.factor(g["P"]+g["P"].subs(k.w,-k.w)) == 0


def test_throat_curvature_and_mass_elimination(replay):
    g = k.geometry()
    assert g["P"].subs(k.w,0) == 0
    for tag in ("R","Ric2","K"):
        throat = sp.factor(g[tag].subs(k.w,0))
        assert throat.free_symbols == {k.u,k.a,k.c,k.s}
        assert sp.factor(throat.subs(k.a,0).as_numer_denom()[1]).free_symbols <= {k.u}
    assert replay["relations"]["kerr_norm"]["coefficients"] == [1,1,-144]
    for tag in ("Ric2","K"):
        row = replay["relations"][tag]
        assert row["coefficients"] == [1,-1,-1]
        assert row["column_scaled_singular_values"][-1] < 1e-12
        assert row["column_scaled_singular_values"][-2] > 1e-3
    # Check the actual polynomial definitions elaborated by Lean against the tensor.
    source = k.LEAN.read_text()
    coeffs = k.throat_polynomials(g)
    for key, names in [("R",("slope","offset")),("Ric2",("ricA","ricB","ricC")),
                       ("K",("kreA","kreB","kreC"))]:
        for expected,name in zip(sp.Poly(coeffs[key],k.m).all_coeffs(),names,strict=True):
            text = re.search(r"^def "+name+r" .*? := (.+)$",source,re.M)[1]
            actual = sp.sympify(text.replace("^","**"),locals={"d":k.d,"h":k.h})
            assert sp.expand(actual-expected) == 0


def test_vulkan_fp64_and_native_dag_sharing(replay):
    result = replay["gpu"]
    assert result["fp64"] and result["backend"] == "vulkan"
    assert "Radeon" in result["device"]
    assert result["shared"] < sum(result["individual"]) == result["separate"]
    assert len(result["individual"]) == len(result["outputs"])
    assert min(result["individual"]) > 0
    assert set(result["outputs"]) >= {"K","P","throat_R","throat_Ric2","throat_K","omega","norm"}
    for key in ("cpu_error","gpu_error","gpu_cpu_error"):
        assert np.isfinite(result[key]).all() and max(result[key]) < 1e-8


def test_independent_high_precision_checks(replay):
    assert replay["precision_digits"] >= 110
    errors = replay["mpmath_residuals"]
    assert set(errors) >= {"coordinate_R","coordinate_Ric2","coordinate_K","coordinate_P",
                           "norm","weyl_sixth","mass_free_K","mass_free_Ric2","omega","area"}
    assert all("ricci_"+str(i) in errors for i in range(10))
    assert max(mp.mpf(err) for err in errors.values()) < mp.mpf("1e-80")
    for row in replay["compact_trees"].values():
        assert 0 < row["dag_size"] <= row["unfolded_gates"]
        assert mp.mpf(row["residual"]) < mp.mpf("1e-80")


def test_kernel(replay):
    names = set(re.findall(r"^theorem (\w+)",k.LEAN.read_text(),re.M))
    assert len(names) >= 18 and names == set(replay["lean"])
    assert set(replay["compact_trees"]) <= names
    for deps in replay["lean"].values():
        assert set(deps) <= {"propext","Classical.choice","Quot.sound"}
    assert not re.search(r"\bsorry\b|^\s*axiom\s",k.LEAN.read_text(),re.M)


def test_saved_report_reproducible(replay):
    saved = json.loads(k.OUT.read_text())
    assert saved == replay

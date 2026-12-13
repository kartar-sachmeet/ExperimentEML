"""Independent limits, identities, orbit checks and Lean axiom audit."""
import json
import re
import subprocess

import numpy as np
import sympy as sp
from experiments import run_gr_toroidal_bounce_discovery as gr


def test_pg_geometry_and_induced_curvature():
    g=gr.pg()
    assert g["integrated_curvature"]==0
    assert len(g["christoffel"])>15
    for i,j,k in g["christoffel"]:
        assert g["christoffel"][i+j+k]==g["christoffel"][i+k+j]
    assert "Derivative" in g["eight_pi_Tkk_for_radial_null"][0]
    K=sp.cos(gr.h)/(gr.rho*gr.major)
    for angle,sign in [(0,1),(sp.pi/2,0),(sp.pi,-1)]:
        assert sp.sign(K.subs({gr.u:0,gr.b:1,gr.R0:3,gr.h:angle}))==sign
    for flow in (-2,-1,1,2):
        for speed in (flow-1,flow+1):
            assert (flow**2-1)-2*flow*speed+speed**2==0


def test_tensors_conformal_scaling_and_exact_limits():
    sect,report=gr.curvature()
    assert report["mixed_components_checked"]==report["entries_each"]==256
    for name in ("static","cyclic"):
        for i,j,k,l in report[name]:
            assert i+j+l+k in report[name]
    # Planar vacuum Kottler has R=4 Lambda and Weyl norm 12*s²/r^6.
    R,_,_,W=gr.invariants(sect)
    env={gr.b:0,gr.u:2,gr.c:0}
    assert sp.factor(R.subs(gr.c,0).subs(gr.b,0).subs(gr.u,2)-4*gr.L)==0
    assert sp.factor(W.subs(env)-12*gr.s**2/2**6)==0
    throat=[x.subs(gr.u,0) for x in sect]
    sphere=throat.copy()
    sphere[-1]+=1/gr.b**2
    assert sp.factor(gr.invariants(sphere)[2]-gr.invariants(throat)[2]-4/gr.b**4)==0
    assert sp.factor(2*(sect[3]-sect[1])/gr.f+2*gr.b**2/gr.rho**4)==0
    d=gr.mining()
    assert d["bulk_nullspace"]==[["3","-3","-6","1"]]
    assert len(d["throat_nullspace"])==3


def test_live_gpu_orbit_and_stress():
    g=gr.gpu()
    assert g["device"]["fp64"] and g["device"]["active_backend"]=="vulkan"
    assert max(g["parity"],g["independent_map_error"],*g["invariant_errors"])<1e-11
    assert g["max_clock_quadrature_error"]<.0005
    assert 0<g["gate_savings"]<1
    tr=np.array(g["representative_tracks"])
    np.testing.assert_allclose(tr[-1,:,2]-tr[0,:,2],4*np.pi,atol=1e-11)
    np.testing.assert_allclose(tr[-1,:,4],tr[0,:,4],atol=1e-11)
    np.testing.assert_allclose(tr[:,1,3]-tr[:,0,3],1.88,atol=1e-14)
    assert np.all(np.diff(tr[:,:,1],axis=0)>0)
    for j,event in enumerate(g["events"]):
        if j%2:
            assert event["flow"]>1 and event["tube"]<0 and np.cos(event["theta_mod"])<0
            assert event["axis_distance_rate"]<0
            assert event["eight_pi_radial_plus_Tkk_cyclic"]<0
        else:
            assert event["flow"] < -1 and event["tube"]>0 and np.cos(event["theta_mod"])>0


def test_hamiltonian_and_saved_result():
    result=gr.high_precision()
    assert float(result["residual_max"])<1e-80 and result["decimal_digits"]==110
    saved=json.loads(gr.OUT.read_text())
    assert saved["high_precision"]==result
    assert saved["invariants"]==gr.mining()
    assert saved["pg"]==gr.pg()
    assert saved["tensors"]==gr.curvature()[1]
    assert saved["gpu"]["winding"]==[0,2,0]


def test_lean_kernel_and_axioms():
    path=gr.ROOT/"lean/EML/GRToroidalBounce.lean"
    source=path.read_text()
    names=set(re.findall(r"^theorem (\w+)",source,re.M))
    assert len(names)>=18 and not re.search(r"\bsorry\b",source)
    run=subprocess.run(["lake","env","lean","EML/GRToroidalBounce.lean"],cwd=path.parents[1],
                       capture_output=True,text=True,check=True)
    rows=re.findall(r"'EML.GRToroidal\.(\w+)' depends on axioms: \[(.*?)\]",run.stdout)
    audited={name for name,_ in rows}
    audited.update(re.findall(r"'EML.GRToroidal\.(\w+)' does not depend on any axioms",run.stdout))
    assert audited==names
    for _,axioms in rows:
        assert set(axioms.split(", "))<={"propext","Classical.choice","Quot.sound"}

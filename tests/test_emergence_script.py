"""Numerical oracles are independent of the EML construction."""
import json
from pathlib import Path

import numpy as np
import pytest

from eml.emergence_script import (catalog, closure_reference, diagnostics, entropy_pair,
                                  material_curves, phase_inputs, real_array, shared_report)
from eml.tree_n import _native

ATOL = 3e-10


def values(name, inputs, *, rates=False):
    return real_array(catalog()[name].evaluate(inputs,"vulkan",rates=rates))


def test_band_edges_and_einstein_planck_derivative():
    T = np.array([.4,.8,1.,1.6])
    k = np.array([0.,.3,.8,1.2])
    data = np.column_stack((T,.5*T+.1,k,.2+T/5))
    v = values("mat_semiconductor_bandgap",data)
    np.testing.assert_allclose(v[:,0],T**1.5*np.exp(-data[:,1]/(2*T)),atol=ATOL)
    np.testing.assert_allclose(v[:,1],1-np.cos(k)*data[:,3],atol=ATOL)
    x = np.array([.1,.5,1.5,3.,5.])
    cv = values("mat_debye_einstein_phonon",x[:,None])[:,0]
    eps = 1e-5
    derivative = (1/np.expm1(x+eps)-1/np.expm1(x-eps))/(2*eps)
    np.testing.assert_allclose(cv,-x*x*derivative,rtol=2e-8)
    assert np.all(np.diff(cv)<0) and cv[0]>.999


def test_landau_bifurcation_and_frenkel_balance():
    T = np.array([.6,1.,1.4,.6,.6])
    psi = np.array([0.,0.,0.,np.sqrt(.4),-np.sqrt(.4)])
    data = np.column_stack((psi,np.ones(5),T,np.ones(5),np.zeros(5),np.full(5,.1)))
    np.testing.assert_allclose(values("mat_landau_phase_crystal",data,rates=True),0,atol=ATOL)
    for shift in (-1e-4,1e-4):
        d = data.copy()
        d[:,0] += shift
        deriv = values("mat_landau_phase_crystal",d,rates=True)[:,0]/shift
        assert deriv[0]>0 and deriv[2]<0 and np.all(deriv[3:]<0)
    cv,ci=.3,.2
    temps=np.array([.4,.8,1.5])
    data = np.array([[cv,ci,.4,.5,.6,.4,t,.3,.05] for t in temps])
    v = values("mat_radiation_defect_healing",data,rates=True)
    want=.4*.5*(1-cv)-.6*np.exp(-.4/temps)*cv*ci
    np.testing.assert_allclose(v[:,0],want,atol=ATOL)
    np.testing.assert_allclose(v[:,0]-v[:,1],.3*ci,atol=ATOL)
    assert np.all(np.diff(v[:,0])<0)


def test_laser_gpu_curve_and_material_branches():
    curves = material_curves("vulkan")
    l = curves["laser"]
    w = np.array(l["pump"])
    n,p = np.array(l["final_inversion"]),np.array(l["final_photons"])
    assert np.array(l["dark_branch_gain"])[w<1/3].max()<0
    assert np.array(l["dark_branch_gain"])[w>1/3].min()>0
    assert p[-1]>100*p[0] and np.all(np.diff(p)>0)
    # High-pump inversion clamps to kappa/c_gain with O(seed) correction.
    assert n[-1]==pytest.approx(.5,abs=.002)
    assert abs(w[-1]*(2-n[-1])-n[-1]-1.1*n[-1]*p[-1])<1e-6
    a,b=curves["landau"]["final_branches"]
    np.testing.assert_allclose(a,-np.array(b),atol=ATOL)
    assert b[0]==pytest.approx(np.sqrt(.45),abs=1e-7) and abs(b[-1])<1e-6


def test_radiolysis_steady_state_and_chain_propagation():
    light=np.array([.1,.4,.9])
    intensity=light*np.exp(-.3*.7*.4)
    r=np.sqrt(.6*intensity/.5)
    pars=np.array([[i,.3,.7,.4,.6,.2,.4,1.,.5,.06] for i in light])
    data=np.column_stack((r,np.full(3,.6),pars))
    flux=values("rad_beer_lambert_and_fluxes",data[:,:-1])
    np.testing.assert_allclose(flux[:,0],intensity,atol=ATOL)
    np.testing.assert_allclose(flux[:,1],flux[:,3],atol=ATOL)
    np.testing.assert_allclose(flux[:,2],.2*np.exp(-.4)*r*.6,atol=ATOL)
    v=values("rad_photochemical_chain_radiolysis",data,rates=True)
    np.testing.assert_allclose(v[:,0],0,atol=ATOL)
    np.testing.assert_allclose(v[:,1],-flux[:,2],atol=ATOL)
    out=catalog()["rad_photochemical_chain_radiolysis"].simulate(
        np.tile([.25,.8],(3,1)),pars,400,400)
    np.testing.assert_allclose(real_array(out)[-1,:,0],r,atol=1e-6)
    assert r[2]/r[0]==pytest.approx(3.)


def test_mined_support_and_counterexamples():
    mined=shared_report()
    assert mined["model_gate_reduction"]>.35
    assert sorted(set(mined["model_rungs"]))==list(range(6))
    mat=np.array(mined["model_report"]["pairwise_shared"])
    np.testing.assert_array_equal(mat,mat.T)
    np.testing.assert_array_equal(mat.diagonal(),mined["model_report"]["model_dag_sizes"])
    rmat=np.array(mined["rung_pairwise_shared"])
    np.testing.assert_array_equal(rmat.diagonal(),mined["joint_gates_by_rung"])
    acts=mined["act_witnesses"]
    assert len(acts)==4
    for w in acts.values():
        assert w["matched_motifs"] and w["template_godel_hex"]
    assert {"rad_einstein_laser_transition","chem_brusselator","bio_replicator"}.issubset(acts["2 multiplicative gain"]["models"])
    assert "postbio_proof_matter_closure" in acts["4 carried state"]["models"]
    assert "field_weyl_phase" not in acts["4 carried state"]["models"]
    d=diagnostics()
    assert d["brusselator"]["max_real_eigenvalue"][0]<0<d["brusselator"]["max_real_eigenvalue"][-1]
    params = [[1.,2.,1.,2.,.1,2.,-.5,.4,.01]]
    rates = values("chem_brusselator_diffusion",params,rates=True)
    np.testing.assert_allclose(rates,[[-.05,.8]],atol=ATOL)
    slow,fast=d["brusselator"]["diffusive_example"]["growth_rates"]
    assert slow<0<fast and d["neuron"]["upcrossings_of_zero"]>=2
    assert entropy_pair(2,1)>0 and entropy_pair(1,1)==0


def test_epistemic_curve_gpu_cpu_and_eigen_threshold():
    mu=np.array([.02,np.log(2.4)/8,.24])
    pars=np.array([[.18,1.5,1.,.24,v,8,2.4,.12] for v in mu])
    ini=np.tile([.12,.85],(3,1))
    model=catalog()["postbio_epistemic_hypercycle"]
    gpu=real_array(model.simulate(ini,pars,250,1))
    cpu=real_array(model.simulate(ini,pars,250,1,"cpu_soa"))
    np.testing.assert_allclose(gpu,cpu,atol=1e-10,rtol=0)
    expected=ini.copy()
    for i in range(250):
        m,f=expected.T
        expected=np.column_stack((m+.12*(.18*np.exp(1.5*m/(1+m))*f-.24*m),
                                  f*(1+.12*(2.4*np.exp(-8*mu)/(1+1.4*f)-1))))
    np.testing.assert_allclose(gpu[-1],expected,atol=ATOL)
    assert gpu[-1,0,1]>.6 and gpu[-1,-1,1]<1e-5
    assert gpu[:,2,0].max()>1.5*ini[2,0] and gpu[-1,2,0]<ini[2,0]/10


def test_live_phase_diagram_gpu_cpu_and_independent_map():
    assert _native().gpu_info()["vulkan_available"]
    mu,k,initial,p=phase_inputs()
    model=catalog()["postbio_proof_matter_closure"]
    gpu=real_array(model.simulate(initial,p,250,25))
    cpu=real_array(model.simulate(initial,p,250,25,"cpu_soa"))
    np.testing.assert_allclose(gpu,cpu,rtol=0,atol=1e-10)
    ref=initial.copy()
    for t in range(1,251):
        ref=closure_reference(ref,p)
        if t%25==0:
            np.testing.assert_allclose(gpu[t//25],ref,atol=1e-10,rtol=0)
    assert gpu.shape==(11,1024,4) and gpu.min()>0
    frac=(gpu[-1,:,0]/gpu[-1,:,:2].sum(axis=1)).reshape(32,32)
    stock=gpu[-1,:,0].reshape(32,32)
    rescued=(frac[:,0,None]<.1)&(frac>=.5)&(stock>.18)&(mu[:,None]>np.log(2.4)/8)
    assert rescued.any() and (gpu[-1,:,:2].sum(axis=1)<.05).any()


def test_saved_experiment():
    path=Path(__file__).resolve().parents[1]/"experiments/materials_radiation_emergence_summary.json"
    doc=json.loads(path.read_text())
    phase=doc["phase_diagram"]
    assert phase["shape"]==[32,32] and phase["steps"]==250
    names,counts=np.unique(phase["regimes"],return_counts=True)
    assert dict(zip(names,counts))==phase["counts"] and set(names)=={"I","II","III","mixed"}
    assert doc["epistemic_curve"]["sweep_shape"]==[32,32]
    h=doc["macro_handoffs"]["0_to_1"]
    assert h["direct_heat"]==pytest.approx(h["heat_from_x_squared_n_times_n_plus_one"])

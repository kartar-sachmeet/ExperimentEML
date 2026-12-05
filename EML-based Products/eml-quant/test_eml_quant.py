import csv
import hashlib
import json
from pathlib import Path
import tempfile

import numpy as np
import pytest

import alpha_discovery as a
import certified_pricing as p
import sde_calibration as s
from eml_core_rs import batch, enumerate_trees, flip, join


def test_frontiers_and_branch():
    frontier=enumerate_trees([0,1,-1],2)
    assert len(frontier)==3 and all(np.isfinite(v).all() for v in frontier)
    assert 1-1j*np.pi in frontier[1]
    assert len(join([0],[0]))==0
    np.testing.assert_array_equal(join(frontier[1],frontier[0],1),join(frontier[1],frontier[0],4))


@pytest.mark.parametrize("sym",[True,False])
def test_tensor(sym):
    rank,adds,moves,w=flip(sym,100000)
    w=w.astype(int)
    idx=np.array([[0,1,2],[1,3,4],[2,4,5]]) if sym else np.arange(9).reshape(3,3)
    target=np.zeros((9,9,9),int)
    for i,j,k in np.ndindex(3,3,3):
        target[idx[i,k],idx[k,j],3*i+j]+=1
    np.testing.assert_array_equal(np.einsum("ai,aj,ak->ijk",*w.transpose(1,0,2)),target)
    assert moves>0 and len(w)==rank and adds==np.count_nonzero(w)-2*rank-9


def test_vm_matches_net_pnl_and_ic():
    x,y,c,exit_cost=a.market(83)
    codes=a.library(70)
    scores=batch(codes,x,y,c,exit_cost=exit_cost[-1])
    for code,(sr,ic) in zip(codes,scores):
        pos=a.position(code,x)
        net=pos*y-abs(np.diff(pos,prepend=0.))*c
        net[-1]-=abs(pos[-1])*exit_cost[-1]
        expected_ic=np.corrcoef(pos,y)[0,1] if pos.std()>0 else 0
        np.testing.assert_allclose([sr,ic],[net.mean()/net.std(ddof=1) if net.std()>0 else 0.,expected_ic],atol=1e-12)
    with pytest.raises(ValueError): batch([[0,255,10]+[255]*12],x,y,c)
    with pytest.raises(ValueError): batch(codes,x,y,-c)


def test_compiled_header_and_bounds():
    with tempfile.TemporaryDirectory(dir=p.HERE) as tmp:
        hdr=Path(tmp)/"certified_bs_pricing.h"
        results=p.benchmark(hdr)
        assert hdr.read_bytes()==(p.HERE/hdr.name).read_bytes()
    for fmt,tolerance,kernel_tol in [("fp32",0.0005,2e-7),("fp64",2e-9,4e-11)]:
        assert all(cert["arb_coefficient_radius"]<1e-55 and cert["max_absolute_error"]<kernel_tol
                   for cert in results["primitive_certificates"][fmt].values())
        stats=results["compiled_benchmark"][fmt]
        assert stats["options_per_second"]>0
        assert all(v<tolerance for stats_by_regime in stats["max_abs"].values() for v in stats_by_regime.values())


def test_heston_and_hmc():
    ref=s.characteristic(0,"reference")
    for scheme,ratio in [("EML-5S",13),("VERLET",3.7)]:
        e=[max(abs(s.characteristic(n,scheme)-ref)) for n in (8,16)]
        assert e[0]/e[1]>ratio
    density=s.sv_posterior()
    q=np.linspace(-.3,.3,12)
    expected=[(density(q+e)[0]-density(q-e)[0])/2e-6 for e in np.eye(12)*1e-6]
    np.testing.assert_allclose(density(q)[1],expected,atol=1e-7)
    for scheme in ("EML-RKN-4S","VERLET"):
        chain=s.hmc(scheme,draws=120,warmup=20)
        assert 0<chain["ess"]<=120 and chain["gradients"]>120*12 and chain["acceptance"]>.5


def test_oos_gate():
    codes=a.library()
    assert len(np.unique(codes,axis=0))==2048
    signal=a.discover(a.market(interaction=True),codes)
    null=a.discover(a.market(null=True),codes)
    assert signal["accepted"] and signal["double_cost_return_sum"]>0
    assert null["dsr"]<.95 and not null["accepted"]
    assert signal["N_trials"]==null["N_trials"]==len(codes)*4
    for train,test in a.folds(9998):
        assert train.stop-1+2+16<test.start


def test_csv_prefix_and_execution_alignment():
    with tempfile.TemporaryDirectory(dir=p.HERE) as tmp:
        path=Path(tmp)/"market.csv"
        rows=[[f"2026-01-{i+1:02}",100,103,99,100+(i%3),90+i] for i in range(24)]
        def load(rows):
            with path.open("w",newline="") as f:
                w=csv.writer(f);w.writerow(["date","open","high","low","close","volume"]);w.writerows(rows)
            return a.load_ohlcv_csv(path)
        full=load(rows);prefix=load(rows[:16])
        for x,z in zip(full,prefix): np.testing.assert_array_equal(x[...,:z.shape[-1]],z)
        assert full[1][0]==102/101-1
        with pytest.raises(ValueError): load(rows[::-1])


def test_saved_evidence_matches_header():
    saved=json.loads((p.HERE/"quant_benchmark_results.json").read_text())
    assert saved["pricing"]["header_sha256"]==hashlib.sha256((p.HERE/"certified_bs_pricing.h").read_bytes()).hexdigest()
    assert saved["alpha"]["random_walk"]["accepted"] is False

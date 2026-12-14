import importlib.util
import math
from pathlib import Path

import numpy as np
import pytest
import torch

from experiments.eml_lm_scaling.corpus import pack, local_documents
from experiments.eml_lm_scaling.models import counts, ladder, TARGETS, compile_slice_to_pure_eml_dag
from experiments.eml_lm_scaling.optimizer import HardwareOptimizerEmulation, ROM
from experiments.eml_lm_scaling.run_scaling_sweep import MODELS, MICRO, train_run, apply_costs
from experiments.eml_lm_scaling.scaling_fit import fit_scaling, compute_optimal


@pytest.fixture(scope="module",autouse=True)
def threads():
    old = torch.get_num_threads()
    torch.set_num_threads(1)
    yield
    torch.set_num_threads(old)


def test_all_rung_parameters():
    with torch.device("meta"):
        for target,shape in zip(TARGETS,ladder(),strict=True):
            census = [counts(m(shape)) for m in MODELS.values()]
            assert census[0]==census[1]==census[2]
            assert census[0]["N_total"]==shape.total
            assert abs(shape.total/target-1)<.02
            assert census[0]["N_non_emb"]==shape.total-256*shape.width


def test_compiler_and_causality():
    for seed in [0,17,222]:
        result = compile_slice_to_pure_eml_dag(seed)
        assert result["max_abs_error"]<1e-11
        assert result["gate0_pole_violations"]==result["multiplications"]==0
    for cls in MODELS.values():
        m = cls(MICRO[0])
        a = torch.arange(6)[None,:]
        b = a.clone()
        b[:,3:] += 100
        torch.testing.assert_close(m(a)[:,:3],m(b)[:,:3])


@pytest.fixture(scope="module")
def corpus():
    docs = list(local_documents(math_docs=128))
    # Real repository prose/code plus all generated derivations. Bound test runtime.
    return pack([doc[:1024] for doc in docs],16)


def test_isolation(corpus):
    k = corpus.manifest["excluded_cross_split_substring_length"]
    seen = set()
    for split in ["val","test","train"]:
        frames = corpus.frames[split]
        windows = {bytes(row) for row in frames}
        assert len(windows)==len(frames)
        snippets = {frame[j:j+k] for frame in windows for j in range(len(frame)-k+1)}
        assert seen.isdisjoint(snippets)
        seen.update(snippets)
    def draw(n):
        return torch.cat([y for _,y in corpus.batches("train",n,3,71)])
    assert torch.equal(draw(48),draw(96)[:3])
    with pytest.raises(ValueError):
        list(corpus.batches("train",16*(1+len(corpus.frames["train"])),1,0))


def test_optimizer_matches_b1_words():
    spec = importlib.util.spec_from_file_location("reference_b1",ROM/"oracle.py")
    oracle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    g = torch.Generator().manual_seed(92)
    w = torch.randn(16,generator=g)
    m,v = torch.zeros_like(w),torch.zeros_like(w)
    config = dict(lr=2**-10,k_wd=17,eps=2**-24)
    for t in [1,2,3,4,31,127,1023,1024]:
        grad = torch.randn(16,generator=g)
        grad[0] = 0
        expected = [oracle.optimizer(a,b,c,e,min(t,1023),10,17) for a,b,c,e in zip(w.tolist(),m.tolist(),v.tolist(),grad.tolist())]
        w,m,v = HardwareOptimizerEmulation.update(w,grad,m,v,t,config)
        assert torch.equal(torch.stack([w,m,v],-1).view(torch.int32),torch.tensor(expected).view(torch.int32))


def test_cpu_smoke_three_rungs(corpus):
    for shape in MICRO:
        rows = []
        for arch in MODELS:
            obs = train_run(corpus,shape,arch,[32,64],seed=42,stream_seed=8,batch=2,val_tokens=32,device="cpu")
            assert [r["D"] for r in obs]==[32,64]
            assert all(r["BPB"]==pytest.approx(r["val_nll_nats"]/math.log(2)) for r in obs)
            rows.append(obs[-1])
        assert len({r["N_total"] for r in rows})==1
        assert rows[1]["val_nll_nats"]!=rows[2]["val_nll_nats"]


def test_fits_holdout_and_costs():
    rows = [dict(N_total=n,D=d,val_nll_nats=1.5+2/n**.3+4/d**.4,architecture="dense",seed=7)
            for n in [10,30,100,300,1000] for d in [100,300,900]]
    fit = fit_scaling(rows,True,bootstrap=6)
    assert fit["parameters"]["alpha"]==pytest.approx(.3,abs=1e-6)
    assert fit["parameters"]["beta"]==pytest.approx(.4,abs=1e-6)
    assert fit["largest_scale"]["rmse"]<1e-9 and fit["R2"]>.9999
    assert fit["bootstrap_success"]==6 and "alpha" in fit["bootstrap_95"]
    curve = compute_optimal(fit["parameters"],12000,6)
    assert curve["N"]*curve["D"]==pytest.approx(2000)
    iso = fit_scaling([r for r in rows if r["D"]==100],bootstrap=4)
    assert iso["parameters"]["alpha"]==pytest.approx(.3,abs=1e-6)
    for r in rows[-3:]:
        r["val_nll_nats"] += 2
    assert fit_scaling(rows,True,bootstrap=0)["largest_scale"]["rmse"]==pytest.approx(2)
    platform = dict(provenance="unit test",clock_hz=1e6,pJ_per_op=2,pJ_per_hbm_byte=3,static_W=1,usd_per_hour=3)
    record = dict(rows[0],platform="fixture",operation_unit="EML gate",counters=dict(cycles=200,ops=500,hbm_bytes=20))
    costs = apply_costs(rows,dict(platforms={"fixture":platform},runs=[record]))
    assert costs[0]["curves"]["joules"][0]["joules"]==pytest.approx(.0002+1060e-12)


def test_pin_level_optimizer_trace():
    # Captured with one active gradient context and 23 zeros per update.
    import struct
    import subprocess
    grads = [.125,-.5,0.,1e-5,-1.2,5.25]
    bits = lambda x: struct.unpack("<I",struct.pack("<f",x))[0]
    commands = [f"write 0 {k} 0 0 {bits(a)}" for k,a in zip((3,4,5),(.6,0,0))]
    for i,g in enumerate(grads,1):
        commands += [f"write 0 1 0 {c} {bits(g if c==0 else 0)}" for c in range(24)]
        commands += [f"run 2 1 0 {i} 10 17"]+[f"read 0 {k} 0 0" for k in (3,4,5)]
    expected = [[1058625869,1015021568,973078528],[1058635093,3175612416,1007140864],
                [1058642151,3173974016,1006862848],[1058647870,3172540080,1006554080],
                [1058658066,3191543888,1029123227],[1058651555,1056843101,1063880499]]
    if (ROM/"bench").is_file():
        pin = subprocess.check_output([ROM/"bench"],input="\n".join(commands)+"\n",
                                      cwd=ROM.parents[2],text=True,timeout=30)
        assert np.array(list(map(int,pin.split()))).reshape(-1,4)[:,1:].tolist()==expected
    w,m,v = [torch.tensor(float(y)) for y in (.6,0,0)]
    for i,g in enumerate(grads,1):
        w,m,v = HardwareOptimizerEmulation.update(w,torch.tensor(g),m,v,i,dict(eps=2**-24,k_wd=17,lr=2**-10))
        assert [bits(y.item()) for y in (w,m,v)]==expected[i-1]


def test_grouped_flash_forward_and_backward():
    from experiments.eml_lm_scaling.models import Signed4
    layer = Signed4(12,20).double()
    x = torch.randn(2,5,12,dtype=torch.float64,requires_grad=True)
    y,reference = layer.flash(x),layer(x)
    torch.testing.assert_close(y,reference)
    delta = torch.randn_like(y)
    args = [x,*layer.parameters()]
    for a,b in zip(torch.autograd.grad(y,args,delta),torch.autograd.grad(reference,args,delta)):
        torch.testing.assert_close(a,b)


def test_paired_exponent_equivalence():
    from experiments.eml_lm_scaling.scaling_fit import optimizer_exponent_comparison
    rows = [dict(N_total=n,D=d,val_nll_nats=2+.01*s+4/n**alpha+6/d**.35,seed=s,architecture=arch)
            for s in (2,3,4) for n in (10,30,100,300,1000) for d in (100,300,900)
            for arch,alpha in [("PureEMLLM",.4),("PureEMLLM_ShiftAdamW",.42)]]
    comparison = optimizer_exponent_comparison(rows,bootstrap=4)
    assert comparison["delta_alpha_shift_minus_ieee"]==pytest.approx(.02,abs=1e-6)
    assert comparison["within_margin"]
    with pytest.raises(ValueError):
        optimizer_exponent_comparison(rows[:-1],bootstrap=4)


def test_measured_board_energy():
    row = dict(architecture="dense",seed=1,N_total=100,D=80,val_nll_nats=2.4)
    platform = dict(provenance="test fixture",clock_hz=1,pJ_per_op=0,pJ_per_hbm_byte=0,static_W=0,usd_per_hour=3.6)
    obs = dict(row,platform="RTX 4090",measurement=dict(seconds=2,joules=400,operations=99,source="meter fixture"),
               operation_unit="FLOPs")
    got = apply_costs([row],dict(platforms={"RTX 4090":platform},runs=[obs]))[0]["curves"]["joules"][0]
    assert got["joules"]==400 and got["cloud_USD"]==pytest.approx(.002)
    assert got["kind"]=="measured"

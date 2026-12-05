"""Reproduce measured evidence from both products. Run with the repository venv."""
import cmath
import hashlib
import json
import math
import os
import platform
import statistics
import struct
import subprocess
import time

import numpy as np

import alpha_discovery as alpha
import certified_pricing as pricing
import sde_calibration as calibration
from eml_core_rs import batch, flip, join

HERE=pricing.HERE


def measure(fn,n,repeats=5):
    value=fn()  # warmup
    times=[]
    for _ in range(repeats):
        start=time.perf_counter_ns()
        value=fn()
        times.append(time.perf_counter_ns()-start)
    return value,dict(units=n,ns=times,units_per_second=n*1e9/statistics.median(times))


def python_join(a,b):
    pack=struct.Struct("=d").pack
    unpack=struct.Struct("=Q").unpack
    def key(z):
        return unpack(pack(z))[0]&~0xffff if z else 0
    left=[cmath.exp(z) for z in a]
    right=[complex(math.log(math.hypot(z.real,z.imag)),math.atan2(z.imag,z.real)) for z in b]
    return sorted({(key(x.real-y.real),key(x.imag-y.imag)) for x in left for y in right})


def engines():
    # Two already-enumerated half-frontiers, with repeats and a branch-cut probe.
    rng=np.random.default_rng(581)
    a=rng.uniform(-1,1,480)+1j*rng.uniform(-1,1,480)
    f=np.r_[a,a[:31],-1+0j]
    expected,py=measure(lambda:python_join(f,f),len(f)**2,3)
    actual,rs=measure(lambda:join(f,f),len(f)**2)
    np.testing.assert_array_equal(actual,np.array(expected,dtype=np.uint64))
    trees=dict(python=py,rust=rs,unique=len(actual),speedup=rs["units_per_second"]/py["units_per_second"])
    flips={}
    for sym in (True,False):
        proposals=2000000
        (r,a,m,w),rate=measure(lambda:flip(sym,proposals),proposals)
        initial_tensor=np.zeros((9,9,9),int)
        index=np.array([[0,1,2],[1,3,4],[2,4,5]]) if sym else np.arange(9).reshape(3,3)
        for i,j,k in np.ndindex(3,3,3):
            initial_tensor[index[i,k],index[k,j],3*i+j]+=1
        w=w.astype(int)
        np.testing.assert_array_equal(np.einsum("ri,rj,rk->ijk",w[:,0],w[:,1],w[:,2]),initial_tensor)
        flips["Sym_3" if sym else "3x3"]=dict(proposals=rate,rank=r,additions=a,accepted=m,
                                               moves_per_second=m*1e9/statistics.median(rate["ns"]))
    codes=alpha.library()
    x,y,c,exit_cost=alpha.market(4098)
    def numpy_scores():
        out=[]
        for code in codes:
            pos=alpha.position(code,x)
            pnl=pos*y-np.abs(np.diff(pos,prepend=0.))*c
            pnl[-1]-=abs(pos[-1])*exit_cost[-1]
            ic=np.corrcoef(pos,y)[0,1] if pos.std()>0 else 0.
            out.append([pnl.mean()/pnl.std(ddof=1) if pnl.std()>0 else 0.,ic])
        return out
    oracle,pyvm=measure(numpy_scores,len(codes)*len(y),3)
    scores,vm=measure(lambda:batch(codes,x,y,c,exit_cost=exit_cost[-1]),len(codes)*len(y))
    np.testing.assert_allclose(scores,oracle,rtol=3e-9,atol=3e-12)
    return dict(workers=8,tree_frontier=trees,flip_graph=flips,alpha_vm=dict(rust=vm,numpy=pyvm,
                speedup=vm["units_per_second"]/pyvm["units_per_second"]))


def main():
    grade="SYNTHETIC_MARKET_BENCHMARK"
    header=HERE/"certified_bs_pricing.h"
    result=dict(environment=dict(cpu=next(l.split(":")[1].strip() for l in open("/proc/cpuinfo")
                                          if l.startswith("model name")),affinity=len(os.sched_getaffinity(0)),
                                 platform=platform.platform(),python=platform.python_version(),numpy=np.__version__,
                                 gcc=subprocess.check_output(["gcc","-dumpfullversion"],text=True).strip(),
                                 rust=subprocess.check_output(["rustc","--version"],text=True).strip()),
                core=engines(),pricing=pricing.benchmark(header),calibration=calibration.benchmark(),
                alpha={key:alpha.discover(alpha.market(**args),grade=grade) for key,args in
                       [("imbalance",{}),("random_walk",dict(null=True)),("interaction_control",dict(interaction=True))]})
    result["pricing"]["header_sha256"]=hashlib.sha256(header.read_bytes()).hexdigest()
    (HERE/"quant_benchmark_results.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()

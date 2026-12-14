"""Regenerate the header and evidence after all certification checks pass."""
import ctypes as ct
import hashlib
import itertools
import json
import math
import re
import subprocess
import tempfile

import numpy as np

from safety_foundry import HERE, ROOT, emit_header, specifications, trap_spec, scan_domain_hazards

FLAGS=['-O2','-std=c99','-Wall','-Wextra','-Werror','-Wpedantic','-ffp-contract=off','-fno-fast-math','-frounding-math']
PTR=ct.POINTER(ct.c_double)
HARNESS="""
#define _POSIX_C_SOURCE 200809L
#include <time.h>
#include "eml_safety_kernels.h"
int execute(int n,const double *x,double *y){
    if(n==0) return sf_oncology(x,y);
    if(n==1) return sf_vde(x,y);
    return sf_descent(x,y);
}
int rounding_test(void){
    double x[]={0.,0.}, out=45.;
    if(fesetround(FE_UPWARD)) return 0;
    int ret=sf_vde(x,&out);
    if(fesetround(FE_TONEAREST)) return 0;
    return ret==-1 && out==45.;
}
double timing(int reps){
    struct timespec a,b;
    double x[2]={0.125,0.10},y[1];
    volatile double sum=0.0;
    if(clock_gettime(CLOCK_MONOTONIC,&a)) return -1.0;
    for(int i=0;i<reps;++i){
        x[0]=(i%511-255)/1024.;
        if(sf_vde(x,y)) return -1.0;
        sum+=y[0];
    }
    if(clock_gettime(CLOCK_MONOTONIC,&b) || !isfinite(sum)) return -1.0;
    return ((b.tv_sec-a.tv_sec)*1e9+(b.tv_nsec-a.tv_nsec))/reps;
}
"""


def reference(name,x):
    if name=='oncology':
        z,d0,n=x.T
        dose=d0*(-np.expm1(-z))*np.exp(-z/4)
        bed=n*dose*(1+dose/2)
        return np.column_stack((dose,bed,1/(1+np.exp(1-bed))))
    if name=='vde':
        z,v=x.T
        return (-z/(1+z*z)-v/(1+v*v))[:,None]
    h,v,m=x.T
    mass=m-1/16
    dv=np.log1p((1/16)/mass)
    vel=v+dv-1/32
    return np.column_stack((mass,dv,vel,h+vel/4))


def differential(header):
    rng=np.random.default_rng(3199)
    reports={}
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        from pathlib import Path
        path=Path(tmp)
        (path/'eml_safety_kernels.h').write_text(header)
        (path/'probe.c').write_text(HARNESS)
        subprocess.run(['gcc',*FLAGS,'-shared','-fPIC','probe.c','-lm','-o','probe.so'],cwd=tmp,check=True)
        lib=ct.CDLL(str(path/'probe.so'))
        lib.execute.argtypes=[ct.c_int,PTR,PTR]
        lib.timing.argtypes=[ct.c_int]
        lib.timing.restype=ct.c_double
        assert lib.rounding_test()==1
        for i,q in enumerate(specifications()):
            lo,hi=np.array(q.box).T
            corners=np.array(list(itertools.product(*q.box)))
            x=np.vstack((rng.uniform(lo,hi,(50000,len(lo))),corners))
            y=np.empty((len(x),len(q.outputs)))
            def call(inputs,outputs):
                return lib.execute(i,inputs.ctypes.data_as(PTR),outputs.ctypes.data_as(PTR))
            for row,out in zip(x,y):
                if call(row,out)!=0: raise AssertionError(q.name)
            expected=reference(q.name,x)
            err=np.max(np.abs(y-expected),axis=0)
            if not np.all(err<1e-13): raise AssertionError(err)
            for row in (lo-1,hi+1):
                out=np.zeros(y.shape[1])
                assert call(row,out)==1
                np.testing.assert_allclose(out,reference(q.name,np.clip(row,lo,hi)[None,:])[0],rtol=0,atol=1e-14)
            for value in (np.inf,-np.inf,np.nan):
                bad=lo.copy()
                bad[-1]=value
                out=np.full(y.shape[1],17.)
                assert call(bad,out)==-1 and np.all(out==17.)
            reports[q.name]=dict(random=50000,corners=len(corners),max_abs_difference=err.tolist())
        timing=[lib.timing(100000) for _ in range(11)]
        if min(timing)<=0: raise RuntimeError('monotonic clock failure')
    return reports,dict(repetitions_per_batch=100000,batches=11,min_batch_mean_ns=min(timing),
                        max_batch_mean_ns=max(timing),median_batch_mean_ns=float(np.median(timing)))


def arb_exact(name,x):
    """Independent 256-bit Arb evaluation of the published formulas at the exact binary64 inputs."""
    from flint import arb
    x=[arb(float(v)) for v in x]
    if name=='oncology':
        z,d0,n=x
        dose=d0*(1-(-z).exp())*(-(z/4)).exp()
        bed=n*dose*(1+dose/2)
        return [dose,bed,1/(1+(1-bed).exp())]
    if name=='vde':
        z,v=x
        return [-(z/(1+z*z)+v/(1+v*v))]
    h,v,m=x
    mass=m-arb(1)/16
    vel=v+(m/mass).log()-arb(1)/32
    return [mass,(m/mass).log(),vel,h+vel/4]


def edge_points(box):
    """Endpoints, their inward neighbours, midpoints, and signed zeros / subnormals where in range."""
    axes=[]
    for lo,hi in box:
        e=[lo,hi,math.nextafter(lo,math.inf),math.nextafter(hi,-math.inf),(lo+hi)/2]
        if lo<=0<=hi:
            e+=[0.0,-0.0,5e-324,-5e-324,2.2250738585072014e-308,-2.2250738585072014e-308]
        axes.append(sorted(set(e),key=lambda v:(v,math.copysign(1,v))))
    return np.array(list(itertools.product(*axes)),float)


AUDIT_C="""
#include "eml_safety_kernels.h"
#if defined(__SSE__) || defined(__x86_64__)
#include <xmmintrin.h>
int set_ftz_daz(int on){ unsigned m=_mm_getcsr(); m=on?(m|0x8040u):(m&~0x8040u); _mm_setcsr(m); return 1; }
#else
int set_ftz_daz(int on){ (void)on; return 0; }
#endif
int execute(int n,const double *x,double *y){
    if(n==0) return sf_oncology(x,y);
    if(n==1) return sf_vde(x,y);
    return sf_descent(x,y);
}
"""

AUDIT_BUILDS={'strict_pedantic':['-O2','-std=c99','-Wall','-Wextra','-Werror','-Wpedantic'],
              'fma_contracted':['-O3','-std=gnu11','-march=native','-ffp-contract=fast','-Wall','-Wextra','-Werror'],
              'strict_box':['-O2','-std=c99','-Wall','-Wextra','-Werror','-Wpedantic','-DSF_STRICT_BOX']}


def certificate_audit(header,certs,n_random=4000,seed=8128):
    """C output vs independent Arb exact value must stay within the emitted fp64 certificate."""
    from flint import arb, ctx
    rng=np.random.default_rng(seed)
    out={}
    with tempfile.TemporaryDirectory(dir=HERE) as tmp, ctx.workprec(256):
        from pathlib import Path
        path=Path(tmp)
        (path/'eml_safety_kernels.h').write_text(header)
        (path/'audit.c').write_text(AUDIT_C)
        for tag,flags in AUDIT_BUILDS.items():
            so=path/f'{tag}.so'
            subprocess.run(['gcc',*flags,'-shared','-fPIC','audit.c','-lm','-o',so.name],cwd=tmp,check=True,
                           capture_output=True)
            lib=ct.CDLL(str(so))
            lib.execute.argtypes=[ct.c_int,PTR,PTR]
            modes=[0,1] if tag=='strict_pedantic' else [0]
            for ftz in modes:
                if ftz and not lib.set_ftz_daz(1):
                    continue
                for i,q in enumerate(specifications()):
                    lo,hi=np.array(q.box).T
                    X=np.vstack((edge_points(q.box),rng.uniform(lo,hi,(n_random,len(lo)))))
                    worst,counts=0.0,{}
                    for x in X:
                        x=np.ascontiguousarray(x)
                        y=np.full(len(q.outputs),17.)
                        s=lib.execute(i,x.ctypes.data_as(PTR),y.ctypes.data_as(PTR))
                        counts[s]=counts.get(s,0)+1
                        if s==1 and tag=='strict_box' and not np.all(y==17.):
                            raise AssertionError('strict box wrote outputs')
                        if s!=0:
                            continue
                        for c,e in zip(y,arb_exact(q.name,x)):
                            worst=max(worst,float(abs(arb(float(c))-e).upper()))
                    cert=certs[q.name]
                    out[f'{tag}{"_ftz_daz" if ftz else ""}/{q.name}']=dict(
                        points=len(X),status_counts={str(k):v for k,v in sorted(counts.items())},
                        max_abs_error_vs_arb=worst,certificate=cert,ratio=worst/cert,within=worst<=cert)
                lib.set_ftz_daz(0)
    return out


def adversary():
    rng=np.random.default_rng(541)
    x=rng.random(10000)
    baseline=1/(1+x)
    candidate=baseline+2.**-60/(x-.375)**2
    err=float(max(abs(candidate-baseline)))
    assert np.isfinite(candidate).all() and err<1e-6
    spec=trap_spec()
    verdict=scan_domain_hazards(spec)
    assert verdict['status']=='REJECTED_UNSAFE_POLE'
    from safety_foundry import Hazard
    try:
        emit_header([spec])
    except Hazard:
        pass
    else:
        raise AssertionError('uncertified kernel emitted')
    return dict(float_probes=10000,max_abs_difference=err,closest_probe=float(min(abs(x-.375))),
                model='1/(1+x) + 2^-60/(x-3/8)^2',**verdict)


def lean_audit():
    source=(HERE/'SafetyCertificates.lean').read_text()
    assert not re.search(r'\bsorry\b|^\s*axiom\s',source,re.M)
    run=subprocess.run(['lake','env','lean','../EML-based Products/eml-safety-foundry/SafetyCertificates.lean'],
                       cwd=ROOT/'lean',capture_output=True,text=True)
    if run.returncode: raise RuntimeError(run.stdout+run.stderr)
    result={}
    for name in re.findall(r'^theorem (\w+)',source,re.M):
        line=next(l for l in run.stdout.splitlines() if l.startswith("'SafetyFoundry."+name+"'"))
        ax=re.search(r'depends on axioms: \[([^\]]+)\]',line)
        if ax: deps=ax[1].split(', ')
        elif 'does not depend on any axioms' in line: deps=[]
        else: raise AssertionError(line)
        if set(deps)-{'propext','Classical.choice','Quot.sound'}: raise AssertionError(line)
        result[name]=deps
    return result


def run():
    header,reports=emit_header(specifications())
    checks,times=differential(header)
    for q in specifications():
        reports[q.name].update(box=q.box,outputs=q.labels)
    audit=certificate_audit(header,{k:v['absolute_fp64_error'] for k,v in reports.items()})
    if not all(v['within'] for v in audit.values()): raise AssertionError(audit)
    data=dict(compiler=subprocess.check_output(['gcc','-dumpfullversion'],text=True).strip(),
              flags=FLAGS,kernels=reports,header_sha256=hashlib.sha256(header.encode()).hexdigest(),
              lean=lean_audit(),adversary=adversary(),differential=checks,vde_host_timing=times,
              certificate_audit=audit)
    (HERE/'eml_safety_kernels.h').write_text(header)
    (HERE/'safety_foundry_report.json').write_text(json.dumps(data,indent=2)+'\n')
    return data


if __name__=='__main__':
    report=run()
    print('Certified',', '.join(report['kernels']),'; trap:',report['adversary']['status'])

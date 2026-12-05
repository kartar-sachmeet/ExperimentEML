"""Generate branchless C99 piecewise Taylor kernels and certify their primitive errors."""
import ctypes
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import flint
import numpy as np
from scipy.special import erfc

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"eml-certify"))
from fp_certification import FLOAT_FORMATS, _out, _arb
from flint import arb

# Integer endpoints and power-of-two scales make floor(x*scale) exact.
SPECS={"phi":(-10,10,16),"exp":(-64,0,8),"log":(0.25,4,64)}
DEG=7


def coefficients(name,x):
    if name=="exp":
        return [x.exp()/math.factorial(k) for k in range(DEG+1)]
    if name=="log":
        return [x.log()]+[(-1)**(k+1)/(k*x**k) for k in range(1,DEG+1)]
    root=arb(2).sqrt()
    phi=(-x/root).erfc()/2
    density=(-x*x/2).exp()/(2*arb.pi()).sqrt()
    terms=[phi,density]
    # Differentiate the Gaussian using f'=-x*f.
    prev,cur=arb(1),-x
    for k in range(2,DEG+1):
        terms.append(density*cur/math.factorial(k))
        prev,cur=cur,-x*cur-(k-1)*prev
    return terms


def table(name,fmtname):
    lo,hi,scale=SPECS[name]
    fmt=FLOAT_FORMATS[fmtname]
    single=fmtname=="fp32"
    ctype="float" if single else "double"
    suffix="f" if single else ""
    label=f"eml_{name}_{fmtname}"
    lo_i,hi_i=int(lo*scale),int(hi*scale)
    rows=[];worst=arb(0);max_radius=arb(0)
    # Bound |f^(8)|. For Phi use Fourier inversion of the Gaussian:
    # integral_0^inf t^7 exp(-t^2/2) dt / pi = 48/pi.
    derivative={"phi":48/arb.pi(),"exp":arb(1),"log":arb(math.factorial(7))/arb(lo)**8}[name]
    h=arb(1)/scale
    remainder=derivative*h**8/math.factorial(8)
    u,eta=_arb(fmt.u),_arb(fmt.eta)
    for j in range(lo_i,hi_i):
        exact=coefficients(name,arb(j)/scale)
        literals=[];errors=[];magnitudes=[]
        for v in exact:
            max_radius=max(max_radius,v.rad().upper())
            # Certify the actual emitted dyadic constant (including subnormals).
            rounded=float(np.float32(float(v))) if single else float(v)
            literals.append(rounded.hex()+suffix)
            errors.append(abs(v-arb(rounded)).upper())
            magnitudes.append(abs(arb(rounded)))
        err=errors[-1];bound=magnitudes[-1]
        for k in reversed(range(DEG)):
            product=h*bound
            mul_err=u*product+eta
            total=product+mul_err+magnitudes[k]
            add_err=u*total+eta
            err=h*err+(u*h+eta)*bound+errors[k]+mul_err+add_err
            bound=total+add_err
        worst=max(worst,(err+remainder).upper())
        rows.append("{"+",".join(literals)+"}")
    tail={"phi":(arb(10)/arb(2).sqrt()).erfc()/2,"exp":arb(-64).exp(),"log":arb(0)}[name]
    # Clamped tails add at most the exact boundary function's tail mass.
    worst+=tail
    assert max_radius < arb("1e-55")
    horner="p[7]"
    for k in reversed(range(DEG)):
        horner=f"({horner}*d+p[{k}])"
    code=f"""static const {ctype} {label}_table[][8] = {{
{(','+chr(10)).join(rows)}
}};
static inline {ctype} {label}({ctype} x) {{
    x=fmin{suffix}({float(hi).hex()}{suffix}, fmax{suffix}({float(lo).hex()}{suffix},x));
    int j=(int)fmin{suffix}({hi_i-1},floor{suffix}(x*{scale}));
    {ctype} d=x-({ctype})j/{scale};
    const {ctype} *p={label}_table[j-({lo_i})];
    return {horner};
}}
"""
    return code,dict(domain=[lo,hi],cells=len(rows),max_absolute_error=_out(worst),
                     arb_coefficient_radius=_out(max_radius),grade="CERTIFIED_ARB_256B")


def generate(path):
    sections=["#ifndef EML_CERTIFIED_BS_H","#define EML_CERTIFIED_BS_H","#include <math.h>"]
    certificates={}
    with flint.ctx.workprec(256):
        for fmt in FLOAT_FORMATS:
            if fmt not in ("fp32","fp64"): continue
            certificates[fmt]={}
            for name in SPECS:
                code,cert=table(name,fmt)
                sections.append(code);certificates[fmt][name]=cert
            typ,sfx=("float","f") if fmt=="fp32" else ("double","")
            sections.append(f"""
/* Positive S,K,T,vol; S/K in [0.25,4], 0 <= r*T <= 64. */
static inline void eml_bs_{fmt}({typ} s,{typ} k,{typ} t,{typ} r,{typ} vol,{typ} out[6]) {{
    {typ} root=sqrt{sfx}(t), w=vol*root;
    {typ} d1=(eml_log_{fmt}(s/k)+(r+0.5{sfx}*vol*vol)*t)/w, d2=d1-w;
    {typ} df=eml_exp_{fmt}(-r*t), disc=k*df;
    {typ} pdf=0.39894228040143267794{sfx}*eml_exp_{fmt}(-0.5{sfx}*d1*d1);
    {typ} p=eml_phi_{fmt}(d1), q=eml_phi_{fmt}(d2);
    out[0]=s*p-disc*q;
    out[1]=disc*eml_phi_{fmt}(-d2)-s*eml_phi_{fmt}(-d1);
    out[2]=p; out[3]=-eml_phi_{fmt}(-d1);
    out[4]=pdf/(s*w); out[5]=s*pdf*root;
}}
""")
    path.write_text("\n".join(sections)+"\n#endif\n")
    return certificates


def inputs():
    rng=np.random.default_rng(39)
    n=65536
    s=rng.uniform(40,200,n)
    k=s*np.exp(rng.uniform(-1.35,1.35,n))
    t=rng.uniform(0.01,2,n)
    t[::3]=1e-4
    k[::9]=s[::9]*(1+rng.uniform(-.001,.001,len(s[::9])))
    return np.column_stack([s,k,t,rng.uniform(0,.09,n),rng.uniform(.08,.65,n)])


def reference(data):
    s,k,t,r,v=data.astype(float).T
    w=v*np.sqrt(t);d=(np.log(s/k)+(r+v*v/2)*t)/w
    p=lambda z: erfc(-z/np.sqrt(2))/2
    kd=k*np.exp(-r*t)
    pdf=np.exp(-d*d/2)/np.sqrt(2*np.pi)
    return np.column_stack([s*p(d)-kd*p(d-w),kd*p(w-d)-s*p(-d),p(d),-p(-d),pdf/(s*w),s*pdf*np.sqrt(t)])


def benchmark(header=None):
    data=inputs(); result={}
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        tmp=Path(tmp)
        if header is None:
            header=tmp/"certified_bs_pricing.h"
        certs=generate(header)
        source=['#include "certified_bs_pricing.h"','#include <stddef.h>']
        for fmt,typ in [("fp32","float"),("fp64","double")]:
            source.append(f"""void run_{fmt}(const {typ} *x,{typ} *out,size_t n) {{
                for(size_t i=0;i<n;i++,x+=5,out+=6) eml_bs_{fmt}(x[0],x[1],x[2],x[3],x[4],out);
            }}""")
        cfile=tmp/"bench.c";cfile.write_text("\n".join(source))
        so=tmp/"bs.so"
        subprocess.run(["gcc","-O3","-std=c99","-Wall","-Wextra","-Werror","-ffp-contract=off",
                        "-fPIC","-shared","-I",str(header.parent),str(cfile),"-lm","-o",str(so)],
                       check=True,env={**os.environ,"TMPDIR":str(tmp)})
        lib=ctypes.CDLL(str(so))
        for fmt,dtype in [("fp32",np.float32),("fp64",np.float64)]:
            x=data.astype(dtype);out=np.empty((len(x),6),dtype)
            run=getattr(lib,"run_"+fmt);ptr=np.ctypeslib.ndpointer(dtype,flags="C_CONTIGUOUS")
            run.argtypes=[ptr,ptr,ctypes.c_size_t];run.restype=None
            run(x,out,len(x))
            timings=[]
            for _ in range(7):
                start=time.perf_counter_ns();run(x,out,len(x));timings.append(time.perf_counter_ns()-start)
            errors=abs(out-reference(x))
            names=("call","put","delta_call","delta_put","gamma","vega")
            masks={"all":np.ones(len(x),bool),"deep_itm":x[:,0]/x[:,1]>2,
                   "deep_otm":x[:,0]/x[:,1]<0.5,"near_expiry":x[:,2]==dtype(1e-4)}
            result[fmt]=dict(options=len(x),timings_ns=timings,options_per_second=len(x)*1e9/np.median(timings),
                             max_abs={m:dict(zip(names,map(float,errors[mask].max(axis=0)))) for m,mask in masks.items()})
    return dict(primitive_certificates=certs,compiled_benchmark=result)

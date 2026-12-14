"""Generate deterministic input sweeps, independent integer-domain results and FP64 references."""
from pathlib import Path
import json, math, struct
import numpy as np

D=Path(__file__).parent
ROM=D.parent/'ensemble_champion'
C=24
N=4
def table(name):
    return np.array([int(s,16) for s in (ROM/(name+'.hex')).read_text().split()],dtype=np.int64)
exp,log=table('exp'),table('log')
converts=[table('convert'+str(i)) for i in range(4)]
bias=[table('refined/'+t+'bias') for t in ('exp','log')]
def sign(x,w):
    return (x^(1<<(w-1)))-(1<<(w-1))
def interp(tab,bias_table,index,rem):
    word=tab[index]
    corr=sign(bias_table[(index//64)*32+(rem//256)],9)
    return (word>>22)+np.where(rem==0,0,corr)+(((word%2**22)*rem+4096)>>13)
def cell(a,b):
    # Integer range reduction, piecewise table evaluation, exponent alignment and float RNE.
    fixed=np.trunc(np.where(np.abs(a)>=128,96,np.abs(a))*2**24).astype(np.int64)*np.where(a<0,-1,1)
    z=sign(sum(t[(fixed>>(8*i))%256] for i,t in enumerate(converts))%2**36,36)
    ze=z>>26
    xm=2**31+interp(exp,bias[0],(z>>16)%1024,(z>>3)%8192)
    m,e=np.frexp(np.where(b>0,b,2**-22))
    frac=((2*m-1)*2**23).astype(np.int64)
    ln=np.rint((e-1).astype(np.float64)*math.log(2)*2**31).astype(np.int64)+interp(log,bias[1],frac>>13,frac%8192)
    lm=np.abs(ln)
    le=np.where(lm==0,-127,np.frexp(lm)[1]-32)
    lm=np.where(le>=0,lm>>np.maximum(le,0),lm<<np.maximum(-le,0))
    xm=np.where(ze < -126,0,np.where(ze>127,2**32-1,xm))
    ze=np.clip(ze,-127,127)
    base=np.maximum(ze,le)
    total=(xm>>(base-ze))+np.where(ln>=0,-1,1)*(lm>>(base-le))
    v=np.ldexp(total.astype(np.float64),base.astype(int)-31)
    # The datapath saturates to +-FLT_MAX instead of producing infinity.
    v=np.clip(v,-3.4028234663852886e38,3.4028234663852886e38)
    return v.astype(np.float32).astype(np.float64)
def run(p,original,distinct):
    inputs=np.tile(original,(N*C,1))
    if distinct=='adjacent_binary32':
        # Seven independent one-ULP variations give distinct neighboring vectors.
        # Start on the binary32 lattice so the host and FP64 oracle see identical inputs.
        inputs=inputs.astype(np.float32)
        for bit,col in enumerate(np.flatnonzero(original)[:7]):
            use=(np.arange(N*C) >> bit) & 1
            inputs[:,col]=np.where(use,np.nextafter(inputs[:,col],np.float32(np.inf)),inputs[:,col])
        inputs=inputs.astype(float)
        assert len(np.unique(inputs,axis=0))==N*C
    elif distinct=='last_coordinate':
        inputs[:,-1]+=(np.arange(N*C)-(N*C-1)/2)*1e-5
    elif distinct=='first_coordinate':
        inputs[:,0]+=(np.arange(N*C)-(N*C-1)/2)*1e-5
    slot=np.zeros((336,N*C));ref=slot.copy()
    slot[0]=1;ref[0]=1
    slot[1:1+len(original)]=inputs.T.astype(np.float32)
    ref[1:1+len(original)]=inputs.T
    flags=[]
    for pc,(dst,l,r) in enumerate(g for level in p['levels'] for g in level):
        for idx in np.flatnonzero(slot[r]<=0):flags.append((pc,int(idx)))
        slot[dst]=cell(slot[l],slot[r])
        ref[dst]=np.exp(ref[l])-np.log(ref[r])
    roots=p['output_slots']
    gold=ref[roots].T if distinct!='canonical' else np.tile(p['golden_fp64_output'],(N*C,1))
    assert np.isfinite(gold).all()
    result=slot[roots].T
    return inputs,result,gold,flags
programs=json.loads((D.parent/'fixtures/wavefront_programs.json').read_text())
with (D/'vectors.txt').open('w') as f:
 for name,p in programs.items():
    print(name,p['num_vars'],p['num_outputs'],p['dag_gates'],file=f)
    print(*p['output_slots'],file=f)
    for level in p['levels']:
        for gate in level:print(*gate,file=f)
    for distinct in ('canonical','adjacent_binary32','last_coordinate','first_coordinate'):
        inputs,res,gold,flags=run(p,np.array(p['sample_input']),distinct)
        print(name,distinct,'maxerr',np.max(np.abs(res-gold)),'flag events',len(flags),flush=True)
        for a,b,c in zip(inputs,res,gold):
            print(*a,*b.astype(np.float32).view(np.uint32),*c,file=f)
        print(len(flags),file=f)
        for pc,tag in flags:print(pc,tag,file=f)

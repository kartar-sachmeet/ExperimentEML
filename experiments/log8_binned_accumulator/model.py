"""Independent model: vectors, expected hashes, and numerical error of the two accumulators."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'hardware/r2_tile/r2_4way_pnr'))
VEC=Path(sys.argv[1]); VEC.mkdir(parents=True,exist_ok=True)
import numpy as np
from gen_matched_vectors import enc_log8
C=[16384,15024,13777,12634,11585,10624,9742,8933]
rng=np.random.default_rng(20261225); T=512
def grp(a):
    for t in range(0,T,32): a[t:t+32]/=np.abs(a[t:t+32]).max(0,keepdims=True)
    return a
X=np.vectorize(enc_log8)(grp(rng.standard_t(4.,(T,16)))); Wt=np.vectorize(enc_log8)(grp(rng.standard_t(4.,(T,16))))
for n,a in(('x16',X),('w16',Wt)):
    open(VEC/f'{n}.hex','w').write('\n'.join('%032x'%sum(int(v)<<8*i for i,v in enumerate(r)) for r in a)+'\n')
def prod(x,w,B):
    mx,mw=x&127,w&127; k=mx+mw-2
    if not mx or not mw or k>>3>15: return 0,0
    low=3-B; b=(k&7)>>low if B else 0
    m=C[k&((1<<low)-1)]>>(k>>3)
    return b,(-m if (x^w)&128 else m)
def expect(kind,B):
    M=(1<<32)-1; h=0; R=lambda h:((h<<1)|(h>>127))&((1<<128)-1)
    st={}
    def fold():
        y=0
        for (col,_,_),v in st.items(): y^=(v&M)<<(32*col)
        return y
    for t in range(T):
        if t%32==0: st={}
        if t%32==31: h=R(h)^fold()
        it=[(j,r,X[t,j],Wt[t,r]) for j in range(4) for r in range(4)] if kind=='t' else [(0,0,X[t,i],Wt[t,i]) for i in range(16)]
        for j,r,x,w in it:
            b,v=prod(int(x),int(w),B); st[j,r,b]=st.get((j,r,b),0)+v
    return '%032x'%(h^fold())
for n,k,B in(('t_base','t',0),('t_base29','t',0),('t_bin2','t',1),('t_bin8','t',3),('s_base','s',0),('s_bin8','s',3)):
    open(VEC/f'{n}.hash','w').write('FINAL_HASH '+expect(k,B)+'\n')
# numerical error against the exact value of the stored Log8 numbers
dec=lambda c: np.where(c&127,(1-2.*(c>>7))*2.**((1-(c&127))/8),0)
enc=np.vectorize(enc_log8); print('depth | rms error of dot / rms dot:  table+shift , 8 bins , Log8 input rounding itself')
for D in(1536,8960):
    e0=[];e8=[];q=[];ref=[]
    for s in range(40):
        a=rng.standard_t(4.,D);b=rng.standard_t(4.,D); a/=abs(a).max(); b/=abs(b).max()
        ca,cb=enc(a),enc(b); ex=(dec(ca)*dec(cb)).sum()
        k=(ca&127)+(cb&127)-2; ok=((ca&127)>0)&((cb&127)>0)&(k>>3<16); sg=np.where((ca^cb)&128,-1,1)
        t0=np.where(ok,sg*(np.array(C)[k&7]>>(k>>3)),0).sum()/16384
        t8=(np.where(ok,sg*(16384>>(k>>3)),0)*2.**(-(k&7)/8)).sum()/16384
        e0.append(t0-ex);e8.append(t8-ex);q.append(ex-(a*b).sum());ref.append((a*b).sum())
    r=lambda v:np.sqrt(np.mean(np.square(v))); print(D,*('%.2e'%(r(v)/r(ref)) for v in(e0,e8,q)))

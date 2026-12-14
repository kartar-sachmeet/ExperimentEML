"""Gate-accurate scalar replay and precision sensitivity on the canonical fixtures."""
import json, math, struct
from pathlib import Path
D=Path(__file__).parent
programs=json.loads((D.parent/'fixtures/wavefront_programs.json').read_text())

def quantize(x, frac):
    if not x: return 0.
    u,e=math.frexp(x)
    return math.ldexp(round(u*2**(frac+1)),e-frac-1)

def evaluate(program, frac=23, fixed_bits=24, conversion_bits=26, rem_bits=13, curvature=False, minimax=False, rounded=False):
    slot=[0.]*336
    slot[:program['num_vars']+1]=[1.]+[struct.unpack('f',struct.pack('f',x))[0] for x in program['sample_input']]
    reference=[0.]*336
    reference[:program['num_vars']+1]=[1.]+program['sample_input']
    tables=[[int(v,16) for v in (D/(n+'.hex')).read_text().split()] for n in ('exp','log')]
    if minimax:
        for t,fn in enumerate([lambda x:2**x-1,math.log1p]):
            bases=[]
            for i in range(1025):
                x=i/1024
                second=math.log(2)**2*2**x if t==0 else -1/(1+x)**2
                bias=-second/(16*1024**2) if 0<i<1024 else 0
                bases.append(round((fn(x)+bias)*2**31))
            tables[t]=[(bases[i]<<22)+(bases[i+1]-bases[i]) for i in range(1024)]
    flags=[]
    def interp(tab,i,rem):
        word=tables[tab][i]
        error=0
        if curvature and rem:
            anchor=(i//64+.5)/16
            f=((rem*32//2**rem_bits)+.5)/32
            second=math.log(2)**2*2**anchor if tab==0 else -(1+anchor)**-2
            error=round(-second*f*(1-f)*1024)
        return error+(word>>22)+(((word%2**22)*rem+(1<<(rem_bits-1)))>>rem_bits)
    def gate(a,b):
        fixed=(round if rounded else int)(min(96,abs(a))*2**fixed_bits)*(-1 if a<0 else 1)
        # Sum independently rounded byte-conversion ROM values. Sign-extend the final byte.
        terms=[]
        for shift in range(0,fixed_bits+8,8):
            v=fixed>>shift
            if shift+8<fixed_bits+8: v &= 255
            terms.append(round(v*2**(shift+conversion_bits-fixed_bits)/math.log(2)))
        z=sum(terms)+(1<<(conversion_bits-11-rem_bits) if rounded else 0); ze=z>>conversion_bits
        xm=2**31+interp(0,(z>>(conversion_bits-10))%1024,(z>>(conversion_bits-10-rem_bits))%(1<<rem_bits))
        b=b if b>0 else 2**-22
        mant,exp=math.frexp(b); fm=int((mant*2-1)*2**(10+rem_bits))
        ln=round((exp-1)*math.log(2)*2**31)+interp(1,fm>>rem_bits,fm%2**rem_bits)
        lm=abs(ln)
        le=lm.bit_length()-32 if lm else -127
        lm=lm>>le if le>=0 else lm<<-le
        if ze < -126: ze,xm=-127,0
        e=max(ze,le)
        total=(xm>>(e-ze))+(-1 if ln>=0 else 1)*(lm>>(e-le))
        return quantize(math.ldexp(total,e-31),frac)
    i=0
    for level in program['levels']:
        for dst,l,r in level:
            if slot[r]<=0: flags.append(dict(pc=i,rhs=slot[r],fp64_rhs=reference[r]))
            a,b=reference[l],reference[r]
            reference[dst]=math.exp(min(a,88.))-math.log(b if b>0 else 2**-22)
            slot[dst]=gate(slot[l],slot[r]);i+=1
    errors=[slot[i]-v for i,v in zip(program['output_slots'],program['golden_fp64_output'])]
    return dict(flags=flags,max_abs_err=max(map(abs,errors)))
if __name__=='__main__':
    out={}
    for name,settings in [('linear_interpolation',(23,24,26,13)),('as_built',(23,24,26,13,True)),('extended_linear',(27,28,30,17))]:
        out[name]={k:evaluate(v,*settings) for k,v in programs.items()}
    (D/'precision.json').write_text(json.dumps(out,indent=2)+'\n')

"""Integer table oracle; binary32 additions round independently using struct.pack."""
import math
from pathlib import Path
import struct

D = Path(__file__).parent
Q = 1 << 24
def f32(x):
    # The tile uses zero for underflow and largest finite magnitude for overflow.
    limit = float.fromhex('0x1.fffffep127')
    if abs(x)>limit:
        return math.copysign(limit,x)
    rounded=struct.unpack('<f',struct.pack('<f',x))[0]
    return 0. if abs(rounded)<2**-126 else rounded

def bits(x):
    return struct.unpack('<I',struct.pack('<f',x))[0]

def value(word):
    return struct.unpack('<f',struct.pack('<I',word))[0]

def table(name):
    return [int(x,16) for x in (D/(name+'.hex')).read_text().splitlines()]

TABLE = {n:table(n) for n in ('log','exp','bias1','bias2')}
CONSTANTS = {n:[table(n+str(k)) for k in range(5)] for n in ('ln2','loge')}
def signed(x, width):
    return (x+(1<<(width-1)))%(1<<width)-(1<<(width-1))

def constant(name, x):
    return signed(sum(t[(x>>(8*k))&(3 if k==4 else 255)] for k,t in enumerate(CONSTANTS[name])),34)

def interp(name,index,rem):
    word=TABLE[name][index]
    return (word>>17)+(((word%2**17)*rem+2048)>>12)

def logq(x):
    word=bits(x)
    return (((word>>23)&255)-127)*Q+interp('log',(word>>13)&1023,(word>>1)&4095)

def expq(q, negative=False, zero=False):
    e=q//Q
    frac=interp('exp',(q>>14)&1023,(q>>2)&4095)
    mant=(frac>>1)+int(bool(frac&1) and bool(frac&2))
    e+=127+(mant>>23)
    if zero or e<=0:
        return 0.
    if e>=255:
        return value((int(negative)<<31)|0x7f7fffff)
    return value((int(negative)<<31)|(e<<23)|(mant&0x7fffff))

def forward(a,b):
    u=constant('loge',math.trunc(max(-256.,min(256.,a))*Q))
    v=logq(b)
    return f32(expq(u)-f32(constant('ln2',v)/Q)),(u,v)

def backward(g, tape, right=False):
    return expq(logq(g)+(-tape[1] if right else tape[0]),(g<0)^right,g==0)

def reduce24(g):
    g=list(g)
    for _ in range(3):
        g=[f32(a+b) for a,b in zip(g[::2],g[1::2])]
    return f32(f32(g[0]+g[1])+g[2])

def optimizer(w,m,v,g,t,lr,wd):
    t=min(t,1023)
    square=expq(2*logq(g),zero=g==0)
    m=f32(f32(m-f32(m/8))+f32(g/8))
    v=f32(f32(v-f32(v/32))+f32(square/32))
    root=expq((logq(v)+TABLE['bias2'][t])//2,zero=v==0)
    denom=f32(root+2**-24)
    step=expq(logq(m)+TABLE['bias1'][t]-logq(denom)-lr*Q,m<0,m==0)
    return f32(f32(w-f32(w/2**wd))-step),m,v

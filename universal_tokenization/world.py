from itertools import product
import hashlib
import numpy as np
from core import CoordinateSystem, UniversalToken, TokenSequence

# No random scene fingerprints. Each renderer consumes only the physical factors.
names = "shape color count side orientation size motion height".split()
words = [('kite','arrow'),('red','blue'),('one','two'),('left','right'),
         ('up','down'),('small','large'),('west','east'),('low','high')]

def render(row):
    shape,color,count,side,orient,size,motion,height = row
    a,b,c,d,e,f,g,h = [w[i] for w,i in zip(words,row)]
    text = f"{c} {f} {b} {a}{'s' if count else ''} pointing {e} on the {d}, {h} above the floor, moving {g}."
    symbolic = f"(move {g} (at {d} {h} (repeat {c} (face {e} ({a} {b} {f})))))"
    y,x = np.indices((32,32))
    frames = []
    for t in [-1,0,1]:
        im = np.zeros((32,32,3),np.uint8)
        im[30]=90
        for j in range(count+1):
            cx = 8+15*side+(2*motion-1)*2*t
            cy = 21-11*height+(2*j-count)*5
            u,v = abs(x-cx),(y-cy)*(1-2*orient)
            r = 3+size
            if shape:
                mask = ((v>=-r)&(v<=0)&(u<=v+r))|((u<2)&(v>0)&(v<=r))
            else:
                mask = (u+abs(v)<=r)&(v<r-1)
            im[mask] = (244,55,34) if not color else (30,75,244)
        frames.append(im)
    # Sound from impacts. Flight time depends on height, resonance on shape/size.
    time = np.arange(2048)/8000
    audio = np.zeros_like(time)
    for j in range(count+1):
        dt = np.maximum(0,time-.035*height-.09*j)
        audio += np.exp(-32*dt)*np.sin(2*np.pi*(420+190*shape-120*size)*dt)
    return dict(image=frames[1],symbol=symbolic,text=text,audio=audio,video=np.stack(frames))

def world(seed):
    rows=np.array(list(product(range(2),repeat=8)))
    fold={17:0,31:1,53:2,71:3,97:0,109:1,127:2,149:3}.get(seed,0)
    train=((rows[:,0]^rows[:,2])!=fold//2)|((rows[:,1]^rows[:,3])!=fold%2)
    rng=np.random.default_rng(seed)
    perm=np.r_[rng.permutation(np.where(train)[0]),rng.permutation(np.where(~train)[0])]
    return rows[perm],int(train.sum())

def tokenize(raw, scramble=None):
    tokens=[]
    if isinstance(raw,str):
        parts=raw.replace('(',' ').replace(')',' ').replace(',','').replace('.','').split()
        for j,w in enumerate(parts):
            v=np.zeros(192)
            v[int.from_bytes(hashlib.sha256(w.encode()).digest()[:4],'little')%192]=1
            tokens.append(UniversalToken(v,(j,)))
        axes=('word',)
    elif raw.ndim==1:
        for j,a in enumerate(raw.reshape(8,-1)):
            v=np.zeros(192)
            v[j*24:(j+1)*24]=np.abs(np.fft.rfft(a))[:120].reshape(24,5).mean(1)
            tokens.append(UniversalToken(v,(j,),256))
        axes=('window',)
    else:
        frames=raw.reshape(-1,32,32,3).astype(float)/255
        # Video keeps a temporal difference in channel 1.
        im=frames[len(frames)//2].copy()
        if len(frames)>1:
            im[:,:,1]=(frames[-1]-frames[0]).sum(2)
        blocks=im.reshape(8,4,8,4,3).mean((1,3)).reshape(64,3)
        coords=np.arange(64) if scramble is None else scramble.permutation(64)
        for b,j in zip(blocks,coords):
            v=np.zeros(192)
            v[3*j:3*j+3]=b
            tokens.append(UniversalToken(v,divmod(int(j),8),4))
        axes=('row','column')
    return TokenSequence(CoordinateSystem(axes),tokens)

def dataset(seed):
    rows,n=world(seed)
    obs=[render(r) for r in rows]
    raw={m:[s[m] for s in obs] for m in obs[0]}
    tok={m:[tokenize(a) for a in samples] for m,samples in raw.items()}
    x={m:np.stack([t.pool() for t in seq]) for m,seq in tok.items()}
    return rows,n,raw,tok,x

def local_features(images):
    """Exploratory. Replace pooled green by relative foreground statistics.
    No correspondence, object labels, word indices or scene parameters.
    """
    a=np.asarray(images).astype(float)/255
    patches=a.reshape(-1,8,4,8,4,3).mean((2,4))
    mask=np.ptp(a,axis=3)>.1
    pad=np.pad(mask,((0,0),(1,1),(1,1)))
    # Six neighbor occupancy bits for each colored pixel.
    code=np.zeros_like(mask,dtype=int)
    for dy in (0,2):
        for dx in (0,1,2):
            code=2*code+pad[:,dy:dy+32,dx:dx+32]
    hist=np.stack([np.bincount(c[m],minlength=64) for c,m in zip(code,mask)])
    patches[:,:,:,1]=(hist/np.maximum(hist.sum(1,keepdims=True),1)*8).reshape(-1,8,8)
    return patches.reshape(-1,192)

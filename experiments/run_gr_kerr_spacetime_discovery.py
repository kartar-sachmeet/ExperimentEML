"""Exact coordinate curvature of Kerr and its rotating Simpson–Visser deformation."""
from functools import cache
from itertools import combinations, permutations, product
from pathlib import Path
import json
import re
import subprocess
import sys

import mpmath as mp
import numpy as np
import sympy as sp
from flint import fmpz_mpoly_ctx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eml import lagrangian_compiler as lc, tree_n

u,c,a,s,w = variables = sp.symbols('u c a s w', real=True)
ctx = fmpz_mpoly_ctx.get(tuple(map(str,variables)))
pairs = tuple(combinations(range(4),2))
LEAN = ROOT/'lean/EML/GRKerrSpacetime.lean'
OUT = Path(__file__).with_name('gr_kerr_spacetime_summary.json')


class Rat:
    """Reduced multivariate rational functions using FLINT polynomial gcd."""
    def __init__(self, num, den=1):
        num = ctx.constant(num) if isinstance(num,int) else num
        den = ctx.constant(den) if isinstance(den,int) else den
        if den.is_zero():
            raise ZeroDivisionError
        fac = num.gcd(den)
        self.n, self.d = num//fac, den//fac

    def __add__(self, other):
        if isinstance(other,int): other = Rat(other)
        return Rat(self.n*other.d+other.n*self.d,self.d*other.d)

    __radd__ = __add__

    def __neg__(self):
        return Rat(-self.n,self.d)

    def __sub__(self, other):
        return self + -other

    def __mul__(self, other):
        if isinstance(other,int): return Rat(self.n*other,self.d)
        return Rat(self.n*other.n,self.d*other.d)

    __rmul__ = __mul__

    def derivative(self, index):
        return Rat(self.n.derivative(index)*self.d-self.n*self.d.derivative(index),self.d*self.d)

    def sym(self):
        def poly(v):
            return sp.Poly.from_dict({k:int(n) for k,n in v.terms()}, variables).as_expr()
        return sp.factor(poly(self.n)/poly(self.d))

    @classmethod
    def from_sym(cls, expr):
        num,den=sp.cancel(expr).as_numer_denom()
        def poly(e):
            return ctx.from_dict({k:int(v) for k,v in sp.Poly(e,*variables).terms()})
        return cls(poly(num),poly(den))


bounce_scale=sp.Symbol('b', positive=True)


@cache
def metric4d(bounce=False):
    coords=tuple(lc.var(i) for i in range(4))
    rad,chi=coords[1].expr,coords[2].expr
    U=sp.sqrt(rad**2+bounce_scale**2) if bounce else rad
    sigma=U**2+a*a*chi**2
    delta=U**2-s*U+a*a
    H=1-chi**2
    metric=sp.diag(s*U/sigma-1,sigma/delta,sigma/H,H*(U**2+a*a+s*U*a*a*H/sigma))
    metric[0,3]=metric[3,0]=-s*U*a*H/sigma
    return lc.Metric4D(metric.tolist(),coords)


@cache
def geometry():
    # u(r) is a jet coordinate: u'=w, w'=(1-w²)/u. This single rational
    # field covers Kerr (u=r,w=1) and the bounce (u²=r²+b²,w=r/u).
    sigma=u*u+a*a*c*c
    model=metric4d()
    sub={model.coordinates[1].expr:u,model.coordinates[2].expr:c}
    metric=sp.Matrix([[model.metric[i,j].expr.xreplace(sub) for j in range(4)] for i in range(4)])
    assert sp.factor(metric.det()+sigma**2)==0
    def matrix(t):
        return [[Rat.from_sym(t[i,j].expr.xreplace(sub)) for j in range(4)] for i in range(4)]
    g,inv=matrix(model.metric),matrix(model.inverse)
    slope=Rat(ctx.gen(4))
    accel=Rat(1-ctx.gen(4)**2,ctx.gen(0))
    zero=Rat(0)
    def diff(z,i):
        if i==1: return z.derivative(0)*slope+z.derivative(4)*accel
        return z.derivative(1) if i==2 else zero
    @cache
    def gamma(i,j,k):
        return Rat(1,2)*sum(inv[i][n]*(diff(g[n][k],j)+diff(g[n][j],k)-diff(g[j][k],n))
                            for n in range(4) if not inv[i][n].n.is_zero())
    @cache
    def mixed(i,j,k,m):
        if k==m: return zero
        if k>m: return -mixed(i,j,m,k)
        return diff(gamma(i,j,m),k)-diff(gamma(i,j,k),m)+sum(
            gamma(i,k,n)*gamma(n,m,j)-gamma(i,m,n)*gamma(n,k,j) for n in range(4))
    ric=[[sum(mixed(k,i,k,j) for k in range(4)) for j in range(4)] for i in range(4)]
    raised=[[sum(inv[i][k]*ric[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
    scalar=sum(raised[i][i] for i in range(4))
    ric2=sum(raised[i][j]*raised[j][i] for i,j in product(range(4),repeat=2))
    down=[[sum(g[i][n]*mixed(n,j,k,m) for n in range(4)) for k,m in pairs] for i,j in pairs]
    def covariant(i,j,k,l):
        if i==j or k==l: return zero
        sign=(1 if i<j else -1)*(1 if k<l else -1)
        return sign*down[pairs.index(tuple(sorted((i,j))))][pairs.index(tuple(sorted((k,l))))]
    for i,j,k,l in product(range(4),repeat=4):
        recovered=sum(inv[i][v]*covariant(v,j,k,l) for v in range(4))
        if not (mixed(i,j,k,l)-recovered).n.is_zero():
            raise AssertionError(('Riemann component',i,j,k,l))
    biv=[[inv[i][k]*inv[j][m]-inv[i][m]*inv[j][k] for k,m in pairs] for i,j in pairs]
    right=[[sum(down[i][k]*biv[k][j] for k in range(6)) for j in range(6)] for i in range(6)]
    K=4*sum(right[i][j]*right[j][i] for i,j in product(range(6),repeat=2))
    vol=Rat.from_sym(-1/sigma)
    P=4*vol*sum(int(sp.LeviCivita(*p,*t))*sum(right[i][k]*down[j][k] for k in range(6))
                for i,p in enumerate(pairs) for j,t in enumerate(pairs) if not set(p)&set(t))
    kerr_ricci=[sp.factor(ric[i][j].sym().subs(w,1)) for i in range(4) for j in range(i,4)]
    if any(kerr_ricci): raise AssertionError(kerr_ricci)
    return dict(R=scalar.sym(),Ric2=ric2.sym(),K=K.sym(),P=P.sym(),
                ricci=[ric[i][j].sym() for i in range(4) for j in range(i,4)],
                omega=sp.factor(-metric[0,3]/metric[3,3]))

d,h,m=sp.symbols('d h m',real=True)


def throat_polynomials(g):
    # Multiply out all metric denominators; parametrize with dimensionless
    # d=(a χ/b)^2, h=(a/b)^2, m=s/b and b=u on the throat.
    result={}
    for key,scale in [('R',(1+d)**3),('Ric2',2*(1+d)**6),('K',(1+d)**6)]:
        expr=g[key].subs({w:0,u:1,s:m})
        poly=sp.Poly(sp.cancel(expr*scale.subs(d,(a*c)**2)),a,c)
        result[key]=sp.collect(sum(v*d**(j//2)*h**((i-j)//2) for (i,j),v in poly.terms()),m)
    return result


def observables(g):
    throat=throat_polynomials(g)
    sub={d:(a*c/u)**2,h:(a/u)**2,m:s/u}
    # Evaluate in normalized coordinates to avoid large coordinate powers.
    result={k:sp.factor(g[k].subs(w,1)) for k in ('K','P')}
    for k,den in [('R',u**2*(1+sub[d])**3),('Ric2',2*u**4*(1+sub[d])**6),
                  ('K',u**4*(1+sub[d])**6)]:
        result['throat_'+k]=sp.horner(throat[k],m,d,h).subs(sub)/den
    result['norm']=144*s**4/(u*u+(a*c)**2)**6
    result['omega']=s*u*a/((u*u+a*a)*(u*u+(a*c)**2)+s*u*a*a*(1-c*c))
    return result


def gpu_batch(g):
    obs=observables(g)
    slots=(u,c,a,s)
    dag=lc.lower_to_eml_dagn([p.xreplace({v:lc.var(i).expr for i,v in enumerate(slots)})
                              for p in obs.values()])
    # The native API takes prefix trees. Cut at DAG wavefronts and feed the
    # previous wires as VarN to keep transfer size linear in the shared DAG.
    levels={}
    waves=[]
    for i,(left,right) in enumerate(dag.gates):
        level=1+max(levels.get(left,-1),levels.get(right,-1))
        levels[i]=level
        if level==len(waves): waves.append([])
        waves[level].append(i)
    masks=[]
    for root in dag.roots:
        live={root}
        for i in reversed(range(len(dag.gates))):
            if i in live: live.update(dag.gates[i])
        masks.append(live)
    points=np.array([[1.18,.53,.63,.87],[1.27,.57,.61,.92],[1.39,.62,.70,.96]])
    ideal=np.array([sp.lambdify(slots,p,'numpy')(*points.T) for p in obs.values()]).T
    info=tree_n._native().gpu_info()
    if not info['vulkan_available'] or not info['fp64']: raise RuntimeError(info)
    banks=[{-1:np.ones(len(points)),**{-2-i:points[:,i] for i in range(4)}} for _ in range(2)]
    counts=np.zeros(len(obs),dtype=int)
    union=0
    for wave in waves:
        inputs=sorted({arg for i in wave for arg in dag.gates[i]})
        wires={k:tree_n.VarN(i) for i,k in enumerate(inputs)}
        gates={i:tree_n.EmlN(*(wires[k] for k in dag.gates[i])) for i in wave}
        models=[[gates[i] for i in wave if i in mask] for mask in masks]
        active=[i for i,model in enumerate(models) if model]
        report=tree_n.analyze_commonalities_n([models[i] for i in active],top_k=0)
        counts[active]+=report['model_dag_sizes']
        union+=len(wave)
        for bank,backend in zip(banks,('cpu_soa','vulkan')):
            result=tree_n.eval_dagn_batch(list(gates.values()),np.column_stack([bank[k] for k in inputs]),backend=backend)
            bank.update(zip(wave,result.T))
    batches=[np.column_stack([bank[k] for k in dag.roots]) for bank in banks]
    errors=[np.max(abs(batch-ideal),axis=0) for batch in batches]
    if not all(np.isfinite(e).all() and (e<1e-7).all() for e in errors):
        raise AssertionError((list(obs),errors,batches,ideal))
    return dict(outputs=list(obs),inputs=['r (b at throat)','chi','a','s'],points=points.tolist(),
                device=info['device_name'],backend='vulkan',fp64=info['fp64'],wavefronts=len(waves),
                individual=counts.tolist(),shared=union,separate=int(sum(counts)),
                cpu_error=errors[0].tolist(),gpu_error=errors[1].tolist(),
                gpu_cpu_error=np.max(abs(batches[0]-batches[1]),axis=0).tolist())


@cache
def metric_jet():
    """Independent metric, first and second derivatives in the actual chart."""
    r,b=sp.symbols('r b',real=True)
    U=sp.sqrt(r*r+b*b)
    S=U*U+(a*c)**2
    H=1-c*c
    G=sp.diag(-1+s*U/S,S/(U*U+a*a-s*U),S/H,H*(U*U+a*a+s*U*a*a*H/S))
    G[0,3]=G[3,0]=-s*U*a*H/S
    mats=[G,G.diff(r),G.diff(c),G.diff(r,2),G.diff(r,c),G.diff(c,2)]
    return sp.lambdify((r,b,c,a,s),[e for M in mats for e in M],'mpmath',cse=True)


def numeric_curvature(r,b,chi,spin,mass):
    G,Gr,Gc,Grr,Grc,Gcc=np.array(metric_jet()(r,b,chi,spin,mass),object).reshape(6,4,4)
    inv=np.array((mp.matrix(G.tolist())**-1).tolist(),object)
    dg=np.zeros((4,4,4),object)
    dg[1:3]=[Gr,Gc]
    dd=np.zeros((4,4,4,4),object)
    dd[1,1],dd[1,2],dd[2,1],dd[2,2]=Grr,Grc,Grc,Gcc
    # Christoffels of the first kind, followed by the lower-index Riemann formula.
    C=np.empty((4,4,4),object)
    for i,j,k in np.ndindex(C.shape):
        C[i,j,k]=(dg[j,i,k]+dg[k,i,j]-dg[i,j,k])*mp.mpf('.5')
    R=np.empty((4,4,4,4),object)
    for i,j,k,l in np.ndindex(R.shape):
        R[i,j,k,l]=((dd[k,j,i,l]+dd[l,i,j,k]-dd[k,i,j,l]-dd[l,j,i,k])*mp.mpf('.5')
                     +C[:,i,l]@inv@C[:,j,k]-C[:,i,k]@inv@C[:,j,l])
    ric=np.tensordot(inv,R,axes=((0,1),(0,2)))
    mixed=inv@ric
    raised=R
    for idx in range(4):
        raised=np.moveaxis(np.tensordot(inv,raised,axes=(1,idx)),0,idx)
    right=np.tensordot(np.tensordot(R,inv,axes=(2,0)),inv,axes=(2,0))
    vol=mp.sqrt(-mp.det(mp.matrix(G.tolist())))
    P=-sum(int(sp.LeviCivita(i,j,k,l))*np.sum(R[k,l]*right[i,j])
           for i,j,k,l in permutations(range(4)))/(2*vol)
    return dict(R=np.trace(mixed),Ric2=np.trace(mixed@mixed),K=np.sum(R*raised),P=P,
                ricci=[ric[i,j] for i in range(4) for j in range(i,4)])


def mine(columns,params):
    """Fit integer dependencies on rational samples, then check polynomial identities."""
    grid=[]
    for j in range(1,13):
        sub={v:sp.Rational(2+(j**(i+1)+7*i)%31,9+j+i) for i,v in enumerate(params)}
        grid.append([z.subs(sub) for z in columns])
    M=sp.Matrix(grid)
    basis=M.nullspace()
    if len(basis)!=1: raise AssertionError(basis)
    coeff=basis[0]*sp.ilcm(*(v.q for v in basis[0]))
    if coeff[0]<0: coeff=-coeff
    if sp.factor(sum(k*z for k,z in zip(coeff,columns)))!=0: raise AssertionError(coeff)
    arr=np.array(M,float)
    sv=np.linalg.svd(arr/np.linalg.norm(arr,axis=0),compute_uv=False)
    return dict(coefficients=list(map(int,coeff)),samples=M.rows,column_scaled_singular_values=sv.tolist())


def relations(g):
    K,P=[g[k].subs(w,1) for k in ('K','P')]
    norm=mine([K*K,P*P,s**4/(u*u+(a*c)**2)**6],(u,c,a,s))
    norm['columns']=['K²','P²','s⁴/Σ⁶']
    out={'kerr_norm':norm}
    polys=throat_polynomials(g)
    R=polys['R']
    A,B=sp.Poly(R,m).all_coeffs()
    for key in ('Ric2','K'):
        Q=polys[key]
        C,D,E=sp.Poly(Q,m).all_coeffs()
        out[key]=mine([A*A*(Q-E),C*(R-B)**2,D*A*(R-B)],(d,h,m))
        out[key].update(columns=['A²(Q-E)','C(R-B)²','DA(R-B)'],
                        definitions={k:str(v) for k,v in zip('ABCDE',(A,B,C,D,E))},
                        scale='R=b²(1+d)³ scalarR; Q='+('2' if key=='Ric2' else '')+'b⁴(1+d)⁶ '+key)
    return out


def verify(g):
    worst={}
    def check(tag,left,right):
        e=abs(left-right)
        if not mp.isfinite(e) or e>=mp.mpf('1e-80'): raise AssertionError((tag,e))
        worst[tag]=max(worst.get(tag,0),e)
    def f(expr,syms=variables):
        return sp.lambdify(syms,expr,'mpmath',cse=True)
    scalar={k:f(g[k]) for k in ('R','Ric2','K','P')}
    components=[f(expr) for expr in g['ricci']]
    probes=[('1.27','0','.51','.61','.93'),('1.12','.70','-.31','.73','1.42'),
            ('-.86','.82','.48','.51','1.24'),('0','.87','.64','.75','1.13'),
            ('0','1.13','-.53','0','.94')]
    polys=throat_polynomials(g)
    for probe in probes:
        r,b,chi,spin,mass=map(mp.mpf,probe)
        U=mp.sqrt(r*r+b*b)
        point=(U,chi,spin,mass,r/U)
        tensor=numeric_curvature(r,b,chi,spin,mass)
        for k in scalar: check('coordinate_'+k,tensor[k],scalar[k](*point))
        for i,fn in enumerate(components): check('ricci_'+str(i),tensor['ricci'][i],fn(*point))
        if not b:
            sig=U*U+(spin*chi)**2
            check('norm',tensor['K']**2+tensor['P']**2,144*mass**4/sig**6)
            check('weyl_sixth',tensor['K']-1j*tensor['P'],12*mass**2*(r-1j*spin*chi)**6/sig**6)
        if not r:
            D,H,M=(spin*chi/b)**2,(spin/b)**2,mass/b
            R=b*b*(1+D)**3*tensor['R']
            A,B=[f(z,(d,h))(D,H) for z in sp.Poly(polys['R'],m).all_coeffs()]
            check('mass_inversion',(R-B)/A,M)
            for k,scale in [('Ric2',2),('K',1)]:
                C,L,E=[f(z,(d,h))(D,H) for z in sp.Poly(polys[k],m).all_coeffs()]
                Q=scale*b**4*(1+D)**6*tensor[k]
                check('mass_free_'+k,A*A*(Q-E),C*(R-B)**2+L*A*(R-B))
            check('throat_odd',tensor['P'],0)
            if not spin:
                check('spherical_ricci',2*tensor['Ric2']-tensor['R']**2,4/b**4)
                check('spherical_K',3*tensor['K'],3*tensor['R']**2-4*tensor['R']/b**2+16/b**4)
    for chi,spin,mass in [(mp.mpf('.42'),mp.mpf('.34'),mp.mpf('1.37')),
                          (mp.mpf('-.61'),mp.mpf('.52'),mp.mpf('1.62'))]:
        radius=(mass+mp.sqrt(mass**2-4*spin**2))/2
        den=radius**2+spin**2
        sig=radius**2+(spin*chi)**2
        check('ergo_gap',den-mass*radius-(sig-mass*radius),spin**2*(1-chi**2))
        check('area',4*mp.pi*den,4*mp.pi*mass*radius)
        check('entropy',mp.pi*den,mp.pi*mass*radius)
        check('irreducible_mass_squared',4*mp.pi*den/(16*mp.pi),mass*radius/4)
        check('omega',f(g['omega'])(radius,chi,spin,mass,1),spin/(mass*radius))
    return {k:mp.nstr(v,85) for k,v in worst.items()}


def compact_trees():
    from eml import compact, exact_eval
    from eml.tree import Leaf
    X,Y,Z=map(Leaf,(1,2,3))
    sixth=compact.square_tree(compact.cube_tree(X))
    horizon=compact.div_tree(X,compact.mul_tree(Y,Z))
    roots=[tree_n.from_tree3(t) for t in (sixth,horizon)]
    metrics=tree_n.analyze_commonalities_n([[t] for t in roots],top_k=1)
    env=dict(x=mp.mpc('.87','-.21'),y=mp.mpf('1.3'),z=mp.mpf('.94'))
    errors=[abs(exact_eval.evaluate(t,env)-v) for t,v in zip((sixth,horizon),
            (env['x']**6,env['x']/(env['y']*env['z'])))]
    if max(errors)>=mp.mpf('1e-80'): raise AssertionError(errors)
    return {name:dict(dag_size=size,unfolded_gates=n,residual=mp.nstr(err,85))
            for name,size,n,err in zip(('sixth_tree','horizon_tree'),metrics['model_dag_sizes'],
                                       metrics['model_tree_internals'],errors)}


def audit():
    result=subprocess.run(['lake','env','lean','EML/GRKerrSpacetime.lean'],cwd=ROOT/'lean',
                          capture_output=True,text=True,timeout=180)
    if result.returncode: raise RuntimeError(result.stdout+result.stderr)
    source=LEAN.read_text()
    if re.search(r'\bsorry\b|^\s*axiom\s',source,re.M): raise AssertionError('proof placeholder')
    names=re.findall(r'^theorem (\w+)',source,re.M)
    deps={}
    for name in names:
        line=next(line for line in result.stdout.splitlines() if line.startswith("'EML.GRKerr."+name+"'"))
        deps[name]=re.findall(r'[\w.]+',line.split('[')[1].split(']')[0]) if '[' in line else []
        if set(deps[name])-{'Classical.choice','propext','Quot.sound'}: raise AssertionError(line)
    return deps


def run():
    g=geometry()
    with mp.workdps(110):
        residuals=verify(g)
        trees=compact_trees()
    return dict(coordinates=['t','r','chi=cos(theta)','phi'],orientation='epsilon^0123=-1/Sigma',
                jet="u=sqrt(r²+b²), w=r/u, dw/dr=(1-w²)/u. Kerr exterior uses u=r,w=1. At the throat u=b,w=0.",
                domain='Boyer–Lindquist chart off axis and Delta=0; rational invariant limits extend where Sigma is positive. For Kerr nodal cones assume nonzero mass and Sigma>0.',
                metric_source='https://arxiv.org/abs/2102.01105',
                classification=dict(kerr='classical Petrov-D identity',throat='mass-eliminating polynomial relations in this parameterization; no historical priority claim',
                                    gpu='measured structural sharing of this EML lowering',lean='PROVED_LEAN4 for algebraic formulas and guarded tree evaluations; tensor reduction independently checked in Python'),
                general={k:([str(v) for v in val] if isinstance(val,list) else str(val)) for k,val in g.items()},
                kerr={k:str(sp.factor(g[k].subs(w,1))) for k in ('K','P','Ric2','R')},
                throat={k:str(sp.factor(g[k].subs(w,0))) for k in ('K','P','Ric2','R')},
                horizon={'r_plus':'(s+sqrt(s²-4a²))/2 for s>0 and 2|a|≤s',
                         'ergosurface':'(s+sqrt(s²-4a² chi²))/2',
                         'area':'4 pi s r_plus','omega':'a/(s r_plus)',
                         'irreducible_mass_squared':'s r_plus/4','entropy':'pi s r_plus in Planck units'},
                compact_trees=trees,ricci_order=[[i,j] for i in range(4) for j in range(i,4)],
                cones={'z':'a chi','K=0':'r=±z or r/z=±(2±sqrt(3))','P=0':'r z=0 or r²=3z² or 3r²=z²'},
                throat_coordinates='d=(a chi/b)², h=(a/b)², m=s/b',relations=relations(g),
                precision_digits=110,mpmath_residuals=residuals,gpu=gpu_batch(g),lean=audit())


if __name__=='__main__':
    OUT.write_text(json.dumps(run(),indent=2,allow_nan=False)+'\n')
    print(OUT)

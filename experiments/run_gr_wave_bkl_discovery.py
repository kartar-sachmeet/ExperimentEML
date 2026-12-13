"""Cartesian pp-wave and Kasner tensor reductions, exact syzygy mining and native EML rollout."""
from functools import cache
from itertools import combinations, product
import json
from pathlib import Path
import re
import subprocess
import sys

import mpmath as mp
import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "eml-core-rs")]
from eml import compact, lagrangian_compiler as lc, tree_n as tn
import eml_core_rs as native

OUT = Path(__file__).with_name("gr_wave_bkl_summary.json")
LEAN = ROOT / "lean/EML/GRWaveBKLSpacetime.lean"
PAIRS = list(combinations(range(4), 2))
I4 = range(4)
E1, E2, E3 = sp.symbols("e1 e2 e3")
P = sp.symbols("p1:4", real=True)
A, C, B, D = sp.symbols("A_plus A_cross B3 rho")
X, Y, U = sp.symbols("x y u", real=True)


def check(value, label):
    if not value:
        raise AssertionError(label)


def matrix(tensor):
    return sp.Matrix([[tensor[i,j].expr for j in I4] for i in I4])


def curvature(metric):
    """Compress the lowered Riemann tensor in the ordered bivector basis.
    Reconstruct and compare every mixed component before doing contractions.
    """
    g, inv = matrix(metric.metric), matrix(metric.inverse)
    mixed = metric.riemann
    down = sp.Matrix(6,6,lambda m,n: sp.factor(sum(
        g[PAIRS[m][0],i]*mixed[i,PAIRS[m][1],*PAIRS[n]].expr for i in I4)))
    def entry(i,j,k,l):
        if i==j or k==l: return 0
        return (1 if (i<j)==(k<l) else -1)*down[
            PAIRS.index(tuple(sorted((i,j)))),PAIRS.index(tuple(sorted((k,l))))]
    for i,j,k,l in product(I4,repeat=4):
        rebuilt = sum(inv[i,a]*entry(a,j,k,l) for a in I4)
        check(sp.simplify(rebuilt-mixed[i,j,k,l].expr)==0, (i,j,k,l))
    wedge = sp.Matrix([[inv[i,k]*inv[j,l]-inv[i,l]*inv[j,k]
                        for k,l in PAIRS] for i,j in PAIRS])
    ric = matrix(metric.ricci)
    raised = (inv*ric).applyfunc(sp.factor)
    scalar = sp.factor(sp.trace(raised))
    ric2 = sp.factor(sp.trace(raised**2))
    upper = (wedge*down*wedge).applyfunc(sp.factor)
    kretsch = sp.factor(4*sp.trace(down*upper))
    eps = sp.Matrix([[sp.LeviCivita(i,j,k,l) for k,l in PAIRS] for i,j in PAIRS])
    return g,inv,down,ric,scalar,ric2,kretsch,wedge,eps


@cache
def wave():
    coords = tuple(lc.var(i,name) for i,name in enumerate(("t","x","y","z")))
    t,x,y,z = [c.expr for c in coords]
    h = sp.Function("H")(t-z,x,y)
    k = sp.Matrix([-1,0,0,1])
    g = sp.diag(-1,1,1,1)+2*h*k*k.T
    model = lc.Metric4D(g.tolist(),coords)
    _,inv,down,ric,r,ric2,kretsch,wedge,eps = curvature(model)
    profile = (A*(X**2-Y**2)+D*(X**2+Y**2))/2 + C*X*Y + B*(X**3-3*X*Y**2)/6
    lap = h.diff(x,2)+h.diff(y,2)
    check(ric == -lap*k*k.T and g.det().expand()==-1,"exact null Ricci")
    check((k.T*inv*k)[0].expand()==0,"null")
    # Independent Hessian reconstruction in all bivector slots.
    dt,dz,vx,vy = sp.symbols("dt dz vx vy")
    tangent = (dt,vx,vy,dz)
    for i,v in ((1,x),(2,y)):
        accel = -sum(model.christoffel[i,j,k0].expr*tangent[j]*tangent[k0]
                     for j,k0 in product(I4,repeat=2))
        check(sp.expand(accel-h.diff(v)*(dt-dz)**2)==0,"transverse geodesic sign")
    transverse = sp.Matrix([[h.diff(i,j) for j in (x,y)] for i in (x,y)])
    F = sp.Matrix([[k[i]*int(j==a)-k[j]*int(i==a) for a in (1,2)] for i,j in PAIRS])
    check(down == -F*transverse*F.T,"bivector sign or index")
    slots = [PAIRS.index(plane) for plane in ((0,1),(0,2),(1,3),(2,3))]
    raised_operator = (down*wedge).applyfunc(sp.factor)
    block = transverse.row_join(-transverse)
    check(raised_operator.extract(slots,slots)==block.col_join(block),"Lean wave operator")
    check((raised_operator**2).applyfunc(sp.expand)==sp.zeros(6),"raised curvature is nilpotent")
    dual = eps*wedge  # sqrt(-det g)=1 in these Cartesian coordinates
    pontryagin = sp.factor(4*sp.trace(dual*down*wedge*down*wedge))
    check((r,ric2,kretsch,pontryagin)==(0,0,0,0),"VSI contractions")
    # Remove the trace part before forming the two Bel–Robinson terms.
    W = sp.Matrix([[sp.factor(down[m,n]-(g[i,k1]*ric[j,l]-g[i,l]*ric[j,k1]
        -g[j,k1]*ric[i,l]+g[j,l]*ric[i,k1])/2)
        for n,(k1,l) in enumerate(PAIRS)] for m,(i,j) in enumerate(PAIRS)])
    def observer_component(tensor):
        return sp.Matrix(4,4,lambda i,j: 0 if i*j==0 else tensor[PAIRS.index((0,i)),PAIRS.index((0,j))])
    electric,magnetic = [observer_component(v) for v in (W,dual*W)]
    br = sp.factor(sum(sp.trace((inv*part)**2) for part in (electric,magnetic)))
    subs = {h.diff(v,w):profile.diff(vv,ww) for v,vv in ((x,X),(y,Y))
            for w,ww in ((x,X),(y,Y))}
    density = br.xreplace(subs).expand()
    expected = 4*((A+B*X)**2+(C-B*Y)**2)
    check(sp.expand(density-expected)==0,"Weyl/dual contraction")
    # Export all mixed entries with the arbitrary functions of retarded time.
    functions = {a:sp.Function(str(a))(t-z) for a in (A,B,C,D)}
    profile_subs = {d:e.subs({X:x,Y:y,**functions}) for d,e in subs.items()}
    tensor = [model.riemann[idx].expr.xreplace(profile_subs) for idx in np.ndindex((4,)*4)]
    check(all(any(q in v.free_symbols for v in tensor) for q in (t,x,y,z)), "coordinate support")
    # A rotated trefoil has both real and imaginary cubic coefficients.
    # One mixed component then has support in all four coordinates individually.
    bs = sp.symbols("B_sin")
    rotated_profile = profile + bs*(3*X**2*Y-Y**3)/6
    mixed_entry = model.riemann[1,0,1,0].expr.xreplace({
        d:rotated_profile.diff(*[X if v==x else Y for v in d.variables]).subs(
            {X:x,Y:y,bs:sp.Function("B_sin")(t-z),**functions}) for d in subs})
    check(mixed_entry.free_symbols=={t,x,y,z},"rotated helicity-three support")
    symbols = (A,C,B,D,X,Y)
    hnum = sp.lambdify(symbols,profile,"mpmath")
    dnum = sp.lambdify(symbols,down.xreplace(subs),"mpmath")
    wnum = sp.lambdify((h,),wedge,"mpmath")
    bnum = sp.lambdify(symbols,magnetic.xreplace(subs).applyfunc(sp.factor),"mpmath")
    enum = sp.lambdify(symbols,electric.xreplace(subs).applyfunc(sp.factor),"mpmath")
    err = {}
    with mp.workdps(110):
        for j in range(1,5):
            v = [mp.sin(j+i)/mp.sqrt(i+1) for i in range(6)]
            a,c,b,rho,px,py = v
            rm,gw = dnum(*v),wnum(hnum(*v))
            raised = gw*rm*gw
            dual_rm = mp.matrix(eps.tolist())*gw*rm
            tidal = sum(f(*v)[m,n]**2 for f in (enum,bnum) for m,n in product((1,2),repeat=2))
            residuals = dict(K=4*sum(rm[m,n]*raised[m,n] for m,n in product(range(6),repeat=2)),
                    P=4*sum(dual_rm[m,n]*raised[m,n] for m,n in product(range(6),repeat=2)),
                    BR=tidal-4*((a+b*px)**2+(c-b*py)**2))
            for key,value in residuals.items():
                err[key] = max(err.get(key,0),abs(value))
        check(max(err.values())<mp.mpf("1e-80"),"110-digit wave contractions")
        residual_report = {k:mp.nstr(v,12) for k,v in err.items()}
    return dict(rotated_trefoil_R_x_t_x_t=str(mixed_entry),residuals_110_digits=residual_report,
                coordinates=["t","x","y","z"],u="t-z",metric=str(g),profile=str(profile),
                determinant=-1, null_norm=0, ricci=str(-2*D*k*k.T),
                mixed_riemann=list(map(str,tensor)),riemann_index_order="mu,nu,rho,sigma (row-major)",
                scalar=str(r),ricci_squared=str(ric2),kretschmann=str(kretsch),pontryagin=str(pontryagin),
                bel_robinson_0000=str(expected),electric=str(electric.xreplace(subs)),
                magnetic=str(magnetic.xreplace(subs).applyfunc(sp.factor)),laplacian=str(profile.diff(X,2)+profile.diff(Y,2)))


@cache
def kasner():
    coords = tuple(lc.var(i,name) for i,name in enumerate(("t","x","y","z")))
    t = coords[0].expr
    # Differentiate general directional scale factors first; specialize at t>0.
    scale = [sp.Function(f"a{j}")(t) for j in range(3)]
    metric = lc.Metric4D(sp.diag(-1,*(v*v for v in scale)).tolist(),coords)
    g,inv,down,ric,r,ric2,k,_,_ = curvature(metric)
    tau = sp.Symbol("t",positive=True)
    sub = {deriv:v for a,p in zip(scale,P) for deriv,v in
           ((a,tau**p),(a.diff(t),p*tau**(p-1)),(a.diff(t,2),p*(p-1)*tau**(p-2)))}
    def at(expr): return sp.factor(sp.powsimp(expr.xreplace(sub),force=True))
    numerators = [sp.expand(at(v)*tau**n) for v,n in zip((r,ric2,k),(2,4,4))]
    return numerators, dict(coordinates=["t","x","y","z"],domain="t > 0",
        metric=str(sp.diag(-1,*(tau**(2*p) for p in P))),
        mixed_riemann=[str(at(metric.riemann[idx].expr)) for idx in np.ndindex((4,)*4)],
        ricci=str(ric.applyfunc(at)),scalar=str(at(r)),ricci_squared=str(at(ric2)),kretschmann=str(at(k)))


def mine(poly, degree):
    basis = [E1**a*E2**b*E3**c for a,b,c in product(range(degree+1),repeat=3)
             if a+2*b+3*c<=degree]
    e = [sum(P),sum(a*b for a,b in combinations(P,2)),sp.prod(P)]
    expanded = [m.subs(dict(zip((E1,E2,E3),e))) for m in basis]
    rng = np.random.default_rng(702+degree)
    rows = []
    fn = sp.lambdify(P,expanded+[poly],"sympy")
    for _ in range(len(basis)+9):
        pts = [sp.Rational(int(rng.integers(-11,12)),int(rng.integers(2,8))) for _ in P]
        rows.append(fn(*pts))
    M = sp.Matrix(rows)
    kernel = M.nullspace()
    check(len(kernel)==1 and kernel[0][-1]!=0,"rank of symmetric basis")
    coeff = [-v/kernel[0][-1] for v in kernel[0][:-1]]
    expression = sum(v*m for v,m in zip(coeff,basis))
    check(sp.expand(expression.subs(dict(zip((E1,E2,E3),e)))-poly)==0,"polynomial identity")
    return expression,dict(weighted_basis=list(map(str,basis)),coefficients=list(map(str,coeff)),
                           samples=M.rows,rank=M.cols-1,numerator=str(expression))


def numeric_checks(polys,forms):
    errors = {}
    with mp.workdps(110):
        def record(name,d):
            errors[name] = max(errors.get(name,0),abs(d))
        for j in range(1,9):
            t = mp.sqrt(j+1)/3
            a,b,c = [mp.sin(j+m)/mp.sqrt(m+1) for m in range(1,4)]
            for name,poly,form,pow_t in zip(("R","Ric2","K"),polys,forms,(2,4,4)):
                direct = sp.lambdify(P,poly,"mpmath")(a,b,c)
                red = sp.lambdify((E1,E2,E3),form,"mpmath")(a+b+c,a*b+a*c+b*c,a*b*c)
                record(name,(direct-red)/t**pow_t)
            u = -mp.sqrt(j)/3
            denom = 1+u+u*u
            p,q,r = -u/denom,(1+u)/denom,u*(1+u)/denom
            record("vacuum K",sp.lambdify(P,polys[2],"mpmath")(p,q,r)+16*p*q*r)
            record("BKL sphere",p*p+q*q+r*r-1)
            rot = mp.exp(1j*t)
            pol,octu,pos = mp.mpc(p,q),mp.mpc(a,b),mp.mpc(c,r)
            record("helicity",abs(rot**2*pol+rot**3*octu*(rot*pos).conjugate())**2
                   -abs(pol+octu*pos.conjugate())**2)
        check(max(errors.values())<mp.mpf("1e-80"),errors)
        return {k:mp.nstr(v,12) for k,v in errors.items()}


def plus(a,b):
    return tn.compact_n(compact.add_real_tree,a,b)


def integer(n):
    return tn.from_tree3(compact.nat_tree(n))


def wave_circuit(trefoil=True):
    t,z,x,y,vx,vy,a,c,b,dt = map(tn.VarN,range(10))
    mul,sub,sq = tn.mul_n,tn.sub_n,tn.sqr_n
    two = integer(2)
    half = lambda q: tn.div_n(q,two)
    u = sub(t,z)
    pulse = tn.compact_n(compact.exp_neg_tree,mul(integer(4),sq(u)))
    xx,yy,xy = sq(x),sq(y),mul(x,y)
    diff = sub(xx,yy)
    fx,fy = plus(mul(a,x),mul(c,y)),sub(mul(c,x),mul(a,y))
    if trefoil:
        fx,fy = plus(fx,half(mul(b,diff))),sub(fy,mul(b,xy))
    ax,ay = mul(pulse,fx),mul(pulse,fy)
    vx1,vy1 = plus(vx,mul(dt,ax)),plus(vy,mul(dt,ay))
    # Kick then drift in affine retarded time u. The null constraint sets v'=t'+z'.
    twice_profile = plus(mul(a,diff),mul(two,mul(c,xy)))
    if trefoil:
        cubic = tn.div_n(mul(b,mul(x,sub(xx,mul(integer(3),yy)))),integer(3))
        twice_profile = plus(twice_profile,cubic)
    twice_h = mul(pulse,twice_profile)
    vprime = plus(plus(sq(vx1),sq(vy1)),twice_h)
    dz = mul(dt,half(sub(vprime,tn.ONE_N)))
    return [plus(plus(t,dt),dz),plus(z,dz),plus(x,mul(dt,vx1)),plus(y,mul(dt,vy1)),vx1,vy1]


def circuit_card(roots,arity):
    blobs = [tn.serialize_tree_n(q) for q in roots]
    code = native.dagn_godel_encode(blobs,arity)
    def size(i): return len(native.dagn_registers(i)[1])
    shared = size(code)
    separate = sum(size(native.dagn_godel_encode([b],arity)) for b in blobs)
    return dict(arity=arity,dag_godel_hex=hex(code),shared_gates=shared,separate_gates=separate,
                gates_saved=separate-shared)


def reference_step(state,params):
    t,z,x,y,vx,vy = state.T
    a,c,b,dt = params.T
    pulse = np.exp(-4*(t-z)**2)
    wx = vx+dt*pulse*(a*x+c*y+b*(x*x-y*y)/2)
    wy = vy+dt*pulse*(c*x-a*y-b*x*y)
    twice_h = pulse*(a*(x*x-y*y)+2*c*x*y+b*x*(x*x-3*y*y)/3)
    dz = dt*(wx*wx+wy*wy+twice_h-1)/2
    return np.stack([t+dt+dz,z+dz,x+dt*wx,y+dt*wy,wx,wy],axis=1)


def signed_area(state):
    x,y = state[:,2:4].T
    return float(np.sum(x*np.roll(y,-1)-y*np.roll(x,-1))/2)


def rollout():
    info = native.gpu_info()
    check(info["vulkan_available"] and info["fp64"] and "NAVI14" in info["device_name"],info)
    n,steps,dt = 1024,24,.081
    angles = 2*np.pi*(np.arange(n)+.173)/n
    state = np.stack([np.full(n,.17),np.full(n,1.123),.34*np.cos(angles),.34*np.sin(angles),
                      np.full(n,.009),np.full(n,.006)],axis=1)
    fixed = np.tile([.32,.21,.16,dt],(n,1))
    roots = wave_circuit()
    def simulate(backend):
        return tn.rollout_dagn(roots,state,fixed,n_steps=steps,record_stride=1,backend=backend)
    gpu,cpu = simulate("vulkan"),simulate("cpu_soa")
    ref = [state]
    for _ in range(steps): ref.append(reference_step(ref[-1],fixed))
    parity = float(np.max(abs(gpu-cpu)))
    independent = float(np.max(abs(gpu-np.asarray(ref))))
    check(parity<1e-11 and independent<1e-11,(parity,independent))
    # In the quadrupole specialization, the kick-drift transfer is symplectic.
    # A cold ring's projected area is a separate observable.
    eye = np.eye(2)
    omega = np.block([[0*eye,eye],[-eye,0*eye]])
    transfer = np.eye(4)
    deviations = []
    u = state[0,0]-state[0,1]
    for j in range(steps):
        tidal = np.exp(-4*(u+j*dt)**2)*np.array([[.32,.21],[.21,-.32]])
        step = np.block([[eye+dt**2*tidal,dt*eye],[dt*tidal,eye]])
        transfer = step@transfer
        deviations.append(np.max(abs(transfer.T@omega@transfer-omega)))
    quad = state.copy()
    quad_params = fixed.copy()
    quad_params[:,2] = 0
    for _ in range(steps): quad = reference_step(quad,quad_params)
    qgpu = tn.rollout_dagn(wave_circuit(False),state,quad_params,n_steps=steps,
                           record_stride=steps,backend="vulkan")[-1]
    quad_error = float(np.max(abs(qgpu-quad)))
    check(quad_error<1e-11,"quadrupole specialization")
    projected = signed_area(qgpu.real)/signed_area(state)
    check(abs(projected-np.linalg.det(transfer[:2,:2]))<1e-12,"ring area vs position Jacobian")
    check(max(deviations)<1e-12 and abs(np.linalg.det(transfer)-1)<1e-12,"symplectic volume")
    return dict(device=info["device_name"],backend="vulkan",fp64=info["fp64"],steps=steps,
                particles=n,state_order=["t","z","x","y","vx","vy"],
                parameters=dict(A_plus=.32,A_cross=.21,B3=.16,dt=dt),waveform="exp(-4*u^2)",
                max_gpu_cpu=parity,max_gpu_reference=independent,
                transverse_displacement=float(np.max(abs(gpu[-1,:,2:4]-state[:,2:4]))),
                ring_area_ratio=signed_area(gpu[-1].real)/signed_area(state),
                pure_quadrupole=dict(max_gpu_reference=quad_error,tidal_trace=float(np.trace(tidal)),
                    phase_space_determinant=float(np.linalg.det(transfer)),
                    symplectic_defect=float(max(deviations)),projected_area_ratio=projected),
                circuit=circuit_card(roots,10))


def bkl_rollout():
    u = tn.VarN(0)
    one = tn.ONE_N
    den = plus(plus(one,u),tn.sqr_n(u))
    p = tn.div_n(tn.compact_n(compact.neg_tree,u),den)
    q = tn.div_n(plus(one,u),den)
    r = tn.mul_n(u,q)
    roots = [p,q,r,tn.mul_n(tn.mul_n(p,q),r)]
    initial = np.array([[3.31],[3.47],[3.62],[3.79]])
    # Two epoch decrements, then the era transition 1/(u-1) for 1<u<2.
    errors = []
    state = initial
    cpu_state = initial
    epochs = []
    for transition in ("minus_one","minus_one","era_inverse",None):
        vals = tn.eval_dagn_batch(roots,state,backend="vulkan")
        cpu = tn.eval_dagn_batch(roots,cpu_state,backend="cpu_soa")
        expected = np.column_stack([-state[:,0],1+state[:,0],state[:,0]*(1+state[:,0])])
        expected /= 1+state+state**2
        errors.extend([np.max(abs(vals-cpu)),np.max(abs(vals[:,:3]-expected)),
                       np.max(abs(vals[:,3]-np.prod(expected,axis=1)))])
        epochs.append(dict(u=state.real.ravel().tolist(),max_sphere_residual=float(
            np.max(abs(np.sum(vals[:,:3]**2,axis=1)-1)))))
        if transition:
            step = tn.sub_n(u,one)
            if transition=="era_inverse": step = tn.inv_n(step)
            state = tn.rollout_dagn([step],state,n_steps=1,backend="vulkan")[-1]
            cpu_state = tn.rollout_dagn([step],cpu_state,n_steps=1,backend="cpu_soa")[-1]
    check(max(errors)<1e-11,"BKL rollout")
    return dict(circuit=circuit_card(roots,1),epochs=epochs,max_error=float(max(errors)))


def lean_check():
    src = LEAN.read_text()
    check(not re.search(r"\b(sorry|admit|axiom)\b",src),"unexpected proof placeholder")
    names = {"EML.GRWaveBKL."+n for n in re.findall(r"^theorem (\w+)",src,re.M)}
    result = subprocess.run(["lake","env","lean","EML/GRWaveBKLSpacetime.lean"],cwd=ROOT/"lean",
                            text=True,capture_output=True)
    if result.returncode: raise RuntimeError(result.stdout+result.stderr)
    axioms = {n:a.split(", ") for n,a in re.findall(r"'([^']+)' depends on axioms: \[([^\]]+)\]",result.stdout)}
    check(len(names)>=18 and names==set(axioms),"incomplete axiom audit")
    check(all(set(a)<={"propext","Classical.choice","Quot.sound"} for a in axioms.values()),axioms)
    return dict(grade="PROVED_LEAN4",theorem_count=len(names),axioms=axioms,
                scope="Scalar and matrix reductions in the named theorems and the two guarded EML gadgets.")


def main():
    w = wave()
    polys,ks = kasner()
    forms,relations = zip(*(mine(p,d) for p,d in zip(polys,(2,4,4))))
    ks = dict(ks,syzygies=dict(zip(("t^2 R","t^4 Ric2","t^4 K"),relations)))
    ks["vacuum"] = {k:str(sp.factor(f.subs({E1:1,E2:0}))) for k,f in zip(("t^2 R","t^4 Ric2","t^4 K"),forms)}
    phi = sp.Symbol("p_phi",real=True)
    ks["stiff"] = {k:str(sp.expand(f.subs({E1:1,E2:phi**2/2}))) for k,f in zip(ks["vacuum"],forms)}
    errors = numeric_checks(polys,forms)
    gpu,bkl = rollout(),bkl_rollout()
    print("Vulkan",gpu["device"],gpu["particles"],"particles, max CPU difference",gpu["max_gpu_cpu"],flush=True)
    report = dict(classical_geometry=dict(wave=w,kasner=ks),finite_precision=dict(
        grade="BOUNDED_FINITE_CHECK",mpmath_digits=110,max_absolute_errors=errors),
        wave_rollout=gpu,bkl_rollout=bkl,lean=lean_check(),
        scope=dict(classical="Single-direction Brinkmann pp-waves and homogeneous Kasner epochs. "
                   "Only four scalar contractions were computed for the VSI family.",
                   discovery="Exact rational nullspaces recovered the symmetric coefficients. "
                   "Gate savings compare these concrete shared and separately compiled output circuits.",
                   bel_robinson="Coordinate T_0000 with no factor 1/4, positive wherever the Weyl tidal field is nonzero.",
                   area="The transverse kick-drift map preserves phase-space volume. A cold ring's projected area can change.",
                   rollout="Finite fp64 trajectories use retarded time as affine parameter and the null constraint for longitudinal drift."))
    OUT.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(ks["vacuum"],report["lean"]["theorem_count"],"kernel-checked theorems")


if __name__=="__main__":
    main()

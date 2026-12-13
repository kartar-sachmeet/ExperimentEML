"""Reproduce the toroidal metric identities and an explicitly engineered cyclic null orbit."""
import json
import sys
from functools import cache
from itertools import combinations
from pathlib import Path

import mpmath as mp
import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eml import lagrangian_compiler as lc
from eml.tree_n import _native, analyze_commonalities_n, eval_dagn_batch, rollout_dagn

OUT = Path(__file__).with_name("gr_toroidal_bounce_summary.json")
coords = tuple(lc.var(i) for i in range(4))
t,u,h,p = (x.expr for x in coords)
b,R0 = sp.symbols("b R_0", positive=True)
s,L,c,k = sp.symbols("s Lambda kappa_0 k",real=True)
a0,eps,w = sp.symbols("a_0 epsilon omega",positive=True)
rho = sp.sqrt(u**2+b**2)
major = R0+rho*sp.cos(h)
f = -L*rho**2/3-s/rho+c
scale = a0*(1+eps*sp.cos(w*t))
pairs = list(combinations(range(4),2))


def require_zero(expr):
    if expr != 0 and sp.factor(sp.trigsimp(expr)) != 0:
        raise AssertionError(expr)


def sparse(arr):
    return {''.join(map(str,idx)):str(arr[idx]) for idx in np.ndindex(arr.shape) if arr[idx]!=0}


@cache
def pg():
    v = sp.Function("v")(t,u,h)
    # Abstract warp functions keep intermediate Christoffels and Ricci contractions small.
    H,B = sp.Function("H")(u),sp.Function("B")(u,h)
    g = sp.diag(v**2-1,1,H**2,B**2)
    g[0,1]=g[1,0]=-v
    m = lc.Metric4D(g.tolist(),coords)
    sub = {H:rho,B:major}
    def actual(z):
        return z.subs(sub).doit()
    inv = sp.Matrix([[m.inverse[i,j].expr for j in range(4)] for i in range(4)])
    assert (g*inv).applyfunc(sp.factor)==sp.eye(4)
    null = sp.Symbol("du_dt")
    require_zero(g[0,0]-2*v*null+null**2-(null-v-1)*(null-v+1))
    G = np.array([actual(m.christoffel[idx].expr) for idx in np.ndindex((4,)*3)],object).reshape((4,)*3)
    # Only the three t,u Ricci entries contribute to a radial null contraction.
    def ric(i,j):
        C=lambda i,j,k:m.christoffel[i,j,k].expr
        return sp.factor(sum(sp.diff(C(n,i,j),coords[n].expr)-sp.diff(C(n,i,n),coords[j].expr)
            +sum(C(n,n,l)*C(l,i,j)-C(n,j,l)*C(l,i,n) for l in range(4)) for n in range(4)))
    tt,tu,uu = ric(0,0),ric(0,1),ric(1,1)
    nec = [str(actual(sp.factor(tt+2*(v+sign)*tu+(v+sign)**2*uu))) for sign in (-1,1)]
    surface = lc.Metric4D(sp.diag(H**2,major**2).tolist(),coords[2:])
    gauss = actual(surface.riemann[0,1,0,1].expr)/major**2
    require_zero(gauss-sp.cos(h)/(rho*major))
    area_integral = sp.integrate(sp.cos(h),(h,0,2*sp.pi))
    assert area_integral==0
    return dict(determinant=str(actual(g.det())),inverse=str(actual(inv)),christoffel=sparse(G),
                radial_null_velocities=["v-1","v+1"],eight_pi_Tkk_for_radial_null=nec,
                gaussian_curvature=str(sp.cos(h)/(rho*major)),integrated_curvature=0,
                domain="rho>0, R0+rho*cos(theta)>0; a complete embedded ring torus requires rho<R0.",
                killing="p_phi=R^2 dphi/d(lambda) is conserved along affine geodesics. Constant distinct phi follows for p_phi=0.",
                reference="https://arxiv.org/abs/gr-qc/9802048",
                horizon_scope="Local instantaneous cones. Global event horizons require a global causal construction.")


def components(m):
    return np.array([m.riemann[idx].expr for idx in np.ndindex((4,)*4)],object).reshape((4,)*4)


def conformal_parts(diag, riem):
    ric = sp.Matrix(4,4,lambda i,j:sp.factor(sum(riem[n,i,n,j] for n in range(4))))
    scalar = sp.factor(sum(ric[i,i]/diag[i] for i in range(4)))
    weyl = np.empty((4,)*4,object)
    for i,j,k,l in np.ndindex(weyl.shape):
        q = (int(i==k)*ric[j,l]-int(i==l)*ric[j,k]
             -int(j==k)*diag[j]*ric[i,l]/diag[i]+int(j==l)*diag[j]*ric[i,k]/diag[i])
        ident = int(i==k and j==l)-int(i==l and j==k)
        weyl[i,j,k,l]=sp.factor(riem[i,j,k,l]-q/2+ident*diag[j]*scalar/6)
    return scalar,weyl


def norm_mixed(tensor,diag):
    return sp.factor(sum(z**2*diag[i]/(diag[j]*diag[k]*diag[l])
                  for (i,j,k,l),z in np.ndenumerate(tensor) if z!=0))


@cache
def curvature():
    H,F,A = sp.Function("H")(u),sp.Function("F")(u),sp.Function("a")(t)
    d = [-F,1/F,H**2,H**2]
    dc = [A**2*z for z in d]
    r,rc = [components(lc.Metric4D(sp.diag(*ds).tolist(),coords)) for ds in (d,dc)]
    scal,W = conformal_parts(d,r)
    scalc,Wc = conformal_parts(dc,rc)
    for idx in np.ndindex(W.shape):
        require_zero(Wc[idx]-W[idx])
    require_zero(norm_mixed(Wc,dc)-norm_mixed(W,d)/A**4)
    require_zero(scalc-scal/A**2-6*sp.diff(A,t,2)/(A**3*F))
    # Each specialization, including kappa_0=0, is exact by substitution into
    # these tensor entries on F!=0. Angular coordinates remain periodic.
    def specialize(z):
        return sp.factor(z.subs({A:scale,H:rho,F:f}).doit())
    sect=[specialize(r[i,j,i,j]/d[j]) for i,j in pairs]
    return sect,dict(coordinates=list(map(str,(t,u,h,p))),index_convention="R^i_jkl, omitted entries zero",
        entries_each=256,static=sparse(r),cyclic=sparse(rc),substitution={"H":str(rho),"F":str(f),"a":str(scale)},
        specialized_static=sparse(np.vectorize(specialize,otypes=[object])(r)),
        specialized_cyclic=sparse(np.vectorize(specialize,otypes=[object])(rc)),
        domain="F!=0, b>0, a0>0, |epsilon|<1; no static chart claim at F=0.",mixed_weyl=sparse(W),mixed_components_checked=256,
        trace_shift="R_cyc = R/a^2 + 6*a''/(F*a^3) in conformal coordinate time",
        weyl_norm="C2_cyc = C2/a^4")


def invariants(sect):
    ric=[sum(z for pair,z in zip(pairs,sect) if i in pair) for i in range(4)]
    R=sum(ric)
    return [sp.factor(z) for z in (R,sum(z*z for z in ric),4*sum(z*z for z in sect),
        4*sum((z-(ric[i]+ric[j])/2+R/6)**2 for (i,j),z in zip(pairs,sect)))]


def discover(columns,samples):
    # Sampling only proposes relations. Symbolic substitution verifies each one.
    table=sp.Matrix([[v.subs(env) for v in columns] for env in samples])
    basis=table.nullspace()
    if not basis:
        raise ValueError("empty nullspace")
    for vec in basis:
        require_zero(sum(z*q for z,q in zip(columns,vec)))
    return [list(map(str,vec)) for vec in basis]


@cache
def mining():
    sect,_=curvature()
    R,Ric,K,W=invariants(sect)
    rng=np.random.default_rng(42)
    samples=[]
    for i in range(20):
        # Rational Pythagorean parameterization keeps sqrt(u²+b²) rational.
        z=sp.Rational(i+1,i+3)
        B=sp.Integer(rng.integers(1,8))
        samples.append({b:B,u:2*B*z/(1-z*z),s:sp.Integer(rng.integers(1,11)),
            L:sp.Rational(int(rng.integers(-9,5)),3),c:sp.Rational(int(rng.integers(-6,7)),3),
            k:i%2})
    bulk=discover([K,W,Ric,R**2],samples)
    # A constant-curvature angular surface adds k/rho² to its angular plane.
    sect0=[v.subs(u,0) for v in sect]
    sect0[-1]+=k/b**2
    rr,ii,kk,ww=invariants(sect0)
    J=L-c/b**2
    H=k/b**2
    cols=[ii,kk,ww,rr**2,rr*J,rr*H,J**2,J*H,H**2]
    throat=discover(cols,samples)
    require_zero(6*ii-(8*H**2-4*H*rr+4*J**2-4*J*rr+3*rr**2))
    require_zero(3*kk-(24*H**2+16*H*J-12*H*rr+8*J**2-8*J*rr+3*rr**2))
    require_zero(3*ww-(rr-4*H-2*J)**2)
    nec=sp.factor(2*(sect[3]-sect[1]))
    # Ric_hat00+Ric_hat11 = 2*(K_uθ-K_tθ).
    require_zero(nec+2*f*b**2/rho**4)
    return dict(static_invariants=dict(zip(("R","Ric2","K","C2"),map(str,(R,Ric,K,W)))),
        bulk_columns=["K","C2","Ric2","R^2"],bulk_nullspace=bulk,
        throat_columns=["Ric2","K","C2","R^2","RJ","RH","J^2","JH","H^2"],
        throat_nullspace=throat,J="Lambda-kappa_0/b^2",H="k/b^2",
        mass_eliminated=["6 Ric2=8H²-4HR+4J²-4JR+3R²",
            "3 K=24H²+16HJ-12HR+8J²-8JR+3R²","3 C2=(R-4H-2J)²"],
        topology="At fixed F, changing k=0 to k=1 adds 4/b^4 to throat K. Genus fixes k, while kappa_0=k is a separate Kottler ansatz.",
        stress="G=8*pi*T. For k^mu=(1/F,1,0,0), 8*pi*Tkk=-2*b^2/rho^4. For static orthonormal radial null direction, 8*pi*(density+p_u)=-2*F*b^2/rho^4 (F>0).",
        throat_stress="At fixed F the radial contraction is independent of angular genus. Setting kappa_0=k changes the orthonormal spherical-minus-toroidal throat value by -2/b².")


def lower(exprs):
    return lc.lower_to_eml_dagn(exprs,real="compact").to_tree_n()


@cache
def ray_circuits():
    # State is lifted phase, conformal time divided by 8, poloidal angle,
    # azimuth, tube coordinate and scale. Step in phase, integrate dt/dchi at midpoint.
    chi,clock,theta,phi,U,scale_old,step,omega = (lc.var(i).expr for i in range(8))
    mid=chi+step/2
    nxt=chi+step
    def time_density(q):
        h2=(1+sp.cos(q)**2)/4
        return sp.Rational(8,3)*h2**2*sp.sqrt(sp.Rational(16,9)*sp.sin(q)**2+1/h2)
    clock_new=clock+step*time_density(mid)/8
    return lower([nxt,clock_new,nxt+sp.sin(2*nxt)/6-2,phi,sp.cos(nxt)/2,
                  1+sp.cos(8*omega*clock_new)/5])


def orbit(q):
    D=.5
    P=4/3
    tube=D*np.cos(q)
    h2=.25+tube**2
    n=np.sqrt(P**2*np.sin(q)**2+1/h2)
    time_density=P*h2**2*n/D
    flow=-np.sin(q)*(D/time_density+P/n)
    return tube,q+np.sin(2*q)/6-2,time_density,flow


def checked(values):
    if not np.isfinite(values).all() or np.max(abs(values.imag))>1e-11:
        raise ArithmeticError("nonfinite or complex circuit output")
    return values.real


def invariant_circuits():
    # Slots t,u,theta,phi,R0,b,s,Lambda,kappa0,epsilon,omega,a0.
    tt,uu,hh,_,maj,bb,mass,lam,offset,epsilon,omega,amp=[lc.var(i).expr for i in range(12)]
    rr=sp.sqrt(bb**2+uu**2)
    BB=maj+rr*sp.cos(hh)
    FF=-lam*rr**2/3-mass/rr+offset
    fp=sp.diff(FF,uu)
    sections=[-sp.diff(fp,uu)/2,-fp*uu/(2*rr**2),
              -fp*uu/(2*rr**2)-FF*bb**2/rr**4,-FF*uu**2/rr**4]
    a,d,e,z=sections
    R=2*(a+2*d+2*e+z)
    K=4*(a*a+2*d*d+2*e*e+z*z)
    W=sp.Rational(4,3)*(a-d-e+z)**2
    A=amp*(1+epsilon*sp.cos(omega*tt))
    groups=[[sp.cos(hh)/(rr*BB),-rr**2*BB**2],[R,K,W],
            [W/A**4,R/A**2+6*sp.diff(A,tt,2)/(A**3*FF)]]
    return [lower(xs) for xs in groups],groups


def gpu():
    device=_native().gpu_info()
    if "NAVI14" not in str(device):
        raise RuntimeError(device)
    phase=1.0
    ports=np.r_[np.linspace(.22,.32,16),np.linspace(2.1,2.2,16)]
    tube,ang,_,_=orbit(phase)
    state=np.column_stack([np.full_like(ports,z) for z in (phase,.025,ang)]+[ports,
                          np.full_like(ports,tube),np.full_like(ports,1+.2*np.cos(.14))])
    nsteps=128
    step=2*np.pi/64
    params=np.tile([step,.7],(len(ports),1))
    trees=ray_circuits()
    runs=[checked(rollout_dagn(trees,state,params,n_steps=nsteps,backend=backend))
          for backend in ("vulkan","cpu_soa")]
    run=runs[0]
    err=float(np.max(abs(run-runs[1])))
    q=phase+step*np.arange(nsteps+1)
    U,angle,_,v=orbit(q)
    clock=.2+np.r_[0,np.cumsum(step*orbit(q[:-1]+step/2)[2])]
    oracle=np.column_stack((q,clock/8,angle,np.full_like(q,ports[0]),U,1+.2*np.cos(.7*clock)))
    independent=float(np.max(abs(run[:,0,:]-oracle)))
    if max(err,independent)>=1e-11 or not np.all(run[:,:,3]==ports):
        raise AssertionError((err,independent))
    groups,expressions=invariant_circuits()
    points=np.array([[.21,.31,.4,.2,2.4,.48,.27,-.51,.8,.14,.67,1.1],
                     [.67,-.23,2.3,2.1,2.,.52,.31,-.34,1.2,.15,.71,1.2]])
    xs=[lc.var(i).expr for i in range(12)]
    invariant_errors=[]
    for roots,exprs in zip(groups,expressions):
        actual=checked(eval_dagn_batch(roots,points,backend="vulkan"))
        cpu=checked(eval_dagn_batch(roots,points,backend="cpu_soa"))
        target=np.array([sp.lambdify(xs,exprs,"numpy")(*row) for row in points])
        invariant_errors.append(float(max(np.max(abs(actual-target)),np.max(abs(actual-cpu)))))
    if max(invariant_errors)>=1e-11:
        raise AssertionError(invariant_errors)
    stats=analyze_commonalities_n([*groups,trees],top_k=5)
    # For the time-only shift the t,u base is flat. Each warp contributes
    # -Hessian(warp)(k,k)/warp to the radial null Ricci contraction.
    U_q=-.5*np.sin(q)
    radius=np.sqrt(.25+U**2)
    radius_q=U*U_q/radius
    angle_q=1+np.cos(2*q)/3
    B=3+radius*np.cos(angle)
    B_q=radius_q*np.cos(angle)-radius*np.sin(angle)*angle_q
    density=orbit(q)[2]
    # Complex-step differentiation uses the analytic square root on this orbit.
    v_t=orbit(q+1e-20j)[3].imag/(1e-20*density)
    factor=1/radius+np.cos(angle)/B
    nec_base=-factor*((U/radius)*v_t+.25/radius**3*(v+1)**2)
    aa=1+.2*np.cos(.7*clock)
    nec_cyclic=nec_base+2*.2*.7**2*np.cos(.7*clock)/aa+4*(.2*.7*np.sin(.7*clock)/aa)**2
    from scipy.integrate import quad
    exact_times=np.array([.2+quad(lambda z:orbit(z)[2],q[0],qi,epsabs=1e-12)[0] for qi in q])
    # Direct momentum-equation and null residuals are also evaluated at high precision.
    return dict(device=device,backend="vulkan",precision="fp64",steps=nsteps,rays=len(ports),
        winding=[0,2,0],periods={"u":4,"theta":"2*pi","phi":"2*pi"},
        spatial_extension="Use u modulo 4 with a smooth periodic extension of rho equal to sqrt(u²+1/4) on |u|<3/4; take R0=3. The orbit stays inside |u|<=1/2.",
        flow_construction="D=1/2, P=4/3, p_theta=1, p_phi=0. u=D cos(q), p_u=P sin(q), theta=q+sin(2q)/6-2. n=sqrt(p_u²+1/rho²), dt/dq=P rho^4 n/D>0. Define v(t(q))=du/dt-p_u/n. Optional spatial dependence proportional to (1-cos(pi*(u-u(q))/2))*(2+cos(theta)) has zero first jet on orbit.",
        metric="a(t)^2 g_PG, a=1+cos(0.7 t)/5. Conformal rescaling preserves the null paths; affine parameter changes. This orbit is a constructed example in the PG extension, separate from the diagonal static and cyclic curvature analysis.",
        time_rule="Midpoint quadrature in q; output clock state is t/8. The spatial parametrization is analytic.",
        max_clock_quadrature_error=float(np.max(abs(exact_times-clock))),parity=err,independent_map_error=independent,invariant_errors=invariant_errors,
        gates_per_circuit=stats["model_dag_sizes"],joint_gates=stats["joint_dag_size"],
        gate_savings=1-stats["joint_dag_size"]/sum(stats["model_dag_sizes"]),
        events=[dict(step=i,flow=float(v[i]),tube=float(run[i,0,4]),theta_mod=float(run[i,0,2]%(2*np.pi)),
                     axis_distance=float(B[i]),axis_distance_rate=float(B_q[i]/density[i]),
                     eight_pi_radial_plus_Tkk_pg=float(nec_base[i]),eight_pi_radial_plus_Tkk_cyclic=float(nec_cyclic[i]),
                     phi_A=float(run[i,0,3]),phi_B=float(run[i,16,3]),scale=float(run[i,0,5])) for i in (0,32,64,96,128)],
        initial_azimuths=ports.tolist(),track_columns=["phase","t/8","theta_lift","phi","u","a"],
        representative_tracks=run[:,[0,16],:].tolist())


def high_precision():
    with mp.workdps(110):
        P=mp.mpf(4)/3
        D=mp.mpf(1)/2
        def orbit_mp(q):
            U=D*mp.cos(q)
            h2=D**2+U**2
            pu=P*mp.sin(q)
            n=mp.sqrt(pu**2+1/h2)
            dt=P*h2**2*n/D
            vel=-D*mp.sin(q)/dt
            flow=vel-pu/n
            return U,q+mp.sin(2*q)/6-2,pu,n,dt,flow
        errors=[]
        for q in map(mp.mpf,("0.31","1","2.37","4.1","6.78")):
            U,angle,pu,n,dt,v=orbit_mp(q)
            h2=D**2+U**2
            du,dtheta,dpu=[mp.diff(lambda x:orbit_mp(x)[j],q)/dt for j in (0,1,2)]
            errors.extend([abs(-1+(du-v)**2+h2*dtheta**2),
                abs(dtheta-1/(h2*n)),abs(dpu-U/(h2**2*n)),abs(du-v-pu/n)])
            A=mp.mpf(".21")-q/2
            d=mp.mpf(".21")+q-mp.mpf(".8")
            H=1/h2
            J=2*A+d
            R=2*(A+2*d+H)
            Ric=A*A+(A+2*d)**2+2*(d+H)**2
            errors.append(abs(6*Ric-(8*H**2-4*H*R+4*J**2-4*J*R+3*R**2)))
        peak=max(errors)
        if peak>=mp.mpf("1e-80"):
            raise ArithmeticError(peak)
        return dict(decimal_digits=110,residual_max=mp.nstr(peak,10),comparisons=len(errors),
                    checks="null norm, three optical Hamilton equations, and throat Ricci syzygy")


def main():
    report=dict(grades={"symbolic":"Exact SymPy coordinate identities on the specified domains",
        "numerical":"BOUNDED_FINITE_CHECK; mpmath residuals are finite probes, not interval certificates",
        "formal":"See individual algebraic and circuit statements in EML.GRToroidal"},
        pg=pg(),tensors=curvature()[1],invariants=mining(),gpu=gpu(),high_precision=high_precision())
    OUT.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(f"{report['gpu']['rays']} rays; CPU/GPU discrepancy {report['gpu']['parity']:.3g}; {OUT}")


if __name__=="__main__":
    main()

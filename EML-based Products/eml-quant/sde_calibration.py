"""Fourier-affine Heston evolution and latent log-volatility HMC."""
from pathlib import Path
import sys
import numpy as np
from scipy.integrate import solve_ivp
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"eml-integrators"))
from eml_integrators import get_scheme, hmc_step


def characteristic(steps,scheme):
    # Fourier transform in log price and affine ansatz exp(C+D*v).
    # D' = f + l*D + b*D^2; C'=kappa*theta*D (zero short rate).
    kappa,theta,sigma,rho,v0=1.6,0.045,0.55,-0.65,0.04
    u=np.array([0.5,2.,5.,8.])
    f=-0.5*(u*u+1j*u)
    linear=-kappa+1j*rho*sigma*u
    quad=0.5*sigma**2
    d=np.zeros(4,complex); c=d.copy()
    if scheme=="reference":
        def rhs(t,z):
            d=z[:4]
            return np.r_[f+linear*d+quad*d*d,kappa*theta*d]
        solution=solve_ivp(rhs,(0,1),np.r_[d,c],method="DOP853",rtol=1e-13,atol=1e-14)
        if not solution.success: raise ArithmeticError(solution.message)
        d,c=np.split(solution.y[:,-1],2)
    else:
        sc=get_scheme(scheme)
        for _ in range(steps):
            for i,a in enumerate(sc.a):
                h=a/steps
                phi=np.expm1(linear*h)/linear
                c+=kappa*theta*(phi*d+f*(phi-h)/linear)
                d+=phi*(linear*d+f)
                if i<len(sc.b):
                    d/=1-(sc.b[i]/steps)*quad*d
    return np.exp(c+v0*d)


def sv_posterior():
    """AR(1) latent log variances with Gaussian returns and known switching mean."""
    rng=np.random.default_rng(184)
    mean=np.repeat([-0.6,0.8,-0.6],4)
    rho,innovation=0.96,0.13
    h=np.zeros(len(mean))
    for i in range(1,len(h)): h[i]=rho*h[i-1]+innovation*rng.normal()
    obs=np.exp((mean+h)/2)*rng.normal(size=len(h))
    def evaluate(q):
        diff=q[1:]-rho*q[:-1]
        energy=obs**2*np.exp(-q-mean)
        u=0.5*((1-rho*rho)*q[0]**2/innovation**2+diff@diff/innovation**2
               +np.sum(q+mean+energy))
        g=0.5*(1-energy)
        g[0]+=(1-rho*rho)*q[0]/innovation**2
        g[1:]+=diff/innovation**2
        g[:-1]-=rho*diff/innovation**2
        return u,g
    return evaluate


def ess(x):
    """Initial positive, monotone paired autocorrelation sum."""
    z=x-np.mean(x)
    cov=np.correlate(z,z,"full")[len(z)-1:]
    if cov[0]==0: return 0.
    corr=cov/cov[0]
    pairs=corr[:2*(len(corr)//2)].reshape(-1,2).sum(axis=1)
    stop=next((i for i,p in enumerate(pairs) if p<=0),len(pairs))
    tau=max(1.,2*np.minimum.accumulate(pairs[:stop]).sum()-1)
    return float(len(z)/tau)


def hmc(scheme, draws=800, warmup=150):
    density=sv_posterior();rng=np.random.default_rng(277)
    q=np.zeros(12); chain=[]; gradients=accepted=0
    def counted(q):
        nonlocal gradients
        gradients+=1
        return density(q)
    for i in range(warmup+draws):
        if i==warmup: gradients=0
        # Same trajectory length and equal kick count per proposal.
        coarse=int(rng.integers(3,8))
        stages=get_scheme(scheme).stages
        q,ok,_=hmc_step(q,counted,0.032*stages,4*coarse//stages,scheme=scheme,rng=rng)
        if i>=warmup:
            chain.append(q.mean());accepted+=int(ok)
    effective=ess(np.array(chain))
    return dict(ess=effective,gradients=gradients,ess_per_1000_grad=1000*effective/gradients,
                acceptance=accepted/draws,draws=draws,posterior_mean_log_variance_offset=float(np.mean(chain)))


def benchmark():
    ref=characteristic(0,"reference")
    errors={s:{str(n):float(np.max(abs(characteristic(n,s)-ref))) for n in (4,8,16)}
            for s in ("EML-5S","VERLET")}
    return dict(grade="SYNTHETIC_MARKET_BENCHMARK",characteristic_max_abs=errors,
                hmc={s:hmc(s) for s in ("EML-RKN-4S","VERLET")})

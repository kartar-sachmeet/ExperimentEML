"""Loss fits and conditional frontiers; fitting never turns a model into a silicon measurement."""
from dataclasses import dataclass
import numpy as np


def fit_scaling(rows, joint=False, bootstrap=100, seed=0):
    from scipy.optimize import least_squares
    n,d,y = np.array([[r["N_total"],r["D"],r["val_nll_nats"]] for r in rows],float).T
    if not np.isfinite([n,d,y]).all() or min(n.min(),d.min())<=0 or y.min()<0:
        raise ValueError("invalid observations")
    if len(set(r.get("architecture") for r in rows))>1:
        raise ValueError("fit architectures independently")
    if not joint and len(set(d))!=1:
        raise ValueError("one-dimensional fit requires a fixed token budget")
    scale_n,scale_d = n.min(),d.min()
    def solve(index, observed):
        x,z = n[index]/scale_n,d[index]/scale_d
        if len(np.unique(x))<3 or (joint and (len(np.unique(z))<3 or np.linalg.matrix_rank(np.stack([np.ones_like(x),np.log(x),np.log(z)],1))<3)):
            raise ValueError("need an independent N by D experimental grid")
        def predict(p,x,z):
            return p[0]+p[1]*x**-p[2]+(p[3]*z**-p[4] if joint else 0)
        def loss(p):
            return predict(p,x,z)-observed
        start = [observed.min()*.8,1,.3]+([1,.3] if joint else [])
        upper = [np.inf,np.inf,5]+([np.inf,5] if joint else [])
        result = least_squares(loss,start,bounds=(0,upper),max_nfev=3000,gtol=1e-13,ftol=1e-13,xtol=1e-13)
        if not result.success or np.linalg.matrix_rank(result.jac)<len(start):
            raise ValueError("unidentified or unconverged loss fit")
        p = result.x
        params = dict(L_inf=p[0],A=p[1]*scale_n**p[2],alpha=p[2])
        if joint:
            params.update(B=p[3]*scale_d**p[4],beta=p[4])
        return params,predict(p,n/scale_n,d/scale_d)
    ids = np.arange(len(y))
    hold = n==n.max()
    held_params,held = solve(ids[~hold],y[~hold])
    holdout = dict(N=int(n.max()),training_parameters=held_params,D=d[hold].tolist(),
                   observed=y[hold].tolist(),predicted=held[hold].tolist(),
                   rmse=float(np.sqrt(np.mean((held[hold]-y[hold])**2))))
    try:
        params,pred = solve(ids,y)
    except ValueError as e:
        return dict(status="unidentified full-data fit",reason=str(e),largest_scale=holdout)
    denom = np.sum((y-y.mean())**2)
    if denom==0:
        raise ValueError("constant loss provides no evidence of scaling")
    # Wild cluster bootstrap: repeated D checkpoints from one training trajectory share a sign.
    groups = sorted(set((r["N_total"],r.get("seed",0)) for r in rows))
    group_ids = [groups.index((r["N_total"],r.get("seed",0))) for r in rows]
    rng = np.random.default_rng(seed)
    samples = []
    for _ in range(bootstrap):
        ys = pred+(y-pred)*rng.choice([-1,1],len(groups))[group_ids]
        try:
            samples.append(solve(ids,ys)[0])
        except ValueError:
            continue
    if bootstrap and len(samples)<.8*bootstrap:
        raise ValueError("bootstrap unstable")
    return dict(parameters=params,R2=float(1-np.sum((pred-y)**2)/denom),
                bootstrap_95={k:np.quantile([s[k] for s in samples],[.025,.975]).tolist() for k in params} if samples else {},
                bootstrap_success=len(samples),bootstrap_unit="training trajectory (N,seed)",
                largest_scale=holdout)


def compute_optimal(params, budget, cost_per_parameter_token):
    """Conditional optimum under C=k*N*D; k must be supplied for the chosen architecture."""
    a,b = params["alpha"],params["beta"]
    product = budget/cost_per_parameter_token
    n = (a*params["A"]/(b*params["B"])*product**b)**(1/(a+b))
    d = product/n
    return dict(N=n,D=d,L=params["L_inf"]+params["A"]/n**a+params["B"]/d**b)


@dataclass
class HardwareCostModel:
    """Per-run counters cover forward, backward and updates. Energy components must be disjoint."""
    platform: str
    provenance: str
    clock_hz: float
    pJ_per_op: float
    pJ_per_hbm_byte: float
    static_W: float
    usd_per_hour: float
    LUT: int | None = None
    URAM: int | None = None

    def evaluate(self, *, cycles, ops, hbm_bytes):
        if not self.provenance or self.clock_hz<=0 or min(cycles,ops,hbm_bytes,self.pJ_per_op,self.pJ_per_hbm_byte,self.static_W,self.usd_per_hour)<0:
            raise ValueError("invalid platform calibration or counters")
        sec = cycles/self.clock_hz
        joules = (ops*self.pJ_per_op+hbm_bytes*self.pJ_per_hbm_byte)*1e-12+self.static_W*sec
        return dict(platform=self.platform,provenance=self.provenance,seconds=sec,operations=ops,
                    joules=joules,cloud_USD=sec*self.usd_per_hour/3600,LUT=self.LUT,URAM=self.URAM)


def frontier(rows, cost):
    """Observed nondominated cost/loss points on one hardware/operation basis."""
    best = np.inf
    result = []
    for r in sorted(rows,key=lambda r:(r[cost],r["val_nll_nats"])):
        if r["val_nll_nats"]<best:
            result.append(r)
            best = r["val_nll_nats"]
    return result


def optimizer_exponent_comparison(rows, bootstrap=100, margin=.05, seed=1, names=None):
    """Paired seed bootstrap on a common rectangular N,D grid. Margin is an absolute alpha difference."""
    if names is None:
        present = {r.get("architecture") for r in rows}
        if {"LogMuP_PureEML_LM", "LogMuP_PureEML_LM_ShiftAdamW"}.issubset(present):
            names = ("LogMuP_PureEML_LM", "LogMuP_PureEML_LM_ShiftAdamW")
        else:
            names = ("PureEMLLM", "PureEMLLM_ShiftAdamW")
    groups = [{(r["seed"],r["N_total"],r["D"]):r for r in rows if r["architecture"]==a} for a in names]
    if not groups[0] or groups[0].keys()!=groups[1].keys():
        raise ValueError("need matched model, token and seed observations for both optimizers")
    seeds = sorted({k[0] for k in groups[0]})
    grid = {(n,d) for _,n,d in groups[0]}
    if len(seeds)<3 or len(groups[0])!=len(grid)*len(seeds) or len(grid)!=len({n for n,d in grid})*len({d for n,d in grid}):
        raise ValueError("need at least three paired seeds across the complete factorial grid")
    if bootstrap<2 or margin<=0:
        raise ValueError("positive equivalence margin and bootstrap replications required")
    def difference(draw):
        alphas = []
        for group in groups:
            fit = fit_scaling([group[s,n,d] for s in draw for n,d in sorted(grid)],joint=True,bootstrap=0)
            if "parameters" not in fit:
                raise ValueError("unidentified full-grid fit")
            alphas.append(fit["parameters"]["alpha"])
        return alphas[1]-alphas[0]
    delta = difference(seeds)
    rng = np.random.default_rng(seed)
    draws = [difference(rng.choice(seeds,len(seeds))) for _ in range(bootstrap)]
    lo,hi = np.quantile(draws,[.025,.975])
    return dict(delta_alpha_shift_minus_ieee=delta,paired_seed_CI95=[lo,hi],absolute_margin=margin,
                within_margin=bool(-margin<lo and hi<margin),replications=bootstrap,seeds=seeds)

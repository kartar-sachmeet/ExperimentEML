"""Reduced radiation-damage kinetics and a normalized optical phantom inverse problem."""
from dataclasses import dataclass
from functools import cache
from itertools import product
from pathlib import Path
import sys

import numpy as np
from flint import arb, ctx

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "eml-core-rs")]
import eml_core_rs as native
from eml import compact, tree_n as tn

KB = "0.00008617333262145"  # eV/K
T_REF = 1200
THRESHOLD = .025
STEPS = 48


@dataclass(frozen=True)
class Alloy:
    name: str
    vacancy_ev: float
    interstitial_ev: float
    sink: float
    creep_cap_K: int


ALLOYS = (
    Alloy("W host",1.66,.013,1.,1480),
    Alloy("EUROFER-like Fe host",.67,.34,1.4,1100),
    Alloy("WTaCrV-like engineered sinks",1.66,.013,3.,1480),
)


def ball(x):
    return x if isinstance(x,arb) else arb(str(x))


def mobility(temp,energy,reference):
    """D0 chosen to give reference mobility at T_REF in reduced time units."""
    return reference*np.exp(energy/float(KB)*(1/T_REF-1/np.asarray(temp)))


def fixed_point(temp,production,alloy):
    if temp<=0 or production<0 or alloy.sink<=0:
        raise ValueError("positive temperature and sinks, nonnegative production required")
    with ctx.workprec(256):
        f,s = ball(production),ball(alloy.sink)
        delta = 1/ball(T_REF)-1/ball(temp)
        dv,di = [ref*(ball(e)/ball(KB)*delta).exp() for ref,e in
                 [(ball(".20"),alloy.vacancy_ev),(ball(".90"),alloy.interstitial_ev)]]
        sv,si = s*dv,s*di
        rec = 2*(dv+di)
        ratio = sv/si
        linear = f*(1+ratio)+sv
        disc = linear**2-4*f*(f-rec)*ratio
        v = 2*f/(linear+disc.sqrt())
        i = ratio*v
        source = f*(1-v)*(1-i)-rec*v*i
        residual = (source-sv*v,source-si*i)
        c,b = -f*(1-i)-rec*i,-f*(1-v)-rec*v
        a,d = c-sv,b-si
        gap = ((a-d)**2+4*b*c).sqrt()
        eig = ((a+d-gap)/2,(a+d+gap)/2)
        if not all(x.contains(0) and abs(x)<ball("1e-55") for x in residual) or not eig[1]<0:
            raise ArithmeticError("uncertified fixed point")
        return v,i,eig,residual


def plus(a,b):
    return tn.compact_n(compact.add_real_tree,a,b)


one = tn.ONE_N
mul,sub,div = tn.mul_n,tn.sub_n,tn.div_n


def product_nonnegative(a,b):
    # Shift away from the zero-log inputs of compact multiplication.
    return sub(plus(one,mul(plus(one,a),plus(one,b))),plus(plus(one,a),plus(one,b)))


def difference_nonnegative(a,b):
    return sub(sub(plus(one,a),b),one)


def one_plus_pos(x):
    """Overflow-free 1 + x for strictly positive x > 0 via eml(ln(x), exp(-1))."""
    return tn.EmlN(tn.log_n(x), tn.inv_n(tn.exp_n(one)))


@cache
def transport():
    # T in kilokelvin, activation in kilokelvin, log reduced D0.
    t,ev,ei,lv,li,s = map(tn.VarN,range(6))
    dv,di = tn.exp_n(sub(lv,div(ev,t))),tn.exp_n(sub(li,div(ei,t)))
    two = plus(one,one)
    # Overflow-free 2*(dv + di) = 2*dv*(1 + di/dv), valid across extreme T > 2000 K.
    rec = mul(two,mul(dv,one_plus_pos(div(di,dv))))
    return [mul(s,dv),mul(s,di),rec]


@cache
def defects():
    """Positivity-preserving Patankar semi-implicit EML step for Frenkel-defect kinetics.

    x_{n+1} = (x_n + dt * birth(v_n, i_n)) / (1 + dt * (s + rec * y_n))
    Unconditionally preserves C_v >= 0, C_i >= 0 for arbitrary dt > 0 and stiff high-T rates.
    """
    v,i,f,sv,si,rec,dt = map(tn.VarN,range(7))
    birth = product_nonnegative(f,product_nonnegative(sub(one,v),sub(one,i)))
    out = []
    for x,y,s in ((v,i,sv),(i,v,si)):
        base = one_plus_pos(mul(dt,s))
        ratio = div(mul(dt,rec),base)
        denom = mul(base,plus(one,product_nonnegative(ratio,y)))
        num = plus(x,product_nonnegative(dt,birth))
        out.append(div(num,denom))
    return out


@cache
def optics():
    # z in cm. beta is the normalized buildup amplitude.
    # Uses overflow-free one_plus_pos(light) so high fluence (I0 >= 1000) never overflows exp(light).
    z,mu,fluence,conc,uptake,beta = map(tn.VarN,range(6))
    trans = tn.compact_n(compact.exp_neg_tree,product_nonnegative(z,mu))
    light = mul(fluence,mul(trans,plus(one,product_nonnegative(beta,sub(one,trans)))))
    triplet = div(mul(mul(conc,uptake),light),one_plus_pos(light))
    return [light,triplet]


@cache
def oxygen_coefficients():
    q,dt,p = map(tn.VarN,range(3))
    s = plus(q,p)
    a = tn.compact_n(compact.exp_neg_tree,mul(s,dt))
    c = div(sub(one,a),s)
    equilibrium = div(p,s)
    return [a,mul(sub(one,a),equilibrium),mul(q,c),mul(mul(q,sub(dt,c)),equilibrium)]


@cache
def oxygen_step():
    # Exact constant-rate integration. Pass one-step coefficients as data.
    o,d,a,restore,slope,offset = map(tn.VarN,range(6))
    return [plus(mul(a,o),restore),plus(d,plus(mul(slope,o),offset))]


@cache
def hill_readout():
    dose = tn.VarN(0)
    fourth = tn.sqr_n(tn.sqr_n(dose))
    # Overflow-free 1 + dose^4 for high reacted doses (dose > 5.16 where dose^4 > 709).
    return [div(fourth,one_plus_pos(fourth))]


def card(roots,arity):
    def size(forest):
        code = native.dagn_godel_encode([tn.serialize_tree_n(t) for t in forest],arity)
        return len(native.dagn_registers(code)[1])
    return size(roots)


def sharing():
    stages = [(transport(),6),(defects(),7),(optics(),6),(oxygen_coefficients(),3),(oxygen_step(),6),(hill_readout(),1)]
    # Give each stage independent input registers. Only genuinely identical
    # constant subcircuits can be shared across unrelated simulation batches.
    offset,all_roots = 0,[]
    for roots,n in stages:
        def shift(v):
            return tn.VarN(offset+v.index) if isinstance(v,tn.VarN) else v
        all_roots.extend(tn._map(t,tn.EmlN,tn.EmlN,shift) for t in roots)
        offset += n
    independent = sum(card([r],n) for roots,n in stages for r in roots)
    per_stage = [card(roots,n) for roots,n in stages]
    combined = card(all_roots,offset)
    return dict(stage_names=["mobilities","defects","optics","oxygen_coefficients","oxygen_step","hill"],
                shared_per_stage=per_stage,independent_output_gates=independent,
                disjoint_input_forest_gates=combined,total_gates_saved=independent-combined,
                cross_stage_gates_saved=sum(per_stage)-combined)


def finite_error(a,b):
    e = float(np.max(abs(a-b)))
    if not np.isfinite(e) or e>=1e-11:
        raise ArithmeticError(f"fp64 discrepancy {e}")
    return e


def rates_grid(mat,temperatures,backend):
    ev,ei = np.array([mat.vacancy_ev,mat.interstitial_ev])/float(KB)/1000
    logs = np.log([.2,.9])+np.array([ev,ei])/(T_REF/1000)
    data = np.column_stack([temperatures/1000,*[np.full_like(temperatures,v,dtype=float)
                            for v in (ev,ei,*logs,mat.sink)]])
    return tn.eval_dagn_batch(transport(),data,backend=backend)


def alloy_run(mat):
    # Flux is normalized to a displacement rate of .001 per reduced time at flux=1.
    ts = np.arange(900,1540,20)
    fluxes = np.linspace(.5,16,32)
    t,flux = (v.ravel() for v in np.meshgrid(ts,fluxes,indexing="ij"))
    f = flux*.001
    rates = rates_grid(mat,t,"vulkan")
    parity = finite_error(rates,rates_grid(mat,t,"cpu_soa"))
    dv,di = mobility(t,mat.vacancy_ev,.2),mobility(t,mat.interstitial_ev,.9)
    finite_error(rates,np.column_stack([mat.sink*dv,mat.sink*di,2*(dv+di)]))
    dt = .35/(1+rates.real.sum(axis=1)+f)
    params = np.column_stack([f,rates,dt])
    start = np.tile([.001,.0003],(len(t),1))
    def run(backend):
        return tn.rollout_dagn(defects(),start,params,n_steps=STEPS,record_stride=8,backend=backend)
    gpu,cpu = run("vulkan"),run("cpu_soa")
    parity = max(parity,finite_error(gpu,cpu))
    v,i = start.T.copy()
    rec_rate = 2*(dv+di)
    for step in range(1,STEPS+1):
        birth = f*(1-v)*(1-i)
        v_next = (v+dt*birth)/(1+dt*(mat.sink*dv+rec_rate*i))
        i_next = (i+dt*birth)/(1+dt*(mat.sink*di+rec_rate*v))
        v,i = v_next,i_next
        if step%8==0:
            finite_error(gpu[step//8],np.column_stack([v,i]))
    rows,lower = [],{}
    for j,(temp,fluxval) in enumerate(zip(t,flux)):
        v,i,eig,res = fixed_point(int(temp),round(float(f[j]),12),mat)
        with ctx.workprec(256):
            inside = bool(v<ball(THRESHOLD) and temp<=mat.creep_cap_K)
            if inside: lower.setdefault(float(fluxval),int(temp))
            rows.append(dict(T_K=int(temp),flux=float(fluxval),production=round(float(f[j]),12),
                             dt=float(dt[j]),vacancy_steady=v.str(60),interstitial_steady=i.str(60),
                             eigenvalues=[x.str(60) for x in eig],residuals=[x.str(60) for x in res],
                             vacancy_final=float(gpu[-1,j,0].real),interstitial_final=float(gpu[-1,j,1].real),
                             trace_cv_ci=gpu[:,j].real.tolist(),in_window=inside))
    windows = [dict(flux=float(fl),T_min_heal_K=lower.get(float(fl)),T_max_creep_K=mat.creep_cap_K)
               for fl in fluxes]
    return dict(parameters=vars(mat),windows=windows,grid=rows,max_gpu_cpu=parity,recorded_steps=list(range(0,STEPS+1,8)))


# Normalized phantom. 1 cm = 10 mm. Triplets relax on a faster timescale than oxygen.
MU = .9
BETA = .2
PERFUSION = .65
HEALTHY_UPTAKE = .07
O_FLOOR = .40
GRID = tuple(product((.25,.5,1.,2.,4.,8.),(2.,4.,6.,8.),(.2,.4,.8,1.2)))


def pdt_exact(z_mm,mu,rate,time,conc,uptake=1):
    """Analytic reference or 256-bit point enclosure, selected by input type."""
    use_arb = isinstance(mu,arb)
    exp = (lambda x:x.exp()) if use_arb else np.exp
    p,beta = (ball(PERFUSION),ball(BETA)) if use_arb else (PERFUSION,BETA)
    z = ball(z_mm)/10 if use_arb else np.asarray(z_mm)/10
    trans = exp(-mu*z)
    light = rate*trans*(1+beta*(1-trans))
    q = conc*uptake*light/(1+light)
    s = p+q
    a = exp(-s*time)
    steady = p/s
    o = steady+(1-steady)*a
    dose = q*(steady*time+(1-steady)*(1-a)/s)
    return o,dose,dose**4/(1+dose**4)


SELECTIVITY_DROP = .20


def sensitivity(z,rate,time,conc,uptake=1,uptake_max=None):
    """256-bit Arb enclosure over mu_eff in [0.85, 1.15]*MU and uptake in [uptake, uptake_max]."""
    with ctx.workprec(256):
        u_lo = ball(uptake)
        u_hi = ball(uptake_max) if uptake_max is not None else u_lo
        mu_lo,mu_hi = ball(MU)*ball(".85"),ball(MU)*ball("1.15")
        r_b,t_b,c_b = map(ball,(rate,time,conc))
        corners = [pdt_exact(z,mu_v,r_b,t_b,c_b,u_v) for mu_v in (mu_lo,mu_hi) for u_v in (u_lo,u_hi)]
        out = corners[0]
        for corner in corners[1:]:
            out = tuple(a.union(b) for a,b in zip(out,corner))
        return out


def pdt_gpu(z,rate,time,conc,uptake,backend):
    z,rate,time,conc,uptake = np.broadcast_arrays(z,rate,time,conc,uptake)
    z,rate,time,conc,uptake = (v.ravel() for v in (z,rate,time,conc,uptake))
    inputs = np.column_stack([z/10,np.full(len(z),MU),rate,conc,uptake,np.full(len(z),BETA)])
    optical = tn.eval_dagn_batch(optics(),inputs,backend=backend)
    trans = np.exp(-MU*z/10)
    light = rate*trans*(1+BETA*(1-trans))
    finite_error(optical,np.column_stack([light,conc*uptake*light/(1+light)]))
    coeff_inputs = np.column_stack([optical[:,1],time/16,np.full(len(z),PERFUSION)])
    coeff = tn.eval_dagn_batch(oxygen_coefficients(),coeff_inputs,backend=backend)
    start = np.column_stack([np.ones(len(z)),np.zeros(len(z))])
    path = tn.rollout_dagn(oxygen_step(),start,coeff,n_steps=16,record_stride=4,backend=backend)
    kill = tn.eval_dagn_batch(hill_readout(),path[-1,:,1:2],backend=backend)
    return path,kill


def inverse_search(depths=(4,6,8,10,12),grid=GRID,healthy_uptake=HEALTHY_UPTAKE,selectivity_drop=SELECTIVITY_DROP):
    depths,grid = tuple(depths),tuple(grid)
    if not depths or not grid or any(not 4<=z<=12 for z in depths):
        raise ValueError("provide candidate settings and depths within [4,12] mm")
    if healthy_uptake<=0 or not (0<=selectivity_drop<1) or not all(len(g)==3 and all(np.isfinite(v) and v>0 for v in g) for g in grid):
        raise ValueError("positive finite controls, uptake, and selectivity_drop in [0,1) required")
    healthy_uptake_worst = healthy_uptake/(1-selectivity_drop)
    rows = [(z,*g,k) for z in depths for g in grid for k in ("tumor","surface","adjacent")]
    z,rate,time,conc,uptake = np.array([(0 if k=="surface" else d,r,t,c,1 if k=="tumor" else healthy_uptake)
                                        for d,r,t,c,k in rows]).T
    pg,kg = pdt_gpu(z,rate,time,conc,uptake,"vulkan")
    pc,kc = pdt_gpu(z,rate,time,conc,uptake,"cpu_soa")
    parity = max(finite_error(pg,pc),finite_error(kg,kc))
    for t_idx in range(5):
        o,d,k = pdt_exact(z,MU,rate,time*t_idx/4,conc,uptake)
        finite_error(pg[t_idx],np.column_stack([o,d]))
    finite_error(kg[:,0],k)
    results = []
    for j,depth in enumerate(depths):
        best = None
        curves = []
        for i,(rate,time,conc) in enumerate(grid):
            certs = [sensitivity(z,rate,time,conc,u,u_hi) for z,u,u_hi in
                     ((depth,1,1),(0,healthy_uptake,healthy_uptake_worst),(depth,healthy_uptake,healthy_uptake_worst))]
            with ctx.workprec(256):
                o,_,tumor = certs[0]
                feasible = bool(tumor>=ball(".90") and all(b[2]<=ball(".05") for b in certs[1:])
                                and all(b[0]>=ball(O_FLOOR) for b in certs))
                idx = 3*(j*len(grid)+i)
                row = dict(I0=rate,t_exp=time,c_PS=conc,feasible=feasible,
                           nominal_kill=kg[idx:idx+3,0].real.tolist(),
                           oxygen_final=pg[-1,idx:idx+3,0].real.tolist(),
                           dose_final=pg[-1,idx:idx+3,1].real.tolist(),
                           # Arb endpoints retain much more precision than float scores.
                           intervals=[dict(oxygen=b[0].str(32,more=True),dose=b[1].str(32,more=True),
                                           kill=b[2].str(32,more=True)) for b in certs])
                curves.append(row)
                worst = pdt_exact(depth,ball(MU)*ball("1.15"),ball(rate),ball(time),ball(conc))[2]
                if feasible and (best is None or worst>best[0]):
                    best = worst,row
        results.append(dict(depth_mm=depth,candidates=curves,feasible_count=sum(r["feasible"] for r in curves),
                            optimum=best[1] if best else None))
    # Dose decreases with depth; oxygen reaches its minimum at the shallow end.
    # Endpoint checks therefore cover the continuous slab between sampled depths.
    shallow,deep = min(results,key=lambda r:r["depth_mm"]),max(results,key=lambda r:r["depth_mm"])
    slab = []
    for i,g in enumerate(grid):
        if shallow["candidates"][i]["feasible"] and deep["candidates"][i]["feasible"]:
            with ctx.workprec(256):
                worst = pdt_exact(deep["depth_mm"],ball(MU)*ball("1.15"),*map(ball,g))[2]
            slab.append((worst,deep["candidates"][i]))
    optimum = max(slab,key=lambda item:item[0])[1] if slab else None
    return dict(depth_results=results,max_gpu_cpu=parity,compartment_order=["tumor","surface","adjacent"],
                continuous_depth_window=dict(depth_mm=[shallow["depth_mm"],deep["depth_mm"]],
                                             feasible_count=len(slab),optimum_at_worst_depth=optimum))


def main():
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="engine",required=True)
    alloy = commands.add_parser("alloy",help="compute model windows on the 32 × 32 phase grid")
    alloy.add_argument("--regime",choices=("W","Fe","WTaCrV"),default="W")
    pdt = commands.add_parser("pdt",help="optimize the synthetic phantom on the normalized control grid")
    pdt.add_argument("--depth-mm",type=float,nargs="+",default=[4,6,8,10,12])
    pdt.add_argument("--healthy-uptake",type=float,default=HEALTHY_UPTAKE)
    args = parser.parse_args()
    if args.engine=="alloy":
        result = alloy_run(dict(zip(("W","Fe","WTaCrV"),ALLOYS))[args.regime])
        result.pop("grid")
    else:
        result = inverse_search(args.depth_mm,healthy_uptake=args.healthy_uptake)
        for row in result["depth_results"]:
            row.pop("candidates")
    print(json.dumps(result,indent=2,allow_nan=False))


if __name__=="__main__":
    main()

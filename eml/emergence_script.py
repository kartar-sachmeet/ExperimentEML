"""Dimensionless EML models and reproducible diagnostics for six proposed rungs.

The last two rungs are toy models of fidelity, resource use and feedback.
All compiled leaves are OneN, MacroIN or VarN. In a dynamical model state
columns precede parameters. Euler models take their step size as the last
parameter. Constitutive models expose observables in the documented order.
"""
from dataclasses import dataclass
from functools import cache
import numpy as np

from eml import compact as C, ladder
from eml.constants import log_template
from eml.tree_n import (ONE_N as one, I_N, TreeN, VarN, compact_n, from_tree3,
                        exp_n, div_n as div, mul_n as mul, inv_n, sqr_n,
                        eval_dagn_batch, rollout_dagn, analyze_commonalities_n)


def plus(a, b):
    return compact_n(C.add_real_tree, a, b)


def minus(a, b):
    return compact_n(ladder.sub_total, a, b)


def decay(x):
    return compact_n(C.exp_neg_tree, x)


@cache
def nat(n):
    return one if n == 1 else from_tree3(C.nat_tree(n))


def sat(x):
    return div(x, plus(one, x))


def safe_scale(a, x):
    """a*x with positive a, admitting x=0 for the sampled range x > -2."""
    return minus(mul(a, plus(nat(2), x)), mul(nat(2), a))


def shifted_product(a, b):
    """Bilinear form regular at both zero inputs for a,b > -2."""
    two = nat(2)
    return minus(mul(plus(two, a), plus(two, b)), safe_scale(two, plus(two, plus(a, b))))


def cosine(k):
    # Shift the product i*k to admit k=0. Each exponential is nonzero, so
    # scaling them separately also admits cos(k)=0.
    ik = compact_n(C.subtract_tree, mul(I_N, plus(one,k)), I_N)
    return compact_n(C.add_tree,div(exp_n(ik),nat(2)),div(decay(ik),nat(2)))


def variables(n):
    return tuple(VarN(i) for i in range(n))


@dataclass(frozen=True)
class Model:
    name: str
    rung: int
    inputs: tuple
    outputs: tuple
    trees: tuple[TreeN, ...]
    rates: tuple[TreeN, ...] = ()
    state_count: int = 0

    def evaluate(self, values, backend="cpu_soa", *, rates=False):
        return eval_dagn_batch(self.rates if rates else self.trees, values, backend=backend)

    def simulate(self, initial, parameters, steps, stride=1, backend="vulkan"):
        return rollout_dagn(self.trees, initial, parameters, n_steps=steps,
                            record_stride=stride, backend=backend)


def euler(name, rung, states, parameters, rhs):
    inputs = (states + " " + parameters + " dt").split()
    states = tuple(states.split())
    dt = VarN(len(inputs)-1)
    steps = tuple(plus(VarN(i), safe_scale(dt, v)) for i, v in enumerate(rhs))
    return Model(name, rung, tuple(inputs), states, steps, tuple(rhs), len(states))


def observable(name, rung, inputs, outputs, *trees):
    return Model(name, rung, tuple(inputs.split()), tuple(outputs.split()), trees)


@cache
def catalog():
    models = []
    def add(m):
        models.append(m)
    x,y = variables(2)
    pi = from_tree3(C.pi_compact_tree())
    add(observable("field_hawking_occupation", 0, "mass frequency", "occupation",
                   inv_n(minus(exp_n(mul(mul(nat(8), pi), mul(x,y))), one))))
    add(observable("field_weyl_phase", 0, "x y", "phase", exp_n(mul(I_N, mul(x,y)))))
    temp, gap, k, hop = variables(4)
    add(observable("mat_semiconductor_bandgap", 1, "T Eg k t_hop", "conductivity dispersion",
                   mul(mul(temp,exp_n(safe_scale(inv_n(nat(2)),compact_n(log_template,temp)))), decay(div(gap,mul(nat(2),temp)))),
                   minus(one,mul(cosine(k),hop))))
    ex = exp_n(x)
    add(observable("mat_debye_einstein_phonon", 1, "theta_over_T", "Cv_per_mode",
                   div(mul(sqr_n(x),ex),sqr_n(minus(ex,one)))))
    psi,tc,temp,u,h = variables(5)
    # Use the shifted form at the symmetric state psi=0 and on the critical isotherm.
    psi2 = shifted_product(psi,psi)
    landau = plus(shifted_product(minus(minus(tc,temp),safe_scale(u,psi2)),psi),h)
    add(euler("mat_landau_phase_crystal",1,"psi","Tc T u h_ext",[landau]))
    cv,ci,sd,flux,rec,barrier,temp,sink = variables(8)
    damage = mul(mul(sd,flux),minus(one,cv))
    healing = mul(mul(rec,decay(div(barrier,temp))),mul(cv,ci))
    vacancy_rate = minus(damage,healing)
    add(euler("mat_radiation_defect_healing",1,"Cv Ci","sigma_d flux k_rec E_m T k_sink",
              [vacancy_rate,minus(vacancy_rate,mul(sink,ci))]))
    n,phot,pump,total,gamma,stim,gain,loss,seed = variables(9)
    pair = mul(n,phot)
    dn = minus(minus(mul(pump,minus(total,n)),mul(gamma,n)),mul(mul(nat(2),stim),pair))
    du = plus(minus(mul(gain,pair),mul(loss,phot)),mul(seed,n))
    add(euler("rad_einstein_laser_transition",1,"inversion photons",
              "pump total spontaneous stimulated gain loss seed",[dn,du]))
    radical,monomer,i0,alpha,conc,z,yield_,kp,ep,temp,kt = variables(11)
    intensity = mul(i0,decay(mul(mul(alpha,conc),z)))
    initiation = mul(mul(nat(2),yield_),intensity)
    propagation = mul(mul(kp,decay(div(ep,temp))),mul(radical,monomer))
    termination = mul(mul(nat(2),kt),sqr_n(radical))
    # Chain propagation consumes monomer and preserves the radical count.
    add(euler("rad_photochemical_chain_radiolysis",2,"R M","I0 alpha c_A z phi_q k_p E_p T k_t",
              [minus(initiation,termination),compact_n(C.neg_global_tree,propagation)]))
    add(observable("rad_beer_lambert_and_fluxes",2,
                   "R M I0 alpha c_A z phi_q k_p E_p T k_t", "intensity initiation propagation termination",
                   intensity,initiation,propagation,termination))
    x,y,a,b = variables(4)
    autocatalysis = mul(sqr_n(x),y)
    reaction_x = minus(plus(a,autocatalysis),mul(plus(one,b),x))
    reaction_y = minus(mul(b,x),autocatalysis)
    add(euler("chem_brusselator",2,"x y","A B",[reaction_x,reaction_y]))
    # One reaction-diffusion lattice site. The caller supplies the discrete
    # Laplacians of its two species at the current time.
    dx,dy,lap_x,lap_y = variables(8)[4:]
    add(euler("chem_brusselator_diffusion",2,"x y","A B D_x D_y lap_x lap_y",
              [plus(reaction_x,shifted_product(dx,lap_x)),
               plus(reaction_y,shifted_product(dy,lap_y))]))
    x,k = variables(2)
    add(observable("bio_hill_switch",3,"ligand K","occupancy",div(sqr_n(x),plus(sqr_n(k),sqr_n(x)))))
    v,w,drive,a,b,tau = variables(6)
    add(euler("bio_fitzhugh_nagumo",3,"voltage recovery","drive a b tau",
              [plus(minus(minus(v,div(mul(sqr_n(v),v),nat(3))),w),drive),
               div(minus(plus(v,a),mul(b,w)),tau)]))
    x,y,a,b,c,d = variables(6)
    pair = mul(x,y)
    add(euler("bio_lotka_volterra",3,"prey predator","a b c d",
              [minus(mul(a,x),mul(b,pair)),minus(mul(d,pair),mul(c,y))]))
    f,fit,other = variables(3)
    mean_fit = plus(mul(f,fit),mul(minus(one,f),other))
    add(euler("bio_replicator",3,"frequency","fitness alternative",[mul(f,minus(fit,mean_fit))]))
    # A discrete fidelity map with the same invasion threshold as single-peak selection.
    m,f,energy,alpha,cap,delta,mu,length,sigma,dt = variables(10)
    quality = decay(mul(length,mu))
    advantage = div(mul(sigma,quality),plus(one,mul(minus(sigma,one),f)))
    fidelity = mul(f,plus(one,safe_scale(dt,minus(advantage,one))))
    discovery = mul(mul(energy,exp_n(div(mul(alpha,m),plus(one,div(m,cap))))),f)
    add(Model("postbio_epistemic_hypercycle",4,
              tuple("M q E alpha M_sat delta mu L sigma dt".split()),("M","q"),
              (plus(m,safe_scale(dt,minus(discovery,mul(delta,m)))),fidelity),state_count=2))
    add(_closure())
    # Reference circuits supply independent thermal pumps, sigmoid selection,
    # relativistic fields and diffusion for the cross-domain comparison.
    from eml.commonalities import default_catalog
    reference = {"quantum_mechanics": 0, "general_relativity": 0, "statmech_and_ml": 1}
    for ref in default_catalog():
        if ref.domain not in reference or ref.name in {"qm_weyl_commutator_phase","gr_hawking_thermal"}:
            continue
        r = {"sm_heat_kernel_1d":2, "sm_logistic_sigmoid":3}.get(ref.name, reference[ref.domain])
        trees = tuple(from_tree3(t) for t in ref.trees)
        add(Model(ref.name,r,("x","y","z"),(ref.formula_human,),trees))
    return {m.name:m for m in models}


def _closure():
    x,y,e,v,mu,kappa,length,sigma,d,feed,cost,dt = variables(12)
    total = plus(x,y)
    f = div(x,total)
    # mu is a Poisson error intensity per symbol, so exp(-L*mu_eff) is exact here.
    # Write kappa*V using the positive V as first argument, admitting kappa=0.
    q = decay(mul(length,mul(mu,decay(safe_scale(v,kappa)))))
    relative = div(mul(sigma,q),plus(one,mul(minus(sigma,one),f)))
    next_f = mul(f,plus(one,safe_scale(dt,minus(relative,one))))
    maintenance = plus(d,safe_scale(cost,kappa))
    surplus = minus(div(e,plus(one,total)),maintenance)
    next_total = mul(total,plus(one,safe_scale(dt,surplus)))
    # Relax resource and verifier capacity toward bounded targets driven by verified stock.
    memory = sat(x)
    target_e = plus(feed,memory)
    target_v = plus(inv_n(nat(3)),mul(nat(2),memory))
    relax = div(dt,nat(2))
    return Model("postbio_proof_matter_closure",5,
                 tuple("verified unverified energy verifier mu kappa L sigma loss feed cost dt".split()),
                 ("verified","unverified","energy","verifier"),
                 (mul(next_total,next_f),mul(next_total,minus(one,next_f)),
                  plus(e,safe_scale(relax,minus(target_e,e))),
                  plus(v,safe_scale(relax,minus(target_v,v)))),state_count=4)


def real_array(values):
    values = np.asarray(values)
    if not np.isfinite(values).all() or np.max(np.abs(values.imag)) > 1e-8:
        raise ArithmeticError("nonfinite or non-real circuit result")
    return values.real


def phase_inputs():
    """Rows run first over error intensity, then verifier coupling (row-major)."""
    mu = np.linspace(.01,.26,32)
    coupling = np.linspace(0,4,32)
    mm,kk = np.meshgrid(mu,coupling,indexing="ij")
    b = mm.size
    params = np.column_stack((mm.ravel(),kk.ravel(),*[np.full(b,v) for v in (8,2.4,.55,.95,.14,.12)]))
    initial = np.tile([.18,.045,1.35,.65],(b,1))
    return mu,coupling,initial,params


def closure_reference(states,p):
    """Independent real-arithmetic implementation for trajectory checks."""
    x,y,e,v = states.T
    mu,k,length,sigma,d,feed,cost,h = p.T
    s = x+y
    f = x/s
    quality = np.exp(-length*mu*np.exp(-k*v))
    f1 = f*(1+h*(sigma*quality/(1+(sigma-1)*f)-1))
    s1 = s*(1+h*(e/(1+s)-d-cost*k))
    return np.column_stack((s1*f1,s1*(1-f1),e+h/2*(feed+x/(1+x)-e),
                            v+h/2*(1/3+2*x/(1+x)-v)))


def phase_diagram(backend="vulkan"):
    mu,k,initial,p = phase_inputs()
    model = catalog()["postbio_proof_matter_closure"]
    v = real_array(model.simulate(initial,p,250,10,backend))
    x,y,e,ver = v[-1].T
    f = x/(x+y)
    stock = x+y
    # Report borderline mixtures explicitly; arbitrarily forcing them into
    # three endmembers would give a spurious sharp physical boundary.
    stagnant = stock < .05
    collapse = (~stagnant) & (f < .1)
    closure = (~stagnant) & (f >= .5) & (x > initial[:,0]) & (e > p[:,5]) & (ver > 1/3)
    labels = np.select((stagnant,collapse,closure),("I","II","III"),default="mixed")
    shape = (len(mu),len(k))
    def grid(a):
        return a.reshape(shape).tolist()
    crossings = []
    for i,m in enumerate(mu):
        row = labels.reshape(shape)[i]
        crossings.append({"mu":float(m),"kappa_brackets":[[float(k[j-1]),float(k[j]),row[j-1],row[j]]
                          for j in range(1,len(k)) if row[j]!=row[j-1]]})
    # Exact rare-verified-stock linear stability on the x=0 branch, V*=1/3.
    # The resource persistence boundary on this branch is feed = d + cost*k.
    quality_threshold = np.log(2.4)*np.exp(k/3)/8
    ref = initial.copy()
    for _ in range(250):
        ref = closure_reference(ref,p)
    return dict(backend=backend,steps=250,dt=.12,shape=list(shape),axes=["mu","kappa"],
                mu=mu.tolist(),kappa=k.tolist(),initial=initial[0].tolist(),
                fixed=dict(L=8,sigma=2.4,loss=.55,feed=.95,cost=.14),
                equations=["S=X+Y; f=X/S; Q=exp(-L*mu*exp(-kappa*V))",
                           "f1=f*(1+dt*(sigma*Q/(1+(sigma-1)*f)-1))",
                           "S1=S*(1+dt*(E/(1+S)-loss-cost*kappa))",
                           "X1=S1*f1; Y1=S1*(1-f1)",
                           "E1=E+dt/2*(feed+X/(1+X)-E); V1=V+dt/2*(1/3+2*X/(1+X)-V)"],
                local_threshold_scope="Rare verified fraction at the unverified equilibrium with V=1/3. Resource persistence on that branch requires feed > loss+cost*kappa.",
                classification={"I":"total stock < 0.05", "II":"total >= 0.05 and verified fraction < 0.1",
                                "III":"total >= 0.05, verified fraction >= 0.5, verified stock above initial, E above feed, V above baseline",
                                "mixed":"remaining finite-time mixtures"},
                regimes=grid(labels),counts={str(i):int(n) for i,n in zip(*np.unique(labels,return_counts=True))},
                final_verified=grid(x),final_unverified=grid(y),final_energy=grid(e),final_verifier=grid(ver),
                verified_fraction=grid(f),peak_verified=grid(v[:,:,0].max(axis=0)),
                late_verified_change=grid(x-v[-2,:,0]),boundary_brackets=crossings,
                analytic_rare_verified_mu_crit=quality_threshold.tolist(),
                analytic_unverified_resource_kappa_crit=(.95-.55)/.14,
                max_error_against_independent_recurrence=float(np.max(abs(v[-1]-ref))))


def epistemic_curve(backend="vulkan"):
    mu = np.linspace(.01,.26,32)
    # Sweep a second control (harvested energy) independently of error rate.
    # Column 16 is the E=0.18 reference slice used for the time traces.
    energy = .18 + (np.arange(32)-16)*.005
    mm,ee = np.meshgrid(mu, energy, indexing="ij")
    init = np.tile([.12,.85],(mm.size,1))
    col = lambda v: np.full(mm.size,v)
    p = np.column_stack((ee.ravel(),col(1.5),col(1.),col(.24),mm.ravel(),col(8),col(2.4),col(.12)))
    sweep = real_array(catalog()["postbio_epistemic_hypercycle"].simulate(init,p,250,5,backend))
    sweep = sweep.reshape(-1,len(mu),len(energy),2)
    v = sweep[:,:,16,:]
    return dict(mu=mu.tolist(),energy_axis=energy.tolist(),sweep_shape=list(mm.shape),reference_energy=.18,
                final_stock_grid=sweep[-1,:,:,0].tolist(),final_fidelity_grid=sweep[-1,:,:,1].tolist(),
                steps=250,record_stride=5,dt=.12,sigma=2.4,L=8,mu_crit=float(np.log(2.4)/8),
                analytic_equilibrium_fidelity=np.maximum(0,(2.4*np.exp(-8*mu)-1)/1.4).tolist(),
                final_fidelity=v[-1,:,1].tolist(),initial_stock=.12,peak_stock=v[:,:,0].max(axis=0).tolist(),
                final_stock=v[-1,:,0].tolist(),stock_trajectories=v[:,:,0].T.tolist(),
                fidelity_trajectories=v[:,:,1].T.tolist())


def material_curves(backend="vulkan"):
    models = catalog()
    # Dark branch N0 = W*Ntot/(W+gamma), instability where gain*N0 = cavity loss.
    pump = np.linspace(.12,1.6,33)
    size = len(pump)
    col = lambda x: np.full(size,x)
    p = np.column_stack((pump,col(2),col(1),col(.55),col(2),col(1),col(.002),col(.08)))
    n0 = 2*pump/(pump+1)
    v = real_array(models["rad_einstein_laser_transition"].simulate(
        np.column_stack((n0,col(.01))),p,750,150,backend))
    temp = np.linspace(.55,1.45,31)
    params = np.column_stack((np.ones(31),temp,np.ones(31),np.zeros(31),np.full(31,.08)))
    branches = []
    for start in [-.2,.2]:
        branches.append(real_array(models["mat_landau_phase_crystal"].simulate(
            np.full((31,1),start),params,420,420,backend))[-1,:,0].tolist())
    return {"laser":{"pump":pump.tolist(),"zero_seed_Wcrit":1/3,"dark_branch_gain":(2*n0-1).tolist(),
                     "spontaneous_seed":.002,"steps":750,"dt":.08,"final_inversion":v[-1,:,0].tolist(),
                     "final_photons":v[-1,:,1].tolist(),"photon_traces":v[:,:,1].T.tolist(),
                     "parameters":{"N_tot":2,"gamma":1,"B_stim":.55,"gain":2,"loss":1}},
            "landau":{"temperature":temp.tolist(),"Tc":1.,"u":1.,"h":0.,"linear_eigenvalue":(1-temp).tolist(),
                      "equilibrium_amplitude":np.sqrt(np.maximum(1-temp,0)).tolist(),
                      "initial_branches":[-.2,.2],"final_branches":branches,"steps":420,"dt":.08}}


def entropy_pair(forward,reverse):
    """Dimensionless affinity times net current for an identified reversible flux pair."""
    a,b = np.asarray(forward),np.asarray(reverse)
    if np.any(a<=0) or np.any(b<=0):
        raise ValueError("entropy diagnostic requires positive forward and reverse fluxes")
    return (a-b)*np.log(a/b)


def diagnostics():
    # Brusselator fixed point (A,B/A): trace=B-1-A², determinant=A².
    b = np.array([1.6,2.,2.4])
    def jac(B, k2=0.):
        return np.array([[B-1-.02*k2,1.],[-B,-1-.5*k2]])
    # One induced transition pair only; unspecified reservoirs and sinks
    # preclude inferring total thermodynamic entropy production.
    cv,ci=.3,.2
    damage=.4*.5*(1-cv)
    heal=.6*np.exp(-.4/.8)*cv*ci
    absorption, stimulated = .55*.4*1.4, .55*.4*.6
    neuron = real_array(catalog()["bio_fitzhugh_nagumo"].simulate(
        np.array([[-1.,.2]]),np.array([[.5,.7,.8,12.5,.04]]),3000,5,"cpu_soa"))[:,0,0]
    return {"reversible_flux_example":{"interpretation":"effective two-channel vacancy creation/removal affinity; total reservoir entropy is unspecified",
                                      "J_plus":damage,"J_minus":heal,"affinity_times_current":float(entropy_pair(damage,heal)),
                                      "equal_flux_control":float(entropy_pair(heal,heal))},
            "einstein_transition_entropy":{"assumption":"equal degeneracies, stimulated up/down channel only; entropy rate in k_B units",
                                          "absorption":absorption,"stimulated_emission":stimulated,
                                          "rate":float(entropy_pair(absorption,stimulated))},
            "neuron":{"dt":.04,"steps":3000,"drive":.5,"upcrossings_of_zero":int(np.sum((neuron[:-1]<0)&(neuron[1:]>=0))),
                      "min_voltage":float(neuron.min()),"max_voltage":float(neuron.max())},
            "brusselator":{"A":1.,"B":b.tolist(),"hopf_B":2.,
                           "max_real_eigenvalue":[float(max(np.linalg.eigvals(jac(t)).real)) for t in b],
                           "diffusive_example":{"B":1.8,"D_u":.02,"D_v":.5,"k_squared":[0.,6.],
                           "growth_rates":[float(max(np.linalg.eigvals(jac(1.8,k)).real)) for k in (0.,6.)]}},
            "hill":{"coefficient":2,"half_activation_ratio":1.,"midpoint_log_slope":.5},
            "memory":{"closure_relaxation_steps":-1/np.log(1-.12/2),
                      "meaning":"e-folding time in steps for a verifier perturbation at fixed verified stock"},
            "counterexample":{"model":"field_weyl_phase","modulus":1.,"state_variables":0,
                              "implication":"Unitary phase alone supplies neither a dissipative pump nor an attracting memory state."}}


def _act_witnesses(models, motifs):
    """Identify complete gadget instances, then map their depth-limited projections
    to mined motifs. A prefix match alone cannot identify a pump or memory.
    """
    from eml.tree_n import EmlN, MacroIN, OneN, dagn_godel_encode
    from collections import defaultdict

    a,b,h = variables(3)
    templates = {
        "1 activated pump": [decay(div(a,b)),decay(a)],
        "2 multiplicative gain": [mul(a,b)],
        "3 saturating selection": [compact_n(lambda t:C.reciprocal_tree(C.plus_one_tree(C.exp_neg_tree(t))),a),sat(a),div(sqr_n(a),plus(sqr_n(b),sqr_n(a))),inv_n(plus(one,exp_n(a)))],
        "4 carried state": [plus(a,safe_scale(h,b)),mul(a,plus(one,safe_scale(h,b)))],
    }
    # Intern once for this annotation pass. All reported counts and ranks come
    # independently from the native DagArenaN miner.
    keys, nodes, memo = {}, [], {}
    expanded_i = from_tree3(C.i_compact_tree())
    def intern(t):
        if isinstance(t,MacroIN):
            t = expanded_i
        if id(t) in memo:
            return memo[id(t)]
        if isinstance(t,EmlN):
            key = ("E",intern(t.left),intern(t.right))
        else:
            key = ("1",) if isinstance(t,OneN) else ("var",t.index)
        if key not in keys:
            keys[key] = len(nodes)
            nodes.append(key)
        memo[id(t)] = keys[key]
        return keys[key]

    support = defaultdict(set)
    for m in models:
        stack = [intern(t) for t in m.trees]
        seen = set()
        while stack:
            i = stack.pop()
            if i in seen:
                continue
            seen.add(i)
            support[i].add(m.name)
            if nodes[i][0] == "E":
                stack.extend(nodes[i][1:])
    def matches(t,i,bindings):
        key = nodes[i]
        if isinstance(t,VarN):
            return bindings.setdefault(t.index,i) == i
        if isinstance(t,OneN):
            return key == ("1",)
        return key[0]=="E" and matches(t.left,key[1],bindings) and matches(t.right,key[2],bindings)
    def pattern(i,d,holes):
        key = nodes[i]
        if key==("1",):
            return "1"
        if key[0]!="E" or not d:
            return f"#{holes.setdefault(i,len(holes))}"
        return f"E({pattern(key[1],d-1,holes)},{pattern(key[2],d-1,holes)})"

    known = {m["pattern"] for m in motifs}
    outcome = {}
    for act, group in templates.items():
        witnesses = defaultdict(set)
        for i,names in support.items():
            if any(matches(t,i,{}) for t in group):
                for depth in (2,3,4):
                    pat = pattern(i,depth,{})
                    if pat in known:
                        witnesses[pat].update(names)
        outcome[act] = {"template_godel_hex":[hex(dagn_godel_encode(t)) for t in group],
                        "models":sorted(set().union(*witnesses.values())),
                        "matched_motifs":{k:sorted(v) for k,v in sorted(witnesses.items())}}
    return outcome


def shared_report():
    models = list(catalog().values())
    raw = analyze_commonalities_n([m.trees for m in models],top_k=2**31-1)
    names = [m.name for m in models]
    for row in raw["motifs"]+raw["kernels"]:
        row["rungs"] = sorted({models[i].rung for i in row["models"]})
    n = len(models)
    raw["pairwise_shared"] = np.array(raw["pairwise_shared"]).reshape(n,n).tolist()
    separate = sum(raw["model_dag_sizes"])
    rungs = [[t for m in models if m.rung==r for t in m.trees] for r in range(6)]
    rung_report = analyze_commonalities_n(rungs,top_k=0)
    separate_rungs = sum(rung_report["model_dag_sizes"])
    # Also report the newly built circuits alone, separately from the full
    # comparison with the twelve named legacy reference circuits.
    new_models=[m for m in models if not m.name.startswith(("qm_","gr_","sm_"))]
    native_only=analyze_commonalities_n([m.trees for m in new_models],top_k=0)
    new_sum=sum(native_only["model_dag_sizes"])
    return {"models":names,"new_circuit_subset":{"models":[m.name for m in new_models],
                "separate_gates":new_sum,"joint_gates":native_only["joint_dag_size"],
                "gate_reduction":1-native_only["joint_dag_size"]/new_sum},"model_inputs":{m.name:m.inputs for m in models},
            "model_outputs":{m.name:m.outputs for m in models},
            "model_rungs":[m.rung for m in models],"joint_dag_gates":raw["joint_dag_size"],
            "separate_model_gates":separate,"model_gate_reduction":1-raw["joint_dag_size"]/separate,
            "joint_gates_by_rung":rung_report["model_dag_sizes"],
            "rung_gate_reduction":1-raw["joint_dag_size"]/separate_rungs,
            "rung_pairwise_shared":np.array(rung_report["pairwise_shared"]).reshape(6,6).tolist(),
            "model_report":raw,"act_witnesses":_act_witnesses(models,raw["motifs"])}


def macro_handoffs(photons,backend="vulkan"):
    """Pass a lower-rung observable through a literal VarN input at the next rung."""
    models=catalog()
    def eval_one(name, row):
        return real_array(models[name].evaluate([row],backend))[0]
    x=.7
    occupation=float(eval_one("qm_bose_planck",[x,1.,1.])[0])
    heat=float(real_array(eval_dagn_batch([mul(sqr_n(VarN(0)),mul(VarN(1),plus(one,VarN(1))))],
                                          [[x,occupation]],backend=backend))[0,0])
    photons=float(photons)
    absorbed=float(eval_one("rad_beer_lambert_and_fluxes",[.2,.3,photons,.3,.7,.4,.6,.2,.4,1.,.5])[0])
    # Hypothetical normalized interfaces. These choices establish numerical
    # composability, not a mechanism connecting laboratory scales.
    radical=float(np.sqrt(.6*absorbed/.5))
    hill=float(eval_one("bio_hill_switch",[radical,1.])[0])
    state4=eval_one("postbio_epistemic_hypercycle",[.12,hill,.18,1.5,1.,.24,.04,8.,2.4,.12])
    initial=[float(state4[0]*state4[1]),float(state4[0]*(1-state4[1])),1.35,.65]
    next5=eval_one("postbio_proof_matter_closure",initial+[.04,1.,8.,2.4,.55,.95,.14,.12])
    return {"0_to_1":{"input":"Bose occupation n","value":occupation,"x":x,"heat_from_x_squared_n_times_n_plus_one":heat,
                      "direct_heat":float(eval_one("mat_debye_einstein_phonon",[x])[0])},
            "1_to_2":{"input":"normalized cavity intensity as incident I0","value":photons,"transmitted":absorbed},
            "2_to_3":{"input":"normalized steady radical concentration as Hill ligand","value":radical,"occupancy":hill},
            "3_to_4":{"input":"Hill occupancy as initial q","value":hill,"step_output":state4.tolist()},
            "4_to_5":{"input":"partition M into verified/unverified using q","initial":initial,"step_output":next5.tolist()}}


def summary():
    from eml.tree_n import _native
    gpu = _native().gpu_info()
    if not gpu["vulkan_available"]:
        raise RuntimeError(gpu["vulkan_error"])
    curves=material_curves()
    return {"device":gpu,"schema_version":1,
            "interpretation":{
                "scope":"Dimensionless, deterministic model circuits. Post-biological states and their couplings are assumptions.",
                "grammar":"Exact structural reuse is measured. Multiplication also occurs in passive formulas. Structural matches alone do not establish positive feedback, entropy production, memory, or a universal sequence.",
                "laser":"Mean intensity and a zero-seed small-signal threshold are observable. Finite seeding rounds the curve. No optical phase or coherence variable is modeled.",
                "phonon":"Single-frequency Einstein heat capacity per mode in units of k_B. A Debye spectrum requires integrating over frequencies.",
                "closure":"V is a fidelity-control proxy. The simulation executes no proof checker and establishes no inevitability of this transition. Feedback is externally fed and resource-limited.",
                "boundaries":"Grid brackets describe finite-time operational labels. Analytic thresholds concern local stability of specified reference equilibria.",
                "ancestry":"Rung labels group models; no historical or causal derivation of higher-rung variables is inferred."},
            "commonalities":shared_report(),"diagnostics":diagnostics(),
            "physical_references":{
                "single_mode_heat_capacity":"https://www-thphys.physics.ox.ac.uk/people/AlexanderSchekochihin/A1/2011/handout7.pdf",
                "laser_rate_equations_and_threshold":"https://doi.org/10.1109/JSTQE.2024.3483900"},
            "material_curves":curves,"macro_handoffs":macro_handoffs(curves["laser"]["final_photons"][-1]),"epistemic_curve":epistemic_curve(),"phase_diagram":phase_diagram()}


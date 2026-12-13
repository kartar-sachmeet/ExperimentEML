"""Reproduce the spherical GR and horizon occupation relation search.

Run from the repository root. Symbolic identities and finite precision witnesses
are reported separately from the scope of the Lean kernel certificates.
"""
from __future__ import annotations

import json
import re
import sys
from functools import cache
from itertools import combinations
from pathlib import Path

import mpmath as mp
import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eml import anti_circle, commonalities, compact, decompiler, exact_eval, math_ir
from eml import lagrangian_compiler as lc
from eml.tree import Leaf, one
from eml.constants import log_template

OUT = Path(__file__).with_name("gr_qm_identities_summary.json")
LEAN = ROOT / "lean/EML/GRQuantumIdentities.lean"
r, s, q, lam, a = sp.symbols("r s q Lambda a", positive=True)
x, y, l, u, v = sp.symbols("x y l u v", real=True)
Q = sp.Rational


@cache
def geometry():
    """Compute the mixed Riemann tensor before substituting either metric.

    For a diagonal spherical metric, R^i_{jij}/g_jj are its orthogonal
    sectional curvatures. All contractions below use these tensor entries.
    """
    coords = tuple(lc.var(j) for j in range(4))
    radius, theta = coords[1].expr, coords[2].expr
    F, H = sp.Function("F")(radius), sp.Function("H")(radius)
    diag = [-F, 1/F, H**2, H**2*sp.sin(theta)**2]
    metric = lc.Metric4D(np.diag(diag), coords)
    tensor = metric.riemann
    pairs = list(combinations(range(4), 2))
    sections = [sp.factor(tensor[i,j,i,j].expr/diag[j]) for i,j in pairs]
    # Verify all 256 entries, including off-diagonal zeros and signs.
    for i,j,k,n in np.ndindex((4,)*4):
        prediction = 0
        if i!=j and {i,j}=={k,n}:
            prediction = sections[pairs.index(tuple(sorted((i,j))))]*diag[j]*(1 if i==k else -1)
        if sp.simplify(tensor[i,j,k,n].expr-prediction)!=0:
            raise AssertionError((i,j,k,n))
    results = {}
    for name, h, f in [
        ("charged",r,1-s/r+q**2/r**2-lam*r**2/3),
        ("bounce",sp.sqrt(r**2+a**2),1-s/sp.sqrt(r**2+a**2)),
    ]:
        def specialize(expr):
            return sp.factor(expr.subs({F:f.subs(r,radius), H:h.subs(r,radius)}).doit().subs(radius,r))
        ks = tuple(map(specialize,sections))
        ric = [sum(z for pair,z in zip(pairs,ks) if j in pair) for j in range(4)]
        R = sp.factor(sum(ric))
        ric2 = sp.factor(sum(z**2 for z in ric))
        K = sp.factor(4*sum(z**2 for z in ks))
        W = sp.factor(4*sum((z-(ric[i]+ric[j])/2+R/6)**2 for (i,j),z in zip(pairs,ks)))
        results[name] = dict(sections=ks,R=R,Ric2=ric2,S2=sp.factor(ric2-R**2/4),K=K,C2=W)
    return results


def optics():
    h=sp.sqrt(r*r+a*a)
    f=1-s/h
    V=f/h**2
    # In asymptotic coordinate time λ² = -f h² V''/2 on a circular null orbit.
    stationary=sp.factor(sp.diff(V,r))
    lyap=sp.factor(-f*h**2*sp.diff(V,r,2)/2)
    branch=sp.sqrt(9*s*s/4-a*a)
    return dict(derivative=stationary,outer_radius=branch,
                b2=sp.simplify(1/V.subs(r,branch)),
                lambda2=sp.factor(lyap.subs(r,branch)),
                throat_lambda2=sp.factor(lyap.subs(r,0)))


def numeric(expr,env):
    symbols=sorted(expr.free_symbols,key=str)
    return sp.lambdify(symbols,expr,"mpmath",cse=True)(*(env[k] for k in symbols))


def discover(columns, symbols):
    """Search the supplied monomial dictionary; reject accidental probe relations."""
    mat=[]; exact=[]
    for j in range(1,13):
        env={z:Q((j+1)**(k%3+1)+3*k+7, j+2*k+3) for k,z in enumerate(symbols)}
        row=[sp.cancel(p.subs(env)) for p in columns]
        exact.append(row)
        mat.append(list(map(float,row)))
    matrix=np.array(mat)
    normalized=matrix/np.maximum(np.linalg.norm(matrix,axis=0),1e-300)
    singular=np.linalg.svd(normalized,compute_uv=False)
    basis=sp.Matrix(exact).nullspace()
    relations=[]
    for vec in basis:
        ints=list(map(int,vec*sp.ilcm(*(v.q for v in vec))))
        if sp.factor(sum(k*v for k,v in zip(ints,columns)))!=0:
            continue
        relations.append(ints)
    if not relations: raise AssertionError("no symbolic relation survived")
    return dict(columns=list(map(str,columns)),singular_values=singular.tolist(),integer_nullspace=relations)


def mine_relations(g):
    bounce=g["bounce"]
    R,Ric,K=[bounce[k].subs(r,0) for k in ("R","Ric2","K")]
    charge=g["charged"]
    reports={
        "charged_decomposition":discover([charge["K"],charge["C2"],charge["Ric2"],charge["R"]**2],(r,s,q,lam)),
        "throat_ricci":discover([Ric,R**2,1/a**4],(a,s)),
        "throat_kretschmann":discover([K,R**2,R/a**2,1/a**4],(a,s)),
    }
    t=mp.sqrt(2)
    A=1/mp.expm1(t); B=1/(mp.exp(t)+1); D=1/mp.expm1(2*t)
    coeff=mp.pslq(mp.matrix([A,B,D]),tol=mp.mpf("1e-70"),maxcoeff=64)
    if not coeff or abs(coeff[0])!=1 or coeff[1]!=-coeff[0] or coeff[2]!=-2*coeff[0]:
        raise AssertionError(coeff)
    reports["thermal_pslq"]=dict(columns=["nB(u)","nF(u)","nB(2u)"],relation=list(coeff))
    return reports


def probes():
    for i in range(3):
        yield {k: mp.mpf(n+i)/(17+i) for k,n in
               [(r,22),(s,11),(q,3),(lam,2),(a,7),(x,6),(y,4),(l,2),(u,9),(v,5)]}


def identities(g):
    """Compare tensor-derived or operator expressions against closed forms."""
    rows = []
    def record(name, lhs, rhs, category, domain, observable=None):
        left = list(lhs) if isinstance(lhs, sp.MatrixBase) else [sp.sympify(lhs)]
        right = list(rhs) if isinstance(rhs, sp.MatrixBase) else [sp.sympify(rhs)]
        err = max(abs(numeric(p,env)-numeric(t,env))
                  for env in probes() for p,t in zip(left,right,strict=True))
        if not mp.isfinite(err) or err > mp.mpf('1e-80'):
            raise AssertionError((name,err))
        outputs = right if observable is None else [sp.sympify(observable)]
        vars_ = sorted(set.union(*(p.free_symbols for p in outputs)),key=str)
        sub = {k:lc.var(i).expr for i,k in enumerate(vars_)}
        dag = lc.lower_to_eml_dagn([p.xreplace(sub) for p in outputs])
        rows.append(dict(lean_theorem='EML.GRQuantum.'+name, lhs=str(lhs),rhs=str(rhs),
                         domain=domain,classification=category,residual=mp.nstr(err,90),
                         dag_outputs=list(map(str,outputs)), dag_inputs=list(map(str,vars_)),
                         dag_size=dag.dag_size,tree_internals=dag.tree_internals,
                         compression_ratio=dag.tree_internals/dag.dag_size if dag.dag_size else 1))
    charged='classical_curvature_identity'
    bounce='multi_param_bounce_curvature_syzygy'
    horizon='gr_qm_horizon_duality'
    spin='classical_spinor_operator_identity'
    c=g['charged']
    z=s/r**3-2*q**2/r**4
    def ch(name,lhs,rhs,observable=None):
        record(name,lhs,rhs,charged,'r>0; scalar continuation across coordinate horizons',observable)
    ch('sectional_decomposition',c['K'],c['C2']+2*c['Ric2']-c['R']**2/3)
    ch('charged_scalar',c['R'],4*lam)
    ch('charged_traceless',c['S2'],4*q**4/r**8)
    ch('charged_kretschmann',c['K'],12*z*z+8*q**4/r**8+8*lam**2/3)
    ch('charged_weyl',c['C2'],12*z*z)
    ch('conformal_balance',c['C2'].subs(r,2*q*q/s),0,2*q*q/s)
    throat={k:g['bounce'][k].subs(r,0) for k in ('R','K','Ric2')}
    R,K,Ric=[throat[k] for k in ('R','K','Ric2')]
    def th(name,lhs,rhs):
        record(name,lhs,rhs,bounce,'a>0, s>0; throat invariant limit at r=0')
    th('throat_scalar',R,3*s/a**3-2/a**2)
    th('throat_ricci_syzygy',2*Ric-R**2,4/a**4)
    th('throat_kretsch_syzygy',3*K,3*R**2-4*R/a**2+16/a**4)
    th('throat_scaled_limit',a**6*K,9*s**2-16*s*a+12*a**2)
    th('throat_singular_bound',3*a**6*K-11*s**2,(6*a-4*s)**2)
    o=optics()
    for name,lhs,rhs in [
        ('photon_stationary',o['derivative'],r*(3*s-2*sp.sqrt(r*r+a*a))/(r*r+a*a)**Q(5,2)),
        ('photon_impact',o['b2'],27*s*s/4),
        ('photon_lyapunov',o['lambda2']*o['b2'],1-4*a*a/(9*s*s)),
        ('throat_photon_instability',o['throat_lambda2'],(a-s)*(2*a-3*s)/(2*a**4))]:
        record(name,lhs,rhs,bounce,'outer branch 0<a<3s/2; throat instability for a>3s/2; marginal at equality')
    B=lambda t:1/(sp.exp(t)-1)
    F=lambda t:1/(sp.exp(t)+1)
    squeeze=sp.atanh(sp.exp(-u/2))
    for name,lhs,rhs in [
        ('horizon_doubling',B(u)-F(u),2*B(2*u)),
        ('pauli_partition',B(u)*(1-F(u)),sp.exp(u)*B(2*u)),
        ('particle_hole',F(u)+F(-u),1),
        ('thermal_coth',sp.coth(u/2),1+2*B(u)),
        ('squeeze_occupation',sp.sinh(squeeze)**2,B(u)),
        ('squeeze_amplification',sp.cosh(squeeze)**2,1+B(u)),
        ('fermi_half_tanh',sp.tanh(u/2),1-2*F(u))]:
        record(name,lhs,rhs,horizon,'real u=omega/T>0; tanh(squeeze)=exp(-u/2)',
               F(-u) if name=='particle_hole' else None)
    rotor=sp.Matrix([[sp.cos(u),-sp.sin(u)],[sp.sin(u),sp.cos(u)]])
    def boost(t):
        return sp.Matrix([[sp.cosh(t),sp.sinh(t)],[sp.sinh(t),sp.cosh(t)]])
    P=sp.ones(2)/2
    J=sp.Matrix([[1,sp.I],[-sp.I,1]])/2
    for name,lhs,rhs in [
        ('boost_composition',boost(u)*boost(v),boost(u+v)),
        ('rotor_projector',boost(u)*P,sp.exp(u)*P),
        ('angle_projector',rotor*J,sp.exp(sp.I*u)*J),
        ('rotor_determinant',rotor.det(),1),
        ('rotor_boost_commutator',rotor*boost(v)-boost(v)*rotor,
         sp.diag(-2*sp.sin(u)*sp.sinh(v),2*sp.sin(u)*sp.sinh(v))),
        ('weyl_translation',(x+u)*sp.exp((x+u)-u),x*sp.exp(x)+u*sp.exp(x))]:
        record(name,lhs,rhs,spin,'real probe parameters; translation tested on psi(x)=exp(x)',
               rotor.det() if name=='rotor_determinant' else None)
    return rows


def circuits():
    X,Y,Z=map(math_ir.var,'xyz')
    ratio=lambda b:(1+b)/(1-b)
    vel=(X+Y)/(1+X*Y)
    mass=X*(1+Y.sqr()/X.sqr()-Z*X.sqr())
    configs=[
        ('rapidity_eml',[ratio(vel).log_l()/2,(ratio(X).log_l()+ratio(Y).log_l())/2,
                         (ratio(X)*ratio(Y)).log_l()/2],lambda x,y,z:mp.atanh(x)+mp.atanh(y)),
        ('doppler_composition',[ratio(vel).sqrt(),ratio(X).sqrt()*ratio(Y).sqrt(),
                                (ratio(X)*ratio(Y)).sqrt()],lambda x,y,z:mp.exp(mp.atanh(x)+mp.atanh(y))),
        ('redshift_chain',[(X/Y).sqrt()*(Y/Z).sqrt(),(X/Z).sqrt()],lambda x,y,z:mp.sqrt(x/z)),
        ('surface_gravity',[(mass/X.sqr()-2*Y.sqr()/(X.sqr()*X)-2*Z*X)/2,
                            (1-(Y/X).sqr()-3*Z*X.sqr())/(2*X)],
         lambda x,y,z:(1-(y/x)**2-3*z*x*x)/(2*x)),
        ('horizon_tree_doubling',[1/(X.exp()-1)-1/(X.exp()+1),2/((2*X).exp()-1)],
         lambda x,y,z:2/mp.expm1(2*x)),
        ('fermi_tree_reflection',[1/((-X).exp()+1),1-1/(X.exp()+1)],
         lambda x,y,z:1/(mp.exp(-x)+1))]
    models=[]; rows=[]
    for name,forms,reference in configs:
        candidates=[e.to_ir().lower().outputs[0] for e in forms]
        if name in ('rapidity_eml','doppler_composition'):
            def cross_tree(t):
                return compact.div_tree(compact.plus_one_tree(t),compact.subtract_tree(one(),t))
            product=compact.mul_tree(cross_tree(Leaf(1)),cross_tree(Leaf(2)))
            candidates.append(compact.div_tree(log_template(product),compact.two_nine_tree())
                              if name=='rapidity_eml' else compact.sqrt_tree(product))
        if name=='horizon_tree_doubling':
            candidates.append(compact.div_tree(compact.two_nine_tree(),
                                               compact.exp_two_minus_one_tree(Leaf(1))))
        if name=='fermi_tree_reflection':
            candidates.append(compact.reciprocal_tree(compact.exp_plus_one_tree(compact.neg_global_tree(Leaf(1)))))
        labels={
            'rapidity_eml':['half log of composed velocity ratio','sum of half logs','half log of ratio product','compact half log of ratio product'],
            'doppler_composition':['square root of composed velocity ratio','product of square roots','square root of ratio product','compact square root of ratio product'],
            'redshift_chain':['two lapse ratios','endpoint lapse ratio'],
            'surface_gravity':['half metric derivative with horizon mass','horizon-reduced charge and lapse terms'],
            'horizon_tree_doubling':['difference of occupations','doubled Bose term','compact doubled Bose denominator'],
            'fermi_tree_reflection':['negative argument','particle-hole complement','compact reflected Fermi denominator']}
        choices=[]
        for label,tree in zip(labels[name],candidates,strict=True):
            audit=anti_circle.check_rule2_dag_complexity(candidates[0],tree,budget=512)
            errors=[]
            for env in probes():
                args=[env[k] for k in (x,y,l)]
                errors.append(abs(exact_eval.evaluate(tree,dict(zip('xyz',args)))-reference(*args)))
            err=max(errors)
            if not mp.isfinite(err) or err>mp.mpf('1e-80'):
                raise AssertionError((name,audit,err))
            choices.append(dict(form=label,dag_size=audit.rhs_dag_size,tree_internals=audit.rhs_tree_size,
                                residual=mp.nstr(err,90),within_budget=audit.admitted))
        idx=min(range(len(choices)),key=lambda i:choices[i]['dag_size'])
        best=choices[idx]
        decoded=decompiler.decompile_tree(candidates[idx],run_simplify=False)
        models.append(commonalities.ModelSpec(name,'Thermal' if 'tree' in name else 'GR',
                                              name,decoded.human_math,(candidates[idx],)))
        proof='compact_horizon_doubling' if name=='horizon_tree_doubling' and idx==2 else name
        rows.append(dict(lean_theorem='EML.GRQuantum.'+proof, target=name,
                         classification=('novel_eml_dag_compression' if best['dag_size']<choices[0]['dag_size']
                                         else 'bounded_eml_candidate_search'),
                         decompiled=decoded.human_math,**best,candidates=choices,winner=idx,
                         domain='real probe inputs with positive lapse and |beta|<1; compact gadget guards apply',
                         compression_ratio=choices[0]['dag_size']/best['dag_size']))
    report=commonalities.mine_commonalities(models)
    return rows,dict(model_order=[m.name for m in models],shared_dag_gates=report.pairwise_shared)


def lean_audit():
    import subprocess
    result=subprocess.run(['lake','env','lean','EML/GRQuantumIdentities.lean'],
                          cwd=ROOT/'lean',capture_output=True,text=True,timeout=180)
    if result.returncode:
        raise RuntimeError(result.stdout+result.stderr)
    names=re.findall(r'^theorem (\w+)',LEAN.read_text(),re.M)
    axioms={}
    for name in names:
        match=re.search(r"'EML\.GRQuantum\."+name+r"' depends on axioms: \[([^\]]*)\]",result.stdout)
        if match:
            deps=set(re.findall(r'[\w.]+',match[1]))
        elif "'EML.GRQuantum."+name+"' does not depend on any axioms" in result.stdout:
            deps=set()
        else:
            raise AssertionError(name)
        if deps-{'propext','Classical.choice','Quot.sound'}:
            raise AssertionError((name,deps))
        axioms[name]=sorted(deps)
    return axioms


def run():
    with mp.workdps(110):
        g=geometry()
        circuit_rows,shared=circuits()
        return dict(precision_digits=110,acceptance_absolute='1e-80',
                    verification='Numerical residuals are maxima over three finite probes. Lean checks the algebra after the Metric4D tensor reduction and the named tree lemmas under their guards. Circuit rankings use the listed candidates only.',
                    compression_conventions='Identity rows compare the unfolded output with the shared DAG. Circuit rows compare baseline and winning DAG gate counts. Novel EML compression denotes a measured improvement within this catalog.',
                    formal_scope='PROVED_LEAN4 applies to the named statements with their hypotheses. The optimized Bose–Fermi circuit has a direct evaluation theorem. Other circuit realizations have finite numerical checks; the boost and derivative reductions also use the stated parametrizations.',
                    references=['https://arxiv.org/abs/2011.03932','https://arxiv.org/abs/1812.07114'],
                    geometry_scope='Static charged de Sitter family and spherical Simpson–Visser bounce. The spherical throat extends in scalar invariants through the null throat a=s.',
                    geometry={n:{k:list(map(str,v)) if k=='sections' else str(v) for k,v in family.items()} for n,family in g.items()},
                    optics={k:str(v) for k,v in optics().items()},relations=mine_relations(g),
                    identities=identities(g),circuits=circuit_rows,commonalities=shared,
                    kernel_dependencies=lean_audit())


if __name__=='__main__':
    OUT.write_text(json.dumps(run(),indent=2,allow_nan=False)+'\n')
    print(OUT)

"""Mine numerical collisions, audit them, then certify the emitted pure-tree equations."""
from collections import Counter, defaultdict
from dataclasses import asdict
from functools import cache
from itertools import combinations, permutations, product
import json
import math
from pathlib import Path
import re
import subprocess
import sys

import mpmath as mp
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "eml-core-rs")]
import eml_core_rs as rust
from eml import anti_circle as ac, canonical, compact as C, constants, decompiler
from eml import exact_eval, godel, keys, lawlib, macros, tree
from eml.math_ir import Matrix2x2Model

LEAN = ROOT / "lean/EML/DiscoveredMathRun.lean"
SUMMARY = Path(__file__).with_name("full_verified_math_discovery_summary.json")
IDS = {"one":0,"x":1,"y":2,"z":3,"i":8}
OPS = {"g":tree.EML, "p":constants.exp_tree, "n":C.neg_log_tree, "r":C.reciprocal_tree,
       "k":C.neg_global_tree, "m":C.mul_tree, "d":C.div_tree, "a":C.add_global_tree,
       "s":C.subtract_tree, "h":lambda a,b: tree.EML(constants.log_template(a),b)}
LEAN_OP = dict(g="Tree.eml", h="H", p="P", n="negLogTree", r="reciprocalTree", k="negGlobalTree",
               m="mulTree", d="divTree", a="addGlobalTree", s="differenceTree")
leaf = lambda s: (s,)


@cache
def node(e):
    op, *args = e
    return tree.Leaf(IDS[op]) if not args else OPS[op](*(node(a) for a in args))


@cache
def terms(e):
    return frozenset([e]).union(*(terms(a) for a in e[1:]))


def generators(lhs, rhs):
    """Can two common macro arguments cover all variable occurrences on both sides?"""
    subs = terms(lhs) | terms(rhs)
    inputs = [e for e in subs if any(v in evars(e) for v in "xyz")]
    def covered(e, pair):
        return e in pair or (e[0] not in "xyz" and all(covered(a,pair) for a in e[1:]))
    # A factor must occur on both sides, or collapsing whole sides would
    # spuriously declare every equation an instance of the false rule u=v.
    common = terms(lhs) & terms(rhs)
    return any(covered(lhs, pair) and covered(rhs, pair)
               for pair in combinations([e for e in inputs if e in common], 2))


@cache
def evars(e):
    return {s[0] for s in terms(e) if s[0] in ("x","y","z")}


def format_expr(e, lean=False):
    op, *args = e
    if not args:
        if lean:
            return {"one":"Tree.one","i":"iCompactTree"}.get(op, f"(Tree.var {max(0,IDS[op]-1)})")
        return "1" if op == "one" else op
    a = [format_expr(x, lean) for x in args]
    if lean:
        return "(" + " ".join([LEAN_OP[op], *a]) + ")"
    if op in ("m","d","a"):
        return f"({a[0]} {dict(m='*',d='/',a='+')[op]} {a[1]})"
    if op == "h": return f"({a[0]} - Log({a[1]}))"
    if op in ("s","g"):
        return (f"({a[0]} - Log(exp({a[1]})))" if op == "s"
                else f"(exp({a[0]}) - Log({a[1]}))")
    return dict(p="exp({})", n="(-Log({}))", k="(-{})", r="(1/{})")[op].format(a[0])


@cache
def raw_cost(e):
    return int(len(e)>1) + sum(raw_cost(a) for a in e[1:])


I_TREE = C.i_compact_tree()


def from_raw(t):
    if t == I_TREE:
        return leaf("i")
    if isinstance(t,tree.Leaf):
        return leaf(tree.LEAF_SYMBOLS[t.id] if t.id else "one")
    a,b = from_raw(t.left),from_raw(t.right)
    return ("p",a) if b == leaf("one") else ("g",a,b)


def coordinates():
    # Include winding in both directions, near-cut pairs and exact negative reals.
    return np.array([[.72,.83,1.17],[-.72,-1.18,-.62],[.4+.3j,.8-.5j,1.2+.4j],
                     [.6+4.2j,1.1-3.6j,.2+4.8j],[-.8+1e-5j,-.6-2e-5j,.9+.3j]]).T.copy()


def deck(space, xyz):
    cards, stats = rust.build_godel_cards(4, *xyz, leaves=[IDS[v] for v in space])
    seeds = []
    macro_size = tree.internal_count(C.i_compact_tree())
    for card in cards:
        # Expansion adds exactly macro_size gates per occurrence of i.
        if card.tree_internals % macro_size > 2: continue
        e = from_raw(canonical.deserialize(card.canonical_tree_bytes))
        if raw_cost(e) <= 2:
            seeds.append(e)
    return sorted(seeds),stats


def semantic(op, a, b=None):
    # Scalar discovery heuristic; actual EML, including all cuts, is checked later.
    if op == "h": return a-np.log(b)
    if op == "g": return np.exp(a)-np.log(b)
    if op == "s": return a-np.log(np.exp(b))
    if op == "m": return a*b
    if op == "d": return a/b
    if op == "a": return a+b
    if op == "p": return np.exp(a)
    if op == "n": return -np.log(a)
    if op == "k": return -a
    return 1/a


@np.errstate(all="ignore")
def collisions(space):
    xyz = coordinates()
    seeds, stats = deck(space, xyz)
    vals = dict(zip("xyz",xyz), one=np.ones_like(xyz[0]), i=np.full_like(xyz[0],1j))
    levels = [[(e, vals[e[0]]) for e in seeds if len(e)==1]]
    card_ops = {e for e in seeds if len(e)>1}
    groups, pairs = {}, []
    for level in range(1,4):
        frontier = {}
        for e,v in levels[-1]:
            for op in "pnrk":
                frontier[(op,e)] = semantic(op,v)
        for i in range(level):
            # At cost three enumerate balanced joins and unary towers.
            if level == 3 and i != 1: continue
            for (a,v),(b,w) in product(levels[i],levels[level-1-i]):
                for op in "gmdash":
                    expr = (op,a,b)
                    if level == 1 and op == "g" and expr not in card_ops: continue
                    frontier[expr] = semantic(op,v,w)
        for e in seeds:
            if raw_cost(e)==level:
                values, _, bad, ambiguous = lawlib.vec_eval(node(e),xyz[0],xyz[1],z=xyz[2])
                if not np.any(bad|ambiguous): frontier[e] = values
        if level == 1:
            frontier = {**dict(levels[0]), **frontier}
        exprs = list(frontier)
        matrix = np.stack(list(frontier.values()))
        keep = np.flatnonzero(np.isfinite(matrix).all(axis=1) &
                              (np.max(np.abs(matrix),axis=1)<1e30))
        reps = []
        for j,key in zip(keep,keys.value_keys(matrix[keep],bits=29,tiny=1e-9)):
            e,v = exprs[j],matrix[j]
            key = int(key)
            if key in groups:
                rhs = groups[key]
                if rhs != e:
                    pairs.append((e,rhs))
            else:
                groups[key] = e
                if len(e)>1:
                    reps.append((e,v))
        levels.append(reps)
    stats.update(semantic_classes=len(groups), fingerprint_pairs=len(pairs))
    return pairs, stats


def pair_key(l,r):
    def rename(e,d):
        return (d.get(e[0],e[0]), *(rename(a,d) for a in e[1:]))
    return min(tuple(sorted((rename(l,d),rename(r,d)))) for p in permutations("xyz")
               for d in [dict(zip("xyz",p))])


def seed_book():
    x,y,z = map(tree.var,"xyz")
    g = tree.EML
    log = constants.log_template
    base = g(y,g(g(y,x),tree.one()))
    return [("exponential retract",constants.exp_tree(log(x)),x),
            ("base exponential retract",constants.exp_tree(base),x),
            ("base normalization",g(base,z),g(log(x),z)),
            ("left strictification of log-exp",g(log(constants.exp_tree(x)),z),g(x,z))]


def verify(l,r):
    # Independently constructed decimal inputs, including a cut and its two banks.
    probes = [
        (".54",".91","1.29"), ("-.81","-1.03","-.57"),
        ((".74",".38"),("1.11","-.49"),(".91",".66")),
        ((".61","4.52"),("1.23","-4.21"),(".86","3.72")),
        (("-.84","1e-20"),("-.66","-1e-20"),("1.2",".33")),
        (("-.84","-1e-20"),("-.66","1e-20"),("1.2","-.33")),
    ]
    with mp.workdps(50):
        errors, winds = [], []
        for row in probes:
            env = {v:mp.mpc(*(s if isinstance(s,tuple) else (s,))) for v,s in zip("xyz",row)}
            a,b = [exact_eval.evaluate(t,env) for t in (l,r)]
            errors.append(abs(a-b)/max(1,abs(a),abs(b)))
            if isinstance(l,tree.EML) and isinstance(r,tree.EML) and l.right == r.right:
                d = (exact_eval.evaluate(l.left,env)-exact_eval.evaluate(r.left,env))/(2j*mp.pi)
                if abs(d-mp.nint(d.real)) < mp.mpf("1e-40"):
                    winds.append(int(mp.nint(d.real)))
        return float(max(errors)), sorted(set(winds)),len(errors)


def category(l,r,space):
    allterms = terms(l)|terms(r)
    vs = evars(l)|evars(r)
    if not vs or (not evars(l) or not evars(r)): return None
    if len(vs)==3:
        if len(evars(l) & evars(r)) != 3 or generators(l,r): return None
        if any(t[0]=="h" for t in allterms): return "three_log"
        return "three_variable"
    if space[-1]=="i" and ("i",) in allterms: return "phase_i"
    if any(t[0] in ("n","k") for t in allterms): return "negated"
    if any(t[0]=="s" for t in allterms): return "winding"
    return None


def candidates(pairs,space):
    found = {}
    for l,r in pairs:
        cat = category(l,r,space)
        if cat is None: continue
        key = pair_key(l,r)
        if key in found: continue
        found[key] = (cat,l,r)
    # Interleave root-operation pairs to avoid harvesting just one identity family.
    buckets = defaultdict(list)
    for cat,l,r in found.values():
        buckets[cat,l[0],r[0]].append((cat,l,r))
    for bucket in buckets.values():
        bucket.sort(key=lambda t: (len(terms(t[1])|terms(t[2])),str(t)))
    for i in range(max(map(len,buckets.values()),default=0)):
        for bucket in buckets.values():
            if i<len(bucket): yield bucket[i]


HEADER = """import EML.Compact

/-! Generated from numerical collision classes. Each hypothesis specifies a
domain condition for an actual intermediate wire in the two EML circuits. -/
namespace EML.DiscoveredMathRun
open EML EML.Compact EML.Arithmetic
abbrev H (a b : Tree) : Tree := .eml (logTree a) b
private theorem hEval (a b : Tree) (env : Env) (ha : a.eval env ≠ 0) :
    (H a b).eval env = a.eval env - Complex.log (b.eval env) := by
  change Complex.exp ((logTree a).eval env) - Complex.log (b.eval env) = _
  rw [exp_logTree_eval a env ha]
abbrev P (a : Tree) : Tree := .eml a .one
private theorem expLogExp (u : ℂ) :
    Complex.exp (Complex.log (Complex.exp u)) = Complex.exp u :=
  Complex.exp_log (Complex.exp_ne_zero u)
private theorem pEval (a : Tree) (env : Env) :
    (P a).eval env = Complex.exp (a.eval env) := by
  simp [P, Tree.eval, eml]
private theorem gEval (a b : Tree) (env : Env) :
    (Tree.eml a b).eval env = Complex.exp (a.eval env) - Complex.log (b.eval env) := rfl
private theorem sEval (a b : Tree) (env : Env) (ha : a.eval env ≠ 0) :
    (differenceTree a b).eval env = a.eval env - Complex.log (Complex.exp (b.eval env)) := by
  change Complex.exp ((logTree a).eval env) - Complex.log ((P b).eval env) = _
  rw [exp_logTree_eval a env ha, pEval]
"""


def lean_theorem(name,l,r):
    """Lower the same grammar to Lean constructors, with explicit local domain guards."""
    guards, facts, local = {}, [], {}
    def hyp(p):
        if p not in guards: guards[p] = f"h{len(guards)}"
        return guards[p]
    def visit(e):
        if e in local: return local[e]
        op,*kids = e
        t = format_expr(e,True)
        if not kids:
            val = {"one":"1","i":"Complex.I"}.get(op,f"(env {max(0,IDS.get(op,0)-1)})")
            proof = "(i_thirty_three env).2" if op=="i" else "rfl"
        else:
            vals = [visit(k)[0] for k in kids]
            ts = [format_expr(k,True) for k in kids]
            a,b = (vals+[None])[:2]
            v = lambda x: f"({x}.eval env)"
            ev = [v(x) for x in ts]
            nz = lambda j: hyp(ev[j]+" ≠ 0")
            safe = lambda j: hyp(f"Complex.exp 1 - Complex.log {ev[j]} ≠ 0")
            if op in ("g","h"):
                nz(1)
            rules = {"h":"hEval","p":"pEval","g":"gEval","s":"sEval","m":"mulTree_eval","d":"divTree_eval",
                     "n":"negLogTree_eval","r":"reciprocalTree_eval","k":"negGlobalTree_eval",
                     "a":"addGlobalTree_spec"}
            args = []
            if op in ("s","k","h"): args = [nz(0)]
            if op == "n": args = [nz(0),safe(0)][1:]
            if op == "r": args = [nz(0),safe(0)]
            if op in ("m","d"): args = [nz(0),nz(1),safe(int(op=="d"))]
            if op == "a":
                args = [hyp(x+".Defined env") for x in ts]+[nz(0),nz(1),
                    hyp(ev[0]+" + "+ev[1]+" ≠ 0"),safe(0),safe(1)]
            proof = " ".join([rules[op],*ts,"env",*args])
            if op=="a": proof=f"({proof}).2"
            val = {"h":f"({a} - Complex.log {b})","p":f"(Complex.exp {a})","g":f"(Complex.exp {a} - Complex.log {b})",
                   "s":f"({a} - Complex.log (Complex.exp {b}))","n":f"(-Complex.log {a})",
                   "k":f"(-{a})","r":f"({a}⁻¹)","a":f"({a} + {b})","m":f"({a} * {b})",
                   "d":f"({a} / {b})"}[op]
        f = f"w{len(local)}"
        if kids:
            proof = "by\n    calc\n      _ = _ := "+proof+"\n      _ = _ := by rw ["+", ".join(dict.fromkeys(local[k][1] for k in kids))+"]"
        facts.append(f"  have {f} : {t}.eval env = {val} := {proof}")
        local[e] = val,f
        return val,f
    _,lf = visit(l)
    _,rf = visit(r)
    params = "\n".join(f"    ({h} : {p})" for p,h in guards.items())
    # Normalize exp of differences before field arithmetic. Assumptions about
    # logarithm inputs follow from primitive guards, rewritten at their wires.
    reduce = ", ".join(v[1] for v in reversed(list(local.values())))
    hnames = " ".join(guards.values())
    return (f"\ntheorem {name} (env : Env)\n    (_domain : {format_expr(l,True)}.Defined env ∧ "
            f"{format_expr(r,True)}.Defined env)\n{params} :\n    "
            f"{format_expr(l,True)}.eval env = {format_expr(r,True)}.eval env := by\n"
            +"\n".join(facts)+f"\n  rw [{lf}, {rf}]\n"
            +(f"  try simp only [{reduce}] at {hnames}\n" if hnames else "")
            +"  try simp_all only [expLogExp, log_exp_one, Complex.exp_sub, Complex.exp_neg, Complex.exp_add, "
             "Complex.exp_log, Complex.exp_ne_zero, Complex.log_one, Complex.I_mul_I, "
             "Complex.I_ne_zero, one_ne_zero, sub_zero, zero_sub, mul_one, one_mul]\n"
             "  all_goals try field_simp [Complex.exp_ne_zero, *]\n  all_goals ring_nf <;> simp [Complex.I_sq]\n"
            +f"\n#print axioms {name}\n")


def transfer_class(report):
    d = report.max_defects["matrix_2x2_noncomm"]
    if not math.isfinite(d): return "unresolved_on_matrix_domain"
    if report.holds_in["matrix_2x2_noncomm"]: return "matrix_surviving"
    return "commutator_sensitive"


def additive_matrix_form(expr):
    """A free additive normal form, using only the matrix-valid H identity."""
    if expr[0] != "h":
        return Counter({expr:1})
    result = additive_matrix_form(expr[1])
    result[("principal_matrix_log",expr[2])] -= 1
    return result


def matrix_trials(l,r):
    """Keep pure-tree tests distinct from tests with the certified i macro atomic."""
    model = Matrix2x2Model()
    trials = []
    for t in (.05,.15,.3):
        env = dict(x=np.array([[.8,t],[t,1.4]]), y=np.array([[1.4,-.1],[-.1,1.2]]),
                   z=np.array([[1.3,.05j],[-.05j,1.1]]))
        diagonal = {s:np.diag(np.linalg.eigvalsh(v)) for s,v in env.items()}
        def measure(pair, points):
            try:
                a,b = [model.evaluate(n,points) for n in pair]
                value = float(np.linalg.norm(a-b,ord="fro"))
                return value if math.isfinite(value) else None
            except (ValueError,OverflowError,np.linalg.LinAlgError):
                return None
        raw = [node(l),node(r)]
        pure = [macros.expand(n) for n in raw]
        row = dict(t=t, noncommuting_frobenius=measure(pure,env),
                   commuting_frobenius=measure(pure,diagonal))
        if ("i",) in terms(l)|terms(r):
            row["central_i_macro_frobenius"] = measure(raw,dict(env,i=1j*np.eye(2)))
        trials.append(row)
    return trials


def write_lean(items):
    blocks = [lean_theorem(name,l,r) for name,l,r,_ in items]
    LEAN.write_text(HEADER+"".join(blocks)+"\nend EML.DiscoveredMathRun\n")
    run = subprocess.run(["lake","env","lean","EML/DiscoveredMathRun.lean"],cwd=ROOT/"lean",
                         text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    return run


def as_pair(record):
    def parse(a): return tuple(parse(b) if isinstance(b,list) else b for b in a)
    return tuple(parse(record[k]) for k in ("lhs","rhs"))


def main():
    allowed_axioms = {"propext","Classical.choice","Quot.sound"}
    stats, queues = {}, defaultdict(list)
    for space in (("one","x","y","z"),("one","x","y","i")):
        p, stat = collisions(space)
        stats["".join(space)] = stat
        for cat,l,r in candidates(p,space):
            if space[-1]=="i" and cat!="phase_i": continue
            queues[cat].append((l,r))
    # Prefer winding candidates whose outer EML has the same right input.
    queues["winding"] = [(l,r) for l,r in queues["winding"] if
                           isinstance(node(l),tree.EML) and isinstance(node(r),tree.EML)
                           and node(l).right == node(r).right]
    counts, rejected = Counter(), Counter()
    limits = {"three_log":4,"three_variable":12,"winding":3,"negated":8,"phase_i":6}
    items, signatures, lifted_cores = [], set(), set()
    basis = seed_book()
    queues["three_log"].sort(key=lambda pair: (any(t[0] not in ("h","x","y","z") for e in pair for t in terms(e)), sum(raw_cost(e) for e in pair)))
    for cat in limits:
        for l,r in queues[cat]:
            a,b = (macros.expand(node(e)) for e in (l,r))
            if a == b: continue
            # Avoid inflating the set with neutral identities inserted at leaves.
            if any(t[0] in ("m","d") and (t[1]==("one",) or t[2]==("one",) or
                   (t[0]=="d" and t[1]==t[2])) for t in terms(l)|terms(r)): continue
            if cat != "winding" and l[0]==r[0] and any(u==v for u,v in zip(l[1:],r[1:])):
                continue
            if cat in ("negated","phase_i") and any(t[0]=="s" for t in terms(l)|terms(r)):
                continue
            if cat=="three_variable" and any(t[0]=="s" and len(t[2])!=1 for t in terms(l)|terms(r)):
                continue
            if cat=="phase_i" and not any(t[0] in ("k","n","p","d","s") for t in terms(l)|terms(r)):
                continue
            signature = pair_key(l,r)
            if signature in signatures: continue
            c2 = ac.check_rule2_dag_complexity(a,b)
            if not c2.admitted: continue
            try:
                err,winds,num = verify(a,b)
            except (ArithmeticError,ValueError):
                rejected["undefined_heldout"]+=1
                continue
            if err>1e-40 or (cat=="winding" and not any(winds)): continue
            core = None
            if isinstance(a,tree.EML) and isinstance(b,tree.EML) and a.right == b.right:
                normalized = ac.canonicalize_variables(a.left,b.left)
                core = tuple(sorted(canonical.serialize(n) for n in normalized))
                if core in lifted_cores: continue
            if c2.rhs_dag_size > c2.lhs_dag_size:
                l,r,a,b = r,l,b,a
                winds = sorted(-w for w in winds)
                c2 = ac.check_rule2_dag_complexity(a,b)
            c1 = ac.check_rule1_lawvere_quotient(a,b,basis)
            if not c1.admitted:
                rejected["rule1"]+=1
                continue
            # Test admitted equations for direct instances of earlier discoveries too.
            if any(ac.is_substitution_instance(a,b,node(u),node(v)) for _,u,v,_ in items):
                continue
            tr = ac.check_rule3_model_transfer(a,b)
            if not tr.holds_in["complex_principal"]: continue
            if cat=="negated" and any(t[0]=="n" and t[1]==("one",) for t in terms(l)|terms(r)): continue
            if cat.startswith("three_") and not tr.holds_in["dual_nilpotent_jet"]: continue
            name = f"{cat}_{counts[cat]+1:02}"
            print(name,format_expr(l),"=",format_expr(r), transfer_class(tr),flush=True)
            rec = dict(category=cat,lhs=l,rhs=r,equation=f"{format_expr(l)} = {format_expr(r)}",
                       theorem="EML.DiscoveredMathRun."+name,
                       dag_godel_ids=[str(godel.dag_godel_encode(t)) for t in (a,b)],
                       rule1_admitted=c1.admitted,rule1=c1.reason,rule2=asdict(c2),max_relative_error=err,
                       precision_digits=50,high_precision_probes=num,inner_winding_turns=winds,
                       holds_in=tr.holds_in, max_defects={k:v if math.isfinite(v) else None
                       for k,v in tr.max_defects.items()},matrix_class=transfer_class(tr))
            items.append((name,l,r,rec))
            if core is not None: lifted_cores.add(core)
            counts[cat]+=1
            signatures.add(signature)
            if counts[cat]>=limits[cat]: break
    print("Checking",len(items),"theorems",flush=True)
    run = write_lean(items)
    if run.returncode:
        audited = {n for n, ax in re.findall(r"'EML.DiscoveredMathRun\.(\w+)' depends on axioms: \[([^\]]+)\]",run.stdout)
                   if set(ax.split(", ")) <= allowed_axioms}
        rejected["kernel"] = len(items)-len(audited)
        print("Proof search did not close:", [i[0] for i in items if i[0] not in audited], flush=True)
        items = [i for i in items if i[0] in audited]
        if len(items)<18: print(run.stdout,flush=True)
        run = write_lean(items)
        if run.returncode: raise RuntimeError(run.stdout)
        counts = Counter(i[3]["category"] for i in items)
    for name,l,r,rec in items:
        match = re.search(rf"'{re.escape(rec['theorem'])}' depends on axioms: \[([^\]]+)\]",run.stdout)
        if not match: raise ValueError("missing axiom audit: "+name)
        rec["axioms"] = match[1].split(", ")
        assert set(rec["axioms"]) <= allowed_axioms
        a,b = (macros.expand(node(e)) for e in (l,r))
        rec["matrix_trials"] = matrix_trials(l,r)
        rec["padic_status"] = ("unresolved" if rec["max_defects"]["padic_rescaled"] is None
                               else "passed" if rec["holds_in"]["padic_rescaled"] else "residue_mismatch")
        if additive_matrix_form(l) == additive_matrix_form(r) and l!=r:
            rec["matrix_domain_proof"] = (
                "On the common domain of the principal matrix logarithms, exp(Log(A))=A. "
                "A scalar multiple of the identity commutes with every matrix, so exponentiating "
                "the generated logTree(A) likewise recovers A. Each H(U,V) therefore equals "
                "U-Log(V). Expanding the indicated H nodes gives identical signed sums of "
                "matrix terms on the two sides by commutativity of matrix addition.")
        rec["decompiled"] = asdict(decompiler.decompile_law(a,b,basis=basis))
    records = [rec for _,_,_,rec in items]
    assert len(records)>=18 and counts["winding"] and counts["three_variable"] and counts["phase_i"]
    assert {r["matrix_class"] for r in records} >= {"matrix_surviving","commutator_sensitive"}
    controls = {s:ac.check_rule4_impossibility(s).status for s in ("erf","gamma","bessel_J0")}
    summary = dict(native_decks=stats,seed_rules=[n for n,*_ in basis], categories=counts,
                   exclusions=rejected,rule4_target_controls=controls, laws=records,
                   transfer_scope="Finite probes; null defect denotes undefined or unresolved.",
                   matrix_probes=[dict(t=t,commutator_frobenius=float(np.linalg.norm(x@y-y@x)))
                       for t in (.05,.15,.3) for x,y in [(np.array([[.8,t],[t,1.4]]),
                                                        np.array([[1.4,-.1],[-.1,1.2]]))]])
    SUMMARY.write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
    print("Certified",len(records),"equations",dict(counts),flush=True)


if __name__=="__main__":
    main()

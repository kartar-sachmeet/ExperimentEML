"""Fail-closed continuum certification and C99 emission for normalized model kernels."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from pathlib import Path
import argparse
import ast
import json
import math
import operator
import re
import sys

from flint import arb, ctx

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from eml import anti_circle, compact as C, constants, math_ir as ir, tree_n
from eml.lagrangian_compiler import _Arena
from eml.tree import EML, Leaf

X,Y,Z = map(ir.var, 'xyz')
F = Fraction
ONE = Leaf(0)
DELTA = F(1,2**100)
MAX = sys.float_info.max


@dataclass(frozen=True)
class Spec:
    name: str
    box: tuple
    outputs: tuple
    labels: tuple
    dry_mass: Fraction | None = None


def specifications():
    dose = Y*(1-(-X).exp())*(-(X/4)).exp()
    bed = Z*dose*(1+dose/2)
    risk = 1/(1+(1-bed).exp())
    kick = -(X/(1+X.sqr())+Y/(1+Y.sqr()))
    remaining = Z-F(1,16)  # flow=1/4, dt=1/4
    dv = (Z/remaining).log_l()  # normalized exhaust speed=1
    velocity = Y+dv-F(1,32)  # normalized gravity=1/8
    return (
        Spec('oncology',((.125,.25),(.5,1.),(1.,2.)),(dose,bed,risk),('dose','bed','ntcp')),
        Spec('vde',((-.25,.25),(-.25,.25)),(kick,),('kick',)),
        Spec('descent',((.5,1.),(-.25,0.),(1.,1.25)),
             (remaining,dv,velocity,X+velocity/4),('mass','delta_v','velocity','height'),F(7,8)),
    )


def trap_spec():
    seam=F(3,8)
    # Tiny rational correction to the [0/1] Padé approximant of exp(-x).
    return Spec('resonant',((0.,1.),),(1/(1+X)+F(1,2**60)/(X-seam).sqr(),),('response',))


def number(q):
    q=F(q)
    return arb(q.numerator)/q.denominator


def ball(lo,hi):
    return number(lo).union(number(hi))


def upper_float(a):
    return math.nextafter(float(a.upper()),math.inf)


class Hazard(ValueError):
    pass


def positive(x, site):
    if not x > number(DELTA):
        raise Hazard(site)


def finite(x, site):
    if not x.is_finite() or not abs(x)<arb(MAX):
        raise Hazard(site)
    return x


def evaluate(op,args,site):
    a=args[0]
    if op=='NEG': return -a
    if op=='EXP': return finite(a.exp(),site)
    if op=='SQR': return a**2
    if op in ('SQRT','LOG_L'):
        positive(a,site)
        return a.sqrt() if op=='SQRT' else a.log()
    b=args[1]
    if op=='DIV' and b.is_zero(): raise Hazard(site+' zero denominator')
    if op in ('DIV','EML'): positive(b,site)
    if op=='ADD': return a+b
    if op=='SUB': return a-b
    if op=='MUL': return a*b
    if op=='DIV': return a/b
    if op=='EML': return finite(a.exp(),site)-b.log()
    raise ValueError(op)


def negative(t):
    return C.add_real_tree(C.subtract_tree(ONE,t),C.neg_one_tree())


def multiply(x,y):
    # (1+x)(1+y)-(1+x+y), valid wherever both shifted factors are positive.
    p=C.add_real_tree(x,ONE)
    q=C.add_real_tree(y,ONE)
    return C.subtract_tree(C.mul_tree(p,q),C.add_real_tree(p,y))


def divide(x,y):
    return C.subtract_tree(C.div_tree(C.add_real_tree(x,ONE),y),C.div_tree(ONE,y))


def natural(n):
    if n==1: return ONE
    if n==0: return C.subtract_tree(ONE,ONE)
    if n==2: return C.two_nine_tree()
    if n>1:
        half=natural(n//2)
        doubled=C.add_real_tree(half,ONE) if n==3 else C.mul_tree(C.two_nine_tree(),half)
        if n==3: return C.add_real_tree(doubled,ONE)
        return C.add_real_tree(doubled,ONE) if n%2 else doubled
    raise ValueError(n)


def div_safe(x,y):
    # A reciprocal via exp(-log y) avoids compact division's log(y) < e guard.
    return multiply(x,constants.exp_tree(negative(constants.log_template(y))))


@cache
def graph(spec):
    return ir.PortGraphIR(*spec.outputs)


@cache
def circuit(spec):
    arena=_Arena()
    roots={}
    def build(n,args):
        if n.op=='LEAF': root=-1 if n.value==1 else -2-'xyz'.index(n.value)
        elif n.op=='CONST_NAT': root=arena.import_tree(natural(n.value))
        elif n.op=='CONST_NEG_ONE': root=arena.import_tree(C.neg_one_tree())
        else:
            op={'NEG':negative,'EXP':constants.exp_tree,'SQR':lambda x:multiply(x,x),
                'SQRT':lambda x:constants.exp_tree(divide(constants.log_template(x),C.two_nine_tree())),
                'LOG_L':constants.log_template,'ADD':C.add_real_tree,
                'SUB':lambda a,b:C.add_real_tree(a,negative(b)),
                'MUL':multiply,'DIV':div_safe,'EML':EML}[n.op]
            root=arena.import_tree(op(*args))
        roots[n]=root
        return root
    outputs=graph(spec).map(build)
    return arena,roots,outputs


def source_ranges(spec,box):
    values={}
    for i,n in enumerate(graph(spec).nodes):
        args=[values[k] for k in n.args]
        if n.op=='LEAF': v=arb(1) if n.value==1 else ball(*box['xyz'.index(n.value)])
        elif n.op=='CONST_NAT': v=arb(n.value)
        elif n.op=='CONST_NEG_ONE': v=arb(-1)
        else: v=evaluate(n.op,args,f'source {i} {n.op}')
        values[n]=finite(v,f'source {i}')
    if spec.dry_mass is not None and not values[spec.outputs[0]] >= number(spec.dry_mass):
        raise Hazard('dry mass')
    return values


def gate_ranges(spec,box,values):
    arena,roots,_=circuit(spec)
    # Every macro gate is checked first. At a macro output intersect its
    # enclosure with the equivalent real arithmetic operation to limit wrapping.
    clamps={}
    for n,k in roots.items(): clamps.setdefault(k,[]).append(values[n])
    wires={-1:arb(1),**{-2-i:ball(*p) for i,p in enumerate(box)}}
    minimum=arb(1)
    for i,(a,b) in enumerate(arena.gates):
        x,y=wires[a],wires[b]
        positive(y,f'gate {i} log argument')
        v=finite(finite(x.exp(),f'gate {i} exp')-y.log(),f'gate {i}')
        if y.lower()<minimum: minimum=y.lower()
        for enclosure in clamps.get(i,()):
            v=v.intersection(enclosure)
        wires[i]=v
    return minimum


def _scan(spec,max_depth,max_boxes,source_only):
    box=tuple(tuple(F(v) for v in p) for p in spec.box)
    if not (1<=len(box)<=3) or any(lo>=hi or F(float(lo))!=lo or F(float(hi))!=hi for lo,hi in box): raise ValueError('invalid box')
    todo=[(box,0)]
    visited=leaves=0
    bound=0.
    margin=1.
    with ctx.workprec(256):
        while todo:
            part,depth=todo.pop()
            visited+=1
            try:
                values=source_ranges(spec,part)
                if source_only:
                    leaves+=1
                    continue
                gap=gate_ranges(spec,part,values)
                err=roundoff(spec,values)
                if not err<number(F(1,10**13)): raise Hazard('roundoff budget')
            except Hazard as exc:
                mid=tuple((lo+hi)/2 for lo,hi in part)
                try:
                    source_ranges(spec,tuple((v,v) for v in mid))
                except Hazard as point:
                    return dict(status='REJECTED_UNSAFE_POLE' if 'zero denominator' in str(point) else 'REJECTED_HAZARD',
                                site=str(point),witness=list(map(float,mid)),visited=visited,depth=depth)
                if depth>=max_depth or visited>=max_boxes:
                    return dict(status='REJECTED_UNRESOLVED',site=str(exc),visited=visited,depth=depth)
                axis=max(range(len(box)),key=lambda i:(part[i][1]-part[i][0])/(box[i][1]-box[i][0]))
                lo,hi=part[axis]
                for segment in ((mid[axis],hi),(lo,mid[axis])):
                    todo.append((part[:axis]+(segment,)+part[axis+1:],depth+1))
            else:
                leaves+=1
                bound=max(bound,upper_float(err))
                margin=min(margin,math.nextafter(float(gap),-math.inf))
    return dict(status='CERTIFIED_ARB_256B',visited=visited,leaves=leaves,
                absolute_fp64_error=bound,min_eml_log_argument=margin,precision=256)

# Each pair stores the ideal interval and the absolute implementation error.
# The bound includes gradual underflow even when the ideal result contains 0.
def step(op,A,B):
    a,e=A
    b,f=B
    if op=='+': v,t=a+b,e+f
    elif op=='-': v,t=a-b,e+f
    elif op=='*': v,t=a*b,abs(a)*f+abs(b)*e+e*f
    else:
        positive(abs(b)-f,'rounded divisor')
        v=a/b
        t=(e+abs(v)*f)/(abs(b)-f)
    t=abs(t).upper()
    finite(abs(v)+t,'C operation before rounding')
    slack=(abs(v)+t)*arb(2)**-53+arb(2)**-1074
    finite(abs(v)+t+slack,'C rounded output')
    return v,(t+slack).upper()


def transcend(op,pair):
    x,e=pair
    radius=abs(x).upper()
    if op=='EXP':
        if not radius<=2: raise Hazard('exp polynomial domain')
        y=(arb(1),arb(0))
        for k in range(20,0,-1):
            y=step('+',(arb(1),arb(0)),step('/',step('*',pair,y),(arb(k),arb(0))))
        return x.exp(),(y[1]+radius.exp()*radius**21/math.factorial(21)).upper()
    if op=='LOG_L':
        t=step('-',pair,(arb(1),arb(0)))
        r=abs(t[0]).upper()
        if not r<arb('.25'): raise Hazard('log polynomial domain')
        y=(arb(0),arb(0))
        for k in range(32,0,-1):
            coeff=step('/',(arb(1 if k%2 else -1),arb(0)),(arb(k),arb(0)))
            y=step('+',coeff,step('*',t,y))
        poly=step('*',t,y)
        return x.log(),(poly[1]+r**33/(33*(1-r))).upper()
    raise Hazard('unsupported C transcendental '+op)


def roundoff(spec,values):
    pairs={}
    for n,v in values.items():
        args=[pairs[k] for k in n.args]
        if not args:
            err=abs(v-arb(float(v))).upper() if n.op=='CONST_NAT' else arb(0)
        elif n.op=='NEG': err=args[0][1]
        elif n.op in ('EXP','LOG_L'): err=transcend(n.op,args[0])[1]
        elif n.op=='SQR': err=step('*',args[0],args[0])[1]
        elif n.op=='SQRT':
            a,e=args[0]
            positive(a-e,'rounded sqrt')
            err=e/((a-e).sqrt()+a.sqrt())+(a+e).sqrt()*arb(2)**-53+arb(2)**-1074
        elif n.op=='EML': err=step('-',transcend('EXP',args[0]),transcend('LOG_L',args[1]))[1]
        else: err=step({'ADD':'+','SUB':'-','MUL':'*','DIV':'/'}[n.op],*args)[1]
        pairs[n]=v,err.upper()
    return max(pairs[n][1] for n in spec.outputs)


def audit_dag(spec):
    arena,_,outputs=circuit(spec)
    # Supply each wavefront to native DagArenaN with earlier wires as ports.
    stages=[]
    depths={}
    legacy={-1:ONE,**{-2-i:Leaf(i+1) for i in range(len(spec.box))}}
    for i,(a,b) in enumerate(arena.gates):
        depth=1+max(depths.get(a,-1),depths.get(b,-1))
        depths[i]=depth
        if depth==len(stages): stages.append([])
        stages[depth].append((a,b))
        legacy[i]=EML(legacy[a],legacy[b])
    gate_count=0
    for stage in stages:
        ports={w:tree_n.VarN(i) for i,w in enumerate(sorted({v for pair in stage for v in pair}))}
        trees=[tree_n.EmlN(ports[a],ports[b]) for a,b in stage]
        gate_count+=tree_n.analyze_commonalities_n([trees],top_k=0)['model_dag_sizes'][0]
    if gate_count!=len(arena.gates): raise AssertionError('native DAG gate mismatch')
    verdict=[anti_circle.check_rule2_dag_complexity(legacy[k],ONE,budget=4096) for k in outputs]
    if not all(v.admitted for v in verdict): raise Hazard('Anti-Circle circuit budget')
    return dict(shared_gates=gate_count,individual_gates=[v.lhs_dag_size for v in verdict],
                wavefronts=len(stages),rule2_budget=4096)


C_PRELUDE="""/* Generated for the certified boxes and binary64 contract in README.md.
 * Status: 0 in-box, -1 null/nonfinite/rounding-mode (outputs untouched), 1 out of box.
 * Status 1 leaves outputs untouched unless built with -DSF_STRICT_BOX=0. */
#ifndef SF_STRICT_BOX
#define SF_STRICT_BOX 1
#endif
#include <stdint.h>
#include <string.h>
#ifndef EML_SAFETY_KERNELS_H
#define EML_SAFETY_KERNELS_H
#include <math.h>
#include <float.h>
#include <fenv.h>
#if FLT_RADIX != 2 || DBL_MANT_DIG != 53 || DBL_MAX_EXP != 1024 || FLT_EVAL_METHOD != 0
#error Unsupported floating-point format
#endif
#ifdef __FAST_MATH__
#error Unsafe fast-math mode
#endif
/* Compare IEEE binary64 encodings without consuming subnormals as FP operands.
 * Reverse negative magnitudes and give both signed zeros the same key. */
typedef char sf_binary64_size[sizeof(double)==sizeof(uint64_t) ? 1 : -1];
static inline uint64_t sf_key(const double *p) {
    uint64_t bits;
    memcpy(&bits, p, sizeof bits);
    const uint64_t sign=UINT64_C(1)<<63;
    return bits & sign ? sign-(bits^sign) : sign+bits;
}
static inline double sf_exp(double x) {
    double y=1.0;
    for (int k=20;k>0;--k) y=1.0+(x*y)/(double)k;
    return y;
}
static inline double sf_log(double x) {
    double t=x-1.0, y=0.0;
    for (int k=32;k>0;--k) y=(k%2 ? 1.0 : -1.0)/(double)k+t*y;
    return t*y;
}
"""


def emit_header(specs):
    lines=[C_PRELUDE]
    reports={}
    for spec in specs:
        if not re.fullmatch('[a-z][a-z0-9_]*', spec.name) or spec.name in reports or spec.name in ('key','log','exp','binary64_size'):
            raise ValueError('expected distinct C identifiers')
        report=scan_domain_hazards(spec)
        if report['status']!='CERTIFIED_ARB_256B': raise Hazard(str(report))
        reports[spec.name]={**report,**audit_dag(spec)}
        lines += [f'static inline int sf_{spec.name}(const double *in, double *out) {{',
                  '    if (!in || !out || fegetround()!=FE_TONEAREST) return -1;',
                  '    int clamped=0;']
        for i in range(len(spec.box)):
            lines.append(f'    if (!isfinite(in[{i}])) return -1;')
        for i,(lo,hi) in enumerate(spec.box):
            lines += [f'    double x{i}=in[{i}];',
                      f'    const double lo{i}={float(lo).hex()}, hi{i}={float(hi).hex()};',
                      f'    const uint64_t k{i}=sf_key(&in[{i}]);',
                      f'    if (k{i}<sf_key(&lo{i}) || k{i}>sf_key(&hi{i})) {{',
                      '#if SF_STRICT_BOX',
                      '        return 1;',
                      '#else',
                      f'        x{i}=k{i}<sf_key(&lo{i}) ? lo{i} : hi{i};',
                      '        clamped=1;',
                      '#endif',
                      '    }',
                      f'    (void)x{i};']
        names={}
        for i,n in enumerate(graph(spec).nodes):
            args=[names[a] for a in n.args]
            if n.op=='LEAF': expr='1.0' if n.value==1 else 'x'+str('xyz'.index(n.value))
            elif n.op.startswith('CONST'): expr=float(-1 if n.op=='CONST_NEG_ONE' else n.value).hex()
            elif n.op=='NEG': expr='-'+args[0]
            elif n.op=='SQR': expr='*'.join(args*2)
            elif n.op in ('EXP','LOG_L','SQRT'): expr={'EXP':'sf_exp','LOG_L':'sf_log','SQRT':'sqrt'}[n.op]+'('+args[0]+')'
            elif n.op=='EML': expr=f'sf_exp({args[0]})-sf_log({args[1]})'
            else: expr={'ADD':'+','SUB':'-','MUL':'*','DIV':'/'}[n.op].join(args)
            names[n]=f'w{i}'
            lines.append(f'    const double w{i}={expr};')
        for i,n in enumerate(spec.outputs): lines.append(f'    out[{i}]={names[n]};')
        lines+=['    return clamped;','}']
    return '\n'.join([*lines,'#endif','']),reports


def scan_domain_hazards(spec,max_depth=24,max_boxes=32768):
    preliminary=_scan(spec,max_depth,max_boxes,True)
    if preliminary['status']!='CERTIFIED_ARB_256B': return preliminary
    return _scan(spec,max_depth,max_boxes,False)


def parse_formula(source, variables):
    """Translate only the supported expression grammar, preserving every division."""
    binary = {ast.Add: operator.add, ast.Sub: operator.sub,
              ast.Mult: operator.mul, ast.Div: operator.truediv}
    unary = {'exp': ir.exp, 'log': ir.log_l, 'sqrt': ir.sqrt, 'sqr': ir.sqr}

    def build(node):
        if isinstance(node, ast.Name) and node.id in variables:
            return variables[node.id]
        if isinstance(node, ast.Constant) and type(node.value) is int and node.value <= 2**53:
            return ir.const_int(node.value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -build(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in binary:
            return binary[type(node.op)](build(node.left), build(node.right))
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in unary and len(node.args) == 1 and not node.keywords):
            return unary[node.func.id](build(node.args[0]))
        raise ValueError(f'unsupported formula: {source}')

    if not isinstance(source, str) or len(source) > 512:
        raise ValueError('expected a formula string up to 512 characters')
    return build(ast.parse(source, mode='eval').body)


def load_spec(path):
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError('duplicate JSON field')
        return result

    data = json.loads(path.read_text(), object_pairs_hook=unique)
    if not isinstance(data, dict) or set(data) != {'name', 'box', 'outputs'}:
        raise ValueError('expected name, box and outputs')
    box, outputs = data['box'], data['outputs']
    if (not isinstance(box, list) or not 1 <= len(box) <= 3
            or any(not isinstance(p, list) or len(p) != 2 or
                   any(type(v) not in (int, float) or not math.isfinite(v) for v in p)
                   for p in box)):
        raise ValueError('expected one to three finite interval pairs')
    if (not isinstance(data['name'], str) or not isinstance(outputs, dict)
            or not outputs or not all(outputs)):
        raise ValueError('expected kernel name and nonempty labeled outputs')
    variables = dict(zip('xyz'[:len(box)], (X, Y, Z)))
    formulas = tuple(parse_formula(expr, variables) for expr in outputs.values())
    return Spec(data['name'], tuple(map(tuple, box)), formulas, tuple(outputs))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--spec', type=Path, help='JSON formula file (default: three demos)')
    parser.add_argument('--output', type=Path, required=True, help='destination C99 header')
    args = parser.parse_args(argv)
    try:
        specs = [load_spec(args.spec)] if args.spec else specifications()
        header, reports = emit_header(specs)
        for spec in specs:
            reports[spec.name].update(box=spec.box, outputs=spec.labels)
        args.output.write_text(header)
    except (ValueError, SyntaxError, OSError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(reports, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()

import hashlib
import json
from fractions import Fraction

import pytest
from flint import arb, ctx

import benchmark_safety_foundry as bench
import safety_foundry as sf


@pytest.fixture(scope='module')
def built():
    return sf.emit_header(sf.specifications())


@pytest.mark.parametrize('index',[0,1,2])
def test_entire_box(index,built):
    spec=sf.specifications()[index]
    row=built[1][spec.name]
    assert row['status']=='CERTIFIED_ARB_256B' and row['precision']==256
    assert row['visited']==2*row['leaves']-1
    assert row['min_eml_log_argument']>float(sf.DELTA)
    assert 0<row['absolute_fp64_error']<1e-13
    assert max(row['individual_gates'])<=row['shared_gates']<=sum(row['individual_gates'])


def test_adversarial_pole_blocks_emission():
    row=bench.adversary()
    assert 0<row['max_abs_difference']<1e-6
    assert row['status']=='REJECTED_UNSAFE_POLE'
    assert row['visited']>1 and row['witness']==[.375]
    with pytest.raises(sf.Hazard,match='zero denominator'):
        sf.emit_header([*sf.specifications(),sf.trap_spec()])


@pytest.mark.parametrize('expr',[sf.X.log_l(),sf.X.sqrt(),sf.Y.eml(sf.X)])
def test_internal_guard(expr):
    spec=sf.Spec('unsafe',((-.25,.25),(.5,1.)),(expr,),('out',))
    assert sf.scan_domain_hazards(spec)['status']=='REJECTED_HAZARD'


def test_budget_fails_closed():
    q=sf.specifications()[0]
    assert sf.scan_domain_hazards(q,max_depth=0)['status']=='REJECTED_UNRESOLVED'
    with pytest.raises(ValueError):
        sf.scan_domain_hazards(sf.Spec('bad',((1.,0.),),(sf.X,),('x',)))


def test_exp_overflow():
    q=sf.Spec('overflow',((710.,712.),),(sf.X.exp(),),('out',))
    assert sf.scan_domain_hazards(q)['status']=='REJECTED_HAZARD'


def test_compiled_macro_internal_cut():
    # Both the source and its output are real and finite. The shifted product
    # template needs 1+x positive, and this input violates its internal guard.
    q=sf.Spec('internal',((-3.,-2.),(.5,1.)),(sf.X*sf.Y,),('out',))
    with ctx.workprec(256):
        values=sf.source_ranges(q,q.box)
        with pytest.raises(sf.Hazard,match='gate'):
            sf.gate_ranges(q,q.box,values)
    assert sf.scan_domain_hazards(q,max_depth=2)['status']=='REJECTED_UNRESOLVED'


def test_eml_and_source_match_at_points():
    with ctx.workprec(256):
        for spec in sf.specifications():
            point=tuple((Fraction(lo)+Fraction(hi))/2 for lo,hi in spec.box)
            vals=sf.source_ranges(spec,tuple((x,x) for x in point))
            arena,_,outputs=sf.circuit(spec)
            wires={-1:arb(1),**{-2-i:sf.number(x) for i,x in enumerate(point)}}
            for i,(a,b) in enumerate(arena.gates):
                assert wires[b]>sf.number(sf.DELTA)
                wires[i]=wires[a].exp()-wires[b].log()
            for n,k in zip(spec.outputs,outputs):
                assert wires[k].overlaps(vals[n])
                assert wires[k].rad()<arb('1e-55')


def test_depletion_guard():
    q=sf.specifications()[2]
    bad=sf.Spec(q.name,q.box,q.outputs,q.labels,Fraction(5,4))
    assert sf.scan_domain_hazards(bad)['site']=='dry mass'


def test_gcc_differential_and_edges(built):
    results,timing=bench.differential(built[0])
    assert timing['median_batch_mean_ns']>0
    for q in sf.specifications():
        row=results[q.name]
        assert row['random']==50000 and row['corners']==2**len(q.box)
        assert max(row['max_abs_difference'])<1e-13


def test_lean_axioms():
    actual=bench.lean_audit()
    assert {'energy_derivative','dissipation_strict','depth_slope','buildup_slope_positive',
            'bed_strict','dry_mass','impulse_pos'}<=actual.keys()
    assert actual==json.loads((sf.HERE/'safety_foundry_report.json').read_text())['lean']


def test_saved_evidence(built):
    header,reports=built
    assert (sf.HERE/'eml_safety_kernels.h').read_text()==header
    saved=json.loads((sf.HERE/'safety_foundry_report.json').read_text())
    assert saved['header_sha256']==hashlib.sha256(header.encode()).hexdigest()
    for name,report in reports.items():
        assert all(saved['kernels'][name][key]==value for key,value in report.items())
    hw=json.loads((sf.HERE/'hardware_profile.json').read_text())
    assert hw['deadline_targets']['worst_case_latency_jitter_ns_exclusive']==100


class TestCrossModelAdversarialAudit:
    """Round-2 audit (claude-2 on codex-1): executable counterexamples, kept as regressions."""

    CODIM1 = {
        'diagonal_pole': lambda X, Y: 1/(X-Y),
        'offdyadic_pole_line': lambda X, Y: 1/(X-Y-Fraction(1, 3)).sqr(),
        'diagonal_log_cut': lambda X, Y: (X-Y).sqr().log_l(),
        'offdyadic_log_cut': lambda X, Y: (X-Y-Fraction(1, 3)).sqr().log_l(),
        'thin_slab_2^-90': lambda X, Y: (X-Y+Fraction(1, 2**90)).log_l(),
        'sqrt_parabola_cut': lambda X, Y: (Y-X.sqr()).sqrt(),
    }

    @pytest.mark.parametrize('name', sorted(CODIM1))
    @pytest.mark.parametrize('budget', [(0, 32768), (2, 32768), (24, 8), (24, 32768)])
    def test_codimension_one_hazards_fail_closed(self, name, budget):
        spec = sf.Spec('attack', ((0., 1.), (0., 1.)), (self.CODIM1[name](sf.X, sf.Y),), ('o',))
        verdict = sf.scan_domain_hazards(spec, *budget)
        assert verdict['status'].startswith('REJECTED'), verdict

    def test_safe_control_still_certifies(self):
        spec = sf.Spec('control', ((0., 1.), (0., 1.)), (1/(1+sf.X.sqr()+sf.Y.sqr()),), ('o',))
        assert sf.scan_domain_hazards(spec)['status'] == 'CERTIFIED_ARB_256B'

    def test_fp64_certificate_against_independent_arb(self, built):
        header, reports = built
        audit = bench.certificate_audit(header, {k: v['absolute_fp64_error'] for k, v in reports.items()},
                                        n_random=600, seed=11)
        assert audit and all(v['within'] for v in audit.values()), audit
        assert any(k.startswith('fma_contracted/') for k in audit)
        assert any(k.startswith('strict_box/') for k in audit)

    def test_header_pedantic_and_strict_box_macro(self, built, tmp_path):
        import subprocess
        header = built[0]
        assert '#if SF_STRICT_BOX' in header
        (tmp_path/'eml_safety_kernels.h').write_text(header)
        (tmp_path/'t.c').write_text(
            '#include "eml_safety_kernels.h"\n'
            'int main(void){double x[2]={10.0,0.0},y[1]={17.0};int s=sf_vde(x,y);'
            'return !(s==1 && y[0]==17.0);}\n')
        for extra in ([], ['-DSF_STRICT_BOX'], ['-DSF_STRICT_BOX=0']):
            exe = tmp_path/('t' + ''.join(extra))
            subprocess.run(['gcc', '-O2', '-std=c99', '-Wall', '-Wextra', '-Werror', '-Wpedantic', *extra,
                            str(tmp_path/'t.c'), '-lm', '-o', str(exe)], cwd=tmp_path, check=True)
            rc = subprocess.run([str(exe)]).returncode
            assert rc == int(extra == ['-DSF_STRICT_BOX=0'])

    def test_lean_definitions_match_python_specs(self):
        """Parse the Lean defs and compare them numerically with the Python MathIR outputs."""
        import re
        import mpmath as mp
        import sympy as sp
        src = (sf.HERE/'SafetyCertificates.lean').read_text()
        defs = {}
        for name, args, body in re.findall(r'^def (\w+) \(([^:]+): ℝ\) := (.+)$', src, re.M):
            body = body.replace('Real.exp', 'exp').replace('Real.log', 'log').replace('^', '**').replace('d₀', 'd0')
            body = re.sub(r'\b(sat|remaining|impulse|velocity|bed|dose|ntcp)((?:\s+[a-z]\w*)+)(?![\w(])',
                          lambda m: f"{m[1]}({','.join(m[2].split())})", body)
            params = [a.replace('d₀', 'd0') for a in args.split()]
            defs[name] = sp.Lambda(tuple(sp.symbols(params)), sp.sympify(body, locals={k: v for k, v in defs.items()}))
        z, d0, n, v, h, m = sp.symbols('z d0 n v h m')
        lean = {
            'oncology': ((z, d0, n), [defs['dose'](z, d0), defs['bed'](n, defs['dose'](z, d0)),
                                      defs['ntcp'](defs['bed'](n, defs['dose'](z, d0)))]),
            'vde': ((z, v), [defs['kick'](z, v)]),
            'descent': ((h, v, m), [defs['remaining'](m), defs['impulse'](m), defs['velocity'](v, m),
                                    defs['height'](h, v, m)]),
        }
        rng = __import__('random').Random(5)
        mp.mp.dps = 60
        with ctx.workprec(256):
            for spec in sf.specifications():
                syms, exprs = lean[spec.name]
                fns = [sp.lambdify(syms, e, 'mpmath') for e in exprs]
                for _ in range(16):
                    pt = tuple(Fraction(lo) + (Fraction(hi) - Fraction(lo)) * Fraction(rng.randrange(1, 999), 1000)
                               for lo, hi in spec.box)
                    vals = sf.source_ranges(spec, tuple((p, p) for p in pt))
                    for out, f in zip(spec.outputs, fns):
                        ref = f(*[mp.mpf(p.numerator)/p.denominator for p in pt])
                        assert abs(vals[out] - arb(mp.nstr(ref, 58))) < arb('1e-45'), (spec.name, pt)

    def test_round2_lean_theorems_audited(self):
        lean = json.loads((sf.HERE/'safety_foundry_report.json').read_text())['lean']
        for name in ('ntcp_strict_mono', 'sat_restoring', 'impulse_le'):
            assert name in lean and 'sorryAx' not in lean[name]


def test_daz_boundary(built, tmp_path):
    import subprocess
    (tmp_path/'kernels.h').write_text(built[0])
    (tmp_path/'check.c').write_text(r"""
#include "kernels.h"
#ifdef __SSE2__
#include <xmmintrin.h>
#endif
int main(void) {
    volatile uint64_t tiny=1;
    uint64_t bits=tiny;
    double in[]={0.75,0,1.125}, out[]={17,17,17,17};
#ifdef __SSE2__
    _mm_setcsr(_mm_getcsr() | 0x8040u);
#endif
    memcpy(&in[1],&bits,sizeof bits);
    if(sf_descent(in,out)!=1 || out[0]!=17 || out[3]!=17) return 1;
    bits |= UINT64_C(1)<<63;
    memcpy(&in[1],&bits,sizeof bits);
    if(sf_descent(in,out)!=0) return 2;
    in[1]=-0.0;
    return sf_descent(in,out);
}
""")
    subprocess.run(['gcc','-std=c99','-O2','check.c','-lm','-o','check'],cwd=tmp_path,check=True)
    subprocess.run([tmp_path/'check'],check=True)


def test_customer_header(tmp_path, capsys):
    import subprocess
    spec = tmp_path/'model.json'
    spec.write_text(json.dumps(dict(name='gain', box=[[0, 1]],
                                    outputs={'gain':'1/(1+sqr(x))', 'input':'x'})))
    sf.main(['--spec', str(spec), '--output', str(tmp_path/'gain.h')])
    report = json.loads(capsys.readouterr().out)['gain']
    assert report['status'] == 'CERTIFIED_ARB_256B'
    assert report['outputs'] == ['gain', 'input']
    (tmp_path/'test.c').write_text(
        '#include "gain.h"\nint main(void){double x=1,y[2];'
        'return sf_gain(&x,y) || y[0]!=0.5 || y[1]!=1;}')
    subprocess.run(['gcc','-std=c99','-Wall','-Werror','test.c','-lm','-o','test'],
                   cwd=tmp_path,check=True)
    subprocess.run([tmp_path/'test'],check=True)


@pytest.mark.parametrize('formula', ['y', 'x.__class__', '__import__("os")', '1/(x-x)'])
def test_bad_customer_spec(tmp_path, formula):
    spec, header = tmp_path/'bad.json', tmp_path/'bad.h'
    spec.write_text(json.dumps(dict(name='bad', box=[[0, 1]], outputs={'out':formula})))
    with pytest.raises(SystemExit) as err:
        sf.main(['--spec', str(spec), '--output', str(header)])
    assert err.value.code == 2 and not header.exists()

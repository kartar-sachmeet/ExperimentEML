"""B1 binary32 training, pin-level reverse hazards and mapped primitive checks."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sysconfig
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / 'hardware/eml_training/b1_gpt_barrel_backward'
THESIS = D.parent/'debate/r1_b1_gpt_thesis.json'


@pytest.fixture(scope='module')
def model(tmp_path_factory):
    build = tmp_path_factory.mktemp("b1")
    generated = build / "model.cc"
    src = D.relative_to(ROOT)
    inputs = ' '.join(str(src/name) for name in
                      ('champion_bwd_cell.v','champion_adamw_unit.v','champion_bwd_top.v'))
    cmd = (f"read_verilog {inputs}; chparam -set N_LANES 2 champion_bwd_top; "
           "hierarchy -top champion_bwd_top; proc; write_cxxrtl -noflatten")
    with generated.open('w') as out:
        subprocess.run([ROOT/'.venv/bin/yowasp-yosys','-QqT','-p',cmd],cwd=ROOT,stdout=out,check=True)
    inc = Path(sysconfig.get_path("purelib"))/"yowasp_yosys/share/include/backends/cxxrtl/runtime"
    bench = build / 'bench'
    subprocess.run(['g++','-O1','-std=c++17',f'-I{inc}',f'-DB1_MODEL="{generated}"',
                    D/'bench.cc','-o',bench],check=True)
    sys.path.insert(0,str(D))
    try:
        import train
        dtype=train.torch.get_default_dtype()
        threads=train.torch.get_num_threads()
        with pytest.MonkeyPatch.context() as patch:
            patch.setenv('B1_BENCH',str(bench))
            try:
                yield train
            finally:
                train.torch.set_default_dtype(dtype)
                train.torch.set_num_threads(threads)
    finally:
        sys.path.remove(str(D))


def test_training_and_independent_fp64_adamw(model):
    report = model.run()
    assert report['steps'] >= 25 and report['contexts'] == 24
    assert report['lanes'] == 2 and report['gates'] >= 64
    assert report['bit_exact_words'] >= 100000
    assert report['max_forward_relative'] < 5e-5
    assert report['max_parameter_gradient_relative'] < 5e-5
    assert min(report['loss_drop']) > 5
    assert max(report['final_loss_relative']) < .02
    assert report == json.loads((D/'training.json').read_text())


def test_max_pc_in_place_aliases_and_signed_seeds(model):
    # 128 retired gates, last physical slot, same destination/source, shared weight,
    # and a three-way alias at the output. Negative and zero seed words are included.
    from oracle import backward, bits, f32, forward
    h = model.Host()
    gates = [(127,126,127)]*127 + [(127,127,127)]
    cmds = [f'write 0 2 {pc} 0 {(d<<14)|(l<<7)|r}' for pc,(d,l,r) in enumerate(gates)]
    expected = []
    for lane in range(2):
        for ctx in range(24):
            w,x = f32(.55+ctx/128+lane/32), f32(1.4+ctx/64)
            seeds = f32((ctx-11)/16)
            for kind,slot,a in ((0,126,w),(0,127,x),(1,126,0),(1,127,0)):
                cmds.append(f'write {lane} {kind} {slot} {ctx} {bits(a)}')
            trace=[]
            for _,left,_ in gates:
                x,tape=forward(w if left==126 else x,x)
                trace.append(tape)
            gw,gx=0.,seeds
            for (_,left,_),tape in zip(reversed(gates),reversed(trace)):
                dl,dr=backward(gx,tape),backward(gx,tape,True)
                if left==126:
                    gw,gx=f32(gw+dl),dr
                else:
                    gx=f32(dl+dr)
            expected.append((x,gw,gx,seeds))
    h.tx(cmds)
    h.tx(['run 0 128 0 1 7 16'])
    h.compare(h.tx([f'read {i//24} 0 127 {i%24}' for i in range(48)]),
              [v[0] for v in expected],'in-place output')
    h.tx([f'write {i//24} 1 127 {i%24} {bits(v[3])}' for i,v in enumerate(expected)])
    h.tx(['run 1 128 0 1 7 16'])
    for slot,col in ((126,1),(127,2)):
        h.compare(h.tx([f'read {i//24} 1 {slot} {i%24}' for i in range(48)]),
                  [v[col] for v in expected],'in-place reverse')
    h.p.stdin.close()
    assert h.p.wait()==0


def test_mapping_and_routed_clock():
    for p in D.glob('*.v'):
        clean=re.sub(r'//[^\n]*|/\*.*?\*/|\(\*.*?\*\)','',p.read_text(),flags=re.S)
        assert '*' not in clean
    cells=json.loads((D/'xcup.json').read_text())['design']['num_cells_by_type']
    assert cells.get('DSP48E2',0)==0
    assert cells['URAM288'] == 8
    ecp=json.loads((D/'ecp5_stat.json').read_text())['design']['num_cells_by_type']
    assert ecp.get('MULT18X18D',0)==0
    route=json.loads((D/'route.json').read_text())
    assert route['utilization']['MULT18X18D']['used']==0
    assert len(route['fmax'])==1 and next(iter(route['fmax'].values()))['achieved']>0


def test_reproducible_evidence_sources():
    thesis=json.loads(THESIS.read_text())
    for filename,digest in thesis['sha256'].items():
        assert hashlib.sha256((D/filename).read_bytes()).hexdigest()==digest,filename


def test_optimizer_zero_negative_and_saturated_bias_index(model):
    from oracle import bits, f32, optimizer, reduce24
    h=model.Host()
    for t in (1,2,1023,4096):
        states=[(f32(-.75),f32(-.001),f32(1e-8)),(f32(.25),0.,0.)]
        rows=[[f32((-1)**i*(i+1)*1e-4) for i in range(24)],[0.]*24]
        commands=[]
        for lane,state in enumerate(states):
            commands.extend(f'write {lane} {k} 127 0 {bits(w)}' for k,w in enumerate(state,3))
            commands.extend(f'write {lane} 1 127 {i} {bits(g)}' for i,g in enumerate(rows[lane]))
        h.tx(commands)
        h.tx([f'run 2 1 127 {t} 7 16'])
        for lane,state in enumerate(states):
            expect=optimizer(*state,reduce24(rows[lane]),t,7,16)
            h.compare(h.tx([f'read {lane} {k} 127 0' for k in (3,4,5)]),expect,'AdamW')
            h.compare(h.tx([f'read {lane} 0 127 {i}' for i in range(24)]),[expect[0]]*24,'broadcast')
            h.compare(h.tx([f'read {lane} 1 127 {i}' for i in range(24)]),[0.]*24,'clear')
    h.p.stdin.close()
    assert h.p.wait()==0


def test_range_and_cancellation_operands(model):
    from oracle import backward, bits, f32, forward
    h=model.Host()
    cmds=[f'write 0 2 0 0 {(2<<14)|1}']
    expected=[]
    for i in range(48):
        x=[-400.,-90.,-87.,-.5,0.,.25,.5,88.,90.,400.,1.,-1.][i%12]
        b=f32([2**-126,2.7182817459106445,1.,2**126][i%4])
        if x==0.:
            b=f32(2.718281828459045)
        seed=f32([1.,-2.,0.,1e-30][i//12])
        z,tape=forward(x,b)
        expected.append((z,backward(seed,tape),backward(seed,tape,True),seed))
        for kind,slot,val in ((0,0,x),(0,1,b),(1,0,0),(1,1,0)):
            cmds.append(f'write {i//24} {kind} {slot} {i%24} {bits(val)}')
    h.tx(cmds)
    h.tx(['run 0 1 0 1 7 16'])
    h.compare(h.tx([f'read {i//24} 0 2 {i%24}' for i in range(48)]),
              [v[0] for v in expected],'range forward')
    h.tx([f'write {i//24} 1 2 {i%24} {bits(v[3])}' for i,v in enumerate(expected)])
    h.tx(['run 1 1 0 1 7 16'])
    for s in (0,1):
        h.compare(h.tx([f'read {i//24} 1 {s} {i%24}' for i in range(48)]),
                  [v[s+1] for v in expected],'range reverse')
    h.p.stdin.close()
    assert h.p.wait()==0

"""Live RTL witnesses for burst ordering, tagged all-reduce and fixed-point AdamW."""
from pathlib import Path
import importlib.util
import json
import math
import random
import subprocess
import sysconfig

import pytest

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'hardware/eml_training/b2_neon_hbm_ring'
VFILES=['shift_adam_lane.v','eml_hbm2_axi_dma.v','eml_hbm2_slr_ring_top.v']


@pytest.fixture(scope='module')
def benches(tmp_path_factory):
    out=tmp_path_factory.mktemp('b2')
    inc=Path(sysconfig.get_path('purelib'))/'yowasp_yosys/share/include/backends/cxxrtl/runtime'
    src=' '.join(str((D/f).relative_to(ROOT)) for f in VFILES)
    for name,top,cc in [('ring','eml_hbm2_slr_ring_top','test_hbm2_slr_ring_cxxrtl.cc'),
                        ('dma','eml_hbm2_axi_dma','dma_stress.cc'),('adam','shift_adam_lane','adam_stress.cc')]:
        model=out/f'{name}_model.cc'
        script=f'read_verilog -noautowire {src}; hierarchy -top {top}; proc; flatten; write_cxxrtl'
        with model.open('w') as stream:
            subprocess.run([ROOT/'.venv/bin/yowasp-yosys','-QqT','-p',script],cwd=ROOT,stdout=stream,check=True)
        # Copy only the pin driver beside the fresh generated model for quoted includes.
        driver=out/cc
        driver.write_bytes((D/cc).read_bytes())
        subprocess.run(['g++','-std=c++17','-O1',f'-I{inc}',f'-DRING_MODEL="{model}"',
                        driver,'-o',out/name],check=True)
    return out


def test_split_bursts(benches):
    r=json.loads(subprocess.check_output([benches/'dma'],text=True))
    assert r['beats_each_direction']==386 and r['singletons']==2
    assert r['w_before_aw']==r['aw_before_w']==13
    assert min(r['r_stalls'],r['r_gaps'],r['w_stalls'])>0


@pytest.mark.parametrize('order,beats,budget,tiles,pattern',[
    ('normal',64,512,8,'plain'),('normal',384,512,2,'plain'),
    ('early',1,1,1,'inject'),('early',384,8,2,'inject')])
def test_tagged_ring(benches,tmp_path,order,beats,budget,tiles,pattern):
    dest=tmp_path/'report.json'
    subprocess.run([benches/'ring',order,str(beats),str(budget),str(tiles),dest,pattern],check=True)
    r=json.loads(dest.read_text())
    assert r['ch0_read_beats']==r['ch0_write_beats']==3*beats*tiles
    assert r['all_pass'] and r['adamw_word_mismatches']==r['ring_index_data_timing_errors']==0
    assert r['ring_words_checked_all_hops']==3*8*beats*tiles
    assert r['adamw_words_verified']==3*8*beats*tiles
    assert (r['w_before_aw_beats']>0)==(order=='early')
    if beats>1:
        assert r['optimizer_clocks_per_8_words']==265


@pytest.mark.parametrize('mode',['range','read','write'])
def test_reject_and_drain(benches,tmp_path,mode):
    dest=tmp_path/'fault.json'
    subprocess.run([benches/'ring','normal','3','1','1',dest,'plain',mode],check=True)
    assert json.loads(dest.read_text())['pass']


def test_optimizer_extrema_and_bias_correction(benches):
    rand=random.Random(8373)
    vectors=[]
    expected=[]
    p1=p2=1<<30
    signed=lambda:rand.randrange(-2**31,2**31)
    clamp=lambda x:max(-2**31,min(2**31-1,x))
    for t in range(1,65):
        p1-=((p1+7)>>3)
        p2-=((p2+63)>>6)
        b1,b2=(1<<30)-p1,(1<<30)-p2
        for w,m,v,g in [(signed(),signed(),rand.randrange(2**31),signed()),
                        (0,65536,0,-2**31),(2**31-1,-2**31,0,0),
                        (0,65536,65536,32768),(0,65536,65536*20,32768)]:
            mn=m-(m>>3)+(g>>3)
            vn=clamp(v-(v>>6)+((g*g)>>22))
            mh=(abs(mn)<<30)//b1
            root=math.isqrt(((vn<<30)//b2)<<16)
            update=(mh<<12)//(root+1)
            wn=clamp(w-(w>>10)+(update if mn<0 else -update))
            vectors.append(' '.join(str(z&0xffffffff) for z in (w,m,v,g,b1,b2)))
            expected.append([z&0xffffffff for z in (wn,mn,vn)])
    output=subprocess.check_output([benches/'adam'],input='\n'.join(vectors)+'\n',text=True)
    assert [list(map(int,row.split())) for row in output.splitlines()]==expected


def test_byte_ledger_and_small_batch_sensitivity():
    spec=importlib.util.spec_from_file_location('b2_roof',D/'roofline_b2_model.py')
    roof=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(roof)
    for m in roof.MODELS:
        for batch in (24,48,96,192,384,4096):
            p=int(m[1]*1e6)
            r=roof.compute_model_metrics(*m,1024,batch)
            s=r['single']
            groups=math.ceil(batch/384)
            b=s['byte_ledger']
            assert b['weight_forward_read']==b['weight_rematerialization_read']==4*p*groups
            assert sum(v for k,v in b.items() if k.startswith('adam_'))==24*p
            assert s['total_bytes']==(16*groups+16)*p+8*m[2]*m[3]*batch
            assert r['per_replica']['byte_ledger']['adam_w_write']==4*p
            assert s['modeled_seconds']>=s['compute_only_seconds']+s['optimizer_compute_seconds']
    assert roof.compute_model_metrics(*roof.MODELS[-1],1024,24)['single']['required_GB_s_at_compute_rate']>12

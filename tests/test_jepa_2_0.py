"""Regression checks for the native panoramic JEPA experiment."""
import json
import math
import pytest
import torch
import torch.nn.functional as F
from experiments.jepa_2_0 import spherical_geometry as geo
from experiments.jepa_2_0.models_jepa2 import (
    EML_360_JEPA, Dense_360_JEPA_C, Encoder, FlatShiftAdamW, Projection,
    audit_jepa2_q8_24_envelope, compile_jepa2_slice_to_pure_eml_dag)
from experiments.jepa_2_0.panoramic_scenes import pair, render, trace
from experiments.jepa_2_0.train_and_benchmark_360repbench import ROOT, RESULTS, CONDITIONS, report


@pytest.fixture(scope='module',autouse=True)
def threads():
    before = torch.get_num_threads()
    torch.set_num_threads(16)
    yield
    torch.set_num_threads(before)


def test_chart_transport_rotations_and_jacobian():
    rng = torch.Generator().manual_seed(7)
    rays = geo.grid(19,38,torch.double).flatten(0,1)
    torch.testing.assert_close(geo.pi_inv(geo.pi(rays)),rays)
    a,b = [geo.rotation(rng,h,torch.double) for h in (True,False)]
    for r in (a,b):
        torch.testing.assert_close(r.T@r,torch.eye(3,dtype=torch.double))
        assert r.det().item()==pytest.approx(1)
    assert b.trace() >= 1
    dest = geo.transport(rays,a,b)
    torch.testing.assert_close(dest@b.T,rays@a.T)
    j = geo.jacobian(geo.pi(rays),a,b)
    keep = (geo.solid_angle(dest)>.2)&(geo.solid_angle(rays)>.2)
    ratio = geo.solid_angle(rays)/geo.solid_angle(dest)
    torch.testing.assert_close(j.det().abs()[keep],ratio[keep],atol=2e-6,rtol=2e-6)
    shape,area = geo.anisotropy(j)
    assert (shape>=0).all()
    torch.testing.assert_close(area,j.det().abs().log())


def test_seam_poles_targets_and_quadrature():
    field = torch.arange(24,dtype=torch.double).reshape(1,3,4,2)
    uv = torch.tensor([[[-1e-9,0.],[1e-9,0.],[1.,-.1],[0.,1.1]]],dtype=torch.double)
    z = geo.seam_bilinear(field,uv)
    torch.testing.assert_close(z[0,0],z[0,1])
    for i,row in ((2,0),(3,2)):
        torch.testing.assert_close(z[0,i],(field[0,row,0]+field[0,row,-1])/2)
    rays = geo.grid(3,4,torch.double).reshape(1,-1,3)
    torch.testing.assert_close(geo.aligned_target(field,rays),
                               F.layer_norm(field.reshape(1,-1,2),(2,)))
    loss = torch.arange(12,dtype=torch.double)[None,:].square()
    mask = loss%2==0
    w = geo.solid_angle(rays)
    expected = (loss[~mask]@w[~mask])/w[~mask].sum()+.5*(loss[mask]@w[mask])/w[mask].sum()
    torch.testing.assert_close(geo.weighted_loss(loss,mask,rays),expected)


def test_physical_scene_ground_truth():
    r = geo.rotation(torch.Generator().manual_seed(10))
    s,t = pair(14,torch.eye(3),r,32)
    assert s['image'].shape==(3,32,64) and t['image'].shape==(3,48,96)
    assert (s['patches']['instance'][:,[0,-1]]==4).any(0).all()
    assert (s['patches']['semantic'][[0,-1]]==3).any()
    for view in (s,t):
        assert (view['pixels']['depth']>0).all()
        normals = view['pixels']['normal']
        torch.testing.assert_close(normals.norm(dim=-1),torch.ones_like(normals[...,0]))
        assert not torch.equal(view['image'],view['degraded'])
    rays = geo.grid(8,16).reshape(-1,3)
    restored = geo.transport(rays,torch.eye(3),r)@r.T
    gt = torch.from_numpy(trace(14,restored.numpy())['depth']).float()
    torch.testing.assert_close(gt,s['patches']['depth'].flatten())


def test_visible_only_projection_and_dense_parameter_match():
    torch.manual_seed(6)
    model = EML_360_JEPA()
    dense = Dense_360_JEPA_C()
    assert sum(p.numel() for p in model.parameters())==sum(p.numel() for p in dense.parameters())
    x = torch.randn(1,3,16,32)
    ids = torch.arange(32)[::2][None]
    y = x.clone()
    y.reshape(1,3,16,8,4)[:,:,:,1::2] += 5
    torch.testing.assert_close(model.student(x,ids),model.student(y,ids))
    assert all(isinstance(p,Projection) for p in (model.student.patch,model.student.block.q,
               model.student.block.k,model.student.block.v,model.student.block.out,
               model.student.block.up,model.student.block.down,model.predictor.q))


@pytest.mark.parametrize('objective',['C','P'])
def test_loss_learns_with_b1_and_shifted_teacher(objective):
    torch.manual_seed(42)
    model = EML_360_JEPA(objective)
    rs = torch.eye(3)
    rt = geo.rotation(torch.Generator().manual_seed(99))
    data = [pair(i,rs,rt) for i in (42,43)]
    x,y = [torch.stack([p[k]['image'] for p in data]) for k in (0,1)]
    ids = torch.arange(32)[::2].expand(2,-1)
    opt = FlatShiftAdamW(model,2**-9)
    losses = []
    for _ in range(32):
        model.zero_grad(set_to_none=True)
        loss = model(x,y,rs.expand(2,-1,-1),rt.expand(2,-1,-1),ids)
        loss.backward()
        assert all(p.grad is None for p in model.teacher.parameters())
        assert model.student.patch.weights.grad.abs().sum()>0
        opt.step()
        old = model.teacher.pos.detach().clone()
        expected = old-(old-model.student.pos.detach())/256
        model.update_teacher()
        assert torch.equal(expected,model.teacher.pos)
        losses.append(loss.item())
    assert sum(losses[-4:])<sum(losses[:4])
    if objective=='P':
        assert model.center.abs().sum()>0


def test_checkpoint_dag_and_range():
    student = Encoder()
    student.load_state_dict(torch.load(RESULTS/'eml_360_jepa_c_student.pt',weights_only=True))
    model = EML_360_JEPA('P')
    model.student.load_state_dict(student.state_dict())
    sample = render(301,torch.eye(3))['image'][None]
    stats = audit_jepa2_q8_24_envelope(model,sample)
    assert 0 < stats['max_exp'] < 128 and stats['gate0_pole_violations']==0
    assert set(stats['layers'])=={name for name,m in model.named_modules() if isinstance(m,Projection)}
    proof = compile_jepa2_slice_to_pure_eml_dag(student.patch)
    assert proof['gates']>0 and proof['multiplications']==0 and proof['max_abs_err']<1e-12


def test_measured_benchmark_artifacts():
    data = json.loads((RESULTS/'jepa_2_0_360repbench_results.json').read_text())
    cfg,rows = data['config'],data['conditions']
    assert set(rows)==set(CONDITIONS)|{'Initialization'}
    assert cfg['threads']==16 and cfg['presentations']==cfg['batch']*cfg['steps']
    assert (ROOT/'JEPA_2_0_360_REPORT.md').read_text()==report(data)
    for name in CONDITIONS:
        r = rows[name]
        assert len(r['training']['loss_curve'])==cfg['steps']
        history = r['training']
        win = history['window']
        assert history['last_window']==pytest.approx(sum(history['loss_curve'][-win:])/win)
        assert history['first_window']==pytest.approx(sum(history['loss_curve'][:win])/win)
        assert sum(history['fixed_target_step_drops'])>0
        assert len(r['scene_errors'])==cfg['test_scenes'] and len(r['quintiles'])==5
        assert r['match_degrees']==pytest.approx(sum(r['scene_errors'])/cfg['test_scenes'],abs=1e-4)
        assert sum(q['sites'] for q in r['quintiles'])==128*cfg['test_scenes']
        assert 0<r['rotated_miou']<=100 and r['seam_sites']>0
        assert 0<=r['depth_delta1']<=1 and math.isfinite(r['psnr_db'])
        if name.startswith('EML'):
            a = r['audit']
            assert all(sum(a[k].values())==0 for k in ('datapath','ema','shiftadamw'))
            assert a['max_exp']<128 and a['dag']['max_abs_err']<1e-12
    assert all(g['ci95'][0]>0 for g in data['angular_gains'].values())


def test_rom_shift_add_is_bit_exact():
    from experiments.jepa_2_0.models_jepa2 import _ShiftROMInterpolation
    from experiments.eml_lm_scaling.optimizer import HardwareOptimizerEmulation
    rng = torch.Generator().manual_seed(101)
    w,g,m,v = torch.randn(4,128,generator=rng)
    opt = dict(lr=2**-9,k_wd=17,eps=2**-24)
    args = w,g,m,v.abs(),71,opt
    reference = HardwareOptimizerEmulation._update_torch(*args)
    with _ShiftROMInterpolation():
        actual = HardwareOptimizerEmulation._update_torch(*args)
    assert all(torch.equal(a,b) for a,b in zip(actual,reference))


def test_paper_matching_identity_and_pooled_query_count():
    from experiments.jepa_2_0.train_ray_alignment import paper_matching
    scores = paper_matching(Encoder(),[41,42],[torch.eye(3),torch.eye(3)])
    assert scores['queries']==4*128
    assert scores['area_weighted_median_degrees']<.05


def test_retrieval_auxiliary_uses_corresponding_ray_and_backpropagates():
    from experiments.jepa_2_0.train_ray_alignment import RayAlignedJEPA
    model = RayAlignedJEPA(None,4,True)
    rays = geo.grid(4,8).flatten(0,1)
    ids = torch.arange(0,32,2)[None]
    target = torch.eye(32)[None]
    context = target[:,::2].clone().requires_grad_(True)
    loss = torch.zeros(1,32)
    mask = loss.bool().scatter_(1,ids,True)
    good = model.training_objective(loss,mask,rays,context,target,ids)
    wrong = model.training_objective(loss,mask,rays,context.roll(1,1),target,ids)
    assert good < wrong
    wrong.backward()
    assert context.grad.abs().sum()>0


def test_vitl_adapter_can_be_folded_into_last_projection():
    from experiments.jepa_2_0.transfer_vitl import Adapter
    torch.manual_seed(31)
    weights = {'norms_block.3.weight':torch.randn(1024),'norms_block.3.bias':torch.randn(1024)}
    adapter = Adapter(weights)
    hidden = torch.randn(2,4,4096)
    residual = torch.randn(2,4,1024)
    def normalized(x):
        return F.layer_norm(x,(1024,),adapter.weight,adapter.bias,1e-6)
    torch.testing.assert_close(adapter((residual,hidden)),normalized(residual))
    with torch.no_grad():
        adapter.up.weight.normal_(std=.01)
        folded = adapter.up.weight@adapter.down.weight
        expected = normalized(residual+F.linear(hidden,folded))
        torch.testing.assert_close(adapter((residual,hidden)),expected)


def test_vitl_rotary_preserves_norm_and_zero_axes():
    from experiments.jepa_2_0.transfer_vitl import rotary
    x = torch.randn(2,16,8,64)
    angles = F.pad(torch.rand(2,1,8,20).repeat_interleave(2,-1),(20,4))
    y = rotary(x,angles)
    torch.testing.assert_close(y.norm(dim=-1),x.norm(dim=-1))
    assert torch.equal(x[...,:20],y[...,:20])
    assert torch.equal(x[...,-4:],y[...,-4:])


def test_vitl_paired_depth_and_matching():
    data = json.loads((RESULTS/'vitl_transfer.json').read_text())
    assert set(data['paired_ci95'])=={'591','592'}
    for seed,intervals in data['paired_ci95'].items():
        before = data['rows'][seed+' C']
        after = data['rows'][seed+' C + retrieval']
        assert len(before['training_loss'])==len(after['training_loss'])>0
        for row in (before,after):
            assert len(row['scene_delta'])==data['test']
            assert row['delta1_pct']==pytest.approx(sum(row['scene_delta'])/data['test'])
            assert row['rmse_m']**2==pytest.approx(sum(row['scene_mse'])/data['test'])
            assert row['mean_deg']==pytest.approx(sum(row['scene_error'])/data['test'])
        for lo,hi in intervals.values():
            assert math.isfinite(lo) and math.isfinite(hi) and lo<=hi


def test_photo_split_cost_and_correspondence():
    from experiments.jepa_2_0.photo_report import ARMS,read
    from experiments.jepa_2_0.real_panoramas import MANIFEST
    manifest = json.loads(MANIFEST.read_text())
    assert len(set(item['asset'] for item in manifest))==len(manifest)==72
    for group in ('indoor','outdoor'):
        for split,count in [('train',24),('test',12)]:
            assert sum(x['environment']==group and x['split']==split for x in manifest)==count
    for arm in ARMS:
        row = read(arm)
        assert len(row['scene_errors'])==24
        assert row['mean']==pytest.approx(sum(row['scene_errors'])/24)
        assert row['exposures']==len(row['loss'])*row['batch']==768
        assert row['total']['wall_s']>=row['loop']['wall_s']>0
        assert row['total']['peak_rss_mib']>0
    for arm in ('real','dense_retrieval','vit_c','vit_retrieval'):
        row = read('single_'+arm)
        assert row['available_cores']==1 and row['exposures']==64
        assert all(math.isfinite(x) for x in row['loss'])


def test_replayed_photographic_encoder():
    replay = json.loads((RESULTS/'lane_replay.json').read_text())
    encoder = Encoder()
    encoder.load_state_dict(torch.load(RESULTS/'photo_mixed.pt',weights_only=True))
    layers = {name:m for name,m in encoder.named_modules() if isinstance(m,Projection)}
    assert layers.keys()==replay['layers'].keys()
    for name,layer in layers.items():
        record = replay['layers'][name]
        assert record['terms']==128*layer.dout*(layer.din//2)*4
        assert record['cycles']==record['terms']+4
    assert replay['max_encoder_error']<1e-3
    assert replay['vendor']['dsp48e2']==0


def test_f2_projection_and_stimulus():
    data = json.loads((RESULTS/'f2_projection.json').read_text())
    lane = data['VERIFIED_CXXRTL']
    assert lane['part']=='xcvu47p-fsvh2892-2L-e'
    assert lane['projected_ms']==pytest.approx(lane['cycles']/250000)
    with (RESULTS/'photo_lane.hex').open() as vectors:
        assert sum(len(row)==25 for row in vectors)==sum(v['terms'] for v in lane['layers'].values())
    rows = data['CALIBRATED_F2_6XLARGE_BOARD_PROJECTION']
    assert {(r['batch']*r['steps'],r['lanes']) for r in rows}=={
        (n,l) for n in (768,84992) for l in (1,12,364)}
    for row in rows:
        assert row['seconds']==pytest.approx(sum(row['step_seconds'].values())*row['steps'])
        assert row['prorated_usd']==pytest.approx(row['seconds']*1.65/3600)

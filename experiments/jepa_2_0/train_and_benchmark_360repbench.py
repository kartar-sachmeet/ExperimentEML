"""Local, matched-exposure 360RepBench-EML. Invoke with python -m."""
import copy
import json
import math
from pathlib import Path
import time
import numpy as np
import torch
import torch.nn.functional as F
from torch.utils._python_dispatch import TorchDispatchMode

from .models_jepa2 import (EML_360_JEPA, EML_SharedRot_JEPA, EML_Vanilla_JEPA, Dense_360_JEPA_C,
                           FlatShiftAdamW, audit_jepa2_q8_24_envelope, compile_jepa2_slice_to_pure_eml_dag)
from .panoramic_scenes import render, render_image, CLASSES
from .spherical_geometry import grid, rotation, pi, transport, seam_bilinear, jacobian, anisotropy

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT/'results'
STEPS, BATCH, SEED = 240, 4, 591
HEIGHT = 16
PROBE_SCENES, TEST_SCENES = 64, 80
CONDITIONS = {'EML vanilla':(EML_Vanilla_JEPA,'C'), 'EML shared':(EML_SharedRot_JEPA,'C'),
              'EML cross C':(EML_360_JEPA,'C'), 'EML cross P':(EML_360_JEPA,'P'),
              'Dense cross C':(Dense_360_JEPA_C,'C')}


def manifest(seed=SEED):
    rng = torch.Generator().manual_seed(seed)
    batches = []
    for step in range(STEPS):
        examples = []
        for j in range(BATCH):
            seed = step*BATCH+j
            rs,rt = rotation(rng, bool(seed%2)),rotation(rng, bool((seed//2)%2))
            # Two diagonal quadrants, with a random periodic horizontal offset.
            row,col = torch.meshgrid(torch.arange(4),torch.arange(8),indexing='ij')
            mask = ((row//2 + ((col+torch.randint(8,(),generator=rng))%8)//4)%2
                    == torch.randint(2,(),generator=rng))
            examples.append((seed,rs,rt,mask.flatten().nonzero().flatten()))
        batches.append(examples)
    return batches


def train(model, batches):
    eye = torch.eye(3)
    lr = 2**-9
    opt = torch.optim.AdamW(model.parameters(),lr=lr) if model.dense else FlatShiftAdamW(model,lr)
    history, fixed_target_drops = [], []
    for step,examples in enumerate(batches):
        sample, high, frames_s, frames_t, visible = [],[],[],[],[]
        for seed,rs,rt,ids in examples:
            if model.frame_mode=='upright':
                rs=rt=eye
            elif model.frame_mode=='shared':
                rt=rs
            sample.append(render_image(seed,rs,HEIGHT))
            high.append(render_image(seed,rt,HEIGHT*3//2))
            frames_s.append(rs)
            frames_t.append(rt)
            visible.append(ids)
        model.zero_grad(set_to_none=True)
        args = tuple(torch.stack(x) for x in (sample,high,frames_s,frames_t,visible))
        measure = step%20==0
        if measure:
            model.eval()
            with torch.no_grad():
                before = model(*args).item()
            model.train()
            old_center = model.center.clone() if model.objective=='P' else None
        loss = model(*args)
        loss.backward()
        opt.step()
        if measure:
            model.eval()
            with torch.no_grad():
                if old_center is not None:
                    new_center = model.center.clone()
                    model.center.copy_(old_center)
                fixed_target_drops.append(before-model(*args).item())
                if old_center is not None:
                    model.center.copy_(new_center)
            model.train()
        model.update_teacher()
        history.append(loss.item())
    if not np.isfinite(history).all():
        raise ArithmeticError('nonfinite training objective')
    return dict(first_window=float(np.mean(history[:20])),last_window=float(np.mean(history[-20:])),
                window=20,loss_curve=history,fixed_target_step_drops=fixed_target_drops)


def build_suite(probe_start=10000,test_start=20000,probe_count=PROBE_SCENES,test_count=TEST_SCENES,
                rotation_seed=7103):
    rng = torch.Generator().manual_seed(rotation_seed)
    eye = torch.eye(3)
    probe = [render(probe_start+i,eye,32) for i in range(probe_count)]
    test = []
    for i in range(test_count):
        r = rotation(rng,haar=bool(i%2))
        test.append((render(test_start+i,eye,32),render(test_start+i,r,32),r))
    return probe,test


def design(features):
    return F.pad(features.double(),(0,1),value=1)


def ridge(x,y):
    x = design(x.flatten(0,-2))
    y = y.reshape(len(x),-1).double()
    return torch.linalg.solve(x.T@x+.01*torch.eye(x.shape[1]),x.T@y)


def neighbors(z,periodic):
    left,right = z.roll(1,-2),z.roll(-1,-2)
    if not periodic:
        left[...,0,:] = 0
        right[...,-1,:] = 0
    return torch.cat((left,z,right),-1)


def miou(pred,target):
    count = len(CLASSES)
    confusion = torch.bincount((target*count+pred).flatten(),minlength=count**2).reshape(count,count)
    intersection = confusion.diag()
    union = confusion.sum(0)+confusion.sum(1)-intersection
    return (intersection[union>0]/union[union>0]).mean().item()*100


@torch.no_grad()
def evaluate(encoder, suite):
    probe,test = suite
    upright,rotated,frames = zip(*test)
    def features(scenes, key='image'):
        images = torch.stack([s[key] for s in scenes])
        return torch.cat([encoder(batch) for batch in images.split(4)]).reshape(len(scenes),8,16,-1)
    def target(scenes,key):
        return torch.stack([s['patches'][key] for s in scenes])
    def colors(scenes):
        images = torch.stack([s['image'] for s in scenes])
        return F.unfold(images,4,stride=4).transpose(1,2).reshape(len(scenes),8,16,48)
    z,u,r = (features(s) for s in (probe,upright,rotated))
    y = F.one_hot(target(probe,'semantic'),len(CLASSES))
    weights = ridge(z,y)
    pred_u,pred_r = [(design(f)@weights).argmax(-1) for f in (u,r)]
    labels_u,labels_r = [target(s,'semantic') for s in (upright,rotated)]
    rays = grid(8,16).flatten(0,1)
    pole = rays[:,2].abs().reshape(8,16) > math.sin(math.radians(60))
    um,rm = miou(pred_u,labels_u),miou(pred_r,labels_r)
    out = dict(upright_miou=um,rotated_miou=rm,orientation_drop_pct=100*(um-rm)/um,
               tilted_miou=miou(pred_r[::2],labels_r[::2]),haar_miou=miou(pred_r[1::2],labels_r[1::2]),
               polar_miou=miou(pred_r[:,pole],labels_r[:,pole]))
    eye,frames = torch.eye(3),torch.stack(frames)
    expected = transport(rays,eye,frames)
    uf,rf = u.flatten(1,2),r.flatten(1,2)
    idx = (F.normalize(uf,dim=-1)@F.normalize(rf,dim=-1).transpose(1,2)).argmax(-1)
    errors = (rays[idx]*expected).sum(-1).clamp(-1,1).acos().rad2deg().mean(-1)
    cos = F.cosine_similarity(uf,seam_bilinear(r,pi(expected)),dim=-1).flatten()
    shape,_ = anisotropy(jacobian(pi(rays),eye,frames))
    bins = shape.flatten().argsort().tensor_split(5)
    out.update(match_degrees=errors.mean().item(),scene_errors=errors.tolist(),
               quintiles=[dict(mean_shape=shape.flatten()[i].mean().item(),cosine=cos[i].mean().item(),
                               sites=len(i)) for i in bins])
    seam = target(upright,'instance')==4
    # Require the same instance on both border columns in the evaluated scene.
    seam &= (seam[:,:,0].any(1)&seam[:,:,-1].any(1))[:,None,None]
    out['seam_sites'] = int(seam.sum())
    for wrap,name in [(False,'planar'),(True,'periodic')]:
        head = ridge(neighbors(z,wrap),y)
        seg = (design(neighbors(u,wrap))@head).argmax(-1)
        out[name+'_recall'] = (seg[seam]==labels_u[seam]).float().mean().item()*100
    dp = (design(r)@ridge(z,target(probe,'depth'))).squeeze(-1).clamp_min(.01)
    depth = target(rotated,'depth')
    restaur = ridge(features(probe,'degraded'),colors(probe))
    rgb_hat = (design(features(rotated,'degraded'))@restaur).clamp(0,1)
    out.update(depth_delta1=(torch.maximum(dp/depth,depth/dp)<1.25).double().mean().item(),
               depth_rmse=(dp-depth).square().mean().sqrt().item(),
               psnr_db=-10*(rgb_hat-colors(rotated)).square().mean().log10().item())
    return out


class CountProducts(TorchDispatchMode):
    def __init__(self):
        super().__init__()
        self.floating = self.integer = 0

    def __torch_dispatch__(self,func,types,args=(),kwargs=None):
        if func._schema.name in ('aten::mul','aten::mul_','aten::mm','aten::bmm','aten::addmm'):
            if args[0].is_floating_point():
                self.floating += 1
            else:
                self.integer += 1
        return func(*args,**(kwargs or {}))


def audit(model,sample):
    result = audit_jepa2_q8_24_envelope(model,sample)
    patch = F.unfold(sample,4,stride=4)[0,:,0]
    result['dag'] = compile_jepa2_slice_to_pure_eml_dag(model.student.patch,patch)
    def count(operation):
        counter = CountProducts()
        with torch.no_grad(),counter:
            operation()
        return dict(fp_product_ops=counter.floating,integer_product_ops=counter.integer)
    # Audit copies so diagnostic steps cannot change the evaluated checkpoint.
    m = copy.deepcopy(model)
    def core():
        ctx = m.student(sample)
        m.predictor(ctx+m.queries.flatten(2).transpose(1,2),ctx)
        if m.objective=='P':
            m.head(ctx)
    result['datapath'] = count(core)
    result['ema'] = count(m.update_teacher)
    opt = FlatShiftAdamW(m,2**-9)
    for p in opt.params:
        p.grad = torch.ones_like(p)
    result['shiftadamw'] = count(opt.step)
    if any(sum(result[k].values()) for k in ('datapath','ema','shiftadamw')):
        raise ArithmeticError(result)
    return result


def comparisons(rows):
    rng = np.random.default_rng(7105)
    draws = rng.integers(TEST_SCENES,size=(4000,TEST_SCENES))
    gains = {}
    for other in ('Initialization','EML vanilla','EML shared'):
        diff = np.array(rows[other]['scene_errors'])-np.array(rows['EML cross C']['scene_errors'])
        gains[other] = dict(mean_degrees=diff.mean(),ci95=np.quantile(diff[draws].mean(1),[.025,.975]).tolist())
    return gains


def report(data):
    cfg = data['config']
    lines = ['# Panoramic latent prediction with EML','',
             'ExperimentEML’s earlier JEPA predicts continuous robot state and force for MPC. Here a masked patch transformer predicts momentum-teacher features along physical viewing rays. Only its student encoder supplies downstream features. This local analytic benchmark uses newly trained compact encoders. The upstream study uses pretrained vision backbones and different datasets. [360-JEPA paper and project](https://deepcybo-physai.github.io/360-JEPA/)','',
             '## Architecture and equations','',
             'Equation 1 maps a student ray into the teacher frame by inverse teacher rotation after student rotation. Equation 2 converts longitude and latitude to ERP coordinates. Equation 3 wraps longitude, clamps latitude and layer-normalizes the bilinearly sampled teacher target. Equation 4 measures local ERP deformation via singular values of the chart Jacobian. Equation 5 averages by cosine latitude separately on masked and visible sites, with half weight on visible loss. Equation 6 uses mean absolute feature error. Equation 7 distils a centered, sharpened prototype distribution. Equation 8 bounds cross-view prediction disagreement by the sum of aligned target errors. The matching probe measures the bare encoder empirically.','',
             f"Training used seed {cfg['seed']}, {cfg['steps']} updates and {cfg['presentations']} unlabeled scene presentations per condition. Each {cfg['student_height']}-row student panorama has half of its patches visible in alternating quadrants. The {cfg['teacher_height']}-row teacher sees the complete view. The predictor cross-attends from learned site queries and visible residuals. Same-frame controls share architecture, initial EML weights, scenes, masks and exposure. The dense control uses dot-product attention and AdamW. EML projections expand signed exponential differences and attention uses absolute-distance energy with signed exponential value aggregation. Teacher updates subtract the parameter difference shifted by {cfg['ema_shift']} bits.",'',
             f"Frozen probes fit ridge regressions on {cfg['probe_scenes']} disjoint upright scenes and evaluate on {cfg['test_scenes']} new scenes with alternating tilted and Haar rotations. Segmentation uses patch-center labels. Polar mIoU uses rotated chart latitude. Both seam probes concatenate horizontal neighbors and differ only in boundary handling. Restoration predicts all clean patch pixels from degraded features. Depth and restoration use rotated test images.",'',
             '## Frozen readouts','',
             '| Condition | Trainable params | Loss first / last | Upright mIoU | Rotated mIoU | Drop % | Polar mIoU | Match deg | Seam recall planar / periodic % | Depth delta1 | RMSE m | PSNR dB |',
             '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for name,r in data['conditions'].items():
        tr = r.get('training')
        loss = f"{tr['first_window']:.3f} / {tr['last_window']:.3f}" if tr else 'untrained'
        lines.append(f"| {name} | {r['parameters']} | {loss} | {r['upright_miou']:.2f} | {r['rotated_miou']:.2f} | {r['orientation_drop_pct']:.2f} | {r['polar_miou']:.2f} | {r['match_degrees']:.2f} | {r['planar_recall']:.2f} / {r['periodic_recall']:.2f} | {r['depth_delta1']:.3f} | {r['depth_rmse']:.3f} | {r['psnr_db']:.2f} |")
    lines += ['', 'The first and last loss windows follow an evolving momentum teacher. On sampled updates the same batch, teacher and center were also scored just before and just after the optimizer step. The mean fixed-target loss reductions were measured as follows.', '']
    for name,r in data['conditions'].items():
        if 'training' in r:
            lines.append(f"- {name} averaged {np.mean(r['training']['fixed_target_step_drops']):.5f}.")
    cross,shared,dense = (data['conditions'][k] for k in ('EML cross C','EML shared','Dense cross C'))
    lines += ['', f"Against shared rotation, continuous cross-frame EML gained {cross['rotated_miou']-shared['rotated_miou']:.2f} rotated mIoU points and {cross['polar_miou']-shared['polar_miou']:.2f} polar mIoU points. The dense control reached {dense['rotated_miou']:.2f} rotated mIoU. The continuous EML model's periodic seam recall was {cross['periodic_recall']:.2f}% versus {cross['planar_recall']:.2f}% with planar padding."]
    lines += ['', '## Physical-ray matching and ERP deformation','',
              'The paired mean reduction in angular error for EML cross C uses scene-bootstrap confidence intervals conditional on the training seed. Positive values favor cross-frame training.','']
    for name,c in data['angular_gains'].items():
        lo,hi = c['ci95']
        lines.append(f"- Against {name}, {c['mean_degrees']:.2f} degrees ({lo:.2f} to {hi:.2f}).")
    lines += ['', 'Aligned feature cosine by increasing log singular-value ratio. Column headings give mean log ratio within each quintile.','']
    qs = data['conditions']['EML cross C']['quintiles']
    lines += ['| Condition | '+' | '.join(f"{q['mean_shape']:.2f}" for q in qs)+' |','|---|---:|---:|---:|---:|---:|']
    for name,r in data['conditions'].items():
        lines.append('| '+name+' | '+' | '.join(f"{q['cosine']:.3f}" for q in r['quintiles'])+' |')
    lines += ['', '## Silicon audit','',
              'The table reports observed Mode-2 exponential peaks on the sample, pole violations, scalar projection DAG error against fp64, and dispatched floating product operators for the core, EMA and optimizer. The optimizer computes each ROM slope interpolation product with conditional integer shifts and additions. Geometry, loss, probe fitting and automatic differentiation fall outside the core count. This is a software audit.','',
              '| Condition | Layers | Peak exp | Poles | DAG gates | Absolute error | Core / EMA / optimizer products | Integer optimizer product ops |',
              '|---|---:|---:|---:|---:|---:|---:|---:|']
    for name,r in data['conditions'].items():
        if 'audit' in r:
            a = r['audit']
            counts = ' / '.join(str(a[k]['fp_product_ops']) for k in ('datapath','ema','shiftadamw'))
            lines.append(f"| {name} | {len(a['layers'])} | {a['max_exp']:.3f} | {a['gate0_pole_violations']} | {a['dag']['gates']} | {a['dag']['max_abs_err']:.2e} | {counts} | {a['shiftadamw']['integer_product_ops']} |")
    return '\n'.join(lines)+'\n'


def main():
    torch.set_num_threads(16)
    start = time.monotonic()
    RESULTS.mkdir(exist_ok=True)
    suite,batches = build_suite(),manifest()
    rows = {}
    for name,(cls,obj) in CONDITIONS.items():
        torch.manual_seed(SEED)
        m = cls(obj)
        params = sum(p.numel() for p in m.parameters() if p.requires_grad)
        if not rows:
            rows['Initialization'] = dict(parameters=params,**evaluate(m.student.eval(),suite))
        print('Training',name,flush=True)
        m.train()
        history = train(m,batches)
        sample = render(20000,torch.eye(3),HEIGHT)['image'][None]
        hardware = {} if m.dense else {'audit':audit(m,sample)}
        student = m.student.eval().requires_grad_(False)
        del m
        metrics = evaluate(student,suite)
        rows[name] = dict(parameters=params,training=history,**hardware,**metrics)
        if name=='EML cross C':
            torch.save(student.state_dict(),RESULTS/'eml_360_jepa_c_student.pt')
        print(name,history['first_window'],history['last_window'],metrics['match_degrees'],flush=True)
    data = dict(config=dict(seed=SEED,steps=STEPS,batch=BATCH,presentations=BATCH*STEPS,
                            student_height=HEIGHT,teacher_height=HEIGHT*3//2,ema_shift=8,
                            probe_scenes=PROBE_SCENES,test_scenes=TEST_SCENES,threads=torch.get_num_threads()),
                conditions=rows,angular_gains=comparisons(rows),elapsed_seconds=time.monotonic()-start)
    markdown = report(data)
    (RESULTS/'jepa_2_0_360repbench_results.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
    (ROOT/'JEPA_2_0_360_REPORT.md').write_text(markdown)
    print(data['angular_gains'],flush=True)


if __name__=='__main__':
    main()

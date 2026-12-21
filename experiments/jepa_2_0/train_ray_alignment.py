"""Select a training-only change on independent scenes and compare with Table 2."""
import json
import numpy as np
import torch
import torch.nn.functional as F
from .models_jepa2 import EML_360_JEPA, Encoder, select
from .panoramic_scenes import render_image
from .spherical_geometry import grid, rotation, solid_angle
from .train_and_benchmark_360repbench import (
    ROOT, RESULTS, SEED, train, manifest, build_suite, evaluate, audit)

# Each change is also evaluated on its own. Integers specify dyadic shifts.
CANDIDATES = {'Baseline':(None,0), 'Aligned half':(1,0), 'Aligned full':(0,0),
              'Small position':(None,4), 'Small position + aligned half':(1,4),
              'Ray retrieval':(None,0,True), 'Small position + ray retrieval':(None,4,True)}


class RayAlignedJEPA(EML_360_JEPA):
    def __init__(self,align_shift,pos_shift,retrieval=False):
        super().__init__()
        self.align_shift = align_shift
        self.retrieval = retrieval
        with torch.no_grad():
            self.student.pos.div_(2**pos_shift)
            self.teacher.pos.copy_(self.student.pos)

    def training_objective(self,loss,mask,rays,context,target,ids):
        base = super().training_objective(loss,mask,rays,context,target,ids)
        weights = solid_angle(rays)[ids]
        if self.retrieval:
            # Each positive is a teacher feature at the same transported ray.
            # Exclude very close negatives inside the same coarse patch footprint.
            near = (rays[ids] @ rays.T) > .93
            near.scatter_(-1,ids[...,None],False)
            scores = F.normalize(context,dim=-1) @ F.normalize(target,dim=-1).transpose(1,2)
            scores = (scores/.10).masked_fill(near,-torch.inf)
            nll = -scores.log_softmax(-1).gather(-1,ids[...,None]).squeeze(-1)
            direct = ((nll*weights).sum(-1)/weights.sum(-1)).mean()
            return base+torch.ldexp(direct,torch.tensor(-1))
        if self.align_shift is None:
            return base
        normalized = F.layer_norm(context,(context.shape[-1],))
        distances = (normalized-select(target,ids)).abs().mean(-1)
        direct = ((distances*weights).sum(-1)/weights.sum(-1)).mean()
        return base+torch.ldexp(direct,torch.tensor(-self.align_shift))


def fit(name,seed):
    torch.manual_seed(seed)
    model = RayAlignedJEPA(*CANDIDATES[name])
    history = train(model,manifest(seed))
    sample = render_image(31001,torch.eye(3),16)[None]
    proof = audit(model,sample)
    return model.student.eval().requires_grad_(False),history,proof


@torch.no_grad()
def paper_matching(encoder,scene_seeds,frames):
    """Rotated-to-upright matching. Pool solid angle over scenes, frames and rays."""
    rays = grid(8,16).flatten(0,1)
    frames = torch.stack(frames)
    world = rays @ frames.transpose(1,2)
    errors = []
    for seed in scene_seeds:
        u = F.normalize(encoder(render_image(seed,torch.eye(3),32)[None]),dim=-1)
        images = torch.stack([render_image(seed,r,32) for r in frames])
        z = F.normalize(torch.cat([encoder(x) for x in images.split(4)]),dim=-1)
        ids = (z@u.transpose(1,2)).argmax(-1)
        errors.append((rays[ids]*world).sum(-1).clamp(-1,1).acos().rad2deg())
    err = torch.stack(errors)
    weights = solid_angle(rays).expand_as(err).flatten()
    sorted_errors,indices = err.flatten().sort()
    median = sorted_errors[torch.searchsorted(weights[indices].cumsum(0),weights.sum()/2)]
    return dict(area_weighted_median_degrees=median.item(),queries=err.numel())


def paired_summary(before,after):
    diff = np.array(before['scene_errors'])-np.array(after['scene_errors'])
    rng = np.random.default_rng(3709)
    draws = rng.choice(diff,size=(4000,len(diff))).mean(1)
    return dict(mean_degrees=diff.mean(),ci95=np.quantile(draws,[.025,.975]).tolist())


def summarize(data):
    chosen = data['selected']
    lines = ['# Direct alignment of visible panorama features','',
             'The training ablation adds a cosine-latitude-weighted L1 loss between layer-normalized visible student features and the transported teacher features. A separate ablation reduces the initial scale of learned ERP positions by a factor of sixteen. Position embeddings remain trainable. A retrieval variant contrasts each visible feature with teacher targets from other directions in the same panorama, excluding close neighbors. The contrastive objective runs only during training. Every variant has the same bare encoder, predictor, optimizer and exposure.','',
             '## Validation selection','',
             'Among conditions meeting the baseline rotated mIoU, selection minimizes mean ray-matching error. All candidates use the original training seed and identical scenes, masks and rotations. Validation scenes differ from the original benchmark and from the confirmation set.','',
             '| Training condition | Rotated mIoU | Mean error (degrees) |','|---|---:|---:|']
    for k,r in data['validation'].items():
        lines.append(f"| {k} | {r['rotated_miou']:.2f} | {r['match_degrees']:.2f} |")
    lines += ['',f'**{chosen}** qualified with the lowest validation error.','',
              '## Fresh-scene confirmation','',
              '| Training seed and condition | Upright mIoU | Rotated mIoU | Polar mIoU | Orientation drop % | Mean error (degrees) | Area-weighted median (degrees) | Depth delta1 % |',
              '|---|---:|---:|---:|---:|---:|---:|---:|']
    for seed,pair in data['confirmation'].items():
        for k,r in pair['conditions'].items():
            lines.append(f"| {seed}, {k} | {r['upright_miou']:.2f} | {r['rotated_miou']:.2f} | {r['polar_miou']:.2f} | {r['orientation_drop_pct']:.2f} | {r['match_degrees']:.2f} | {r['paper_matching']['area_weighted_median_degrees']:.2f} | {100*r['depth_delta1']:.2f} |")
    lines += ['', 'Paired reductions in mean error use scene-bootstrap intervals conditional on each training seed.','']
    for seed,pair in data['confirmation'].items():
        ci = pair['gain']['ci95']
        lines.append(f"- Seed {seed} reduced error by {pair['gain']['mean_degrees']:.2f} degrees (95% interval {ci[0]:.2f} to {ci[1]:.2f}).")
    lines += ['', '## Comparison with the paper','',
              '| Published continuous cross-frame condition | Upright mIoU | Rotated mIoU | Polar mIoU | Orientation drop % | Area-weighted median (degrees) | Depth delta1 % |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for name,row in data['published_table_2'].items():
        lines.append('| '+name+' | '+' | '.join(f'{v:.2f}' for v in row.values())+' |')
    lines += ['', f"The deployed local student has {data['student_parameters']:,} parameters. Its parameter count and inference graph are identical across the tested training variants. The paper lists a 304.68-million-parameter V-JEPA backbone. Neither this comparison nor the software operator count measures board-level energy or throughput.", '', 'Table 2 uses pretrained ViT-L backbones adapted on 84,992 panoramic presentations. Local training starts from random weights and uses 960 analytic panorama presentations. For the paper-style correspondence statistic we match rotated queries to upright features under sixteen fixed Haar rotations and take the pooled solid-angle-weighted median. The original local mean uses upright queries against a mix of tilted and Haar views. The paper uses different images, a different patch grid and 3,055,616 correspondence queries. Its polar segmentation selects equator-to-pole transitions. Local polar segmentation includes all rotated polar patches. Absolute scores describe their respective benchmarks. A claim of improvement on the published task requires an evaluation on its images and splits. [360-JEPA, Table 2 and benchmark protocols](https://deepcybo-physai.github.io/360-JEPA/)']
    return '\n'.join(lines)+'\n'


def main():
    torch.set_num_threads(16)
    val = build_suite(30000,31000,48,40,9711)
    test = build_suite(40000,41000,64,80,9712)
    baseline = Encoder()
    baseline.load_state_dict(torch.load(RESULTS/'eml_360_jepa_c_student.pt',weights_only=True))
    baseline.eval().requires_grad_(False)
    students = {'Baseline':baseline}
    validation,training = {},{}
    for name in CANDIDATES:
        if name!='Baseline':
            students[name],history,proof = fit(name,SEED)
            training[name] = dict(history=history,audit=proof)
        validation[name] = evaluate(students[name],val)
        print('Validation',name,validation[name]['match_degrees'],flush=True)
    eligible = [k for k,r in validation.items() if r['rotated_miou']>=validation['Baseline']['rotated_miou']]
    best = min(eligible,key=lambda k:validation[k]['match_degrees'])
    print('Selected',best,flush=True)
    torch.save(students[best].state_dict(),RESULTS/'selected_ray_alignment_student.pt')
    rng = torch.Generator().manual_seed(731)
    frames = [rotation(rng) for _ in range(16)]
    confirmation = {}
    for seed in (SEED,SEED+1):
        conditions = {}
        for name in dict.fromkeys(('Baseline',best)):
            if seed==SEED:
                student = students[name]
            else:
                student,history,proof = fit(name,seed)
                training[f'{seed} {name}'] = dict(history=history,audit=proof)
            row = evaluate(student,test)
            row['paper_matching'] = paper_matching(student,range(41000,41024),frames)
            conditions[name] = row
        confirmation[seed] = dict(conditions=conditions,gain=paired_summary(conditions['Baseline'],conditions[best]))
        print('Confirmation',seed,confirmation[seed]['gain'],flush=True)
    metrics = ('upright','rotated','polar','drop_pct','median_degrees','depth_delta1_pct')
    paper = {k:dict(zip(metrics,v,strict=True)) for k,v in
             [('V-JEPA 2.1-L',(48.18,46.69,38.65,3.09,19.47,74.40)),
              ('DINOv3-L',(51.60,50.04,45.36,3.02,26.99,78.19))]}
    data = dict(validation=validation,training=training,selected=best,confirmation=confirmation,
                published_table_2=paper,student_parameters=sum(p.numel() for p in baseline.parameters()))
    (RESULTS/'ray_alignment_comparison.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
    (ROOT/'RAY_ALIGNMENT_COMPARISON.md').write_text(summarize(data))


if __name__=='__main__':
    main()

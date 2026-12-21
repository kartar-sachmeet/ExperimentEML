"""Paired V-JEPA 2.1 ViT-L image-branch adaptation on analytic panoramas."""
import copy
import json
import torch
import numpy as np
from torch import nn
import torch.nn.functional as F

from .fetch_backbone import load
from .panoramic_scenes import render_image, trace
from .spherical_geometry import grid, rotation, transport, solid_angle, aligned_target, weighted_loss
from .train_and_benchmark_360repbench import ROOT, RESULTS, miou

TRAIN = 96
PROBE = 40
TEST = 48


def rotary(z,angles):
    a,b = z.unflatten(-1,(-1,2)).unbind(-1)
    rotated = torch.stack((-b,a),-1).flatten(-2)
    return z*angles.cos()+rotated*angles.sin()


@torch.no_grad()
def backbone(w,images,ids=None):
    """Meta image mode. Cache the final block residual and input to its fc2."""
    def project(name,x):
        return F.linear(x,w[name+'.weight'],w[name+'.bias'])
    def norm(name,x):
        return F.layer_norm(x,(1024,),w[name+'.weight'],w[name+'.bias'],1e-6)
    mean = images.new_tensor([.485,.456,.406])[:,None,None]
    std = images.new_tensor([.229,.224,.225])[:,None,None]
    patches = F.conv2d((images-mean)/std,w['patch_embed_img.proj.weight'].squeeze(2),
                       w['patch_embed_img.proj.bias'],stride=16)
    batch,_,h,width = patches.shape
    x = patches.flatten(2).transpose(1,2)+w['img_mod_embed']
    if ids is None:
        ids = torch.arange(h*width).expand(batch,-1)
    else:
        x = x.gather(1,ids[...,None].expand(-1,-1,1024))
    frequencies = (10000**(-torch.arange(10)/10)).repeat_interleave(2)
    y = (ids//width)*15/(h-1)
    col = (ids%width)*15/(width-1)
    angles = F.pad(torch.cat((y[...,None]*frequencies,col[...,None]*frequencies),-1),(20,4))[:,None]
    for i in range(24):
        prefix = f'blocks.{i}.'
        qkv = project(prefix+'attn.qkv',norm(prefix+'norm1',x))
        q,k,v = qkv.unflatten(-1,(3,16,64)).permute(2,0,3,1,4)
        a = F.scaled_dot_product_attention(rotary(q,angles),rotary(k,angles),v)
        x = x+project(prefix+'attn.proj',a.transpose(1,2).flatten(2))
        hidden = F.gelu(project(prefix+'mlp.fc1',norm(prefix+'norm2',x)))
        x = x+project(prefix+'mlp.fc2',hidden)
    return x,hidden


class Adapter(nn.Module):
    def __init__(self,w):
        super().__init__()
        self.down = nn.Linear(4096,16,bias=False)
        self.up = nn.Linear(16,1024,bias=False)
        nn.init.zeros_(self.up.weight)
        for key in ('weight','bias'):
            self.register_buffer(key,w['norms_block.3.'+key].clone())

    def forward(self,cache):
        residual,hidden = cache
        x = residual+self.up(self.down(hidden))
        return F.layer_norm(x,(1024,),self.weight,self.bias,1e-6)


def prepare(w):
    rng = torch.Generator().manual_seed(871)
    eye = torch.eye(3)
    def encode(start,frames,height,ids=None):
        outputs = []
        for j in range(0,len(frames),8):
            images = torch.stack([render_image(start+j+i,r,height) for i,r in enumerate(frames[j:j+8])])
            outputs.append(backbone(w,images,None if ids is None else ids[j:j+8]))
        return tuple(torch.cat(group) for group in zip(*outputs))
    rs,rt = [torch.stack([rotation(rng) for _ in range(TRAIN)]) for _ in range(2)]
    row,col = torch.meshgrid(torch.arange(4),torch.arange(8),indexing='ij')
    offsets = torch.randint(8,(TRAIN,1,1),generator=rng)
    mask = (row//2+((col+offsets)%8)//4)%2==0
    ids = mask.flatten(1).nonzero()[:,1].reshape(TRAIN,16)
    student = encode(50000,rs,64,ids)
    teacher = encode(50000,rt,96)
    coords = transport(grid(4,8).flatten(0,1),rs,rt)
    print('Training features ready',flush=True)
    frames = torch.stack([rotation(rng) for _ in range(TEST)])
    upright = encode(51000,[eye]*(PROBE+TEST),128)
    rotated = encode(51000+PROBE,frames,128)
    rays = grid(8,16).flatten(0,1)
    world = rays@frames.transpose(1,2)
    scenes = [trace(51000+i,r.numpy()) for i,r in enumerate([rays]*PROBE+list(world))]
    labels = {k:torch.from_numpy(np.stack([s[k] for s in scenes])) for k in ('depth','semantic')}
    return (student,teacher,coords,ids,mask.flatten(1)),(upright,rotated,world,labels)


def subset(cache,idx):
    return tuple(x[idx] for x in cache)


def adapt(w,training,retrieval,seed):
    torch.manual_seed(seed)
    student,teacher,coords,ids,mask = training
    online = Adapter(w)
    ema = copy.deepcopy(online).requires_grad_(False)
    queries = nn.Parameter(torch.randn(1,32,128)*.02)
    reduce = nn.Linear(1024,128)
    block = nn.TransformerEncoderLayer(128,4,256,dropout=0,batch_first=True)
    expand = nn.Linear(128,1024)
    params = [queries]+list(nn.ModuleList([online,reduce,block,expand]).parameters())
    online.training_parameter_count = sum(p.numel() for p in params)
    opt = torch.optim.AdamW(params,lr=.001)
    rays = grid(4,8).flatten(0,1)
    history = []
    for epoch in range(8):
        for idx in torch.randperm(len(ids)).split(8):
            visible = ids[idx]
            x = online(subset(student,idx))
            t = ema(subset(teacher,idx)).reshape(len(idx),6,12,1024)
            target = aligned_target(t,coords[idx])
            tokens = queries.expand(len(idx),-1,-1).scatter_add(1,visible[...,None].expand(-1,-1,128),reduce(x))
            pred = expand(block(tokens))
            loss = weighted_loss((pred-target).abs().mean(-1),mask[idx],rays)
            if retrieval:
                close = (rays[visible]@rays.T)>.93
                close.scatter_(-1,visible[...,None],False)
                scores = F.normalize(x,dim=-1)@F.normalize(target,dim=-1).transpose(1,2)
                logits = (scores/.10).masked_fill(close,-torch.inf)
                nll = -logits.log_softmax(-1).gather(-1,visible[...,None]).squeeze(-1)
                weights = solid_angle(rays)[visible]
                loss = loss+.5*((nll*weights).sum(-1)/weights.sum(-1)).mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
            with torch.no_grad():
                for a,b in zip(ema.parameters(),online.parameters()):
                    a.lerp_(b,1/256)
            history.append(loss.item())
    return online,history


@torch.no_grad()
def evaluate(model,suite):
    upright,rotated,world,labels = suite
    z = model(upright)
    probe,u = z[:PROBE],z[PROBE:]
    r = model(rotated)
    ids = (F.normalize(r,dim=-1)@F.normalize(u,dim=-1).transpose(1,2)).argmax(-1)
    rays = grid(8,16).flatten(0,1)
    err = (rays[ids]*world).sum(-1).clamp(-1,1).acos().rad2deg()
    angles,order = err.flatten().sort()
    mass = solid_angle(rays).expand_as(err).flatten()[order].cumsum(0)
    median = angles[torch.searchsorted(mass,mass[-1]/2)]
    x = probe.double().flatten(0,1)
    y = r.double()
    center = x.mean(0)
    x,y = x-center,y-center
    targets = torch.cat((labels['depth'][:PROBE,None].transpose(1,2),
                         F.one_hot(labels['semantic'][:PROBE],6)),dim=-1).flatten(0,1)
    gram = x.T@x
    beta = torch.linalg.solve(gram+torch.eye(1024)*gram.trace()/1024*.1,x.T@(targets-targets.mean(0)))
    pred = y@beta+targets.mean(0)
    depth = labels['depth'][PROBE:]
    estimate = pred[...,0].clamp_min(.01)
    delta = (torch.maximum(estimate/depth,depth/estimate)<1.25).double().mean(1)*100
    mse = (estimate-depth).square().mean(1)
    return dict(median_deg=median.item(),mean_deg=err.mean().item(),delta1_pct=delta.mean().item(),
                rmse_m=mse.mean().sqrt().item(),rotated_miou=miou(pred[...,1:].argmax(-1),labels['semantic'][PROBE:]),
                scene_delta=delta.tolist(),scene_mse=mse.tolist(),scene_error=err.mean(1).tolist())


def main():
    torch.set_num_threads(16)
    w = load()
    training,suite = prepare(w)
    rows = {'Frozen':evaluate(Adapter(w),suite)}
    print('Frozen',rows['Frozen']['median_deg'],flush=True)
    intervals = {}
    for seed in (591,592):
        for retrieval,name in ((False,'C'),(True,'C + retrieval')):
            model,history = adapt(w,training,retrieval,seed)
            key = f'{seed} {name}'
            rows[key] = evaluate(model,suite)
            rows[key]['training_loss'] = history
            print(key,rows[key]['median_deg'],rows[key]['delta1_pct'],flush=True)
            if retrieval:
                torch.save(model.state_dict(),RESULTS/f'vitl_retrieval_{seed}.pt')
        rng = np.random.default_rng(919)
        draws = rng.integers(TEST,size=(4000,TEST))
        intervals[seed] = {}
        for metric in ('scene_delta','scene_error','scene_mse'):
            def scores(name):
                values = np.array(rows[f'{seed} {name}'][metric])[draws].mean(1)
                return np.sqrt(values) if metric=='scene_mse' else values
            intervals[seed][metric] = np.quantile(scores('C + retrieval')-scores('C'),[.025,.975]).tolist()
    result = dict(rows=rows,paired_ci95=intervals,train=TRAIN,probe=PROBE,test=TEST)
    (RESULTS/'vitl_transfer.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    lines = ['# Matched retrieval transfer to V-JEPA 2.1 ViT-L','',
             'Both arms start from the official EMA image encoder. The frozen prefix runs once per view. Each arm learns a rank-16 update to the last MLP output matrix and a masked transformer predictor. The paired runs share initialization, order, quadrant masks and teacher updates. Only the retrieval arm adds the visible-ray contrastive loss at half weight. The native backbone uses rotary positions. The small EML position initialization has no counterpart here.','',
             f'Each seed uses eight passes over {TRAIN} fixed scene pairs at 64 x 128 and 96 x 192. An upright linear ridge probe fits {PROBE} separate scenes. Evaluation uses {TEST} held-out panoramas at 128 x 256 with one Haar view each. Matching queries the upright view from each rotated patch. The median weights by solid angle. Depth uses exact ray hits, including the courtyard sky dome. The two seeds share test scenes. This local CPU adaptation uses dense AdamW and synthetic data. The paper uses full adaptation and different datasets.','',
             '| Arm | Median deg | Mean deg | Depth delta1 % | RMSE m | Rotated mIoU |',
             '|---|---:|---:|---:|---:|---:|']
    for key,r in rows.items():
        lines.append(f"| {key} | {r['median_deg']:.3f} | {r['mean_deg']:.3f} | {r['delta1_pct']:.3f} | {r['rmse_m']:.3f} | {r['rotated_miou']:.3f} |")
    lines += ['', 'Paired 95% scene-bootstrap intervals for retrieval minus C, conditional on each training seed. Positive delta1 changes and negative error changes favor retrieval.','']
    for seed,metrics in intervals.items():
        for name,ci in metrics.items():
            unit = {'scene_delta':'delta1 points','scene_mse':'RMSE meters','scene_error':'mean degrees'}[name]
            lines.append(f'- {seed} {unit} from {ci[0]:+.3f} to {ci[1]:+.3f}')
    lines += ['', '[Official pretrained weights and architecture](https://github.com/facebookresearch/vjepa2) and [360-JEPA protocol](https://deepcybo-physai.github.io/360-JEPA/).']
    (ROOT/'VITL_TRANSFER.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    main()

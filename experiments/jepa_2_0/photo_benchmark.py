"""Matched real-image comparisons. Run each arm in a fresh process for RSS."""
import json
import resource
import sys
import os
import time
import torch
import torch.nn.functional as F
from .real_panoramas import MANIFEST, DATA
from .spherical_geometry import grid, pi, seam_bilinear, rotation, solid_angle, transport
from .train_ray_alignment import RayAlignedJEPA
from .models_jepa2 import FlatShiftAdamW, Dense_360_JEPA_C
from .panoramic_scenes import render_image
from .train_and_benchmark_360repbench import RESULTS
from . import transfer_vitl as vit

SEED = 829
BATCH = 4
PAIRS = 96


def photos(split):
    items = json.loads(MANIFEST.read_text())
    return torch.stack([torch.frombuffer(bytearray((DATA/(item['asset']+'.rgb')).read_bytes()),
                        dtype=torch.uint8).reshape(256,512,3) for item in items if item['split']==split]).float()/255


def view(images,frames,h):
    rays = grid(h,2*h).flatten(0,1)
    uv = pi(rays@frames.transpose(1,2))
    return seam_bilinear(images,uv).reshape(len(images),h,2*h,3).permute(0,3,1,2).contiguous()


def pairs(h,source):
    rng = torch.Generator().manual_seed(SEED)
    images = photos('train')
    rs,rt = [torch.stack([rotation(rng) for _ in range(PAIRS)]) for _ in range(2)]
    row,col = torch.meshgrid(torch.arange(4),torch.arange(8),indexing='ij')
    mask = (row//2+((col+torch.randint(8,(PAIRS,1,1),generator=rng))%8)//4)%2==0
    ids = mask.flatten(1).nonzero()[:,1].reshape(PAIRS,16)
    def views(frames,height):
        output = []
        for i in range(0,PAIRS,BATCH):
            group = frames[i:i+BATCH]
            first = i%len(images)
            if source=='synthetic' or (source=='mixed' and i>=len(images)):
                output.extend(render_image(60000+i+j,r,height) for j,r in enumerate(group))
            else:
                output.extend(view(images[first:first+BATCH],group,height))
        return torch.stack(output)
    return views(rs,h),views(rt,h*3//2),rs,rt,ids,mask.flatten(1)


class DenseRetrieval(RayAlignedJEPA):
    dense = True


def compact(name,data):
    if name=='dense':
        model = Dense_360_JEPA_C()
    elif name=='dense_retrieval':
        model = DenseRetrieval(None,4,True)
    elif name=='eml_c':
        model = RayAlignedJEPA(None,0)
    else:
        model = RayAlignedJEPA(None,4,True)
    opt = torch.optim.AdamW(model.parameters(),lr=2**-9) if model.dense else FlatShiftAdamW(model,2**-9)
    losses = []
    for _ in range(8):
        for idx in torch.randperm(len(data[0])).split(BATCH):
            model.zero_grad(set_to_none=True)
            loss = model(*(x[idx] for x in data[:5]))
            loss.backward()
            opt.step()
            model.update_teacher()
            losses.append(loss.item())
    return model.student,losses,sum(p.numel() for p in model.parameters() if p.requires_grad)


@torch.no_grad()
def score(encode,h):
    images = photos('test')
    rng = torch.Generator().manual_seed(330)
    frames = torch.stack([rotation(rng) for _ in range(len(images))])
    rays = grid(8,16).flatten(0,1)
    errors = []
    for i in range(0,len(images),BATCH):
        x = images[i:i+BATCH]
        r = frames[i:i+BATCH]
        u = encode(view(x,torch.eye(3).expand(len(x),3,3),h))
        z = encode(view(x,r,h))
        match = (F.normalize(z,dim=-1)@F.normalize(u,dim=-1).transpose(1,2)).argmax(-1)
        world = rays@r.transpose(1,2)
        errors.append((rays[match]*world).sum(-1).clamp(-1,1).acos().rad2deg())
    errors = torch.cat(errors)
    angles,idx = errors.flatten().sort()
    mass = solid_angle(rays).expand_as(errors).flatten()[idx].cumsum(0)
    median = angles[torch.searchsorted(mass,mass[-1]/2)]
    return dict(median=median.item(),mean=errors.mean().item(),scene_errors=errors.mean(1).tolist())


def clock():
    return time.monotonic(),time.process_time()


def measure(start):
    wall,cpu = clock()
    return dict(wall_s=wall-start[0],cpu_s=cpu-start[1],
                peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)


def main(name):
    torch.set_num_threads(16)
    cores = len(os.sched_getaffinity(0))
    torch.manual_seed(SEED)
    large = name.startswith('vit')
    height = 64 if large else 16
    start = clock()
    data = pairs(height,name)
    if cores==1:
        data = tuple(a[:8] for a in data)
    if large:
        w = vit.load()
        def cache(x,ids=None):
            chunks = [vit.backbone(w,x[i:i+8],None if ids is None else ids[i:i+8]) for i in range(0,len(x),8)]
            return tuple(torch.cat(parts) for parts in zip(*chunks))
        x,y,rs,rt,ids,mask = data
        coords = transport(grid(4,8).flatten(0,1),rs,rt)
        training = cache(x,ids),cache(y),coords,ids,mask
    prep = measure(start)
    loop = clock()
    if large:
        model,losses = vit.adapt(w,training,name=='vit_retrieval',SEED)
        params = model.training_parameter_count
        def encode(image):
            return model(vit.backbone(w,image))
    else:
        model,losses,params = compact(name,data)
        encode = model
    stats = measure(loop)
    total = measure(start)
    model.eval()
    print(name,stats,flush=True)
    results = score(encode,height*2) if cores>1 else {}
    results.update(name=name,prepare=prep,loop=stats,total=total,loss=losses,
                   trainable=params,exposures=len(data[0])*8,batch=8 if large else BATCH,
                   encoder_parameters=sum(v.numel() for v in w.values()) if large else sum(p.numel() for p in model.parameters()))
    results['available_cores'] = cores
    if cores==1:
        name = 'single_'+name
    if name in ('real','mixed','vit_retrieval'):
        torch.save(model.state_dict(),RESULTS/f'photo_{name}.pt')
    (RESULTS/f'photo_{name}.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
    print(name,results.get('median','training only'),flush=True)


if __name__=='__main__':
    main(sys.argv[1])

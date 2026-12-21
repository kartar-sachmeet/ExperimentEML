"""Small, single-head patch transformers for the CPU study."""
import copy
import numpy as np
import torch
from torch import nn
from torch.utils._python_dispatch import TorchDispatchMode
import torch.nn.functional as F
from experiments.eml_lm_scaling.models import LogMuP_Sinh2, eml_squash
from experiments.eml_lm_scaling.optimizer import HardwareOptimizerEmulation, scale
from .spherical_geometry import grid, aligned_target, transport, weighted_loss


class Projection(LogMuP_Sinh2):
    """Execute the expanded Mode-2 datapath, including in CPU training."""
    def forward(self, x):
        z = eml_squash(x).reshape(-1, 2, 1, self.din//2)
        wp, wm = self.weights.clamp(-10,3.3).unbind()
        pos = (wp+z).exp() - (wp-z).exp()
        neg = (wm+z).exp() - (wm-z).exp()
        return (pos-neg).sum(-1).transpose(-1,-2).reshape(*x.shape[:-1], self.dout) + self.bias


class Block(nn.Module):
    def __init__(self, width, dense):
        super().__init__()
        proj = nn.Linear if dense else Projection
        self.q, self.k, self.v, self.out = [proj(width,width) for _ in range(4)]
        self.up, self.down = proj(width,2*width), proj(2*width,width)
        self.dense = dense

    def forward(self, x, context=None):
        context = x if context is None else context
        q,k,v = self.q(x), self.k(context), self.v(context)
        if self.dense:
            attended = F.scaled_dot_product_attention(q[:,None],k[:,None],v[:,None])[:,0]
        else:
            # Negative L1 energy. exp(log p +/- v) weights signed sinh values.
            energy = -(eml_squash(q).unsqueeze(2)-eml_squash(k).unsqueeze(1)).abs().sum(-1)
            logp = energy.log_softmax(-1).unsqueeze(-1)
            value = eml_squash(v).unsqueeze(1)
            attended = ((logp+value).exp()-(logp-value).exp()).sum(2)
        x = x+self.out(attended)
        return x+self.down(F.softplus(self.up(x)))


def positions(table, h, w):
    return F.interpolate(table, size=(h,w), mode='nearest').flatten(2).transpose(1,2)


def select(x, ids):
    return x.gather(1, ids.unsqueeze(-1).expand(-1,-1,x.shape[-1]))


class Encoder(nn.Module):
    def __init__(self, width=16, dense=False):
        super().__init__()
        self.patch = (nn.Linear if dense else Projection)(48,width)
        self.pos = nn.Parameter(torch.randn(1,width,4,8)*.22)
        self.block = Block(width,dense)

    def forward(self, image, ids=None):
        h,w = image.shape[-2:]
        patches = F.unfold(image,4,stride=4).transpose(1,2)
        pos = positions(self.pos,h//4,w//4).expand(image.shape[0],-1,-1)
        if ids is not None:
            patches,pos = select(patches,ids),select(pos,ids)
        return self.block(self.patch(patches)+pos)


class EML_360_JEPA(nn.Module):
    frame_mode = 'cross'
    dense = False

    def __init__(self, objective='C', width=16):
        super().__init__()
        if objective not in ('C','P'):
            raise ValueError(objective)
        self.objective = objective
        self.student = Encoder(width,self.dense)
        self.teacher = copy.deepcopy(self.student).requires_grad_(False)
        self.queries = nn.Parameter(torch.randn(1,width,4,8)*.12)
        self.predictor = Block(width,self.dense)
        if objective == 'P':
            self.head = Projection(width,16)
            self.teacher_head = copy.deepcopy(self.head).requires_grad_(False)
            self.register_buffer('center',torch.zeros(16))

    @torch.no_grad()
    def update_teacher(self):
        pairs = [(self.teacher,self.student)]
        if self.objective == 'P':
            pairs.append((self.teacher_head,self.head))
        for target,online in pairs:
            for a,b in zip(target.parameters(),online.parameters(),strict=True):
                a.sub_(scale(a-b,8))

    def forward(self, image, high, rs, rt, ids):
        b,_,height,width = image.shape
        h,w = height//4,width//4
        rays = grid(h,w).reshape(-1,3).to(image)
        context = self.student(image,ids)
        queries = positions(self.queries,h,w).expand(b,-1,-1)
        queries = queries.scatter_add(1,ids[...,None].expand_as(context),context)
        pred = self.predictor(queries,context)
        with torch.no_grad():
            field = self.teacher(high).reshape(b,high.shape[-2]//4,high.shape[-1]//4,-1)
            coords = transport(rays,rs,rt) if self.frame_mode=='cross' else rays.expand(b,-1,-1)
            target = aligned_target(field,coords)
        if self.objective=='P':
            with torch.no_grad():
                logits = self.teacher_head(target)
                q = ((logits-self.center)/.07).softmax(-1)
                if self.training:
                    self.center.sub_(scale(self.center-logits.mean((0,1)),4))
            loss = -(q*(self.head(pred)/.12).log_softmax(-1)).sum(-1)
        else:
            loss = (pred-target).abs().mean(-1)
        mask = torch.zeros_like(loss,dtype=torch.bool).scatter_(1,ids,True)
        return self.training_objective(loss,mask,rays,context,target,ids)

    def training_objective(self,loss,mask,rays,context,target,ids):
        return weighted_loss(loss,mask,rays)


class EML_Vanilla_JEPA(EML_360_JEPA):
    frame_mode = 'upright'


class EML_SharedRot_JEPA(EML_360_JEPA):
    frame_mode = 'shared'


class Dense_360_JEPA_C(EML_360_JEPA):
    dense = True


class _ShiftROMInterpolation(TorchDispatchMode):
    """Lower the reference B1 kernel's int32 slope times 12-bit fraction."""
    def __torch_dispatch__(self, func, types, args=(), kwargs=None):
        if func is torch.ops.aten.mul.Tensor:
            slope, frac = args
            if slope.dtype != torch.int32 or frac.dtype != torch.int32:
                raise TypeError("unexpected product in B1 ROM interpolation")
            acc = torch.zeros_like(slope)
            for bit in range(12):
                acc += torch.where(frac.bitwise_and(1 << bit) != 0, slope << bit, 0)
            return acc
        return func(*args, **(kwargs or {}))


class FlatShiftAdamW:
    """Batch the independent B1 register updates into one ROM lookup per step."""
    def __init__(self, model, lr):
        self.params = [p for p in model.parameters() if p.requires_grad]
        self.options = HardwareOptimizerEmulation(self.params,lr=lr).param_groups[0]
        w = nn.utils.parameters_to_vector(self.params).detach()
        self.m,self.v,self.t = torch.zeros_like(w),torch.zeros_like(w),0

    @torch.no_grad()
    def step(self):
        self.t += 1
        w = nn.utils.parameters_to_vector(self.params)
        g = torch.cat([p.grad.flatten() for p in self.params])
        with _ShiftROMInterpolation():
            w,self.m,self.v = HardwareOptimizerEmulation._update_torch(
                w,g,self.m,self.v,self.t,self.options)
        nn.utils.vector_to_parameters(w,self.params)


@torch.no_grad()
def audit_jepa2_q8_24_envelope(model,sample_erp):
    stats = {}
    handles = []
    def inspect(name,layer,args):
        x = eml_squash(args[0]).reshape(-1,2,layer.din//2)
        # Max over actual token and sign for each lane, then over weights.
        bound = x.abs().amax(0)[:,None,:]+layer.weights.clamp(-10,3.3)
        # Squash's log input is 1+exp(-x). Mode-2 lanes themselves use only exp.
        domain = 1+torch.exp(-args[0].double())
        stats[name] = (bound.exp().max().item(),int((domain<=0).sum()))
    for name,layer in model.named_modules():
        if isinstance(layer,LogMuP_Sinh2):
            handles.append(layer.register_forward_pre_hook(lambda l,a,n=name: inspect(n,l,a)))
    training = model.training
    try:
        model.eval()
        b,_,h,w = sample_erp.shape
        eye = torch.eye(3).expand(b,-1,-1)
        ids = torch.arange(h*w//16)[::2].expand(b,-1)
        model(sample_erp,F.interpolate(sample_erp,scale_factor=1.5,mode='nearest'),eye,eye,ids)
    finally:
        model.train(training)
        for handle in handles:
            handle.remove()
    peak = max(v[0] for v in stats.values())
    poles = sum(v[1] for v in stats.values())
    if not peak < 128 or poles:
        raise ArithmeticError(stats)
    return dict(max_exp=peak,gate0_pole_violations=poles,layers=stats)


def compile_jepa2_slice_to_pure_eml_dag(layer=None, patch=None):
    from experiments.run_exp1_continuous_eml_lm_v2 import EmlDag, VarPool
    layer = copy.deepcopy(layer if layer is not None else Encoder().patch).double()
    patch = torch.linspace(-.8,.8,layer.din,dtype=torch.double) if patch is None else patch.double()
    dag = EmlDag()
    var = VarPool(dag)
    acc = var(layer.bias[0].item())
    for i in range(layer.din//2):
        value = var(patch[i].item())
        sig = dag.exp(dag.neg(dag.softplus(dag.neg(value))))
        x = dag.sub(dag.add(sig,sig),dag.one)
        wp,wm = [var(v.item()) for v in layer.weights[:,0,0,i].clamp(-10,3.3)]
        def lane(w):
            return dag.sub(dag.exp(dag.add(w,x)),dag.exp(dag.sub(w,x)))
        acc = dag.add(acc,dag.sub(lane(wp),lane(wm)))
    value,stats = dag.evaluate(np.array([var.values]),acc)
    err = abs(value.item()-layer(patch)[0].item())
    if not err < 1e-12 or stats['gate0_pole_violations']:
        raise ArithmeticError((err,stats))
    return dict(max_abs_err=err,**stats)

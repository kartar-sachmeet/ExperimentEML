"""Learn to follow shuffled edges. At evaluation only predictions feed later queries."""
import json
import sys

import torch
from torch.nn import functional as F

from .chain_data import pairs, verify_pair
from .joint_bridge import PilotLM
from .joint_local import ROOT


class TripleLM(PilotLM):
    def __init__(self):
        super().__init__("mixed")
        self.embedding = torch.nn.Embedding(256,16)

    def encode(self, ids):
        e = self.embedding(ids)
        return torch.stack((F.pad(e[:,:-2], (0,0,2,0)), F.pad(e[:,:-1], (0,0,1,0)), e),-1).flatten(-2)


def tensors(seed, count, hops, style):
    rows = []
    for pair in pairs(seed,count,hops,style):
        verify_pair(pair,hops,style)
        rows.extend([(pair[0],pair[1]),(pair[2],pair[3])])
    return tuple(torch.tensor([list(s) for s in col]) for col in zip(*rows))


def advance(x, value):
    return torch.cat((x,value[:,None],torch.full_like(value[:,None],ord("?"))),dim=1)


@torch.no_grad()
def evaluate(model, trace, hops, style):
    x,y = tensors(30001,100,hops,style)
    outputs = []
    for _ in range(hops if trace else 1):
        digit = torch.cat([model.recall(z) for z in x.split(32)]).argmax(1)
        outputs.append(digit)
        x = advance(x,digit)
    ok = outputs[-1]==y[:,-1]
    path = (torch.stack(outputs,1)==y).all(1) if trace else None
    return dict(final_pairs=int(ok.view(-1,2).all(1).sum()),final_digits=int(ok.sum()),
                path_pairs=int(path.view(-1,2).all(1).sum()) if trace else None)


def run(seed,trace):
    torch.manual_seed(seed)
    model = TripleLM()
    opt = torch.optim.AdamW(model.parameters(),lr=.008)
    for step in range(1200):
        hops = 1 if step<200 or step%5==0 else 2
        x,y = tensors(seed*10000+step,8,hops,"train")
        opt.zero_grad(set_to_none=True)
        if trace and hops==2:
            loss = (F.cross_entropy(model.recall(x),y[:,0])+
                    F.cross_entropy(model.recall(advance(x,y[:,0])),y[:,1]))/2
        else:
            loss = F.cross_entropy(model.recall(x),y[:,-1])
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
        opt.step()
    ROOT.mkdir(exist_ok=True,parents=True)
    torch.save(model.state_dict(),ROOT/f"chain_{seed}_{int(trace)}.pt")
    return dict(seed=seed,trace=trace,scores={f"{style}_{h}":evaluate(model.eval(),trace,h,style)
                                             for h in (1,2,3) for style in ("train","test")})


if __name__=="__main__":
    torch.set_num_threads(1)
    for seed in (42,43,44):
        print(json.dumps(run(seed,bool(int(sys.argv[1])))),flush=True)

"""Original MIT synthetic paired data. Controlled comparison of data diversity and receptive field."""
import hashlib
import json
import random
import sys

import torch
from torch.nn import functional as F

from .joint_bridge import PilotLM
from .joint_local import ROOT

SEPS = (b"", b"=", b": ", b" is ", b" -> ")
TEST = {"adjacent": b"", "equals": b"=", "unseen": b" := ", "word": b" has ",
        "far": b" equals: ", "long": b" := ", "crowded": b"="}


class LocalLM(PilotLM):
    def __init__(self, span):
        super().__init__("mixed")
        self.span = span

    def encode(self, ids):
        if self.span == 1:
            return super().encode(ids)
        e = self.embedding(ids)
        # A causal local sum, same features and parameter count for all spans.
        local = F.avg_pool1d(F.pad(e[:, :-1].transpose(1,2), (self.span,0)),
                             self.span, stride=1).transpose(1,2)
        return torch.stack((local * self.span**.5, e), -1).flatten(-2)


def example(rng, length, seps, crowded=False):
    keys = rng.sample(b"ABCDEFGH",5)
    values = rng.sample(b"0123456789",5)
    target, other = rng.sample(range(5),2)
    separators = [rng.choice(seps) for _ in keys]
    buf = bytearray(rng.choices(b"abcdefghijklmnopqrstuvwxyz ",k=length))
    buf[-2:] = bytes((63,keys[target]))
    offset = rng.randrange(8,length-28) if crowded else 0
    positions = [offset+4*i if crowded else rng.randrange(i*(length//5), (i+1)*(length//5)-19)
                 for i in range(5)]
    def render():
        for p,k,s,v in zip(positions,keys,separators,values):
            buf[p:p+len(s)+2] = bytes([k])+s+bytes([v])
        return bytes(buf), values[target]
    first = render()
    values[target], values[other] = values[other],values[target]
    return first, render()


def data(rng, n, length, seps, crowded=False):
    rows = [item for _ in range(n) for item in example(rng,length,seps,crowded)]
    return torch.tensor([list(x) for x,_ in rows]), torch.tensor([y for _,y in rows])


@torch.no_grad()
def score(model, n=100):
    result = {}
    for name,sep in TEST.items():
        rng = random.Random(90872)
        length = 2048 if name=="long" else 128
        count = min(n,25) if name=="long" else n
        both = hits = changed = 0
        for i in range(0,count,5):
            x,y = data(rng,min(5,count-i),length,(sep,),name=="crowded")
            pred = model.recall(x).argmax(1)
            good = pred==y
            hits += int(good.sum())
            both += int(good.view(-1,2).all(1).sum())
            changed += int((pred[::2]!=pred[1::2]).sum())
        result[name] = dict(pairs=count,both=both,digits=hits,changed=changed)
    return result


def run(seed,span,varied,warmup=0):
    torch.manual_seed(seed)
    model = LocalLM(span)
    opt = torch.optim.AdamW(model.parameters(),lr=.012)
    rng = random.Random(seed)
    h = hashlib.sha256()
    for step in range(500):
        # Sample the same separator indices even for the all-adjacent control.
        seps = SEPS if varied and step>=warmup else (b"",)*len(SEPS)
        x,y = data(rng,6,128,seps)
        h.update(x.byte().numpy().tobytes()+y.byte().numpy().tobytes())
        opt.zero_grad(set_to_none=True)
        loss = F.cross_entropy(model.recall(x),y)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
        opt.step()
    ROOT.mkdir(exist_ok=True,parents=True)
    suffix = f"_warm{warmup}" if warmup else ""
    torch.save(model.state_dict(),ROOT/f"transfer_{span}_{int(varied)}_{seed}{suffix}.pt")
    return dict(seed=seed,span=span,varied=varied,warmup=warmup,train_sha=h.hexdigest(),scores=score(model.eval()))


if __name__ == "__main__":
    torch.set_num_threads(1)
    for seed in (42,43,44):
        print(json.dumps(run(seed,int(sys.argv[1]),bool(int(sys.argv[2])),int(sys.argv[3]) if len(sys.argv)>3 else 0)),flush=True)

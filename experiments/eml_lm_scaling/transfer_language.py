"""Adapt to varied descriptions and questions. Test on fresh, unseen question templates."""
import json
import random
import sys

import torch
from torch.nn import functional as F

from .transfer_memory import ROOT, LocalLM, data, SEPS, score
from .transfer_prose import load_stories


def sentences(rng, count, split):
    if split=="train":
        facts = ("box {} has {} coins.", "pile {} has {}.", "case {}: {} pins.", "in {} are {} toys.")
        questions = ("?{}", "which count for {}?", "total in {}:", "how many for {}?")
    elif split=="eval":
        facts = ("bag {} holds {} beads.", "cart {} got {}.", "tin {} = {} stones.")
        questions = ("number in {}?", "count of {}:", "what is in {}?")
    else:
        raise ValueError(split)
    rows, labels = [], []
    for _ in range(count):
        keys = rng.sample("ABCDEFGH",5)
        digits = rng.sample("0123456789",5)
        idx,other = rng.sample(range(5),2)
        patterns = rng.choices(facts,k=5)
        question = rng.choice(questions).format(keys[idx])
        for _ in range(2):
            text = " ".join(p.format(k,d) for p,k,d in zip(patterns,keys,digits))+" "+question
            if len(text)>128:
                raise ValueError("sentence overflow")
            rows.append(list(text.rjust(128).encode()))
            labels.append(ord(digits[idx]))
            digits[idx],digits[other] = digits[other],digits[idx]
    return torch.tensor(rows),torch.tensor(labels)


@torch.no_grad()
def measure(model, test):
    x,y = sentences(random.Random(17654),100,"eval")
    pred = torch.cat([model.recall(z).argmax(1) for z in x.split(16)])
    return dict(sentence_pairs=int((pred==y).view(-1,2).all(1).sum()),
                test_nll=F.cross_entropy(model(test[:,:-1]).flatten(0,1),test[:,1:].flatten()).item(),
                scores=score(model))


def adapt(seed, train, test, varied):
    model = LocalLM(8)
    model.load_state_dict(torch.load(ROOT/f"stories_continue_{seed}.pt",weights_only=True))
    base = measure(model.eval(),test)
    model.train()
    opt = torch.optim.AdamW(model.parameters(),lr=.002)
    rng = random.Random(10923+seed)
    for i in range(300):
        x,y = (sentences(rng,6,"train") if varied and i%4 else data(rng,6,128,SEPS))
        text = train[i:i+1]
        opt.zero_grad(set_to_none=True)
        loss = F.cross_entropy(model.recall(x),y)+F.cross_entropy(model(text[:,:-1])[0],text[0,1:])
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
        opt.step()
    torch.save(model.state_dict(),ROOT/f"language_{seed}_{int(varied)}.pt")
    return dict(seed=seed,varied=varied,before=base,after=measure(model.eval(),test))


if __name__=="__main__":
    torch.set_num_threads(1)
    train,test = load_stories(sys.argv[1])
    for mode in (False,True):
        print(json.dumps(adapt(int(sys.argv[2]),train,test,mode)),flush=True)

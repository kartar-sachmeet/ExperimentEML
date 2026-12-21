"""Stage the same 128 updates and targets as the joint GPU run."""
import json
import torch
from torch.nn import functional as F
from time import perf_counter

from .joint_eval import recall
from .joint_local import ROOT, ADAM, load_pinned_corpus, make_model, stream, validate


def staged(data):
    # Preserve order within all three tasks. Retrieval gets two pairs every step.
    text = torch.cat([x[:4] for x,y,a in data])
    targets = torch.cat([y for x,y,a in data])
    arithmetic = torch.cat([x[8:] for x,y,a in data])
    answers = torch.cat([a[4:] for x,y,a in data])
    for step,(x,_,a) in enumerate(data):
        j = max(0, step-48)
        k = max(0, step-47)
        t = slice(j*512//80, k*512//80)
        s = slice(j*256//80, k*256//80)
        yield torch.cat((text[t], x[4:8], arithmetic[s])), targets[t], torch.cat((a[:4],answers[s]))


def run():
    torch.set_num_threads(1)
    corpus = load_pinned_corpus()
    data = list(staged(list(stream(corpus,7))))
    model = make_model(3,"mixed_pair",7).to("cuda")
    opt = torch.optim.AdamW(model.parameters(), **{**ADAM,"lr":.003},foreach=False)
    torch.cuda.synchronize()
    start = perf_counter()
    for x,y,a in data:
        opt.zero_grad(set_to_none=True)
        logits = model(x.to("cuda"))
        n = len(y)
        loss = .5*F.cross_entropy(logits[n:,-1],a.to("cuda"))
        if n:
            loss = loss + F.cross_entropy(logits[:n].flatten(0,1), y.to("cuda").flatten())
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.,foreach=False)
        opt.step()
    torch.cuda.synchronize()
    elapsed = perf_counter()-start
    model.cpu()
    ROOT.mkdir(exist_ok=True,parents=True)
    torch.save(model.state_dict(),ROOT/"device_staged.pt")
    test = tuple(corpus.batches("test",8192,4,73))
    results = {}
    for name in ("staged","mixed_pair"):
        model.load_state_dict(torch.load(ROOT/f"device_{name}.pt",weights_only=True))
        with torch.inference_mode():
            results[name] = dict(test_nll=validate(model,test),
                                 retrieval=recall(model.eval(),128,20))
    print(json.dumps(dict(seed=7, staged_seconds=elapsed,results=results)))


if __name__ == "__main__":
    run()

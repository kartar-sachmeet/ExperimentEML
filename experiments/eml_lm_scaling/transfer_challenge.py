"""Post-training stress tests. Matched facts, novel query forms and explicit missing keys."""
import json
import random
import torch
from .transfer_memory import LocalLM, ROOT


def challenge(kind):
    rng = random.Random(781204)
    cases = []
    for i in range(100):
        keys = rng.sample("JKLMNOPQ" if kind=="new_keys" else "ABCDEFGH",6)
        values = rng.sample("0123456789",6)
        target = i%5
        other = (target+2)%5
        query = keys[5] if kind=="missing" else keys[target]
        for _ in range(2):
            if kind=="sentences":
                facts = " ".join(f"Box {k} holds {v} gems." for k,v in zip(keys[:5],values))
            else:
                facts = " ".join(f"box label {k} := {v}." for k,v in zip(keys[:5],values))
            if kind=="update":
                facts = f"old {query} := {values[5]}. "+facts
            question = f"?{query}" if kind!="question" else f"How many in box {query}?"
            text = (facts+" "+question).rjust(128).encode()
            if len(text)!=128:
                raise ValueError("context overflow")
            cases.append((list(text),ord(values[target]) if kind!="missing" else ord("?")))
            values[target],values[other] = values[other],values[target]
    return torch.tensor([x for x,_ in cases]), torch.tensor([y for _,y in cases])


@torch.no_grad()
def evaluate(model):
    result = {}
    for name in ("labels","sentences","question","new_keys","update","missing"):
        x,y = challenge(name)
        pred = torch.cat([model.recall(z).argmax(1) for z in x.split(16)])
        result[name]=dict(correct=int((pred==y).sum()),both=int((pred==y).view(-1,2).all(1).sum()),
                          emitted_digit=int(((pred>=48)&(pred<=57)).sum()))
    return result


if __name__=="__main__":
    torch.set_num_threads(1)
    for seed in (42,43,44):
        model = LocalLM(8).eval()
        model.load_state_dict(torch.load(ROOT/f"stories_continue_{seed}.pt",weights_only=True))
        print(json.dumps(dict(seed=seed,results=evaluate(model))))

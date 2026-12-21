"""Small SimpleStories sample. Group-split before framing and reject changed inputs."""
from hashlib import sha256
import json
from pathlib import Path
import random
import sys

import torch
from torch.nn import functional as F
from .joint_bridge import language_batch_count
from .transfer_memory import ROOT, LocalLM, SEPS, data, score

URL = "https://datasets-server.huggingface.co/rows?dataset=SimpleStories%2FSimpleStories&config=default&split=train&offset=0&length=100"
STORY_HASH = "01bf99c9d0a65b124371f78662548004a8b66ed76a5d113cc6de714a09bad1e3"


def load_stories(path):
    rows = json.loads(Path(path).read_text())["rows"]
    stories = [r["row"]["story"] for r in rows]
    if sha256(json.dumps(stories).encode()).hexdigest()!=STORY_HASH:
        raise ValueError("different SimpleStories sample")
    if len({r["row"]["generation_id"] for r in rows})!=100 or any(r["truncated_cells"] for r in rows):
        raise ValueError("need 100 distinct complete generations")
    def frames(split):
        result = []
        for s in split:
            raw = s.encode()
            result.extend(raw[i:i+129] for i in range(0,len(raw)-128,129))
        random.Random(73).shuffle(result)
        return result
    train, test = frames(stories[:80])[:500],frames(stories[80:])[:64]
    if set(train)&set(test) or (len(train),len(test))!=(500,64):
        raise ValueError("frame count or overlap")
    return torch.tensor(list(map(list, train))), torch.tensor(list(map(list, test)))


def run(train,test,seed,task):
    torch.manual_seed(seed)
    rng = random.Random(seed)
    model = LocalLM(8)
    if task=="continue":
        model.load_state_dict(torch.load(ROOT/f"transfer_8_1_{seed}_warm200.pt",
                                         map_location="cpu", weights_only=True))
        rng = random.Random(seed+500)
    opt = torch.optim.AdamW(model.parameters(),lr=.003 if task=="continue" else .012)
    offset = 0
    for step in range(200 if task=="continue" else 0,500):
        opt.zero_grad(set_to_none=True)
        n = language_batch_count("staged",step)
        if task in ("joint","continue"):
            x,y = data(rng,6,128,SEPS if step>=200 else (b"",)*len(SEPS))
            F.cross_entropy(model.recall(x),y).backward()
        elif task!="prose":
            raise ValueError("expected joint, continue or prose")
        if n:
            z = train[offset:offset+n]
            offset += n
            F.cross_entropy(model(z[:,:-1]).flatten(0,1),z[:,1:].flatten()).backward()
        if n or task=="joint":
            torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
            opt.step()
    assert offset==500
    model.eval()
    ROOT.mkdir(exist_ok=True,parents=True)
    torch.save(model.state_dict(),ROOT/f"stories_{task}_{seed}.pt")
    with torch.no_grad():
        loss = F.cross_entropy(model(test[:,:-1]).flatten(0,1),test[:,1:].flatten())
    return dict(seed=seed,task=task,story_hash=STORY_HASH,test_nll=loss.item(),scores=score(model))


if __name__=="__main__":
    torch.set_num_threads(1)
    train,test=load_stories(sys.argv[1])
    for seed in (42,43,44):
        print(json.dumps(run(train,test,seed,sys.argv[2])),flush=True)

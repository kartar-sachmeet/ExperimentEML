"""Replay a staged pilot and change only the key/value separator in new pairs."""
import json
import random
import torch

from .joint_bridge import PilotLM, ROOT, run
from .distance_pilot import batch, BINS


@torch.no_grad()
def score(model, length):
    data = {"adjacent":0, "equals":0}
    for p in BINS:
        x,y = batch(random.Random(35000+length+p), length, 20, p)
        # There is at least one filler byte following every pair by construction.
        sep = x.clone()
        i,j = torch.where((x>=65)&(x<=72))
        before = j < length-2
        i,j = i[before],j[before]
        sep[i,j+2] = x[i,j+1]
        sep[i,j+1] = ord("=")
        for name, inputs in (("adjacent", x), ("equals", sep)):
            logits = torch.cat([model.recall(z) for z in inputs.split(4)])
            data[name] += int((logits.argmax(1)==y).view(-1,2).all(1).sum())
    return data


if __name__ == "__main__":
    torch.set_num_threads(1)
    replay = run(42,"staged")
    model = PilotLM("mixed")
    model.load_state_dict(torch.load(ROOT/"pilot_staged_42.pt", weights_only=True)["weights"])
    model.eval()
    print(json.dumps(dict(replay=replay, pairs_per_length=100,
                          transfer={n:score(model,n) for n in (128,512,2048)})))

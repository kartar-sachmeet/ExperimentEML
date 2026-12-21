"""Local two-byte pointer experiment. Train on raw user prompts, without the answer stub."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import random

import torch
from torch import nn
from torch.nn import functional as F

from .binding_probe import NAMES, cases
from .models import LogMuP_Sinh2, eml_squash


def random_names(seed):
    rng = random.Random(seed)
    return tuple(sorted({"".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=rng.randrange(3, 7)))
                         for _ in range(512)}))


def unseen_names():
    return tuple(sorted(set(random_names(1547)) - set(random_names(931)) - set(NAMES)))


def examples(seed, n, *, heldout, count=3, template=0, names=NAMES):
    """Pick distinct numbers. Test pairs differ only in the requested value."""
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        keys = rng.sample(names, count)
        target = keys[i % count]
        used = set()
        values = {}
        for k in keys:
            options = [v for v in range(11, 89) if ((names.index(k)+v) % 7 == 3) == heldout
                       and v not in used]
            picks = rng.sample(options, 2 if k == target else 1)
            values[k] = picks[0]
            used.update(picks)
            if k == target:
                answers = picks
        form = rng.randrange(3) if template == -1 else template
        for answer in answers if heldout else answers[:1]:
            values[target] = answer
            bindings = ", ".join(f"{k} = {values[k]}" for k in keys)
            prompt = (f"Given {bindings}, what value is bound to {target}?",
                      f"{bindings}. Find {target}?",
                      f"Given {bindings}, give the value of {target}?",
                      f"Here are the values: {bindings}. Please return {target}?")[form]
            rows.append((prompt, str(answer)))
    return rows


def probe_rows():
    return [(r["prefix"].splitlines()[1], r["expected"]) for r in cases()]


def encode(rows):
    prompts, answers = zip(*rows)
    data = [list(x.encode()) for x in prompts]
    lengths = torch.tensor(list(map(len, data)))
    tokens = nn.utils.rnn.pad_sequence([torch.tensor(x) for x in data], batch_first=True, padding_value=256)
    return tokens, lengths, torch.tensor([list(a.encode()) for a in answers])


class CopyAttention(nn.Module):
    """Score every contiguous two-byte span by its preceding context. No number or name parser."""
    def __init__(self, dense=False):
        super().__init__()
        self.embed = nn.Embedding(257, 8, padding_idx=256)
        proj = nn.Linear if dense else LogMuP_Sinh2
        self.key = proj(8*12, 32)
        self.query = proj(8*32, 32)
        self.dense = dense

    def forward(self, tokens, lengths, *, question_anchor=False):
        x = self.embed(tokens)
        end = lengths
        if question_anchor:
            # A punctuation cue only. The network still chooses the span.
            positions = torch.arange(tokens.size(1)) + 1
            last = torch.where(tokens == ord("?"), positions, 0).amax(1)
            end = torch.where(last > 0, last, lengths)
        q = F.pad(x, (0, 0, 32, 0))[torch.arange(len(x))[:, None], end[:, None]+torch.arange(32)]
        k = F.pad(x, (0, 0, 12, 0)).unfold(1, 12, 1)[:, :-2]
        q, k = self.query(q.flatten(1)), self.key(k.transpose(-1, -2).flatten(2))
        if not self.dense:
            q, k = [2 * torch.sinh(eml_squash(t)) for t in (q, k)]
        scores = (k @ q.unsqueeze(-1)).squeeze(-1) / 4
        return scores.masked_fill(torch.arange(scores.size(1))[None, :] + 1 >= lengths[:, None], -torch.inf)


def loss_for(scores, tokens, labels):
    positive = (tokens.unfold(1, 2, 1) == labels[:, None]).all(-1)
    return -F.log_softmax(scores, -1).masked_fill(~positive, -torch.inf).logsumexp(-1).mean()


@torch.inference_mode()
def evaluate(model, rows, *, question_anchor=False):
    tokens, lengths, labels = encode(rows)
    idx = torch.cat([model(a,b,question_anchor=question_anchor).argmax(1) for a,b in zip(tokens.split(64), lengths.split(64))])
    pred = tokens.unfold(1, 2, 1)[torch.arange(len(rows)), idx]
    correct = (pred == labels).all(1)
    return dict(correct=int(correct.sum()), prompts=len(rows), pairs=len(rows)//2,
                both_correct=int(correct.view(-1, 2).all(1).sum()),
                unchanged=int((pred[::2] == pred[1::2]).all(1).sum()))


def train(seed, mode, steps=256):
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    model = CopyAttention(dense=mode == "dense")
    opt = torch.optim.AdamW(model.parameters(), lr=0.008)
    names = NAMES + random_names(931) if mode == "diverse" else NAMES
    rows = examples(381, steps*32, heldout=False, names=names,
                    template=-1 if mode in ("varied", "diverse") else 0)
    if mode == "mixed":
        familiar = examples(381, steps*8, heldout=False, template=-1)
        novel = examples(382, steps*24, heldout=False, template=-1, names=random_names(931))
        rows = familiar + novel
        random.Random(383).shuffle(rows)
    for start in range(0, len(rows), 32):
        x, lengths, labels = encode(rows[start:start+32])
        opt.zero_grad()
        loss = loss_for(model(x, lengths), x, labels)
        if not torch.isfinite(loss):
            raise ArithmeticError("nonfinite span loss")
        loss.backward()
        opt.step()
    tests = dict(original=probe_rows(), fresh=examples(401, 120, heldout=True),
                 longer=examples(402, 120, heldout=True, count=6),
                 wording=examples(403, 120, heldout=True, template=3),
                 combined=examples(405, 120, heldout=True, count=6, template=3, names=unseen_names()),
                 new_names=examples(404, 120, heldout=True,
                                    names=("cedar","mint","lilac","ruby","sage","iris","jade","opal")))
    challenge = examples(556, 120, heldout=True, count=6, names=unseen_names())
    tests["query_first"] = [(f"Find {prompt.split()[-1]} Given {prompt[6:].split(', what')[0]}.", answer)
                            for prompt, answer in challenge]
    scores = {k:evaluate(model, v) for k,v in tests.items()}
    if mode == "mixed":
        scores["query_first_anchored"] = evaluate(model, tests["query_first"], question_anchor=True)
    return dict(seed=seed, mode=mode, steps=steps, batch=32, train_sha256=sha256(json.dumps(rows).encode()).hexdigest(),
                parameters=sum(p.numel() for p in model.parameters()),
                scores=scores), model


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modes", nargs="+", choices=("eml", "dense", "varied", "diverse", "mixed"),
                        default=["eml", "dense", "varied", "diverse", "mixed"])
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for mode in args.modes:
        result, model = train(args.seed, mode)
        print(mode, result["scores"], flush=True)
        path = args.output_dir / f"{mode}_{args.seed}.json"
        path.write_text(json.dumps(result, indent=2)+"\n")
        if mode in ("varied", "diverse", "mixed"):
            torch.save(model.state_dict(), path.with_suffix(".pt"))

"""Fit byte classifiers only on frozen activations. Swap values to defeat bag-of-digits shortcuts."""
from hashlib import sha256
import json
import random
import sys

import torch
from torch import nn

from .binding_probe import SOURCE, NAMES, USER_TAG, ASSISTANT_TAG
from .models import Shape, LogMuP_PureEML_LM_ShiftAdamW, LogMuP_Sinh2


def pairs(seed, count):
    rng = random.Random(seed)
    for _ in range(count):
        names = rng.sample(NAMES, 3)
        target, other = rng.sample(range(3), 2)
        digits = rng.sample("12345678", 3)
        for _ in range(2):
            bindings = ", ".join(f"{k} = {d}0" for k, d in zip(names, digits))
            key = names[target]
            text = (f"{USER_TAG}Given {bindings}, what value is bound to {key}?\n"
                    f"{ASSISTANT_TAG}From the bindings, {key} is assigned ")
            buf = text.encode()
            yield buf, buf.index((digits[target]+"0").encode()), ord(digits[target])
            digits[target], digits[other] = digits[other], digits[target]


@torch.no_grad()
def features(model, rows):
    vectors = []
    original = []
    for i in range(0, len(rows), 8):
        part = rows[i:i+8]
        seq = [torch.tensor(list(b)) for b, _, _ in part]
        x = nn.utils.rnn.pad_sequence(seq, batch_first=True)
        saved = []
        handle = model.output.register_forward_pre_hook(lambda m, args: saved.append(args[0]))
        try:
            out = model(x)
        finally:
            handle.remove()
        ends = [len(s)-1 for s in seq]
        idx = torch.arange(len(seq))
        original.append(out[idx, ends])
        vectors.append(torch.stack([saved[0][idx, ends], saved[0][idx, [r[1] for r in part]]]))
        print(i+len(part), file=sys.stderr, flush=True)
    return torch.cat(vectors, dim=1), torch.cat(original)


def score(logits, y):
    ok = logits.argmax(-1) == y
    return dict(correct=int(ok.sum()), both=int(ok.reshape(-1, 2).all(1).sum()))


def fit(x, y, n, kind, seed):
    torch.manual_seed(seed)
    d = x.shape[1]
    head = nn.Linear(d, 256) if kind == "dense" else LogMuP_Sinh2(d, 256, is_output=True)
    optimizer = torch.optim.AdamW(head.parameters(), lr=.015)
    for _ in range(200):
        optimizer.zero_grad()
        nn.functional.cross_entropy(head(x[:n]), y[:n]).backward()
        optimizer.step()
    with torch.no_grad():
        logits = head(x)
        return dict(seed=seed, train=score(logits[:n], y[:n]), test=score(logits[n:], y[n:]))


def main():
    torch.set_num_threads(3)
    shard, = SOURCE.glob("shard*.json")
    meta = json.loads(shard.read_text())["assistant_sft"]
    path = SOURCE / "checkpoints" / meta["checkpoint_path"].split("/")[-1]
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != meta["checkpoint_sha256"]:
        raise ValueError("unexpected checkpoint")
    data = torch.load(path, map_location="cpu", weights_only=True)
    model = LogMuP_PureEML_LM_ShiftAdamW(Shape(**data["shape"])).eval()
    model.load_state_dict(data["state_dict"])
    train, test = list(pairs(119, 128)), list(pairs(120, 48))
    assert not {r[0] for r in train}.intersection(r[0] for r in test)
    n = len(train)
    y = torch.tensor([r[2] for r in train+test])
    xs, original = features(model, train+test)
    results = dict(sha256=digest, train_rows=n, test_rows=len(test),
                   original=score(original[n:], y[n:]))
    for location, x in zip(("answer", "source_control"), xs):
        # Fit normalization on train only. Apply identical transformations to each head.
        z = (x - x[:n].mean(0)) / x[:n].std(0).clamp_min(1e-5)
        results[location] = {kind: [fit(z, y, n, kind, seed) for seed in (1,2,3)]
                             for kind in ("dense", "eml")}
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()

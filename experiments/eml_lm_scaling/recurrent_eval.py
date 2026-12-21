"""Score exact counterfactual paths and stopping separately, with oracle controls."""

import json
import sys

import torch

from .recurrent_memory import encode, examples, load, original, pack, tokenise


def suites():
    for hops in (1, 2, 3):
        yield f"original{hops}", list(original(hops))
    for hops in (1, 2, 3, 5):
        yield f"words{hops}", list(examples(538012 + hops, 50, hops))
    for style in ("collision", "far", "repeat", "decoy"):
        yield style, list(examples(70171, 50, 1, style=style))
    for kind in ("letter", "name", "code", "mixed"):
        yield kind, list(examples(737451, 50, 3, kind))
    yield "mixed5", list(examples(85632, 50, 5, "mixed"))


def first_digit(text, key):
    start = text.rfind(key)
    if start < 0:
        return None
    return next(
        (
            bytes([c])
            for c in text[start + len(key) : start + len(key) + 10]
            if 48 <= c <= 57
        ),
        None,
    )


def rule_path(text, key):
    # A format-specific parser, with explicit record boundaries.
    table = {}
    for clause in text.split(b";"):
        tokens = tokenise(clause)
        if len(tokens) >= 3:
            table[tokens[0]] = tokens[-1]
    result = []
    for _ in range(7):
        if key not in table:
            break
        key = table[key]
        result.append(key)
    return result


def both(good):
    return int(good.reshape(-1, 2).all(1).sum())


@torch.inference_mode()
def decode(net, ids, keys, mode="hard", cap=7):
    # No answers or hop counts enter the free-running routine.
    last = mode == "last"
    cache = net.prepare(ids, last)
    initial = q = net.represent(keys, last)
    out = []
    for _ in range(cap):
        logits, soft = net.step(cache, q)
        at = logits[:, :-1].argmax(1)
        idx = torch.arange(len(keys))
        copied = ids[idx, at]
        out.append((copied, logits.argmax(1) == ids.size(1)))
        if mode == "off":
            q = initial
        elif mode == "soft":
            q = soft
        else:
            q = cache[0][idx, at]
    return out


@torch.inference_mode()
def score(net, rows):
    ids, keys = pack(rows)
    paths = torch.tensor([[encode(t) for t in path] for _, _, path in rows])
    hops = paths.shape[1]
    metrics = {}
    for mode in ("hard", "soft", "last", "off"):
        outputs = decode(net, ids, keys, mode)
        pred = torch.stack([p for p, _ in outputs], 1)
        stop = torch.stack([s for _, s in outputs], 1)
        ok = (pred[:, :hops] == paths).all(-1)
        length_ok = ~stop[:, :hops].any(1) & stop[:, hops]
        metrics[mode] = both(ok.all(1) & length_ok)
        if mode == "hard":
            metrics["given_length"] = both(ok.all(1))
            metrics["stop_length"] = both(length_ok)
            metrics["final"] = both(ok[:, -1] & length_ok)
            metrics["steps"] = [int(x.sum()) for x in ok.unbind(1)]
    # Teacher forcing supplies the correct preceding node at every step.
    cache = net.prepare(ids)
    forced = []
    for i in range(hops):
        q = net.represent(keys if i == 0 else paths[:, i - 1])
        logits, _ = net.step(cache, q)
        got = ids[torch.arange(len(rows)), logits[:, :-1].argmax(1)]
        forced.append((got == paths[:, i]).all(1))
    metrics["teacher"] = both(torch.stack(forced, 1).all(1))
    metrics["parser"] = both(torch.tensor([rule_path(t, k) == p for t, k, p in rows]))
    metrics["digit_rule"] = both(
        torch.tensor([first_digit(t, k) == p[-1] for t, k, p in rows])
    )
    return metrics


if __name__ == "__main__":
    torch.set_num_threads(1)
    seed = int(sys.argv[1])
    for stage in sys.argv[2:]:
        model = load(seed, stage)
        print(
            json.dumps(
                {
                    "stage": stage,
                    "seed": seed,
                    "scores": {name: score(model, rows) for name, rows in suites()},
                }
            ),
            flush=True,
        )

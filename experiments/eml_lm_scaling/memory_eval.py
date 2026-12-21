"""Measure the pointer independently. Abstentions fail positive probes."""

import json
import math
import random
import re
import sys
from collections import Counter

import torch
from torch.nn import functional as F

from .context_bench import LARGE, document, load
from .context_short import forward
from .memory_reader import TABLE, TRAIN, WIDTH, Reader, windows
from .transfer_memory import ROOT
from .transfer_prose import load_stories


def challenge(n, kind, rep):
    """Swap newest digits, keeping all older facts and misleading mentions fixed."""
    rng = random.Random(72891 + rep + n)
    keys = b"QRSTUV" if kind == "new_keys" else b"ABCDEF"
    seps = (b" equals: ", b" holds ", b" => ") if kind == "new_format" else TRAIN
    if kind == "fresh":
        seps = (b" stores ", b" lists ", b" marks: ")
    digits = rng.sample(b"0123456789", 6)
    # Reserve queried letters for deliberately constructed mentions.
    table = bytes(32 if c in keys else c for c in TABLE)
    buf = bytearray(rng.randbytes(n - 1).translate(table))
    buf[-1] = 63
    positions = []

    def put(slot, key, payload):
        pos = slot * 32 + rng.randrange(8)
        buf[pos : pos + 1 + len(payload)] = bytes([key]) + payload
        return pos + len(payload)

    for j, key in enumerate(keys):
        count = max(6, n // 8192)
        slots = sorted(rng.sample(range(j, (n - 32) // 32, 6), count))
        latest = count - 1 if kind == "before" else count // 2
        for i, slot in enumerate(slots):
            if kind == "missing" and i == latest:
                positions.append(put(slot, key, b"lbert 9"))
            elif i == latest:
                pos = put(slot, key, rng.choice(seps) + b"0")
                positions.append(pos)
            elif i == 1 and kind != "missing":
                put(
                    slot,
                    key,
                    rng.choice(TRAIN)
                    + bytes(
                        [rng.choice([d for d in range(48, 58) if d not in digits])]
                    ),
                )
            else:
                bad = (
                    (b"aron saw 4", b" is blue 7", b"da=1", b"909", b"=void5", b" in 6")
                    if kind == "fresh"
                    else (
                        b"lice read 3",
                        b" is red 5",
                        b"nn=7",
                        b"123",
                        b"=none2",
                        b" in 8",
                    )
                )
                put(slot, key, rng.choice(bad))
    for values in (digits, [digits[j ^ 1] for j in range(6)]):
        if kind != "missing":
            for pos, d in zip(positions, values):
                buf[pos] = d
        yield bytes(buf), list(zip(keys, values, positions))
        if kind == "missing":
            return


def scope_pair():
    """The last record switches from binding to invalid without changing its payload."""
    for first, second, answer in [
        (b"ignore", b"accept", b"8"),
        (b"accept", b"ignore", b"3"),
    ]:
        text = first + b" A=3" + b" " * 16 + second + b" A=8" + b" " * 16 + b"?A"
        yield text, answer[0]


def scope_check(net):
    probes = list(scope_pair())
    views = [windows(text[:-2], text[-1]) for text, _ in probes]
    assert views[0] == views[1]
    return [net.predict(text, lambda: None) == y for text, y in probes]


def controls(text):
    key = text[-1:]
    past = text[:-2]
    i = past.rfind(key)
    digit = re.search(rb"[0-9]", past[i + 1 : i + 1 + WIDTH]) if i >= 0 else None
    matches = list(
        re.finditer(
            re.escape(key) + b"(?:" + b"|".join(map(re.escape, TRAIN)) + rb")([0-9])",
            past,
        )
    )
    broad = list(
        re.finditer(
            re.escape(key) + rb"(?:=|: | (?!in )[a-z]+:? | [:=!>\-]+ )([0-9])", past
        )
    )
    return {
        "broad": broad[-1].start(1) if broad else None,
        "last": i + 1 + digit.start() if digit else None,
        "grammar": matches[-1].start(1) if matches else None,
    }


def evaluate(net, n, kind, reps):
    counts = Counter()
    for rep in reps:
        hits = []
        docs = (
            document(n, kind, rep)
            if kind in ("plain", "noise", "updates")
            else challenge(n, kind, rep)
        )
        for buf, queries in docs:
            side = []
            for key, y, pos in queries:
                text = buf + bytes([key])
                ids = controls(text)
                ids["reader"] = net.locate(text)
                ids["no_time"] = net.locate(text, temporal=False)
                if kind == "missing":
                    counts["queries"] += 1
                    for name, i in ids.items():
                        counts[name + "_false"] += int(i is not None)
                    continue
                assert text[pos] == y
                side.append({k: i is not None and text[i] == y for k, i in ids.items()})
                counts["exact_position"] += int(ids["reader"] == pos)
                counts["abstain"] += int(ids["reader"] is None)
            hits.append(side)
        if kind != "missing":
            for a, b in zip(*hits):
                counts["pairs"] += 1
                for k in a:
                    counts[k] += int(a[k] and b[k])
    return dict(n=n, kind=kind, **counts)


@torch.inference_mode()
def prose_eval(seed, net, test):
    lm, digest = load(seed)
    logp = forward(lm, test[:, :-1], k=32).log_softmax(-1)
    baseline = F.nll_loss(logp.flatten(0, 1), test[:, 1:].flatten())
    calls = 0
    gate = net.intent(test[:, :-1].unfold(1, 2, 1)) > 0
    for row, j in gate.nonzero().tolist():
        text = bytes(test[row, : j + 2].tolist())
        pos = net.locate(text)
        if pos is not None:
            calls += 1
            # 99% copy, 1% language model to keep log loss finite.
            p = logp[row, j + 1].exp() * 0.01
            p[text[pos]] += 0.99
            logp[row, j + 1] = p.log()
    loss = F.nll_loss(logp.flatten(0, 1), test[:, 1:].flatten())
    return {
        "checkpoint": digest,
        "targets": test[:, 1:].numel(),
        "gates": int(gate.sum()),
        "copies": calls,
        "baseline": float(baseline) / math.log(2),
        "mixed": float(loss) / math.log(2),
    }


if __name__ == "__main__":
    torch.set_num_threads(1)
    _, test = load_stories(sys.argv[1])
    seed = int(sys.argv[2])
    variant = sys.argv[3] if len(sys.argv) > 3 else ""
    net = Reader().eval()
    net.load_state_dict(
        torch.load(ROOT / f"reader_{variant}{seed}.pt", weights_only=True)
    )
    print(
        json.dumps(
            {
                "seed": seed,
                "scope": scope_check(net),
                "variant": variant or "base",
                "prose": prose_eval(seed, net, test),
                "recency": net.recency.item(),
            }
        ),
        flush=True,
    )
    for n in (512, 2048, 8192, 32768, 131072, LARGE):
        for kind in (
            "plain",
            "noise",
            "updates",
            "before",
            "after",
            "new_keys",
            "new_format",
            "missing",
            "fresh",
        ):
            if n < 2048 and kind not in ("plain", "updates"):
                continue
            reps = (
                range(3) if kind in ("plain", "noise", "updates") else range(100, 110)
            )
            if kind == "fresh":
                reps = range(200, 210)
            print(json.dumps(evaluate(net, n, kind, reps)), flush=True)

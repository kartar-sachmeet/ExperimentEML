"""Mixed-length paths in one document. All nodes, including terminals, look alike."""

import json
import random
import string
from collections import Counter

import torch

from .recurrent_eval import rule_path
from .recurrent_memory import load


def documents(seed=457708, count=50):
    rng = random.Random(seed)
    for _ in range(count):
        labels = []
        while len(labels) < 12:
            item = "".join(rng.choices(string.ascii_lowercase, k=5)).encode()
            if item not in labels:
                labels.append(item)
        paths = [labels[:2], labels[2:6], labels[6:]]
        slots = [(i, j) for i, path in enumerate(paths) for j in range(len(path) - 1)]
        rng.shuffle(slots)
        sides = []
        for swap in (0, 1):
            routes = [p[:-1] + [paths[(i + swap) % 3][-1]] for i, p in enumerate(paths)]
            text = b"".join(
                routes[i][j] + b"=" + routes[i][j + 1] + b";" for i, j in slots
            )
            sides.append((text, routes))
        yield sides


def stress(net):
    total = Counter()
    for sides in documents():
        for i, hops in enumerate((1, 3, 5)):
            hits = []
            for text, routes in sides:
                path = routes[i]
                guess, status = net.follow(text, path[0])
                assert rule_path(text, path[0]) == path[1:]
                hits.append(status == "stop" and guess == path[1:])
                total[status] += 1
            total[f"hop{hops}"] += int(all(hits))
        total["missing"] += int(net.follow(sides[0][0], b"zzzzzz")[1] == "missing")
    return dict(total)


if __name__ == "__main__":
    torch.set_num_threads(1)
    for seed in (7, 31):
        for stage in ("A", "D", "C", "control", "full_C"):
            print(
                json.dumps(
                    {"seed": seed, "stage": stage, "stress": stress(load(seed, stage))}
                ),
                flush=True,
            )

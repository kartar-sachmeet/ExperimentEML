"""One fixed inventory per pair. Only the final query byte picks the chain length."""

import json
import random
import string

import torch

from .adaptive_data import render
from .adaptive_eval import measure
from .adaptive_lm import initial, path


def mixed():
    rng = random.Random(8882119)
    result = {1: [], 3: [], 5: []}
    for _ in range(50):
        letters = rng.sample(string.ascii_uppercase, 12)
        paths = [letters[:2], letters[2:6], letters[6:]]
        slots = [(i, j) for i, p in enumerate(paths) for j in range(len(p) - 1)]
        rng.shuffle(slots)
        for shift in (0, 1):
            routes = [
                p[:-1] + [paths[(i + shift) % 3][-1]] for i, p in enumerate(paths)
            ]
            edges = [(routes[i][j], routes[i][j + 1]) for i, j in slots]
            for route in routes:
                result[len(route) - 1].append(
                    (
                        render(edges, route[0], "compact"),
                        "".join(route[1:]).encode(),
                        tuple(sorted(edges)),
                    )
                )
    return result


if __name__ == "__main__":
    torch.set_num_threads(1)
    for seed in (7, 31):
        for arm in ("answer", "strict"):
            net = initial(seed).eval()
            net.hidden_only = arm == "strict"
            net.load_state_dict(torch.load(path(seed, arm, "core"), weights_only=True))
            scores = {
                h: measure(net, data, f"compact{h}") for h, data in mixed().items()
            }
            print(json.dumps({"seed": seed, "arm": arm, "scores": scores}), flush=True)

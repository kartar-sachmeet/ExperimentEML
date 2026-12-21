"""Keep answer positions fixed and change only the placement of the key and equals sign."""

import json
import random
import sys

import torch

from .integrated_eval import paired, predictions
from .integrated_trial import build_arm, filename


def examples(count=50):
    rng = random.Random(971014)
    inputs = {"adjacent": [], "equals": []}
    labels = []
    for _ in range(count):
        buf = bytearray(rng.choices(b"abcdefghijklmnopqrstuvwxyz ", k=128))
        keys = rng.sample(b"ABCDEFGH", 5)
        digits = rng.sample(b"0123456789", 5)
        slots = rng.sample(range(1, 121, 4), 5)
        buf[-2:] = bytes([63, keys[0]])
        for _ in range(2):
            for kind, rows in inputs.items():
                for k, v, i in zip(keys, digits, slots):
                    buf[i : i + 3] = bytes(
                        [61, k, v] if kind == "adjacent" else [k, 61, v]
                    )
                rows.append(list(buf))
            labels.append(digits[0])
            digits[0], digits[1] = digits[1], digits[0]
    return {k: torch.tensor(v) for k, v in inputs.items()}, torch.tensor(labels)


@torch.inference_mode()
def evaluate(device, seed, arm):
    state = torch.load(
        filename(device, seed, arm), map_location="cpu", weights_only=True
    )
    net = build_arm(arm, seed).eval()
    net.load_state_dict(state["weights"])
    x, y = examples()
    return {k: paired(predictions(net, v), y) for k, v in x.items()}


if __name__ == "__main__":
    torch.set_num_threads(1)
    print(json.dumps(evaluate(sys.argv[1], int(sys.argv[2]), sys.argv[3])))

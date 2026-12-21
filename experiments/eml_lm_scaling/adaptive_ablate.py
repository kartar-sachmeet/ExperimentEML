"""Remove contextual hidden features, retaining byte embeddings, recurrence and output."""

import json
import sys

import torch

from .adaptive_data import battery
from .adaptive_eval import measure
from .adaptive_lm import initial, path
from .adaptive_prose import ContextLM


def evaluate(seed, arm):
    net = ContextLM(seed) if arm == "roles" else initial(seed)
    net.load_state_dict(torch.load(path(seed, arm, "language"), weights_only=True))
    net.eval()
    net.lm.hidden = lambda ids: torch.zeros_like(net.lm.base.embedding(ids))
    return {
        "seed": seed,
        "arm": arm,
        "scores": {
            name: measure(net, rows, name)
            for name, rows in battery()
            if name in ("compact3", "compact5", "send3", "novel3", "reverse3")
        },
    }


if __name__ == "__main__":
    torch.set_num_threads(1)
    for arm in ("answer", "roles"):
        print(json.dumps(evaluate(int(sys.argv[1]), arm)), flush=True)

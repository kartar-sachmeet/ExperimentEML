"""Same held-out graphs, but separate consecutive records by a full read window."""

import json
import sys

import torch

from .parallel_eval import trace
from .parallel_memory import Shape, Trial, checkpoint


@torch.inference_mode()
def compare(seed, depth):
    path = checkpoint("output", "joint", seed, 0.008, 192, depth)
    state = torch.load(path, weights_only=True, map_location="cpu")
    model = Trial("output", "joint", seed, Shape(**state["info"]["shape"])).eval()
    result = {"seed": seed, "depth": depth}
    for stage in ("before", "after"):
        model.load_state_dict(
            state["weights"]
            if stage == "before"
            else torch.load(
                path.with_suffix(".chain.pt"), weights_only=True, map_location="cpu"
            )
        )
        result[stage] = {str(h): trace(model, h, spacing=8) for h in (1, 2, 3)}
    return result


if __name__ == "__main__":
    torch.set_num_threads(1)
    print(json.dumps(compare(int(sys.argv[1]), int(sys.argv[2]))))

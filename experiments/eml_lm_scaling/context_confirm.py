"""Check short prose and one fresh noisy long document pair after rehearsal."""

import json
import math
import sys

import torch
from torch.nn import functional as F

from .context_adapt import test
from .context_bench import load
from .context_short import forward
from .transfer_memory import ROOT
from .transfer_prose import load_stories


@torch.inference_mode()
def confirm(seed, prose):
    model, digest = load(seed)
    result = dict(seed=seed, checkpoint=digest)
    for stage in ("before", "after"):
        if stage == "after":
            model.load_state_dict(
                torch.load(ROOT / f"noisy_{seed}.pt", weights_only=True)
            )
        logits = forward(model, prose[:, :-1], k=32)
        loss = F.cross_entropy(logits.flatten(0, 1), prose[:, 1:].flatten())
        result[stage] = dict(
            bits_per_byte=float(loss) / math.log(2),
            noise=test(model, "noise", 1048576, [53]),
        )
    return result


if __name__ == "__main__":
    torch.set_num_threads(1)
    _, prose = load_stories(sys.argv[2])
    print(json.dumps(confirm(int(sys.argv[1]), prose)))

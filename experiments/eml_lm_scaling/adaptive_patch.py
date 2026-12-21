"""Replace post-read latent vectors across paired prompts while preserving each cache."""

import json

import torch

from .adaptive_data import battery
from .adaptive_eval import both
from .adaptive_lm import initial, path


@torch.inference_mode()
def patch(model, rows):
    x = torch.tensor([list(t) for t, _, _ in rows])
    y = torch.tensor([list(a) for _, a, _ in rows])
    depth = y.shape[1]
    q, cache = model.encode(x)
    cut = (y[::2] != y[1::2]).int().argmax(1).repeat_interleave(2)
    original = q
    for i in range(depth):
        q, _ = model.step(q, cache)
        original, _ = model.step(original, cache)
        # Only swap after the edited edge. Downstream edges remain unchanged.
        other = q[torch.arange(len(q)) ^ 1]
        q = torch.where((i == cut)[:, None], other, q)
    before = model.project(original).argmax(-1)
    after = model.project(q).argmax(-1)
    expected = y[torch.arange(len(y)) ^ 1, -1]
    return {
        "pairs": len(x) // 2,
        "forced": both(before == y[:, -1]),
        "changed_to_counterfactual": both((after == expected) & (before == y[:, -1])),
    }


if __name__ == "__main__":
    torch.set_num_threads(1)
    data = dict(battery())
    for phase in ("core", "language"):
        for seed in (7, 31):
            model = initial(seed).eval()
            model.load_state_dict(
                torch.load(path(seed, "answer", phase), weights_only=True)
            )
            print(
                json.dumps(
                    {
                        "seed": seed,
                        "phase": phase,
                        "scores": {
                            k: patch(model, data[k])
                            for k in (
                                "compact3",
                                "compact5",
                                "send3",
                                "novel3",
                                "reverse3",
                            )
                            if phase == "language" or k.startswith("compact")
                        },
                    }
                ),
                flush=True,
            )

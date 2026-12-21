"""Post hoc test of varied relationship training, preserving the original reader."""

import json
import sys

import torch

from .recurrent_eval import score, suites
from .recurrent_memory import examples, file, load


def run(seed, style):
    model = load(seed, "full_C").train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.002)
    for i in range(180):
        rows = list(
            examples(
                seed * 1000000 + 3000 + i, 5, 1 if i % 4 == 0 else 2, "mixed", style
            )
        )
        optimizer.zero_grad(set_to_none=True)
        model.loss(rows).backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
        optimizer.step()
    model.eval()
    torch.save(model.state_dict(), file(seed, "full_" + style))
    scores = {k: score(model, v) for k, v in suites()}
    for n in (1, 3, 5):
        scores[f"fresh{n}"] = score(
            model, list(examples(441199 + n, 50, n, "mixed", "fresh"))
        )
    return {"seed": seed, "stage": "full_" + style, "scores": scores}


if __name__ == "__main__":
    torch.set_num_threads(1)
    for variant in ("normal", "diverse"):
        print(json.dumps(run(int(sys.argv[1]), variant)), flush=True)
    # Exploratory inference-only check on independent document seeds.
    seed = int(sys.argv[1])
    net = load(seed, "full_diverse")
    for scale in (32, 128):
        net.sharpness = scale
        results = {}
        for style, hops in (
            ("collision", 1),
            ("fresh", 5),
            ("decoy", 1),
            ("normal", 5),
        ):
            kind = "digit" if hops == 1 else "mixed"
            rows = list(examples(853111 + hops, 100, hops, kind, style))
            results[style] = score(net, rows)
        print(
            json.dumps({"seed": seed, "stage": f"scale{scale}", "scores": results}),
            flush=True,
        )

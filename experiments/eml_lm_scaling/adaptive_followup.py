"""Evaluate after explicit role supervision. Also round-trip external Markdown memory."""

import json
import random
import string
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import torch

from .adaptive_data import battery, make
from .adaptive_eval import measure, stories
from .adaptive_lm import initial, path
from .adaptive_prose import FRESH, ContextLM, sentence
from .parallel_memory import load_pinned_corpus, validate
from .profile_memory import MarkdownMemory


def extra():
    for i, template in enumerate(FRESH):
        rng = random.Random(501719 + i)
        yield (
            f"fresh{i}",
            [r for _ in range(50) for r in sentence(make(rng, 3, "compact"), template)],
        )
    rng = random.Random(167244)
    rows = []
    for _ in range(50):
        a, b, c = rng.sample(string.ascii_uppercase, 3)
        facts = [f"{a} gives a bag to {b}. ", f"{a} gives a box to {c}. "]
        rng.shuffle(facts)
        for item, answer in (("bag", b), ("box", c)):
            rows.append(
                (
                    ("".join(facts) + f"Who has the {item} now? Start at {a}").encode(),
                    answer.encode(),
                    (),
                )
            )
    yield "item", rows


@torch.inference_mode()
def external(net):
    with TemporaryDirectory() as root:
        user = Path(root) / "demo"
        query = "Who ends up with it? Start at A"
        got = []
        for answer in ("T", "K"):
            MarkdownMemory(user).remember(
                "parcel", f"A sends it to B. B sends it to {answer}."
            )
            prompt = MarkdownMemory(user).prompt("parcel", query)
            logits, steps = net.predict(torch.tensor([list(prompt)]))
            got.append([answer, int(logits.argmax(1)), int(steps)])
        assert not MarkdownMemory(Path(root) / "other").read()
        MarkdownMemory(user).forget("parcel")
        assert not MarkdownMemory(user).read()
    return got


def run(seed, arm):
    net = ContextLM(seed) if arm == "roles" else initial(seed)
    net.load_state_dict(torch.load(path(seed, arm, "language"), weights_only=True))
    result = {
        "seed": seed,
        "arm": arm,
        "params": sum(p.numel() for p in net.parameters()),
        "scores": {},
    }
    if arm == "roles":
        result["nll"] = validate(
            net.lm, tuple(load_pinned_corpus().batches("test", 8192, 4, 73))
        )
        net.eval()
        for name, rows in battery():
            result["scores"][name] = measure(net, rows, name)
        result["scores"]["stories"] = measure(net, stories(), "stories")
        result["external"] = external(net)
    net.eval()
    for name, rows in extra():
        result["scores"][name] = measure(net, rows, "stories")
    return result


if __name__ == "__main__":
    torch.set_num_threads(1)
    print(json.dumps(run(int(sys.argv[1]), sys.argv[2])))

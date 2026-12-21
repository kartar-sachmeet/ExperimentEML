"""Score paired answers, latent budgets and independent narrative examples."""

import json
import re
import sys
from hashlib import sha256

import torch

from .adaptive_data import STYLES, battery
from .adaptive_lm import initial, path
from .parallel_memory import frame_hash, load_pinned_corpus, validate

STORIES = [
    "At the depot, A gives a box to B. B delivers it to X. C takes another box to Y. Who now has the box that began with A?",
    "B now holds a letter that once belonged to A. B mails it to X. D mails a different letter to Y. Whose hands does the first letter reach?",
    "Two bags left the shop. A took one and C took the other. C gave its bag to Y. A left its bag with X. Who has A's bag?",
    "A sent the file to B, who forwarded it to X. D sent a copy to Y. Who received the file from B?",
    "Y picked up a blue card from C. X picked up the red one from A. Who took the red card?",
    "Before lunch A handed a key to B. After lunch B handed that key to X. D gave a second key to Y. Who has the first key now?",
    "X received the envelope from B after B had collected it from A. Y received a postcard. Where did the envelope end up?",
    "At the meeting, A gave the report to X and C gave the agenda to Y. Which person holds the report?",
    "A lends a pen to B. B returns it to A. Later A lends it to X. Y borrows a ruler. Who has the pen?",
    "C passed a parcel to Y. The parcel from A went to B and then to X. Who finally had the parcel from A?",
]


def stories():
    result = []
    for text in STORIES:
        for swap in (False, True):
            t = text.translate(str.maketrans("XY", "YX")) if swap else text
            result.append(((t + " Answer: ").encode(), b"Y" if swap else b"X", ()))
    return result


def oracle(text, style):
    clause, _query = STYLES[style]
    template = clause.format("!", "@")
    regex = (
        re.escape(template)
        .replace("!", "(?P<src>[A-Z])")
        .replace("@", "(?P<dst>[A-Z])")
    )
    graph = {m["src"]: m["dst"] for m in re.finditer(regex, text.decode())}
    node = chr(text[-1])
    count = 0
    while node in graph:
        node = graph[node]
        count += 1
        if count > 10:
            raise ValueError("cycle")
    return ord(str(count)) if style == "count" else ord(node)


def both(mask):
    return int(mask.view(-1, 2).all(1).sum())


@torch.inference_mode()
def measure(net, rows, name):
    out = []
    depths = []
    budget_scores = []
    for i in range(0, len(rows), 10):
        seqs = [x for x, _, _ in rows[i : i + 10]]
        x = torch.tensor([list(t.rjust(max(map(len, seqs)), b" ")) for t in seqs])
        logits, halt = net(x, 6)
        pred = logits.argmax(-1)
        # Include expired budgets, even when no stop was predicted.
        stop = torch.cat(
            (halt[:, :5] >= 0, torch.ones(len(x), 1, dtype=torch.bool)), dim=1
        )
        depth = stop.int().argmax(1)
        adaptive = pred.gather(1, depth[:, None]).flatten()
        out.append(adaptive)
        depths.append(depth + 1)
        budget_scores.append(
            pred.gather(1, torch.minimum(depth[:, None], torch.arange(6)[None, :]))
        )
        if i == 0:
            actual, exits = net.predict(x)
            torch.testing.assert_close(exits, depth + 1)
            torch.testing.assert_close(actual.argmax(-1), adaptive)
    answers = torch.tensor([y[-1] for _, y, _ in rows])
    depth = torch.cat(depths)
    prediction = torch.cat(out)
    scores = [both(p == answers) for p in torch.cat(budget_scores).T]
    result = {
        "pairs": len(rows) // 2,
        "both": scores[-1],
        "budgets": scores,
        "individual": int((prediction == answers).sum()),
        "changes": int((prediction[::2] != prediction[1::2]).sum()),
        "average_depth": float(depth.float().mean()),
        "depths": torch.bincount(depth, minlength=7)[1:].tolist(),
        "sha": sha256(repr(rows).encode()).hexdigest(),
    }
    if name != "stories":
        style = name[:-1]
        ref = torch.tensor([oracle(x, style) for x, _, _ in rows])
        assert torch.equal(ref, answers)
        result["oracle"] = both(ref == answers)
        result["right_depth"] = (
            int((depth == int(name[-1])).sum()) if style != "count" else None
        )
        result["last_uppercase"] = both(
            torch.tensor([re.findall(rb"[A-Z]", x[:-1])[-1][0] for x, _, _ in rows])
            == answers
        )
    return result


def run(seed, arm, phase):
    net = initial(seed)
    net.load_state_dict(torch.load(path(seed, arm, phase), weights_only=True))
    net.hidden_only = arm == "strict"
    test = tuple(load_pinned_corpus().batches("test", 8192, 4, 73))
    result = {
        "seed": seed,
        "arm": arm,
        "phase": phase,
        "params": sum(p.numel() for p in net.parameters()),
        "nll": validate(net.lm, test),
        "text_hash": frame_hash(test),
        "scores": {},
    }
    net.eval()
    for name, rows in battery():
        if phase == "core" and not name.startswith("compact"):
            continue
        result["scores"][name] = measure(net, rows, name)
    if phase == "language":
        result["scores"]["stories"] = measure(net, stories(), "stories")
    return result


if __name__ == "__main__":
    torch.set_num_threads(1)
    print(json.dumps(run(int(sys.argv[1]), sys.argv[2], sys.argv[3]), allow_nan=False))

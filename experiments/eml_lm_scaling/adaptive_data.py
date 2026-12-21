"""Generate matched questions. Model inputs contain only raw bytes."""

import itertools
import random
import string

STYLES = {
    "compact": ("{}={};", "?{}"),
    "send": ("{} sends it to {}. ", "Who ends up with it? Start at {}"),
    "pass": ("{} passes it to {}. ", "Find the final recipient from {}"),
    "novel": (
        "{} hands the parcel to {}. ",
        "Who finally has the parcel if it starts with {}",
    ),
    "reverse": (
        "{1} got the parcel from {0}. ",
        "Who gets it in the end if it starts at {}",
    ),
    "count": ("{} sends it to {}. ", "How many transfers from {}"),
}


def render(edges, start, style):
    clause, query = STYLES[style]
    return (
        "".join(clause.format(a, b) for a, b in edges) + query.format(start)
    ).encode()


def make(rng, hops, style, extra=0):
    # Same byte inventory after swapping the two outgoing destinations.
    other = hops if style != "count" else (1 if hops != 1 else 3)
    chars = rng.sample(string.ascii_uppercase, hops + other + 2 + extra * 2)
    a = chars[: hops + 1]
    b = chars[hops + 1 : hops + other + 2]
    spare = chars[hops + other + 2 :]
    edges = (
        list(itertools.pairwise(a))
        + list(itertools.pairwise(b))
        + list(zip(spare[::2], spare[1::2]))
    )
    rng.shuffle(edges)
    cut = rng.randint(1, min(hops, other))
    out = []
    for side in (0, 1):
        swap = {a[cut]: b[cut], b[cut]: a[cut]} if side else {}
        graph = [(k, swap.get(v, v)) for k, v in edges]
        route = a[1:] if not side else a[1:cut] + b[cut:]
        label = str(len(route)) if style == "count" else "".join(route)
        out.append((render(graph, a[0], style), label.encode(), tuple(sorted(graph))))
    return out


def training(seed, phase, step):
    rng = random.Random(100000 * seed + step + (20000 if phase == "language" else 0))
    h = 1 if (phase == "core" and step < 80) or rng.random() < 0.45 else 2
    style = (
        "compact"
        if phase == "core"
        else rng.choice(["send", "pass", "send", "pass", "compact"])
    )
    return [r for _ in range(3) for r in make(rng, h, style, 2 - h)]


def battery():
    used = set()
    for seed in (7, 31):
        for phase, steps in (("core", 360), ("language", 240)):
            for step in range(steps):
                used.update(g for _, _, g in training(seed, phase, step))
    for i, (style, h) in enumerate(
        [
            ("compact", 1),
            ("compact", 2),
            ("compact", 3),
            ("compact", 5),
            ("send", 2),
            ("send", 3),
            ("novel", 3),
            ("reverse", 3),
            ("count", 3),
        ]
    ):
        rng = random.Random(81723091 + i)
        rows = []
        while len(rows) < 100:
            pair = make(rng, h, style, max(0, 3 - h))
            if any(g in used for _, _, g in pair):
                continue
            used.update(g for _, _, g in pair)
            rows.extend(pair)
        yield style + str(h), rows

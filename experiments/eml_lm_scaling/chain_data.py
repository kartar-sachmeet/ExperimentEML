"""Synthetic byte-level chain tracing with inventory-matched counterfactuals.

Each prompt contains three disjoint chains of equal length, in shuffled
clause order. Train uses A>B;B>7;...;A? and test reverses the written edge
order as B<-A | 7<-B | ... | from A? . The query names the starting node.
Answers contain exactly one ASCII byte per traversed edge, excluding the
start, with no separators or EOS. For A -> B -> 7 the target is b"B7".
Use answer[:-1] for intermediate supervision and answer[-1:] for the digit.

The local RNG is scoped by seed, hops and style. Different seeds or styles
do not guarantee disjoint graphs. The held-out distinction is the syntax.
"""
import random
import re
from collections.abc import Iterator
from string import ascii_uppercase, digits

Pair = tuple[bytes, bytes, bytes, bytes]
_WIDTH = 3


def _validate(hops: int, style: str) -> None:
    if type(hops) is not int or hops not in (1, 2, 3):
        raise ValueError("hops must be 1, 2 or 3")
    if style not in ("train", "test"):
        raise ValueError("style must be 'train' or 'test'")


def pairs(seed: int, count: int, hops: int, style: str) -> Iterator[Pair]:
    """Yield (prompt1, answer1, prompt2, answer2) byte tuples.

    Within each pair only two destination bytes change. The intervention
    can occur at any depth, including the last edge into the digit.
    """
    _validate(hops, style)
    if type(seed) is not int or type(count) is not int or count < 0:
        raise ValueError("expected integer seed and nonnegative integer count")
    rng = random.Random(f"chain-v1/{seed}/{hops}/{style}")
    for _ in range(count):
        labels = rng.sample(ascii_uppercase, _WIDTH * hops)
        chains = [labels[i*hops:(i+1)*hops] + [digit]
                  for i, digit in enumerate(rng.sample(digits, _WIDTH))]
        # Chain zero is the query. Exchange its suffix with chain one's.
        cut = rng.randrange(1, hops + 1)
        edges = [(path[i], path[i+1]) for path in chains for i in range(hops)]
        rng.shuffle(edges)
        start = chains[0][0]
        swap = {chains[0][cut]: chains[1][cut], chains[1][cut]: chains[0][cut]}

        def render(replace):
            if style == "train":
                clauses = "".join(f"{a}>{replace.get(b, b)};" for a, b in edges)
                return (clauses + start + "?").encode("ascii")
            clauses = "".join(f"{replace.get(b, b)}<-{a} | " for a, b in edges)
            return (clauses + "from " + start + "?").encode("ascii")

        original = "".join(chains[0][1:])
        changed = "".join(chains[0][1:cut] + chains[1][cut:])
        yield render({}), original.encode("ascii"), render(swap), changed.encode("ascii")


def _parse(prompt: bytes, hops: int, style: str):
    _validate(hops, style)
    if not isinstance(prompt, bytes) or len(prompt) > 128:
        raise ValueError("expected a prompt of at most 128 bytes")
    train = style == "train"
    *clauses, query = prompt.split(b";" if train else b" | ")
    match = re.fullmatch(rb"([A-Z])\?" if train else rb"from ([A-Z])\?", query)
    if not match or len(clauses) != _WIDTH * hops:
        raise ValueError("invalid query or clause count")
    start = match[1]
    edges = {}
    for clause in clauses:
        edge = re.fullmatch(rb"([A-Z])>([A-Z0-9])" if train else rb"([A-Z0-9])<-([A-Z])", clause)
        if not edge:
            raise ValueError("invalid edge")
        source, dest = edge.groups() if train else edge.groups()[::-1]
        if source in edges:
            raise ValueError("duplicate source")
        edges[source] = dest

    # Walk all roots, including distractors. Reject cyclic or disconnected
    # leftovers, shared suffixes, dangling nodes and premature terminals.
    roots = edges.keys() - set(edges.values())
    if len(roots) != _WIDTH or start not in roots or len(set(edges.values())) != len(edges):
        raise ValueError("expected disjoint chains and a root query")
    visited = set()
    paths = {}
    for root in roots:
        node = root
        path = []
        for _ in range(hops):
            if node in visited or node not in edges:
                raise ValueError("ambiguous or incomplete path")
            visited.add(node)
            node = edges[node]
            path.append(node)
        if not node.isdigit():
            raise ValueError("expected a final digit")
        paths[root] = b"".join(path)
    return start, edges, paths[start]


def execute(prompt: bytes, hops: int, style: str) -> bytes:
    """Independently parse and execute a prompt, raising ValueError on invalid input."""
    return _parse(prompt, hops, style)[2]


def verify_pair(pair: Pair, hops: int, style: str) -> bool:
    """Return True for a valid swap and both exact answers, otherwise raise ValueError."""
    p, a, q, b = pair
    start, left, expected = _parse(p, hops, style)
    other, right, changed = _parse(q, hops, style)
    if not isinstance(a, bytes) or not isinstance(b, bytes) or (a, b) != (expected, changed):
        raise ValueError("incorrect intermediate or final answer")
    if start != other or list(left) != list(right) or a[-1] == b[-1]:
        raise ValueError("expected identical query and clause order, different final digit")
    edits = [k for k in left if left[k] != right[k]]
    if len(edits) != 2 or [left[k] for k in edits] != [right[k] for k in reversed(edits)]:
        raise ValueError("expected exactly one destination swap")
    return True

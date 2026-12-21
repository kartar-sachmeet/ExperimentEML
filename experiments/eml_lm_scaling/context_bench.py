"""Fresh paired documents. Six queries share a prefix. No labels enter search."""

import argparse
from hashlib import sha256
import json
from time import perf_counter

import numpy as np
import torch

from .selective_context import Prefix
from .transfer_memory import ROOT, LocalLM

LARGE = 1 << 20
KINDS = ("plain", "noise", "updates")
MODES = {
    "dense": {},
    "top32": {"k": 32},
    "window_top32": {"k": 32, "local": 2048},
    "sharper": {"temperature": 0.5},
}


def document(n, kind, rep):
    """Six queried keys, three swapped pairs of assignments. Same byte inventory on both sides."""
    rng = np.random.default_rng(781124 + 100 * rep + n)
    alphabet = b"abcdefghijklmnopqrstuvwxyz "
    count = 0
    if kind == "noise":
        alphabet += b"GHIJKLMNOPQRSTUVWXYZ0123456789:= "
        count = max(32, n // 256)
    elif kind.startswith("decoys"):
        count = int(kind[6:])
    elif kind not in KINDS:
        raise ValueError(kind)
    if n < 512 or count + 12 > (n - 32) // 32:
        raise ValueError("document too short")
    buf = bytearray(
        rng.choice(np.frombuffer(alphabet, dtype=np.uint8), n - 1).tobytes()
    )
    buf[-1] = ord("?")
    offsets = rng.choice((n - 32) // 32, 12 + count, replace=False) * 32
    offsets += rng.integers(0, 16, size=len(offsets))
    digits = rng.choice(10, 6, replace=False)
    seps = [b" := "] * 6 if kind == "plain" else [b" := ", b" has ", b"="] * 2
    rng.shuffle(seps)

    def write(pos, key, sep, value):
        fact = bytes([key]) + sep + bytes([48 + int(value)])
        buf[pos : pos + len(fact)] = fact
        return int(pos + len(fact) - 1)

    for pos in offsets[12:]:
        write(pos, int(rng.integers(71, 73)), b" := ", rng.integers(10))
    positions = []
    for j in range(6):
        if kind == "updates":
            old, latest = sorted((offsets[j], offsets[6 + j]))
            write(old, 65 + j, seps[j], (int(digits[j]) + 3) % 10)
            positions.append(latest)
        else:
            positions.append(offsets[j])
    for values in (digits, digits[[1, 0, 3, 2, 5, 4]]):
        queries = []
        for j, v in enumerate(values):
            key = 65 + j
            pos = write(positions[j], key, seps[j], v)
            queries.append((key, 48 + int(v), pos))
        yield bytes(buf), queries


def load(seed):
    path = ROOT / f"stories_continue_{seed}.pt"
    model = LocalLM(8).eval()
    model.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
    return model, sha256(path.read_bytes()).hexdigest()


@torch.inference_mode()
def probe(model, n, kind, rep):
    modes = dict(MODES)
    if n == 32768:
        modes.update({f"top{k}": {"k": k} for k in (4, 8, 64, 256)})
    rows = {name: [] for name in modes}
    hashes = []
    prefill = 0.0
    for text, queries in document(n, kind, rep):
        hashes.append(sha256(text).hexdigest())
        start = perf_counter()
        p = Prefix(model, text)
        prefill += perf_counter() - start
        for name, opts in modes.items():
            hits = []
            found = 0
            for key, answer, pos in queries:
                logits, ids, _ = p.ask(key, **opts)
                hits.append(int(logits.argmax()) == answer)
                found += int(ids is None or (ids == pos).any())
            rows[name].append((hits, found))
        del p
    results = {}
    for name, ((a, fa), (b, fb)) in rows.items():
        results[name] = dict(
            paired=sum(x and y for x, y in zip(a, b)),
            correct=sum(a) + sum(b),
            target_selected=fa + fb,
        )
    return dict(
        n=n, kind=kind, rep=rep, hashes=hashes, prefill_s=prefill, results=results
    )


def cases():
    for n in (2048, 32768, 131072, LARGE):
        for kind in KINDS:
            for rep in range(3):
                yield n, kind, rep
    for count in (0, 8, 32, 128, 512):
        for rep in range(3):
            yield 32768, f"decoys{count}", rep


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("seed", type=int)
    args = parser.parse_args()
    torch.set_num_threads(1)
    model, digest = load(args.seed)
    for case in cases():
        print(
            json.dumps(dict(seed=args.seed, checkpoint=digest, **probe(model, *case))),
            flush=True,
        )

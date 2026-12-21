"""Rebuild the fixed-point witness and collect raw CPU results from independent runs."""

import io
import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch

from . import equivalent
from .equivalence_circuit import replay
from .equivalence_run import CORPUS, ROOT, SHAPE, EquivalentLM

SEEDS = (7, 31, 73)


@torch.no_grad()
def sample():
    # Uniform sub-sample plus worst exponential term per call.
    original = equivalent.product
    generator = torch.Generator().manual_seed(7)
    uniform = []
    extreme = []

    def record(x, y):
        a, b = torch.broadcast_tensors(x, y)
        peak = torch.maximum(*equivalent.parts(x)) + torch.maximum(*equivalent.parts(y))
        a, b = a.flatten(), b.flatten()
        idx = torch.randint(len(a), (64,), generator=generator)
        uniform.append(torch.stack((a[idx], b[idx]), 1))
        i = peak.argmax()
        extreme.append(torch.stack((a[i], b[i])))
        return original(x, y)

    x = torch.tensor(np.load(CORPUS)["frames_test"][:4, :32], dtype=torch.long)
    for seed in SEEDS:
        model = EquivalentLM(SHAPE).double()
        model.load_state_dict(torch.load(ROOT / f"{seed}.pt", weights_only=True)[1])
        with patch.object(equivalent, "product", record):
            model(x)
    return torch.cat(uniform), torch.stack(extreme)


def balanced(x):
    # Return logarithms of both positive parts, softplus(x) and softplus(-x).
    return torch.logaddexp(x, torch.zeros_like(x)).log(), torch.logaddexp(
        -x, torch.zeros_like(x)
    ).log()


def lane_terms(args, exe):
    buf = io.StringIO()
    np.savetxt(buf, args.reshape(-1, 2).numpy())
    raw = subprocess.check_output([exe], input=buf.getvalue(), text=True)
    return np.fromstring(raw, sep=" ").reshape(-1, 4)


@torch.no_grad()
def mixed_replay(parts, exe):
    # Only the four term exponentials in product() go through the RTL.
    # Keep decomposition, final summation and other operations in double.
    calls = []

    def mixed(x, y):
        x, y = torch.broadcast_tensors(x, y)
        a, b = parts(x.flatten())
        c, d = parts(y.flatten())
        args = torch.stack([torch.stack([i, j], 1) for i in (a, b) for j in (c, d)], 1)
        terms = lane_terms(args, exe)
        calls.append((terms.size, int((terms == (2**31 - 1) / 2**24).sum())))
        return torch.from_numpy(terms @ np.array([1.0, -1.0, -1.0, 1.0])).reshape(
            x.shape
        )

    m = EquivalentLM(SHAPE).double()
    m.load_state_dict(torch.load(ROOT / "7.pt", weights_only=True)[1])
    x = torch.tensor([[17, 29]])
    ref = m(x)
    with patch.object(equivalent, "parts", parts):
        fp = m(x)
        with patch.object(equivalent, "product", mixed):
            rtl = m(x)
    return {
        "terms": sum(n for n, _ in calls),
        "saturated": sum(n for _, n in calls),
        "fp_max_delta": (fp - ref).abs().max().item(),
        "mixed_max_delta": (rtl - ref).abs().max().item(),
        "argmax": [m.argmax(-1).tolist() for m in (ref, rtl)],
    }


def hardware(exe):
    uniform, extreme = sample()
    cases = torch.cat(
        [uniform, extreme, torch.tensor([[3.0, 3.0]], dtype=torch.double)]
    )
    return {
        name: dict(
            **simulate(cases, len(uniform), parts, exe), model=mixed_replay(parts, exe)
        )
        for name, parts in [("original", equivalent.parts), ("softplus", balanced)]
    }


def simulate(cases, count, parts, exe):
    a, b = parts(cases[:, 0])
    c, d = parts(cases[:, 1])
    args = torch.stack([torch.stack([i, j], 1) for i in (a, b) for j in (c, d)], 1)
    terms = lane_terms(args, exe)
    got = terms @ np.array([1.0, -1.0, -1.0, 1.0])
    expected = cases.prod(1).numpy()

    def report(i):
        error = got[i] - expected[i]
        worst = np.argmax(abs(error))
        return {
            "n": len(error),
            "max_exp": float(args[i].sum(-1).exp().max()),
            "saturated_terms": int((terms[i] == (2**31 - 1) / 2**24).sum()),
            "max_error": float(abs(error[worst])),
            "rmse": float(np.sqrt(np.mean(error**2))),
            "worst_inputs": cases[i][worst].tolist(),
            "expected": float(expected[i][worst]),
            "rtl": float(got[i][worst]),
        }

    return {
        "random": report(slice(0, count)),
        "peak": report(slice(count, -1)),
        "stress": report(slice(-1, None)),
    }


def report(exe):
    torch.set_num_threads(1)
    results = [
        {
            "train": json.loads((ROOT / f"{s}.json").read_text()),
            "extended": json.loads((ROOT / f"{s}-extended.json").read_text()),
            "evaluation": json.loads((ROOT / f"{s}-eval.json").read_text()),
        }
        for s in SEEDS
    ]
    for row in results:
        assert row["train"]["ranges"]["tail_bound"] < 1e-15
        assert row["evaluation"]["ranges"]["tail_bound"] < 1e-15
    circuit = replay()
    rtl = hardware(exe)
    print(rtl)
    print(
        "mean NLL",
        np.mean([r["evaluation"]["language"]["nll"] for r in results], axis=0),
    )
    print("seconds", np.sum([r["train"]["seconds"] for r in results], axis=0))
    print(
        "primary predictions",
        sum(
            d["count"]
            for r in results
            for k, d in r["evaluation"].items()
            if k != "ranges"
        ),
    )
    dest = Path("docs/research/equivalence.json")
    dest.write_text(
        json.dumps(
            {
                "trained_circuit": replay(trained=True),
                "circuit": circuit,
                "runs": results,
                "rtl": rtl,
            },
            indent=2,
            allow_nan=False,
        )
        + "\n"
    )


if __name__ == "__main__":
    report(sys.argv[1])

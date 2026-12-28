"""Independent real-domain Log8 rewrite probes. Run this file to regenerate the JSON."""

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = HERE / "codex_quant_study.json"
SOURCE = "docs/research/R2_4WAY_POST_ROUTE_SILICON.json"
TILE = "tile16_r2_log8"
SILICON = json.loads((ROOT / SOURCE).read_text())
DESIGN = SILICON["designs"][TILE]
PJ = DESIGN["energy_pj_per_mac"]
SEED = 251226
N = 32
BATCH = 64
WEIGHTS = [
    (1, 1, 0, 0),
    (1, 1, 100, 0.1),
    (1, 1, 500, 0.1),
    (1, 1, 2000, 0.1),
    (2, 4, 500, 1),
]


def encode(x):
    x = np.asarray(x, dtype=np.float64)
    peak = np.max(abs(x), axis=-1, keepdims=True)
    peak = np.where(peak == 0, 1.0, peak)
    a = abs(x) / peak
    code = np.rint(1 - 8 * np.log2(np.maximum(a, 2**-16))).clip(1, 127)
    return np.where(a < 2**-16.75, 0, code + 128 * (x < 0)).astype(np.uint8), peak


def log8(x):
    code, peak = encode(x)
    mag = (code & 127).astype(float)
    return (
        peak
        * np.where(code >= 128, -1.0, 1.0)
        * np.where(mag == 0, 0.0, np.exp2((1 - mag) / 8))
    )


def rules():
    for book, names in [
        ("n6_xy", ("law_9", "law_17", "law_32")),
        ("proposed_lean", ("proposed_law_23", "proposed_law_43")),
    ]:
        rows = json.loads((ROOT / f"laws/rules_{book}.json").read_text())
        for name in names:
            (row,) = [r for r in rows if r["name"] == name]
            sides = ["rhs", "lhs"] if book == "proposed_lean" else ["lhs", "rhs"]
            yield name, sides, [row[s + "_hex"] for s in sides]


def scalar(tree, x, y, quant=False):
    tokens = iter(bytes.fromhex(tree))
    cast = log8 if quant else np.asarray
    leaves = [np.ones_like(x), cast(x), cast(y)]
    gates = {}

    def visit():
        token = next(tokens)
        if token != 255:
            return leaves[token], token, 0
        a, left, da = visit()
        b, right, db = visit()
        key = left, right
        if key not in gates:
            if np.any(b <= 0):
                raise ValueError("outside positive log domain")
            gates[key] = cast(np.exp(a) - np.log(b))
        return gates[key], key, 1 + max(da, db)

    value, _, depth = visit()
    assert next(tokens, None) is None and np.isfinite(value).all()
    return value, len(gates), depth


def scalar_inputs(name):
    rng = np.random.default_rng(SEED)
    low, high = {"law_9": (-0.5, 1.0), "proposed_law_43": (4.0, 4.1)}.get(
        name, (2.0, 2.1)
    )
    if name == "proposed_law_23":
        return rng.uniform(0.9, 1.0, (512, 2)), rng.uniform(4.5, 4.6, (512, 2))
    x = rng.uniform(low, high, (512, 2))
    return x, rng.uniform(1 if name == "law_9" else 2, 2.1, x.shape)


def audit():
    result = {}
    for name, sides, trees in rules():
        x, y = scalar_inputs(name)
        ref, other = [scalar(t, x, y)[0] for t in trees]
        np.testing.assert_allclose(ref, other, rtol=1e-11, atol=1e-12)
        runs = [scalar(t, x, y, True) for t in trees]
        errors = [abs(v - ref) for v, _, _ in runs]
        diff = errors[1] - errors[0]
        tol = 1e-12 * np.maximum(1.0, abs(ref))
        witnesses = {}
        for label, index in [("worst", diff.argmax()), ("best", diff.argmin())]:
            i, j = map(int, np.unravel_index(index, diff.shape))
            witnesses[label] = dict(
                row=i,
                lane=j,
                x=x[i].tolist(),
                y=y[i].tolist(),
                reference=ref[i, j],
                outputs=[v[i, j] for v, _, _ in runs],
                absolute_errors=[e[i, j] for e in errors],
            )
        result[name] = dict(
            sides=sides,
            trees=trees,
            probes=diff.size,
            max_float64_relative_gap=float(np.max(abs(ref - other) / abs(ref))),
            worse=int((diff > tol).sum()),
            better=int((diff < -tol).sum()),
            candidates=[
                dict(gates=g, depth=d, mae=e.mean(), energy_pj=g * PJ)
                for (_, g, d), e in zip(runs, errors)
            ],
            witnesses=witnesses,
        )
    return result


def inputs(task, case, seed):
    rng = np.random.default_rng(seed)
    a, b = rng.uniform(-1, 1, (2, BATCH, N, N))
    if task == "attention":
        a /= np.sqrt(N)
        if case == "single":
            b[:, :, 0] += 16
        elif case != "uniform":
            b += 8
        if case == "sink":
            b[:, 0, :] += 64
        if case in ("sink", "paired"):
            a[:, :, N // 2 :] = -a[:, :, : N // 2]
    elif case != "uniform":
        a[:, :, 0 if case == "peaked" else -1] *= 32
    return a, b


def fit(a, b):
    return np.sqrt(abs(a).max(axis=(0, 1)) / abs(b).max(axis=(0, 1)))


def evaluate(task, method, a, b, scale, quant=False):
    if method == "center8":
        b = b - b[:, :1]
    elif method == "mean":
        b = b - b.mean(axis=1, keepdims=True)
    elif method == "median":
        b = b - np.median(b, axis=1, keepdims=True)
    elif method == "smooth":
        a, b = a / scale, b * scale
    elif method != "identity":
        raise ValueError(method)
    if quant:
        a, b = log8(a), log8(b)
    out = a @ b.swapaxes(-1, -2)
    if task == "attention":
        out = np.exp(out - out.max(axis=-1, keepdims=True))
        out /= out.sum(axis=-1, keepdims=True)
    return out


# Balanced dot reductions, bitonic sort (15 layers for 32 tokens).
EXTRA = {
    "identity": (0, 0),
    "center8": (N * N, 1),
    "mean": (2 * N * N, 7),
    "median": (N * N + N * (15 * N // 2 + 2), 18),
    "smooth": (2 * N * N, 1),
}


def metrics(task, case, seed, scale):
    a, b = inputs(task, case, seed)
    ref = evaluate(task, "identity", a, b, scale)
    methods = (
        ["identity", "center8", "mean", "median"]
        if task == "attention"
        else ["identity", "smooth"]
    )
    rows = {}
    for method in methods:
        exact = evaluate(task, method, a, b, scale)
        np.testing.assert_allclose(exact, ref, rtol=1e-12, atol=1e-13)
        err = evaluate(task, method, a, b, scale, True) - ref
        extra, depth = EXTRA[method]
        rows[method] = dict(
            gates=N**3 + extra,
            depth=6 + depth,
            energy_pj=(N**3 + extra) * PJ,
            extra_pj=extra * PJ,
            max_float64_gap=abs(exact - ref).max(),
            rmse=np.sqrt(np.mean(err**2)),
            error=np.sqrt(np.mean(err**2) / np.mean(ref**2)),
        )
    return rows


def objectives(row):
    return np.array(
        [
            row["gates"] / N**3,
            row["depth"] / 6,
            row["error"],
            row["energy_pj"] / (N**3 * PJ),
        ]
    )


def compare(rows):
    points = {k: objectives(r) for k, r in rows.items()}
    front = [
        k
        for k, p in points.items()
        if not any(np.all(q <= p) and np.any(q < p) for q in points.values())
    ]
    sweep = []
    for weights in WEIGHTS:
        costs = {k: p @ weights for k, p in points.items()}
        sweep.append(
            dict(weights=weights, costs=costs, winner=min(costs, key=costs.get))
        )
    return dict(rows=rows, pareto=front, sweep=sweep)


def study():
    tasks = {}
    for task, shift in [("attention", "sink"), ("matmul", "moved")]:
        scale = fit(*inputs(task, "peaked", SEED)) if task == "matmul" else None
        cases = {
            case: compare(metrics(task, case, seed, scale))
            for case, seed in [
                ("peaked", SEED),
                ("uniform", SEED + 1),
                (shift, SEED + 2),
            ]
        }
        if task == "attention":
            cases["single"] = compare(metrics(task, "single", SEED, scale))
            cases["paired"] = compare(metrics(task, "paired", SEED + 2, scale))
        transfer = []
        for cal, test in zip(cases["peaked"]["sweep"], cases[shift]["sweep"]):
            chosen, oracle = cal["winner"], test["winner"]
            transfer.append(
                dict(
                    weights=cal["weights"],
                    frozen=chosen,
                    oracle=oracle,
                    heldout_error=cases[shift]["rows"][chosen]["error"],
                    regret=test["costs"][chosen] - test["costs"][oracle],
                )
            )
        tasks[task] = dict(
            scale=None if scale is None else scale.tolist(),
            cases=cases,
            transfer=transfer,
        )
    return dict(
        seed=SEED,
        batch=BATCH,
        width=N,
        grade="EMPIRICAL_SYNTHETIC_FLOAT64",
        energy=dict(
            grade="ANALYTICAL_HARDWARE_MODEL",
            source=SOURCE,
            tile=TILE,
            zero_delay_pj_per_mac=PJ,
            sdf_pj_per_mac=DESIGN["sdf_energy_pj_per_mac"],
            approx_glitch_pj_per_mac=SILICON["claude_approx_glitch_pj_per_mac"][TILE],
        ),
        scalar=audit(),
        vectors=tasks,
    )


if __name__ == "__main__":
    OUTPUT.write_text(json.dumps(study(), indent=2, allow_nan=False) + "\n")

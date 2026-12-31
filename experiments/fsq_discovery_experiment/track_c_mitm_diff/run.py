"""Run both CPU comparisons from the repository root."""

import json
from pathlib import Path

from . import typed_law_diffusion, typed_mitm

OUT = Path("docs/research/FSQ_TRACK_C_MITM_DIFF")


def summary(data):
    for name, r in data["mitm"].items():
        yield (
            f"{name} {r['solved']}/{r['total']}, floors {r['floor_recovered']}/4, "
            f"collisions {r['collision_pct']:.2f}%, {r['ms_per_target']:.3f} ms/target"
        )
    diff = data["diffusion"]
    for arm in ("flat", "typed"):
        r = diff[arm]
        yield (
            f"{arm} diffusion /{r['draws']} syntax {r['syntax']}, nonreflexive PASS {r['pass']}, "
            f"congruent {r['congruent']}, novel {r['novel']}, unique {r['unique']}"
        )
    yield (
        f"{diff['train']}/{diff['heldout']} train/held out, {diff['steps']} steps × 2, "
        f"{diff['typed']['params']} parameters each, {diff['seconds']} s CPU wall time"
    )


def main():
    data = {
        "mitm": typed_mitm.benchmark(),
        "diffusion": typed_law_diffusion.benchmark(),
    }
    OUT.with_suffix(".json").write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n"
    )
    print("TRACK_C_DONE", *summary(data), sep="\n")


if __name__ == "__main__":
    main()

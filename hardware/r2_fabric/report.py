"""Regenerate the sweep and real-weight receipt from the repository root."""

import json
import sys
from dataclasses import asdict, replace
from itertools import product

from .simulator import ARTIFACT, FORMATS, LINKS, MESH, MODELS, Config, minimum, simulate
from .verify_sharded import run

OUTPUT = ARTIFACT.with_name("R2_MULTI_CHIP_FABRIC.json")
CHIPS = (1, 4, 8, 16, 64)
BATCHES = (1, 4, 16, 32)
CONTEXTS = (2048, 32768)


def grid():
    for name, fmt, b, t in product(MODELS, FORMATS, BATCHES, CONTEXTS):
        m = MODELS[name]
        for mode in ("TP", "PP", "CP", "EP"):
            if mode == "EP" and not m.experts:
                continue
            required = minimum(m, FORMATS[fmt], b, t, mode, Config())
            rows = {}
            for p in CHIPS:
                if mode == "PP" and p > m.layers:
                    rows[str(p)] = {"invalid": "more stages than layers"}
                    continue
                rows[str(p)] = simulate(name, fmt, b, t, p, mode)
            yield {
                "model": name,
                "format": fmt,
                "B": b,
                "T": t,
                "mode": mode,
                "minimum_chips": required,
                "by_chips": rows,
            }


def sensitivity():
    # Cross both tiers for a fitting dense and a fitting sparse case.
    for model, p in (("Llama3-70B", 8), ("V3-671B", 16)):
        for tiles, name, tree in product(MESH, LINKS, (False, True)):
            link = LINKS[name]
            cfg = Config(tiles=tiles, link=link, tree=tree)
            variants = {"base": cfg}
            for factor in (0.5, 2):
                for key in ("wire_pj_bit_hop", "hop_ns", "mesh_bytes_cycle"):
                    variants[f"{key}*{factor}"] = replace(
                        cfg, **{key: getattr(cfg, key) * factor}
                    )
                for key in ("send_GBs", "alpha_ns", "pj_bit"):
                    value = getattr(link, key) * factor
                    if name.startswith("NVLink") and key == "pj_bit":
                        value = 2 if factor < 1 else 4
                    variants[f"{key}={value}"] = replace(
                        cfg, link=replace(link, **{key: value})
                    )
            yield {
                "model": model,
                "chips": p,
                "tiles": tiles,
                "link": name,
                "tree": tree,
                "format": "center8+k2",
                "B": 4,
                "T": 2048,
                "variants": {
                    k: simulate(model, "center8+k2", 4, 2048, p, cfg=v)
                    for k, v in variants.items()
                },
            }


if __name__ == "__main__":
    data = {
        "defaults": asdict(Config()),
        "links": {k: asdict(v) for k, v in LINKS.items()},
        "models": {k: asdict(v) for k, v in MODELS.items()},
        "verification": run(sys.argv[1]),
        "grid": list(grid()),
        "sensitivity": list(sensitivity()),
    }
    OUTPUT.write_text(
        "{\n"
        + ",\n".join(
            json.dumps(k)
            + ": "
            + (
                "[\n" + ",\n".join(map(json.dumps, v)) + "\n]"
                if isinstance(v, list)
                else json.dumps(v)
            )
            for k, v in data.items()
        )
        + "\n}\n"
    )

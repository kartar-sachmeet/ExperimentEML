"""Replay the seed-417 tiled test or its original serial controls on routed gates."""
from random import Random
import sys

from . import host, host_reuse, replay


def matched(variant):
    rng = Random(417)
    weights = [rng.randbytes(16) for _ in range(2)]
    vectors = [rng.randbytes(16) for _ in range(32)]
    if variant == "reuse":
        cycles = host_reuse.encode_tiled(weights, vectors)
        outputs = host_reuse.reference(cycles)
        rows = host_reuse.combine_tiles(host_reuse.decode_batch(cycles, outputs))
        expected = [tuple(host.dot_oracle(0, x, w) for w in weights) for x in vectors]
        if rows != expected or len(cycles) != 1933:
            raise ValueError("tiled replay mismatch")
        return cycles, outputs
    if variant not in ("log", "paired_log", "paired_int"):
        raise ValueError(variant)
    mode = int(variant == "paired_int")
    cycles = [host.cmd_reset()]
    for x in vectors:
        for w in weights:
            cycles.extend(host.encode_dot_transaction(mode, x, w, check_count=True))
    model = host.ReferenceChip(with_int8=variant != "log")
    return cycles, [p.uo_out for p in model.run(cycles)]


if __name__ == "__main__":
    variant, gates, cells = sys.argv[1:]
    top = "tt_um_r1_log8_reuse" if variant == "reuse" else "tt_um_r1_dot"
    replay.simulate(zip(*matched(variant), strict=True), gates, cells, True, top=top)

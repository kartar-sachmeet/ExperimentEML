"""One DeepSeek-R1-Distill-Qwen-1.5B decode step, amortized per output token."""

import json
from dataclasses import asdict, dataclass
from math import ceil, isclose
from pathlib import Path

ARTIFACT = (
    Path(__file__).resolve().parents[2] / "docs/research/R2_SILICON_ARCHITECTURE.json"
)
# See the study for source boundaries. Writes without published data use parity.
SRAM = {
    "45nm": (5 / 32, 5 / 32),
    "28nm": (0.0084, 0.0084 * 484 / 650),
    "7nm": (10.9 / 96, 10.9 / 96),
}
DRAM = {"HBM2": 3.97, "LPDDR5": 6.6}
MODES = {"center8": "log8", "k2": "log8", "int8": "int8", "bf16": "bf16"}
V2_MODES = {**MODES, "center8+k2": "log8"}
BATCHES = (1, 4, 8, 16, 32)


@dataclass(frozen=True)
class Config:
    batch: int = 4
    context: int = 2048  # including current token, which is forwarded
    read_pj_bit: float = 5 / 32
    write_pj_bit: float = 5 / 32
    dram_pj_bit: float = 3.97
    bandwidth_GBs: float = 256
    sram_um2_bit: float = 0.346 / 0.7
    idle_mw: float = 0  # optional extra system baseline over entire schedule
    extra_pj: float = 0


def schedule(cfg, passes):
    """Counts per token. Overlap within a matrix only, two rows per cycle."""
    b, t = cfg.batch, cfg.context
    groups = ceil(b / 4)
    # (matrix count per step, output rows, depth, quartets per matrix)
    matrices = [
        (28 * 2, 1536, 1536, groups),  # Q, O
        (28 * 2, 256, 1536, groups),  # K, V
        (28 * 2, 8960, 1536, groups),  # gate, up
        (28, 1536, 8960, groups),
        (1, 151936, 1536, groups),
        (28 * 2 * b * passes, t, 128, 2),  # 6 GQA queries as 4 + 2
        (28 * 2 * b, 128, t, 2),
    ]
    cold = issue = drain = stall = tail = 0
    for count, rows, depth, quartets in matrices:
        bursts = ceil(rows / 64) * quartets
        cold += count * depth
        issue += count * bursts * depth
        drain += count * bursts * 128
        stall += count * (bursts - 1) * max(0, 128 - depth)
        tail += count * (1 + 128 + 4)  # capture, row pairs, pipeline flush
    return {
        k: v / b
        for k, v in {
            "cold": cold,
            "issue": issue,
            "drain": drain,
            "stall": stall,
            "tail": tail,
        }.items()
    }


def estimate(measured, mode, cfg=Config()):
    B, T = cfg.batch, cfg.context
    if (
        B < 1
        or not 1 <= T <= 8960
        or cfg.bandwidth_GBs <= 0
        or min(asdict(cfg).values()) < 0
    ):
        raise ValueError("invalid workload or cost")
    v2 = "scalar" in measured
    fmt = (V2_MODES if v2 else MODES)[mode]
    if v2:
        tile, vec = measured[fmt]["issue"], measured["scalar"]
    else:
        tile, vec = measured[fmt]["gated"], measured["vector"]
    width = 2 if fmt == "bf16" else 1
    passes = 2 if mode in ("k2", "center8+k2") else 1
    L, H, F, V, D, Q, K = 28, 1536, 8960, 151936, 128, 12, 2
    kv = K * D
    weights = L * (2 * H * H + 2 * H * kv + 3 * H * F) + H * V
    rows = L * (3 * H + 2 * kv + 2 * F) + V
    # Each projection row has a 32-bit peak. Additional parameters are
    # Q16 norm, QKV biases, a shared RoPE row, and one embedding lookup.
    params = 4 * (rows + (2 * L + 1) * H + L * (H + 2 * kv) + D)
    kv_payload = L * kv * (passes + 1) * width
    kv_scales = L * K * (passes + 1) * 4
    anchor = L * kv * 4 if mode in ("center8", "center8+k2") else 0
    traffic = {
        "weights": weights * width / B,
        "parameters": params / B,
        "embedding": 4 * H,
        "kv_read": (T - 1) * kv_payload,
        "kv_write": kv_payload,
        "kv_scales": T * kv_scales,
        "anchor_read": anchor if T > 1 else 0,
        "anchor_write": anchor if T == 1 else 0,
    }
    # Physical quartet reused sequentially. GQA schedules 6 queries as 4+2.
    groups = ceil(B / 4)
    proj_reads = weights * width * groups / B
    padded = ceil(T / 64) * 64
    att_reads = L * K * ceil(Q / K / 4) * D * (passes * padded + T) * width
    issues = (proj_reads + att_reads) / (64 * width)
    tile_cycles = issues * tile["cycles"] / 64
    qk = L * Q * T
    drains = rows + qk * passes + L * H
    # One log encoding or scratch operation per element where indicated.
    ops = {
        "dot_drain": 18 * drains,
        "norm": (2 * L + 1) * (1 + 3 * H),
        "rope": 3 * L * (H + kv),
        "center": L * kv if anchor else 0,
        "key_encode": L * kv * (1 + 3 * (passes - 1)),
        "softmax": L * Q + 4 * qk,
        "swiglu": 4 * L * F,
        "residual_bias": L * (3 * H + 2 * kv),
        "output_encode": rows,
    }
    if v2:
        timing = schedule(cfg, passes)
        assert isclose(timing["issue"], issues)
        tile_cycles = issues
        ops["dot_drain"] = timing["drain"]
    vector_cycles = sum(ops.values())
    # Local SRAM: weight banks plus packed activations and Q16 scratch.
    # Charge two reads and one write per non-drain micro-op, and a sum,
    # scale and result per drain. Include explicit KV staging.
    accesses = vector_cycles - ops["dot_drain"] + drains
    local_read = {
        "weights": proj_reads,
        "kv": att_reads,
        "activation": issues * 4 * width,
        "scratch": 8 * accesses,
        "metadata": params / B + T * kv_scales + traffic["anchor_read"],
    }
    local_write = {
        "weights": traffic["weights"],
        "kv": T * kv_payload,
        "activation": width * (rows + qk),
        "scratch": 4 * (accesses + drains),
        "metadata": params / B + T * kv_scales + traffic["anchor_write"] + 4 * H,
    }
    # In v2 the cluster owns the drain, only scalar work is serialized.
    elapsed = tile_cycles + vector_cycles
    if v2:
        scalar = vector_cycles - timing["drain"]
        elapsed = scalar + sum(timing[k] for k in ("cold", "issue", "stall", "tail"))
    else:
        scalar = vector_cycles
    # Bulk transfers overlapped. Period fixed to VCD.
    ns = max(10 * elapsed, sum(traffic.values()) / cfg.bandwidth_GBs)
    energy = {
        "tile": tile_cycles * 10 * tile["mW"][-1],
        "vector": scalar * 10 * vec["mW"][-1],
        "idle": (ns - 10 * tile_cycles) * tile["mW"][2]
        + (ns - 10 * scalar) * vec["mW"][2]
        + ns * cfg.idle_mw,
        "sram_read": 8 * sum(local_read.values()) * cfg.read_pj_bit,
        "sram_write": 8 * sum(local_write.values()) * cfg.write_pj_bit,
        "dram": 8 * sum(traffic.values()) * cfg.dram_pj_bit,
        "other": cfg.extra_pj,
    }
    if v2:
        # Both traces include the same cluster leakage. Use the incremental
        # total for each pair, including pairs retired outside issue windows.
        delta = measured[fmt]["overlap"]["mW"][-1] - tile["mW"][-1]
        energy["pipeline"] = timing["drain"] * 10 * delta
        # Counterfactual: hold issue until each capture, drain and flush
        # completes. Same two lanes, dynamic work and memory costs.
        serialized = scalar + timing["cold"] + issues + timing["drain"] * 133 / 128
        hidden_ns = max(0, serialized * 10 - ns)
        overlap_saved = hidden_ns * (tile["mW"][2] + vec["mW"][2] + cfg.idle_mw)
    # Stream logits. Allow 2 MLP intermediates, 4 hidden vectors and
    # one head of scores per context. Reuse weight banks for KV.
    capacity = 2 * 64 * F * width + 4 * B * (2 * F + 4 * H + T)
    logic = (tile["area_um2"] + vec["area_um2"]) / 1e6
    area = logic + capacity * 8 * cfg.sram_um2_bit / 1e6
    return {
        **(
            {
                "schedule": timing,
                "elapsed_cycles": ns / 10,
                "overlap_saved_pJ": overlap_saved,
            }
            if v2
            else {}
        ),
        "traffic_bytes": traffic,
        "sram_read_bytes": local_read,
        "sram_write_bytes": local_write,
        "tile_cycles": tile_cycles,
        "vector_cycles": vector_cycles,
        "ops": ops,
        "pJ": energy,
        "pJ_token": sum(energy.values()),
        "logic_mm2": logic,
        "sram_bytes": capacity,
        "area_mm2": area,
        "tokens_s": 1e9 / ns,
        "tokens_s_mm2": 1e9 / ns / area,
    }


def sweep(measured):
    modes = V2_MODES if "scalar" in measured else MODES
    for batch in BATCHES:
        for node, (read, write) in SRAM.items():
            for dram, cost in DRAM.items():
                cfg = Config(
                    batch=batch, read_pj_bit=read, write_pj_bit=write, dram_pj_bit=cost
                )
                results = {m: estimate(measured, m, cfg) for m in modes}
                yield {
                    "batch": batch,
                    "sram": node,
                    "dram": dram,
                    "pJ_token": {m: r["pJ_token"] for m, r in results.items()},
                    "savings_pct": {
                        f"{a}_vs_{b}": 100
                        * (1 - results[a]["pJ_token"] / results[b]["pJ_token"])
                        for a in modes
                        if modes[a] == "log8"
                        for b in ("int8", "bf16")
                    },
                }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v2", action="store_true", help="use pipelined activity")
    data = json.loads(ARTIFACT.read_text())
    if parser.parse_args().v2:
        data = data["v2"]
    print(json.dumps(list(sweep(data["measured"])), indent=2))

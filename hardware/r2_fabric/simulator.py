"""Analytic R2 inference schedules. Decimal GB, ns, pJ throughout."""

import json
from dataclasses import dataclass
from math import ceil, log2

from hardware.r2_tile.system_energy import ARTIFACT, DRAM, SRAM

ACTIVITY = json.loads(ARTIFACT.read_text())["measured"]
CLOCK_NS = 10
ROWS, LANES, SCALE, SUM = 64, 4, 4, 4
MESH = {16: (4, 4), 64: (8, 8), 128: (8, 16), 256: (16, 16)}


@dataclass(frozen=True)
class Link:
    send_GBs: float
    alpha_ns: float
    pj_bit: float


LINKS = {
    "UCIe": Link(1000 / 2, 2, 0.5),  # one mm of edge, aggregate
    "NVLink4": Link(900 / 2, 1500, 3),
    "NVLink5": Link(1800 / 2, 1500, 3),
    "NDR": Link(400 / 8, 3000, 10),
}


@dataclass(frozen=True)
class Config:
    tiles: int = 64
    hop_ns: float = 2 * CLOCK_NS
    wire_pj_bit_hop: float = 0.06
    mesh_bytes_cycle: int = 16
    hbm_bytes: int = 80 * 10**9
    hbm_GBs: float = 256
    link: Link = LINKS["NVLink4"]
    tree: bool = False


@dataclass(frozen=True)
class Model:
    layers: int
    hidden: int
    ffn: int
    heads: int
    kv: int
    vocab: int
    dense: int
    experts: int = 0
    top: int = 0
    expert_ffn: int = 0
    q_rank: int = 0
    kv_rank: int = 0
    rope: int = 0
    d: int = 128
    bias: bool = False


MODELS = {
    "R1-1.5B": Model(28, 1536, 8960, 12, 2, 151936, 28, bias=True),
    "Llama3-8B": Model(32, 4096, 14336, 32, 8, 128256, 32),
    "Llama3-70B": Model(80, 8192, 28672, 64, 8, 128256, 80),
    "V3-671B": Model(61, 7168, 18432, 128, 128, 129280, 3, 256, 8, 2048, 1536, 512, 64),
}


@dataclass(frozen=True)
class Format:
    logic: str
    width: int
    passes: int = 1
    center: bool = False

    def vector(self, n):
        return self.width * n + (0 if self.logic == "bf16" else SCALE)


FORMATS = {
    "center8": Format("log8", 1, 1, True),
    "center8+k2": Format("log8", 1, 2, True),
    "INT8": Format("int8", 1),
    "FP8-proxy": Format("int8", 1),
    "BF16": Format("bf16", 2),
}


@dataclass(frozen=True)
class Traffic:
    rounds: int = 0
    path_bytes: float = 0
    total_bytes: float = 0

    def ns(self, link):
        return self.rounds * link.alpha_ns + self.path_bytes / link.send_GBs


def allreduce(p, elements, calls=1, tree=False):
    """Full-message binary reduce+broadcast or padded reduce-scatter+gather."""
    size = SUM * elements
    if tree:
        steps = 2 * ceil(log2(p))
        return Traffic(calls * steps, calls * steps * size, calls * 2 * (p - 1) * size)
    steps = 2 * (p - 1)
    path = calls * steps * ceil(elements / p) * SUM
    return Traffic(calls * steps, path, path * p)


def mesh(cfg, size, messages):
    """Corner-rooted pipelined multicast along rows and columns."""
    x, y = MESH[cfg.tiles]
    ns = messages * (x + y - 2) * cfg.hop_ns + size * CLOCK_NS / cfg.mesh_bytes_cycle
    return ns, size * (cfg.tiles - 1) * 8 * cfg.wire_pj_bit_hop


def layout(m, p):
    # Padded GQA groups. Above KV count, replicate each KV head among
    # ranks sharing that group. Uniform buffers also on surplus ranks.
    k = ceil(m.kv / p)
    q = k * ceil((m.heads // m.kv) / max(1, p // m.kv))
    return q, k


def projections(m, p):
    """(input, output, instances) per TP rank, excluding the vocabulary."""
    h, d = m.hidden, m.d
    q, k = layout(m, p)
    moe = m.layers - m.dense
    if m.experts:
        # Replicated low-rank inputs, head-sharded up projections, expanded KV.
        att = [
            (h, m.q_rank),
            (m.q_rank, q * (d + m.rope)),
            (h, m.kv_rank + m.rope),
            (m.kv_rank, k * 2 * d),
            (q * d, h),
        ]
    else:
        att = [(h, q * d), (h, k * d), (h, k * d), (q * d, h)]
    shared = [(a, b, m.layers) for a, b in att]

    def mlp(f, count):
        f = ceil(f / p)
        return [(h, f, 2 * count), (f, h, count)]

    shared += mlp(m.ffn, m.dense)
    if moe:
        shared += [(h, m.experts, moe)] + mlp(m.expert_ffn, moe)
    return shared, mlp(m.expert_ffn, moe) if moe else []


def kv_bytes(m, f, p=1):
    _, k = layout(m, p)
    return k * (f.passes * f.vector(m.d + m.rope) + f.vector(m.d))


def storage(m, f, b, t, p=1, mode="TP"):
    """Provisioned bytes per largest rank, with explicit uniform padding."""
    tp = p if mode == "TP" else 1
    shared, expert = projections(m, tp)
    h = m.hidden

    def weights(matrices):
        return sum(f.vector(a) * z * n for a, z, n in matrices)

    q, k = layout(m, tp)
    meta = SCALE * (2 * h + m.q_rank + m.kv_rank + int(m.bias) * (q + 2 * k) * m.d)
    if mode == "EP":
        b = ceil(b / p)
    anchor = SCALE * k * (m.d + m.rope) * b * int(f.center)
    positions = b * (ceil(t / p) if mode == "CP" else t)
    cache = positions * kv_bytes(m, f, tp) + anchor
    copies = ceil(m.experts / p) if mode == "EP" else m.experts
    head = ceil(m.vocab / tp) * f.vector(h)
    if mode == "PP":
        # Exact maximum for contiguous stages with floor boundaries.
        stages = []
        for i in range(p):
            lo, hi = i * m.layers // p, (i + 1) * m.layers // p
            dense = max(0, min(hi, m.dense) - lo)
            routed = hi - lo - dense
            att = weights(shared[: 5 if m.experts else 4]) // m.layers
            ff = lambda w: 2 * w * f.vector(h) + h * f.vector(w)
            stages.append(
                (hi - lo) * (att + cache + meta)
                + dense * ff(m.ffn)
                + routed * (m.experts * f.vector(h) + (1 + copies) * ff(m.expert_ffn))
                + (lo == 0) * head
                + (hi == m.layers) * (head + SCALE * h)
            )
        return max(stages)
    return (
        weights(shared)
        + copies * weights(expert)
        + m.layers * (cache + meta)
        + 2 * head
        + SCALE * h
    )


def minimum(m, f, b, t, mode, cfg):
    # Search every integer, including non-powers of two.
    limit = {
        "TP": max(m.heads, m.ffn, m.vocab),
        "EP": max(1, m.experts),
        "CP": t,
        "PP": m.layers,
    }[mode]
    if mode in ("TP", "CP") and storage(m, f, b, t, limit, mode) > cfg.hbm_bytes:
        return None
    return next(
        (
            p
            for p in range(1, limit + 1)
            if storage(m, f, b, t, p, mode) <= cfg.hbm_bytes
        ),
        None,
    )


def network(m, f, b, t, p, mode, prefill, tree=False):
    n = b * t if prefill else b
    a = f.vector(m.hidden)
    moe = m.layers - m.dense
    if mode == "TP":
        # O and down. Each selected and shared expert drains separately.
        calls = 2 * m.layers + moe * m.top
        dots = allreduce(p, n * m.hidden, calls, tree)
        if f.logic == "bf16":
            return dots
        # One max per token to agree on the peak of each split input.
        peaks = allreduce(p, n, calls, tree)
        return Traffic(
            dots.rounds + peaks.rounds,
            dots.path_bytes + peaks.path_bytes,
            dots.total_bytes + peaks.total_bytes,
        )
    if mode == "PP":
        return Traffic(p - 1, (p - 1) * n * a, (p - 1) * n * a)
    if mode == "EP":
        # Pairwise dispatch and return. Uniform expected remote fraction.
        total = 2 * moe * n * m.top * a * (p - 1) / p
        return Traffic(2 * moe * (p - 1), total * ceil(b / p) / b, total)
    if mode == "CP":
        # Ring allgather for prefill, direct gather to one decode owner.
        path = m.layers * (p - 1) * b * ceil(t / p) * kv_bytes(m, f)
        return Traffic(m.layers * (p - 1), path, path * (p if prefill else 1))
    raise ValueError(mode)


def phase(m, f, b, t, p, mode, cfg, prefill):
    """One batch. Serialize projection groups, attention and network phases."""
    tp = p if mode == "TP" else 1
    cp = p if mode == "CP" and prefill else 1
    ep = p if mode == "EP" else 1
    owners = min(ep, b)
    ranks = tp * cp * owners
    local_batch = ceil(b / ep)
    n = local_batch * ceil(t / cp) if prefill else local_batch
    tile = ACTIVITY[f.logic]["gated"]
    vec = ACTIVITY["vector"]
    q, k = layout(m, tp)
    h, l, d = m.hidden, m.layers, m.d
    shared, expert = projections(m, tp)
    wire = network(m, f, b, t, p, mode, prefill, cfg.tree)
    elapsed = wire.ns(cfg.link)
    energy = {
        "compute": 0,
        "sram": 0,
        "hbm": 0,
        "noc": 0,
        "fabric": 8 * wire.total_bytes * cfg.link.pj_bit,
    }
    # Charge leakage for every provisioned tile, active or waiting.
    leakage = tile["mW"][2] + vec["mW"][2]

    def account(
        beats,
        ops,
        reads,
        writes,
        hbm,
        multicast,
        messages,
        parallel,
        copies,
        waves,
        drains,
    ):
        nonlocal elapsed
        cycles = beats * tile["cycles"] / 64
        vector = ops + 18 * drains
        scratch = ops + drains
        reads += 8 * scratch
        writes += 4 * (scratch + drains)
        noc_ns, noc_pj = mesh(cfg, multicast, messages)
        local_ns = CLOCK_NS * (cycles + vector) / parallel
        elapsed += waves * max(local_ns, hbm / cfg.hbm_GBs, noc_ns)
        energy["compute"] += (
            copies
            * CLOCK_NS
            * (
                cycles * (tile["mW"][-1] - tile["mW"][2])
                + vector * (vec["mW"][-1] - vec["mW"][2])
            )
        )
        r, w = SRAM["45nm"]
        energy["sram"] += copies * 8 * (reads * r + writes * w)
        energy["hbm"] += copies * 8 * hbm * DRAM["HBM2"]
        energy["noc"] += copies * noc_pj

    def project(matrices, tokens, active=1, workers=1, replicas=ranks):
        for a, z, count in matrices:
            blocks = ceil(z / ROWS)
            groups = ceil(tokens / LANES)
            beats = groups * blocks * a
            weights = z * f.vector(a)
            reads = groups * weights + beats * LANES * f.width
            parallel = blocks / ceil(blocks / cfg.tiles)
            account(
                beats,
                tokens * z,
                reads,
                weights + tokens * z * f.width,
                weights,
                tokens * f.vector(a),
                groups,
                parallel,
                count * active * replicas,
                count * ceil(active / workers),
                tokens * z,
            )

    project(shared, n)
    if expert:
        # Cyclic balanced top-k assignment. Tail groups padded uniformly.
        assignments = n * owners * m.top
        active = min(assignments, m.experts)
        project(expert, ceil(assignments / active), active, ep, replicas=tp * cp)
    # Last-token logits only. CP executes this once on the final owner.
    project([(h, ceil(m.vocab / tp), 1)], local_batch, replicas=tp * owners)

    # Causal prefill with mean legal history, tiled reuse of staged KV.
    length = (t + 1) / 2 if prefill else t
    scores = l * q * n * length
    reads = (
        l
        * n
        * k
        * ceil(q / k / LANES)
        * (f.passes * ceil(length / ROWS) * ROWS * (d + m.rope) + length * d)
    )
    beats = reads / ROWS
    cache = l * kv_bytes(m, f, tp) * (n if prefill else local_batch * t)
    anchors = l * local_batch * k * (d + m.rope) * SCALE * int(f.center)
    meta = SCALE * l * (2 * h + m.q_rank + m.kv_rank + int(m.bias) * (q + 2 * k) * d)
    hbm = cache + anchors + meta + n * f.vector(h)
    # Norm, RoPE, residual, SwiGLU, key packing and softmax proxies.
    ff = m.dense * ceil(m.ffn / tp) + (l - m.dense) * (1 + m.top) * ceil(
        m.expert_ffn / tp
    )
    ops = (
        n
        * (
            l
            * (
                2 * (1 + 3 * h)
                + 3 * (q + k) * d
                + 2 * h
                + k * (d + m.rope) * (1 + int(f.center) + 3 * (f.passes - 1))
            )
            + 4 * ff
        )
        + 4 * scores
    )
    drains = scores * f.passes + n * l * q * d
    # Broadcast Q and softmax vectors to output-row owners.
    multicast = l * n * q * (f.passes * f.vector(d + m.rope) + f.vector(length))
    account(
        beats,
        ops,
        reads * f.width + beats * LANES * f.width + meta,
        hbm + scores * f.width,
        hbm,
        multicast,
        l * n * q * (1 + f.passes),
        min(cfg.tiles, k * ceil(q / k / LANES) * ceil(length / ROWS)),
        ranks,
        1,
        drains,
    )
    energy["compute"] += leakage * elapsed * cfg.tiles * p
    return elapsed, {name: pj / (b * 1e9) for name, pj in energy.items()}, wire


def simulate(model, fmt, b, t, p, mode="TP", cfg=Config()):
    m, f = MODELS[model], FORMATS[fmt]
    if (
        min(cfg.hop_ns, cfg.wire_pj_bit_hop, cfg.link.alpha_ns, cfg.link.pj_bit) < 0
        or min(cfg.link.send_GBs, cfg.hbm_GBs, cfg.mesh_bytes_cycle, cfg.hbm_bytes) <= 0
    ):
        raise ValueError("invalid physical parameters")
    if (
        min(b, t, p) < 1
        or cfg.tiles not in MESH
        or mode not in ("TP", "PP", "CP", "EP")
    ):
        raise ValueError("invalid topology or workload")
    if (
        (mode == "CP" and p > t)
        or (mode == "PP" and p > m.layers)
        or (mode == "EP" and not m.experts)
    ):
        raise ValueError("insufficient layers or experts")
    size = storage(m, f, b, t, p, mode)
    result = {"rank_bytes": size, "fits": size <= cfg.hbm_bytes}
    if not result["fits"]:
        return result
    ns, energy, wire = phase(m, f, b, t, p, mode, cfg, False)
    prefill, _, _ = phase(m, f, b, t, p, mode, cfg, True)
    return dict(
        **result,
        tokens_s=b * 1e9 / ns,
        ttft_s=prefill / 1e9,
        mJ_token=sum(energy.values()),
        components=energy,
        fabric_bytes=wire.total_bytes,
        fabric_us=wire.ns(cfg.link) / 1000,
    )

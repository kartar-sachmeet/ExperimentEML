"""Compare two lowered forests on the requested native device and probe batch."""

from __future__ import annotations

import hashlib
import platform
from dataclasses import dataclass
from statistics import median
from time import perf_counter_ns

import numpy as np

from eml.canonical import serialize
from eml.keys import value_keys
from eml.tree_n import _native


@dataclass(frozen=True)
class ProfileBatch:
    """Representative x, y, z vectors. Each output row forms one discovery key."""

    x: object
    y: object
    z: object
    backend: str = "vulkan"
    bits: int = 40
    pairs: int = 12

    def __post_init__(self):
        if self.backend not in ("cpu_soa", "vulkan"):
            raise ValueError("Choose cpu_soa or vulkan explicitly")
        if type(self.bits) is not int or not 0 <= self.bits <= 52:
            raise ValueError("Invalid discovery key precision")
        if type(self.pairs) is not int or self.pairs < 6 or self.pairs % 2:
            raise ValueError("Use an even number of timing pairs >= 6")
        vectors = [
            np.array(v, dtype=np.complex128, order="C", copy=True)
            for v in (self.x, self.y, self.z)
        ]
        for name, v in zip("xyz", vectors, strict=True):
            if (
                v.ndim != 1
                or not v.size
                or v.shape != vectors[0].shape
                or not np.isfinite(v).all()
            ):
                raise ValueError("Expected equal nonempty finite vectors")
            v.flags.writeable = False
            object.__setattr__(self, name, v)


@dataclass(frozen=True)
class Measurement:
    backend: str
    backend_used: int
    device: str
    points: int
    batch_sha256: str
    bits: int
    baseline_gates: int
    candidate_gates: int
    baseline_ns: tuple[int, ...]
    candidate_ns: tuple[int, ...]
    key_changes: int
    reason: str

    @property
    def accepted(self):
        return self.reason == "faster"


def _decision(original, candidate, times):
    a, phase, flags = original
    b, other_phase, other_flags = candidate
    if not np.array_equal(flags, other_flags):
        return "flags changed"
    if np.any(flags & 1) or not np.isfinite(a).all() or not np.isfinite(b).all():
        return "invalid output"
    if not np.array_equal(phase, other_phase):
        return "phase changed"
    if not np.allclose(a, b, rtol=1e-12, atol=1e-12):
        return "values changed"
    base, trial = times
    wins = sum(t < b for b, t in zip(base, trial, strict=True))
    if median(trial) <= 0.95 * median(base) and 4 * wins >= 3 * len(base):
        return "faster"
    return "insufficient speedup"


def compare(batch, original, candidate):
    from eml.compiler_pipeline import schedule_dag_wavefronts

    rs = _native()
    vectors = (batch.x, batch.y, batch.z)
    backend_id = {"cpu_soa": 3, "vulkan": 2}[batch.backend]
    device = (
        rs.gpu_info()["device_name"]
        if batch.backend == "vulkan"
        else platform.machine()
    )
    forests = []
    expected = []
    for artifact in (original, candidate):
        schedule = schedule_dag_wavefronts(artifact.outputs)
        if 2 * schedule.total_tree_internals + len(artifact.outputs) > 0xFFFFFFFF:
            raise ValueError("Expanded forest exceeds native uint32 offsets")
        forests.append(tuple(map(serialize, artifact.outputs)))
        expected.append(
            (
                schedule.total_dag_gates,
                schedule.num_wavefronts,
                schedule.max_parallel_width,
                backend_id,
            )
        )

    def run(i):
        start = perf_counter_ns()
        values, phase, flags, stats = rs.gpu_eval_dag_batch(
            forests[i], *vectors, backend=batch.backend
        )
        elapsed = perf_counter_ns() - start
        if (
            tuple(
                stats[k]
                for k in (
                    "dag_gates",
                    "wavefront_levels",
                    "max_level_width",
                    "backend_used",
                )
            )
            != expected[i]
        ):
            raise RuntimeError("Native schedule or backend differs from requested plan")
        return (values, phase, flags), elapsed

    # Warm both plans before timing. Compare every timed return with its own warm-up.
    refs = [run(i)[0] for i in (0, 1)]
    times = ([], [])
    for j in range(batch.pairs):
        for i in (0, 1) if j % 2 == 0 else (1, 0):
            result, elapsed = run(i)
            times[i].append(elapsed)
            if any(
                not np.array_equal(a, b, equal_nan=True)
                for a, b in zip(refs[i], result, strict=True)
            ):
                raise RuntimeError("Unstable results across native evaluations")
    reason = _decision(*refs, times)
    changes = 0
    if all(np.isfinite(v).all() for v, _, _ in refs):
        a, b = (value_keys(v, bits=batch.bits) for v, _, _ in refs)
        changes = int(np.count_nonzero(a != b))
        if changes and reason in ("faster", "insufficient speedup"):
            reason = "discovery keys changed"
    digest = hashlib.sha256()
    for v in vectors:
        digest.update(v.tobytes())
    return Measurement(
        batch.backend,
        backend_id,
        device,
        len(batch.x),
        digest.hexdigest(),
        batch.bits,
        expected[0][0],
        expected[1][0],
        tuple(times[0]),
        tuple(times[1]),
        changes,
        reason,
    )

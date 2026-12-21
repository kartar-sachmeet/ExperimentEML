"""Causal patch boundaries over raw bytes. All offsets are exclusive byte ends.

Fit once on training bytes. A True result from stream.push(b) completes a
patch including b, available for predicting the NEXT byte. Never promote an
unfinished suffix to completed context at an arbitrary chunk boundary.
"""

from dataclasses import dataclass
from operator import index
import numpy as np


@dataclass(frozen=True, eq=False)
class BytePatcher:
    target: int
    threshold: float
    costs: np.ndarray | None

    @classmethod
    def fixed(cls, target=6):
        if index(target) < 1:
            raise ValueError("target must be positive")
        return cls(target, float(target), None)

    @classmethod
    def fit(cls, train_bytes, target=6):
        """Accept one bytes object or independent training frames (no cross-frame counts)."""
        if index(target) < 2:
            raise ValueError("dynamic target must be at least two")
        if isinstance(train_bytes, (bytes, bytearray, memoryview)):
            train_bytes = [train_bytes]
        rows = [
            np.frombuffer(bytes(row), dtype=np.uint8) for row in train_bytes if len(row)
        ]
        if not rows:
            raise ValueError("empty training data")
        # Row 256 denotes start-of-frame. Smooth unseen transitions by 1/16.
        counts = np.full((257, 256), 1 / 16, dtype=np.float64)
        for row in rows:
            counts[256, row[0]] += 1
            np.add.at(counts, (row[:-1], row[1:]), 1)
        costs = -np.log2(counts / counts.sum(axis=1, keepdims=True))
        costs.flags.writeable = False
        # Calibrate the number of natural closures, accounting for overshoot
        # and length bounds. No validation examples enter the search.
        scores = [costs[np.r_[256, row[:-1].astype(int)], row].tolist() for row in rows]
        desired = sum(map(len, rows)) / target
        low, high = 0.0, float(costs.max()) * (2 * target)
        best = (float("inf"), high)
        for _ in range(16):
            mid = (low + high) / 2
            n = 0
            for seq in scores:
                length, bits = 0, 0.0
                for surprise in seq:
                    bits += surprise
                    length += 1
                    if length >= 2 * target or (length >= 2 and bits >= mid):
                        n += 1
                        length, bits = 0, 0.0
            best = min(best, (abs(n - desired), mid))
            if n > desired:
                low = mid
            else:
                high = mid
        return cls(target, best[1], costs)

    def stream(self):
        return PatchStream(self)

    def offsets(self, data, *, include_tail=True):
        """[0, end1, ...] for lossless slicing. Set include_tail=False for causal ends."""
        stream = self.stream()
        ends = [0]
        ends.extend(stream.feed(data))
        if include_tail and ends[-1] != stream.position:
            ends.append(stream.position)
        return ends


class PatchStream:
    def __init__(self, patcher):
        self.patcher = patcher
        self.position = self.last_end = 0
        self.previous = 256
        self.bits = 0.0

    def push(self, byte):
        byte = index(byte)
        if not 0 <= byte <= 255:
            raise ValueError("expected byte in [0,255]")
        self.position += 1
        length = self.position - self.last_end
        p = self.patcher
        if p.costs is None:
            close = length == p.target
        else:
            self.bits += float(p.costs[self.previous, byte])
            close = length >= 2 * p.target or (length >= 2 and self.bits >= p.threshold)
        self.previous = byte
        if close:
            self.last_end = self.position
            self.bits = 0.0
        return close

    def feed(self, chunk):
        """Return absolute completed ends only, retaining partial state across calls."""
        return [self.position for byte in chunk if self.push(byte)]

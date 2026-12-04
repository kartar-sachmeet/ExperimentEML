"""Memoized bottom-up enumeration of EML equivalence classes.

Invariant (Exp 4 spec): every depth-d canonical is EML(canon_a, canon_b)
where canon_a, canon_b are canonicals of classes at depth <= d-1 and
max(depth(canon_a), depth(canon_b)) = d-1.

Proof: replacing any non-canonical subtree with its class canonical
strictly decreases (node_count, serialize_bytes) while preserving the
signature — so the per-class min contains only canonical subtrees.

Memoization model
-----------------
Each canonical carries its own `canonical_bytes` and `signature_raw`
(tuple[complex, ...], unrounded).  For any candidate EML(ca, cb):

  candidate_bytes   = b'\\xff' + ca.canonical_bytes + cb.canonical_bytes
  candidate_raw_sig = exp(ca.signature_raw) - ln(cb.signature_raw)  (per probe)

Both reuse already-computed pieces; nothing is stashed in a dict keyed
by the fresh EML node, so memory stays O(# canonicals) rather than
O(# candidates).

Rounding to 12 digits is applied only to the external `Signature`
dedup key, so stepwise composition stays numerically equivalent to
Exp 2's end-to-end `eval_tree`.

Stats ("hit" == a stored-piece was reused, "miss" == a new piece was
produced). For canonical-only enumeration the structural ratio is
2 hits per miss: every fresh candidate produces one new composite and
reuses two child pieces.
"""
from __future__ import annotations

import cmath
import math
import resource
import sys
import time
from dataclasses import dataclass
from typing import Sequence

from eml.cluster import EquivalenceClass
from eml.numeric import eval_tree
from eml.signature import PROBES, ROUND_DIGITS, Signature
from eml.tree import EML, Leaf, Node


def _round_sig(raw: tuple) -> Signature:
    return tuple(
        (round(z.real, ROUND_DIGITS), round(z.imag, ROUND_DIGITS)) for z in raw
    )


def _compose_raw(sa: tuple, sb: tuple) -> tuple | None:
    out: list[complex] = []
    for a, b in zip(sa, sb):
        try:
            val = cmath.exp(a) - cmath.log(b)
        except (OverflowError, ValueError):
            return None
        if not (math.isfinite(val.real) and math.isfinite(val.imag)):
            return None
        out.append(val)
    return tuple(out)


def _exp_safe(raw: tuple) -> bool:
    """True iff exp(raw) is finite at every probe.

    An exp-unsafe canonical can never be a valid *left* child: eml(a, b) =
    exp(a) - ln(b) overflows for every b. It remains valid as a right child,
    so we only skip it in the left position (an exact pruning).
    """
    for v in raw:
        try:
            e = cmath.exp(v)
        except (OverflowError, ValueError):
            return False
        if not (math.isfinite(e.real) and math.isfinite(e.imag)):
            return False
    return True


def _leaf_raw(leaf: Leaf) -> tuple | None:
    out: list[complex] = []
    for env in PROBES:
        try:
            val = eval_tree(leaf, env)
        except (OverflowError, ValueError):
            return None
        if not (math.isfinite(val.real) and math.isfinite(val.imag)):
            return None
        out.append(val)
    return tuple(out)


def _peak_rss_mb() -> float:
    ru = resource.getrusage(resource.RUSAGE_SELF)
    # ru_maxrss: bytes on macOS, kilobytes on Linux.
    if sys.platform == "darwin":
        return ru.ru_maxrss / (1024 * 1024)
    return ru.ru_maxrss / 1024


@dataclass
class _CanonInfo:
    node: Node
    signature: Signature
    signature_raw: tuple
    node_count: int
    canonical_bytes: bytes
    has_var: bool
    exp_safe: bool


def enumerate_memoized(
    max_depth: int,
    leaves: Sequence[int],
    max_internals: int | None = None,
    prune_exp_unsafe_left: bool = False,
    max_const_depth: int | None = None,
    verbose: bool = False,
) -> tuple[list[EquivalenceClass], dict]:
    """Bottom-up memoized enumeration of EML equivalence classes.

    Optional source-pruning (both default off → identical to the unpruned run):

    - prune_exp_unsafe_left: skip exp-unsafe canonicals in the left-child
      position. Exact — every composite skipped would evaluate to None anyway.
    - max_const_depth: variable-free canonicals deeper than this budget are
      neither stored nor reused. Lossy truncation of the constant swamp;
      constants up to the budget remain available as building blocks.
    """
    start = time.monotonic()

    def _log(d: int, new_count: int, total: int) -> None:
        if not verbose:
            return
        print(
            f"[exp4] depth {d}: +{new_count} classes, total {total}, "
            f"{time.monotonic() - start:.0f}s, {_peak_rss_mb():.0f}MB",
            file=sys.stderr,
            flush=True,
        )

    all_classes: dict[Signature, EquivalenceClass] = {}
    canonicals_by_depth: dict[int, list[_CanonInfo]] = {
        d: [] for d in range(max_depth + 1)
    }
    unique_subtrees_per_depth: dict[int, int] = {}
    size_counter: dict[Signature, int] = {}

    # "Cache" accounting: a hit is a reuse of a precomputed per-canonical
    # piece, a miss is a new piece produced. No dict grows per-candidate.
    canonical_bytes_hits = 0
    canonical_bytes_misses = 0
    signature_hits = 0
    signature_misses = 0
    exp_unsafe_left_skipped = 0
    const_truncated = 0

    # --- Depth 0: leaves -----------------------------------------------------
    for leaf_id in leaves:
        leaf = Leaf(leaf_id)
        raw = _leaf_raw(leaf)
        signature_misses += 1  # fresh sig computed
        if raw is None:
            continue
        sig = _round_sig(raw)
        size_counter[sig] = size_counter.get(sig, 0) + 1
        if sig in all_classes:
            continue
        leaf_bytes = bytes([leaf.id])
        canonical_bytes_misses += 1
        all_classes[sig] = EquivalenceClass(signature=sig, members=[leaf])
        canonicals_by_depth[0].append(
            _CanonInfo(
                leaf, sig, raw, 1, leaf_bytes,
                has_var=leaf.id in (1, 2, 3),
                exp_safe=_exp_safe(raw),
            )
        )
    unique_subtrees_per_depth[0] = len(canonicals_by_depth[0])
    _log(0, len(canonicals_by_depth[0]), len(all_classes))

    # --- Depth 1 .. max_depth -----------------------------------------------
    for d in range(1, max_depth + 1):
        new_canon: dict[Signature, _CanonInfo] = {}

        for a_d in range(d):
            for b_d in range(d):
                if max(a_d, b_d) != d - 1:
                    continue
                list_a = canonicals_by_depth[a_d]
                list_b = canonicals_by_depth[b_d]
                for ca in list_a:
                    if prune_exp_unsafe_left and not ca.exp_safe:
                        # exp(ca) overflows at some probe -> eml(ca, *) is
                        # always None. Skip the whole left position.
                        exp_unsafe_left_skipped += len(list_b)
                        continue
                    for cb in list_b:
                        # Rule 2: drop variable-free towers past the budget.
                        if (
                            max_const_depth is not None
                            and not (ca.has_var or cb.has_var)
                            and d > max_const_depth
                        ):
                            const_truncated += 1
                            continue
                        nc = 1 + ca.node_count + cb.node_count
                        if max_internals is not None:
                            # Full binary tree: internals = (nc - 1) / 2.
                            if (nc - 1) // 2 > max_internals:
                                continue

                        # Compose raw signature using the two stored child
                        # sigs (2 reuses) + 1 fresh composite.
                        signature_hits += 2
                        signature_misses += 1
                        raw = _compose_raw(ca.signature_raw, cb.signature_raw)
                        if raw is None:
                            continue
                        sig = _round_sig(raw)
                        size_counter[sig] = size_counter.get(sig, 0) + 1
                        if sig in all_classes:
                            continue

                        # New class at this depth. Build the composite bytes
                        # from two stored child byte strings (2 reuses) + 1
                        # fresh 1-byte marker'd composite.
                        canonical_bytes_hits += 2
                        canonical_bytes_misses += 1
                        node_bytes = (
                            b"\xff" + ca.canonical_bytes + cb.canonical_bytes
                        )
                        acc = new_canon.get(sig)
                        if acc is None:
                            node = EML(ca.node, cb.node)
                            new_canon[sig] = _CanonInfo(
                                node, sig, raw, nc, node_bytes,
                                has_var=ca.has_var or cb.has_var,
                                exp_safe=_exp_safe(raw),
                            )
                        else:
                            if (nc, node_bytes) < (acc.node_count, acc.canonical_bytes):
                                acc.node = EML(ca.node, cb.node)
                                acc.node_count = nc
                                acc.canonical_bytes = node_bytes

        for sig, info in new_canon.items():
            all_classes[sig] = EquivalenceClass(
                signature=sig, members=[info.node]
            )
            canonicals_by_depth[d].append(info)
        unique_subtrees_per_depth[d] = len(new_canon)
        _log(d, len(new_canon), len(all_classes))

    # Finalize observed class sizes.
    for sig, cls in all_classes.items():
        cls.size_override = size_counter[sig]

    runtime = time.monotonic() - start
    stats = {
        "canonical_bytes_cache_hits": canonical_bytes_hits,
        "canonical_bytes_cache_misses": canonical_bytes_misses,
        "signature_cache_hits": signature_hits,
        "signature_cache_misses": signature_misses,
        "unique_subtrees_per_depth": dict(unique_subtrees_per_depth),
        "exp_unsafe_left_skipped": exp_unsafe_left_skipped,
        "const_truncated": const_truncated,
        "total_runtime_seconds": runtime,
        "peak_memory_mb": _peak_rss_mb(),
    }
    return list(all_classes.values()), stats

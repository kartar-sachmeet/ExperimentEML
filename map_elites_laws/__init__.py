"""Step 5: MAP-Elites + Island-Model Genetic Algorithm for ExperimentEML laws.

Evolves formally verified EML algebraic laws across diverse behavioral niches
``(family, compression_bucket, size_bucket)`` and deeper tree sizes
(n = 7, 8, 9, 10, 11, 12+), with Lean 4 (zero sorry, standard axioms only)
as the sole arbiter of truth and admission.
"""
from __future__ import annotations

from pathlib import Path
import sys

# Ensure parent repository root (/.../ExperimentEML) is importable read-only.
_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from .archive import (  # noqa: E402
    ALL_NICHES,
    COMPRESSION_BUCKETS,
    FAMILIES,
    REACHABLE_NICHES,
    SIZE_BUCKETS,
    AdmissionResult,
    ArchiveCell,
    Island,
    LawDescriptor,
    MapElitesArchive,
    MigrationEvent,
    classify_compression_bucket,
    classify_family,
    classify_law,
    classify_size_bucket,
    compute_quality_score,
)

__all__ = [
    "ALL_NICHES",
    "COMPRESSION_BUCKETS",
    "FAMILIES",
    "REACHABLE_NICHES",
    "SIZE_BUCKETS",
    "AdmissionResult",
    "ArchiveCell",
    "Island",
    "LawDescriptor",
    "MapElitesArchive",
    "MigrationEvent",
    "classify_compression_bucket",
    "classify_family",
    "classify_law",
    "classify_size_bucket",
    "compute_quality_score",
]

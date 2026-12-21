"""MAP-Elites behavioral descriptor, niche grid, and multi-island archive.

Strict Trust Boundary:
  * Seed initialization loads ONLY the baseline 116-rule book tagged
    ``origin="seed_116"``.
  * Every newly evolved or proposed law entering the archive MUST carry a
    ``LeanVerificationResult`` with ``accepted=True``, ``status="proved"``,
    zero ``sorry``/``admit``/``sorryAx``, and standard Lean axioms only.
    Unverified or rejected entries raise ``ValueError``.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
import json
from pathlib import Path
import random
import sys
from typing import Any, Iterable

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from eml.canonical import serialize  # noqa: E402
from eml.law_proposer import (  # noqa: E402
    DOMAIN_PROFILES,
    LawBook,
    LawEntry,
    LeanVerificationResult,
    audit_lean_source,
    canonical_law_key,
    peel_common_context,
)
from eml.lean_verify import ALLOWED_AXIOMS  # noqa: E402
from eml.tree import EML, Leaf, Node, depth, internal_count, is_var, pretty  # noqa: E402

# ------------------------------------------------------------------ Behavioral grid axes

FAMILIES: tuple[str, ...] = (
    "compression",
    "exp_log_cancel",
    "right_commutativity",
    "nested_swap",
    "domain_guarded",
    "general_global",
)

COMPRESSION_BUCKETS: tuple[str, ...] = (
    "exact_reduction",
    "mild_reduction",
    "balanced",
)

SIZE_BUCKETS: tuple[str, ...] = (
    "<=6",
    "7",
    "8",
    "9",
    "10",
    "11",
    "12+",
)

NicheKey = tuple[str, str, str]  # (family, compression_bucket, size_bucket)

ALL_NICHES: tuple[NicheKey, ...] = tuple(
    (fam, comp, sz)
    for fam in FAMILIES
    for comp in COMPRESSION_BUCKETS
    for sz in SIZE_BUCKETS
)

# compression requires |lhs| > |rhs| (exact_reduction or mild_reduction);
# the other 5 structural families occur when |lhs| <= |rhs| (balanced).
REACHABLE_NICHES: tuple[NicheKey, ...] = tuple(
    (fam, comp, sz)
    for fam in FAMILIES
    for comp in COMPRESSION_BUCKETS
    for sz in SIZE_BUCKETS
    if (fam == "compression" and comp in ("exact_reduction", "mild_reduction"))
    or (fam != "compression" and comp == "balanced")
)

GUARDED_DOMAINS: frozenset[str] = frozenset({"<strip>", "<real>", "<pos_real>"})

_DOMAIN_QUALITY_BONUS: dict[str, float] = {
    "<global>": 3.0,
    "<strip>": 2.0,
    "<real>": 1.0,
    "<pos_real>": 0.5,
}


# ------------------------------------------------------------------ Structural classifiers

def _is_one(node: Node) -> bool:
    return isinstance(node, Leaf) and node.id == 0


def _is_exp(node: Node) -> bool:
    return isinstance(node, EML) and _is_one(node.right)


def _contains_subtree(tree: Node, target: Node) -> bool:
    if tree == target:
        return True
    if isinstance(tree, EML):
        return _contains_subtree(tree.left, target) or _contains_subtree(tree.right, target)
    return False


def _distinct_vars(node: Node) -> set[int]:
    if isinstance(node, Leaf):
        return {node.id} if is_var(node) else set()
    return _distinct_vars(node.left) | _distinct_vars(node.right)


def _is_exp_log_gauge(node: Node) -> bool:
    """True if ``node`` has the EML exp-log gauge motif ``eml(u, eml(eml(u, v), 1))``
    or its exp-tower variant ``eml(u, eml(eml(u, v), exp(...)))``."""
    if isinstance(node, EML) and isinstance(node.right, EML) and isinstance(node.right.left, EML):
        anchor = node.left
        if node.right.left.left == anchor and (_is_one(node.right.right) or _is_exp(node.right.right)):
            return True
    return False


def _has_exp_log_cancel_motif(node: Node) -> bool:
    """True if ``node`` contains an explicit exp(log(.)) / log(exp(.)) or gauge cancellation motif."""
    if _is_exp_log_gauge(node):
        return True
    # exp(log(v)) = eml(eml(u, eml(eml(u, v), 1)), 1)
    if _is_exp(node) and _is_exp_log_gauge(node.left):
        return True
    # log(exp(v)) = eml(u, eml(eml(u, eml(v, 1)), 1))
    if isinstance(node, EML) and isinstance(node.right, EML) and isinstance(node.right.left, EML):
        if _is_exp(node.right.left.right) and _is_one(node.right.right):
            return True
    if isinstance(node, EML):
        return _has_exp_log_cancel_motif(node.left) or _has_exp_log_cancel_motif(node.right)
    return False


def _count_exp_log_gauges(node: Node) -> int:
    c = 1 if _is_exp_log_gauge(node) else 0
    if isinstance(node, EML):
        c += _count_exp_log_gauges(node.left) + _count_exp_log_gauges(node.right)
    return c


def classify_size_bucket(max_size: int) -> str:
    """Map ``max(|lhs|, |rhs|)`` into ``<=6, 7, 8, 9, 10, 11, 12+``."""
    if max_size <= 6:
        return "<=6"
    if max_size >= 12:
        return "12+"
    return str(max_size)


def classify_compression_bucket(lhs: Node, rhs: Node) -> str:
    """Classify size reduction ``|lhs| - |rhs|`` into exact/mild/balanced."""
    diff = internal_count(lhs) - internal_count(rhs)
    if diff >= 2:
        return "exact_reduction"
    if diff == 1:
        return "mild_reduction"
    return "balanced"


def classify_family(lhs: Node, rhs: Node, dom_tok: str = "<global>") -> str:
    """Classify an EML law ``(lhs, rhs, dom_tok)`` into one of 6 structural algebraic families.

    Families:
      1. ``compression``: strictly size-reducing (``|lhs| > |rhs|``).
      2. ``domain_guarded``: non-compressing law guarded by ``<strip>``, ``<real>``, or ``<pos_real>``.
      3. ``right_commutativity``: outer right operands swap with nested operands on the left
         (``eml(L1(B), A) = eml(L2(A), B)``).
      4. ``exp_log_cancel``: global exp-log gauge cancellation or ``exp(log)/log(exp)`` motif
         cancellation/re-anchoring.
      5. ``nested_swap``: outer left operand swaps with a nested operand inside the right subtree.
      6. ``general_global``: all other global algebraic identities.
    """
    lhs_sz = internal_count(lhs)
    rhs_sz = internal_count(rhs)

    # 1. Compression takes priority whenever |lhs| > |rhs|
    if lhs_sz > rhs_sz:
        return "compression"

    # 2. Domain-guarded laws for <strip>, <real>, <pos_real>
    if dom_tok in GUARDED_DOMAINS:
        return "domain_guarded"

    core_l, core_r = peel_common_context(lhs, rhs)

    # 3. Right commutativity: outer right operands differ and swap across the outer/inner boundary
    if isinstance(lhs, EML) and isinstance(rhs, EML) and lhs.right != rhs.right:
        if _contains_subtree(lhs.left, rhs.right) and _contains_subtree(rhs.left, lhs.right):
            return "right_commutativity"
    if isinstance(core_l, EML) and isinstance(core_r, EML) and core_l.right != core_r.right:
        if _contains_subtree(core_l.left, core_r.right) and _contains_subtree(core_r.left, core_l.right):
            return "right_commutativity"

    # 4. Exp-log cancellation / gauge invariance
    if _is_exp_log_gauge(core_l) and _is_exp_log_gauge(core_r) and core_l.left != core_r.left:
        return "exp_log_cancel"
    if _count_exp_log_gauges(core_l) != _count_exp_log_gauges(core_r):
        return "exp_log_cancel"

    # 5. Nested swap: outer left of peeled core swaps with a subtree nested inside the right child
    if isinstance(core_l, EML) and isinstance(core_r, EML) and core_l.left != core_r.left:
        if _contains_subtree(core_l.right, core_r.left) and _contains_subtree(core_r.right, core_l.left):
            return "nested_swap"

    # Also classify remaining global exp-log cancellation motifs before general_global
    if _has_exp_log_cancel_motif(core_l) ^ _has_exp_log_cancel_motif(core_r):
        return "exp_log_cancel"

    # 6. Fallback global algebraic identity
    return "general_global"


@dataclass(frozen=True)
class LawDescriptor:
    family: str
    compression_bucket: str
    size_bucket: str
    max_size: int
    lhs_size: int
    rhs_size: int
    compression_delta: int
    dom_tok: str

    @property
    def niche(self) -> NicheKey:
        return (self.family, self.compression_bucket, self.size_bucket)

    @property
    def niche_id(self) -> str:
        return f"{self.family}|{self.compression_bucket}|{self.size_bucket}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "family": self.family,
            "compression_bucket": self.compression_bucket,
            "size_bucket": self.size_bucket,
            "niche_id": self.niche_id,
            "max_size": self.max_size,
            "lhs_size": self.lhs_size,
            "rhs_size": self.rhs_size,
            "compression_delta": self.compression_delta,
            "dom_tok": self.dom_tok,
        }


def classify_law(lhs: Node, rhs: Node, dom_tok: str = "<global>") -> LawDescriptor:
    """Compute the full MAP-Elites behavioral descriptor for ``(lhs, rhs, dom_tok)``."""
    lhs_sz = internal_count(lhs)
    rhs_sz = internal_count(rhs)
    max_sz = max(lhs_sz, rhs_sz)
    fam = classify_family(lhs, rhs, dom_tok)
    comp = classify_compression_bucket(lhs, rhs)
    sz_b = classify_size_bucket(max_sz)
    return LawDescriptor(
        family=fam,
        compression_bucket=comp,
        size_bucket=sz_b,
        max_size=max_sz,
        lhs_size=lhs_sz,
        rhs_size=rhs_sz,
        compression_delta=lhs_sz - rhs_sz,
        dom_tok=dom_tok,
    )


def compute_quality_score(entry: LawEntry, desc: LawDescriptor) -> float:
    """Deterministic quality score for selecting the elite inside a fixed niche.

    Higher is better:
      * Lean-proved laws strictly outrank unproved seed conjectures (+4.0).
      * Broader domains outrank narrower domains (<global> > <strip> > <real> > <pos_real>).
      * Larger compression delta and deeper tree size earn bonus points.
      * Multi-variable laws (involving both x and y) outrank constant-only degenerates.
    """
    proved_bonus = 4.0 if entry.lean_status == "proved" else 0.0
    dom_bonus = _DOMAIN_QUALITY_BONUS.get(entry.dom_tok, 0.5)
    comp_bonus = 1.5 * max(0, desc.compression_delta)
    size_bonus = 0.5 * desc.max_size
    n_vars = len(_distinct_vars(entry.lhs) | _distinct_vars(entry.rhs))
    var_bonus = 1.0 * n_vars
    depth_bonus = 0.15 * min(depth(entry.lhs), depth(entry.rhs))
    novel_bonus = 0.5 if entry.origin != "seed_116" else 0.0
    return round(proved_bonus + dom_bonus + comp_bonus + size_bonus + var_bonus + depth_bonus + novel_bonus, 6)


# ------------------------------------------------------------------ Strict Lean Verification Gate

def validate_lean_admission(entry: LawEntry, verification: LeanVerificationResult) -> None:
    """Enforce strict Lean-only admission. Raises ``ValueError`` on any violation."""
    if not isinstance(verification, LeanVerificationResult):
        raise ValueError(
            f"Refusing to admit {entry.name!r}: expected LeanVerificationResult, got {type(verification).__name__}"
        )
    if not verification.accepted or verification.status != "proved":
        raise ValueError(
            f"Refusing to admit unverified law {entry.name!r}: "
            f"accepted={verification.accepted}, status={verification.status!r}, reason={verification.reason!r}"
        )
    if not verification.source or not verification.source.strip():
        raise ValueError(f"Refusing to admit {entry.name!r}: empty Lean proof source")
    ok_src, bad_reason = audit_lean_source(verification.source)
    if not ok_src:
        raise ValueError(f"Refusing to admit {entry.name!r}: static Lean audit failed ({bad_reason})")
    axioms = set(verification.axioms)
    if "sorryAx" in axioms:
        raise ValueError(f"Refusing to admit {entry.name!r}: sorryAx detected in axioms")
    if not axioms <= ALLOWED_AXIOMS:
        disallowed = sorted(axioms - ALLOWED_AXIOMS)
        raise ValueError(f"Refusing to admit {entry.name!r}: disallowed axioms {disallowed}")


# ------------------------------------------------------------------ Archive & Island Structures

@dataclass
class ArchiveCell:
    entry: LawEntry
    descriptor: LawDescriptor
    quality: float
    island_id: int
    generation: int = 0
    operator: str = "seed_116"
    selections: int = 0

    @property
    def niche(self) -> NicheKey:
        return self.descriptor.niche

    def to_dict(self) -> dict[str, Any]:
        rec = self.entry.to_record()
        rec.update({
            "descriptor": self.descriptor.to_dict(),
            "quality": self.quality,
            "island_id": self.island_id,
            "generation": self.generation,
            "operator": self.operator,
            "selections": self.selections,
        })
        return rec


@dataclass(frozen=True)
class AdmissionResult:
    admitted: bool
    is_new_niche: bool
    replaced_elite: bool
    duplicate: bool
    niche: NicheKey
    island_id: int
    quality: float


@dataclass(frozen=True)
class MigrationEvent:
    generation: int
    source_island: int
    target_island: int
    law_name: str
    niche: NicheKey
    quality: float
    replaced_target: bool


DEFAULT_ISLAND_SPECS: tuple[dict[str, Any], ...] = (
    {
        "name": "compression_island",
        "preferred_families": ("compression", "exp_log_cancel"),
        "preferred_domains": ("<global>", "<strip>"),
        "target_min_size": 7,
        "target_max_size": 11,
    },
    {
        "name": "exp_log_island",
        "preferred_families": ("exp_log_cancel", "general_global"),
        "preferred_domains": ("<global>", "<strip>"),
        "target_min_size": 7,
        "target_max_size": 11,
    },
    {
        "name": "commutativity_island",
        "preferred_families": ("right_commutativity", "general_global"),
        "preferred_domains": ("<global>",),
        "target_min_size": 7,
        "target_max_size": 12,
    },
    {
        "name": "nested_swap_island",
        "preferred_families": ("nested_swap", "right_commutativity"),
        "preferred_domains": ("<global>",),
        "target_min_size": 7,
        "target_max_size": 12,
    },
    {
        "name": "domain_guarded_island",
        "preferred_families": ("domain_guarded", "compression"),
        "preferred_domains": ("<real>", "<strip>", "<pos_real>"),
        "target_min_size": 7,
        "target_max_size": 11,
    },
    {
        "name": "deep_frontier_island",
        "preferred_families": ("general_global", "right_commutativity", "nested_swap", "compression"),
        "preferred_domains": ("<global>", "<real>", "<strip>"),
        "target_min_size": 9,
        "target_max_size": 14,
    },
)


class Island:
    """One sub-population island maintaining a local MAP-Elites grid."""

    def __init__(
        self,
        island_id: int,
        name: str,
        preferred_families: tuple[str, ...],
        preferred_domains: tuple[str, ...] = ("<global>",),
        target_min_size: int = 7,
        target_max_size: int = 12,
    ):
        self.island_id = island_id
        self.name = name
        self.preferred_families = preferred_families
        self.preferred_domains = preferred_domains
        self.target_min_size = target_min_size
        self.target_max_size = target_max_size
        self.grid: dict[NicheKey, ArchiveCell] = {}
        self.population: dict[tuple[bytes, bytes], ArchiveCell] = {}
        self.migrants_sent: int = 0
        self.migrants_received: int = 0

    def insert_cell(self, cell: ArchiveCell) -> tuple[bool, bool]:
        """Insert a validated/seed cell into this island's local grid.

        Returns ``(is_new_niche, replaced_elite)``.
        """
        key = canonical_law_key(cell.entry.lhs, cell.entry.rhs)
        if key not in self.population or cell.quality > self.population[key].quality:
            self.population[key] = cell

        niche = cell.niche
        existing = self.grid.get(niche)
        if existing is None:
            self.grid[niche] = cell
            return True, False
        if cell.quality > existing.quality:
            self.grid[niche] = cell
            return False, True
        return False, False

    def elites(self) -> list[ArchiveCell]:
        return list(self.grid.values())

    def all_cells(self) -> list[ArchiveCell]:
        return list(self.population.values())

    def select_parent(self, rng: random.Random) -> ArchiveCell | None:
        """Select a parent favoring less-selected niches and higher quality."""
        pool = self.elites() or self.all_cells()
        if not pool:
            return None
        # Inverse selection count weighting + quality tie-breaking (curiosity-driven QD)
        weights = [
            max(0.1, (1.0 + 0.15 * c.quality) / (1.0 + c.selections))
            for c in pool
        ]
        chosen = rng.choices(pool, weights=weights, k=1)[0]
        chosen.selections += 1
        return chosen

    def top_migrants(self, k: int, rng: random.Random) -> list[ArchiveCell]:
        """Pick up to ``k`` high-quality diverse elites for cross-island migration."""
        pool = self.elites()
        if not pool:
            return []
        # Prefer newly evolved Lean-proved laws and larger sizes, with mild diversity jitter
        ranked = sorted(
            pool,
            key=lambda c: (
                1 if c.entry.origin != "seed_116" else 0,
                1 if c.entry.lean_status == "proved" else 0,
                c.quality + rng.uniform(0.0, 0.25),
            ),
            reverse=True,
        )
        return ranked[:k]

    def summary(self) -> dict[str, Any]:
        cells = self.all_cells()
        elites = self.elites()
        return {
            "island_id": self.island_id,
            "name": self.name,
            "preferred_families": list(self.preferred_families),
            "target_size_range": [self.target_min_size, self.target_max_size],
            "occupied_niches": len(elites),
            "population_size": len(cells),
            "lean_proved_count": sum(1 for c in cells if c.entry.lean_status == "proved"),
            "evolved_count": sum(1 for c in cells if c.entry.origin != "seed_116"),
            "max_size": max((c.descriptor.max_size for c in cells), default=0),
            "migrants_sent": self.migrants_sent,
            "migrants_received": self.migrants_received,
        }


class MapElitesArchive:
    """Global MAP-Elites grid + multi-island archive with strict Lean-only admission."""

    def __init__(self, n_islands: int = 6):
        if n_islands < 2:
            raise ValueError(f"MapElitesArchive requires at least 2 islands; got {n_islands}")
        self.grid: dict[NicheKey, ArchiveCell] = {}
        self.niche_entries: dict[NicheKey, list[ArchiveCell]] = {}
        self.all_cells: list[ArchiveCell] = []
        self._keys: dict[tuple[bytes, bytes], ArchiveCell] = {}
        self.migration_history: list[MigrationEvent] = []

        self.islands: list[Island] = []
        for idx in range(n_islands):
            spec = DEFAULT_ISLAND_SPECS[idx % len(DEFAULT_ISLAND_SPECS)]
            name = spec["name"] if idx < len(DEFAULT_ISLAND_SPECS) else f"{spec['name']}_{idx}"
            self.islands.append(
                Island(
                    island_id=idx,
                    name=name,
                    preferred_families=spec["preferred_families"],
                    preferred_domains=spec["preferred_domains"],
                    target_min_size=spec["target_min_size"],
                    target_max_size=spec["target_max_size"],
                )
            )

    @classmethod
    def from_law_book(cls, book: LawBook, n_islands: int = 6) -> "MapElitesArchive":
        """Initialize the baseline MAP-Elites archive from the 116-rule seed book."""
        archive = cls(n_islands=n_islands)
        archive.seed_from_entries(book.seed_entries)
        return archive

    def _default_island_for_descriptor(self, desc: LawDescriptor) -> int:
        # Deep frontier island attracts n >= 10 laws preferentially
        if desc.max_size >= 10 and len(self.islands) >= 6:
            return 5
        for isl in self.islands:
            if desc.family == isl.preferred_families[0]:
                return isl.island_id
        for isl in self.islands:
            if desc.family in isl.preferred_families:
                return isl.island_id
        return hash(desc.niche) % len(self.islands)

    def seed_from_entries(self, seed_entries: Iterable[LawEntry]) -> int:
        """Load baseline seed entries tagged ``origin='seed_116'`` into the archive.

        Any entry whose ``origin != 'seed_116'`` is refused (must go through ``admit``).
        """
        loaded = 0
        for entry in seed_entries:
            if entry.origin != "seed_116":
                raise ValueError(
                    f"seed_from_entries only accepts origin='seed_116'; "
                    f"got {entry.origin!r} for {entry.name!r}. Use admit() with Lean verification."
                )
            key = canonical_law_key(entry.lhs, entry.rhs)
            if key in self._keys:
                continue
            desc = classify_law(entry.lhs, entry.rhs, entry.dom_tok)
            qual = compute_quality_score(entry, desc)
            island_id = self._default_island_for_descriptor(desc)
            cell = ArchiveCell(
                entry=entry,
                descriptor=desc,
                quality=qual,
                island_id=island_id,
                generation=0,
                operator="seed_116",
            )
            self._register_cell(cell, key)
            # Also seed a secondary island that welcomes this family so every island starts populated
            for isl in self.islands:
                if isl.island_id != island_id and desc.family in isl.preferred_families:
                    isl.insert_cell(cell)
            loaded += 1
        # Guarantee no island starts completely empty if seed_entries is non-empty
        if self.all_cells:
            for isl in self.islands:
                if not isl.all_cells():
                    for cell in self.all_cells[: min(6, len(self.all_cells))]:
                        isl.insert_cell(cell)
        return loaded

    def _register_cell(self, cell: ArchiveCell, key: tuple[bytes, bytes]) -> tuple[bool, bool]:
        self._keys[key] = cell
        self.all_cells.append(cell)
        self.niche_entries.setdefault(cell.niche, []).append(cell)

        existing = self.grid.get(cell.niche)
        is_new_niche = existing is None
        replaced = False
        if is_new_niche:
            self.grid[cell.niche] = cell
        elif cell.quality > existing.quality:
            self.grid[cell.niche] = cell
            replaced = True

        self.islands[cell.island_id].insert_cell(cell)
        return is_new_niche, replaced

    def admit(
        self,
        entry: LawEntry,
        verification: LeanVerificationResult,
        island_id: int | None = None,
        generation: int = 0,
        operator: str = "evolved",
    ) -> AdmissionResult:
        """Strict Lean-only admission gate for newly discovered laws.

        ONLY entries with ``LeanVerificationResult(accepted=True, status='proved')``,
        zero ``sorry``/``admit``, and standard Lean axioms may enter.
        """
        validate_lean_admission(entry, verification)

        # Stamp Lean verification receipt onto entry
        entry.lean_status = "proved"
        entry.lean_domain = verification.domain_desc
        entry.lean_axioms = verification.axioms
        entry.lean_source = verification.source
        entry.source_sha256 = verification.source_sha256
        if verification.dom_tok and verification.dom_tok in DOMAIN_PROFILES:
            entry.dom_tok = verification.dom_tok
        if verification.holds:
            entry.holds = verification.holds

        desc = classify_law(entry.lhs, entry.rhs, entry.dom_tok)
        qual = compute_quality_score(entry, desc)
        target_island = (
            island_id % len(self.islands)
            if island_id is not None
            else self._default_island_for_descriptor(desc)
        )

        key = canonical_law_key(entry.lhs, entry.rhs)
        if key in self._keys:
            return AdmissionResult(
                admitted=False,
                is_new_niche=False,
                replaced_elite=False,
                duplicate=True,
                niche=desc.niche,
                island_id=target_island,
                quality=qual,
            )

        cell = ArchiveCell(
            entry=entry,
            descriptor=desc,
            quality=qual,
            island_id=target_island,
            generation=generation,
            operator=operator,
        )
        is_new, replaced = self._register_cell(cell, key)
        return AdmissionResult(
            admitted=True,
            is_new_niche=is_new,
            replaced_elite=replaced,
            duplicate=False,
            niche=desc.niche,
            island_id=target_island,
            quality=qual,
        )

    def migrate(
        self,
        generation: int = 0,
        migrants_per_island: int = 2,
        topology: str = "ring_and_random",
        rng: random.Random | None = None,
    ) -> list[MigrationEvent]:
        """Migrate top elites periodically between islands.

        Supports ``ring``, ``random``, and ``ring_and_random`` (default) topologies.
        Only verified or baseline seed cells already in the archive migrate.
        """
        rng = rng or random.Random(generation)
        n_isl = len(self.islands)
        if n_isl < 2 or migrants_per_island <= 0:
            return []

        events: list[MigrationEvent] = []
        # Snapshot migrants before mutating target islands so migration is synchronous
        planned: list[tuple[int, int, ArchiveCell]] = []
        for src in self.islands:
            migrants = src.top_migrants(migrants_per_island, rng)
            if not migrants:
                continue
            ring_dst = (src.island_id + 1) % n_isl
            for idx, cell in enumerate(migrants):
                # Enforce trust invariant even during migration
                if cell.entry.origin != "seed_116" and cell.entry.lean_status != "proved":
                    continue
                if topology == "ring":
                    dst = ring_dst
                elif topology == "random":
                    others = [i for i in range(n_isl) if i != src.island_id]
                    dst = rng.choice(others)
                else:
                    # First migrant follows ring; subsequent migrants jump to a random other island
                    if idx == 0:
                        dst = ring_dst
                    else:
                        others = [i for i in range(n_isl) if i != src.island_id]
                        dst = rng.choice(others)
                planned.append((src.island_id, dst, cell))

        for src_id, dst_id, cell in planned:
            dst_island = self.islands[dst_id]
            migrated_cell = ArchiveCell(
                entry=cell.entry,
                descriptor=cell.descriptor,
                quality=cell.quality,
                island_id=dst_id,
                generation=cell.generation,
                operator=cell.operator,
                selections=0,
            )
            is_new, replaced = dst_island.insert_cell(migrated_cell)
            self.islands[src_id].migrants_sent += 1
            dst_island.migrants_received += 1
            ev = MigrationEvent(
                generation=generation,
                source_island=src_id,
                target_island=dst_id,
                law_name=cell.entry.name,
                niche=cell.niche,
                quality=cell.quality,
                replaced_target=replaced or is_new,
            )
            events.append(ev)
            self.migration_history.append(ev)

        return events

    # ------------------------------------------------------------------ Selection & Replay

    def under_represented_niches(self, limit: int = 12) -> list[NicheKey]:
        """Return reachable niches sorted from emptiest (0) to least populated."""
        scored = [
            (len(self.niche_entries.get(niche, ())), niche)
            for niche in REACHABLE_NICHES
        ]
        scored.sort(key=lambda x: (x[0], SIZE_BUCKETS.index(x[1][2]), FAMILIES.index(x[1][0])))
        return [niche for _, niche in scored[:limit]]

    def select_cross_niche_parents(
        self,
        n_pairs: int,
        rng: random.Random,
    ) -> list[tuple[ArchiveCell, ArchiveCell]]:
        """Select parent pairs explicitly from DIFFERENT families and/or DIFFERENT islands.

        Biases toward under-selected niches and newly Lean-proved laws.
        """
        elites = list(self.grid.values())
        if len(elites) < 2:
            pool = list(self.all_cells)
            if len(pool) < 2:
                return []
            elites = pool

        fam_counts = Counter(c.descriptor.family for c in elites)
        pairs: list[tuple[ArchiveCell, ArchiveCell]] = []

        def _weight(c: ArchiveCell) -> float:
            fam_inv = 1.0 / max(1, fam_counts[c.descriptor.family])
            sel_inv = 1.0 / (1.0 + c.selections)
            proved = 1.5 if c.entry.lean_status == "proved" else 0.7
            return max(0.05, fam_inv * sel_inv * proved * (1.0 + 0.1 * c.quality))

        for _ in range(n_pairs):
            w1 = [_weight(c) for c in elites]
            p1 = rng.choices(elites, weights=w1, k=1)[0]
            # Prefer a second parent from BOTH a different family AND a different island
            diff_both = [
                c for c in elites
                if c.descriptor.family != p1.descriptor.family and c.island_id != p1.island_id
            ]
            diff_fam = [c for c in elites if c.descriptor.family != p1.descriptor.family]
            diff_isl = [c for c in elites if c.island_id != p1.island_id]
            candidates = diff_both or diff_fam or diff_isl or [c for c in elites if c is not p1]
            if not candidates:
                continue
            w2 = [_weight(c) for c in candidates]
            p2 = rng.choices(candidates, weights=w2, k=1)[0]
            p1.selections += 1
            p2.selections += 1
            pairs.append((p1, p2))
        return pairs

    def sample_niche_balanced_replay(
        self,
        max_entries: int,
        rng: random.Random,
        prefer_proved: bool = True,
    ) -> list[LawEntry]:
        """Sample a niche-balanced replay buffer of laws for neural proposer fine-tuning.

        Draws evenly across occupied niches (round-robin over shuffled niches) so
        rare algebraic families and deeper sizes are never drowned out by dense niches.
        """
        if not self.grid or max_entries <= 0:
            return []
        niches = list(self.grid.keys())
        rng.shuffle(niches)

        per_niche_pools: dict[NicheKey, list[LawEntry]] = {}
        for niche in niches:
            cells = list(self.niche_entries.get(niche, [self.grid[niche]]))
            if prefer_proved:
                proved = [c for c in cells if c.entry.lean_status == "proved"]
                if proved:
                    cells = proved
            cells.sort(key=lambda c: c.quality, reverse=True)
            per_niche_pools[niche] = [c.entry for c in cells]

        out: list[LawEntry] = []
        cursor = 0
        while len(out) < max_entries:
            added_any = False
            for niche in niches:
                pool = per_niche_pools[niche]
                if cursor < len(pool):
                    out.append(pool[cursor])
                    added_any = True
                    if len(out) >= max_entries:
                        break
            if not added_any:
                # Cycle over elites if max_entries exceeds total unique cells
                elite_entries = [self.grid[n].entry for n in niches]
                rng.shuffle(elite_entries)
                for e in elite_entries:
                    out.append(e)
                    if len(out) >= max_entries:
                        break
            cursor += 1
        return out

    # ------------------------------------------------------------------ Metrics & Serialization

    def max_size_per_family(self) -> dict[str, int]:
        out = {fam: 0 for fam in FAMILIES}
        for cell in self.all_cells:
            fam = cell.descriptor.family
            if cell.descriptor.max_size > out[fam]:
                out[fam] = cell.descriptor.max_size
        return out

    def niche_counts(self) -> dict[str, int]:
        return {
            f"{fam}|{comp}|{sz}": len(cells)
            for (fam, comp, sz), cells in sorted(self.niche_entries.items())
        }

    def coverage(self) -> float:
        """Fraction of reachable niches occupied (in [0, 1])."""
        return len(self.grid) / len(REACHABLE_NICHES)

    def qd_score(self) -> float:
        """Sum of elite quality scores across all occupied niches."""
        return round(sum(cell.quality for cell in self.grid.values()), 4)

    def stats(self) -> dict[str, Any]:
        fam_counts = Counter(c.descriptor.family for c in self.all_cells)
        fam_niches = Counter(n[0] for n in self.grid)
        sz_counts = Counter(c.descriptor.size_bucket for c in self.all_cells)
        comp_counts = Counter(c.descriptor.compression_bucket for c in self.all_cells)
        seed_cnt = sum(1 for c in self.all_cells if c.entry.origin == "seed_116")
        evolved_cnt = len(self.all_cells) - seed_cnt
        proved_cnt = sum(1 for c in self.all_cells if c.entry.lean_status == "proved")
        elites = list(self.grid.values())
        return {
            "occupied_niches": len(self.grid),
            "reachable_niches": len(REACHABLE_NICHES),
            "total_grid_cells": len(ALL_NICHES),
            "coverage": round(self.coverage(), 4),
            "grid_coverage": round(len(self.grid) / len(ALL_NICHES), 4),
            "qd_score": self.qd_score(),
            "mean_elite_quality": round(
                sum(c.quality for c in elites) / len(elites), 4
            ) if elites else 0.0,
            "total_laws": len(self.all_cells),
            "seed_laws": seed_cnt,
            "lean_accepted_evolved_laws": evolved_cnt,
            "total_lean_proved_laws": proved_cnt,
            "family_counts": {f: fam_counts.get(f, 0) for f in FAMILIES},
            "family_occupied_niches": {f: fam_niches.get(f, 0) for f in FAMILIES},
            "size_bucket_counts": {s: sz_counts.get(s, 0) for s in SIZE_BUCKETS},
            "compression_bucket_counts": {b: comp_counts.get(b, 0) for b in COMPRESSION_BUCKETS},
            "max_size_per_family": self.max_size_per_family(),
            "niche_counts": self.niche_counts(),
            "migrations_total": len(self.migration_history),
            "islands": [isl.summary() for isl in self.islands],
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "stats": self.stats(),
            "elites": {
                cell.descriptor.niche_id: cell.to_dict()
                for _, cell in sorted(self.grid.items())
            },
            "evolved_laws": [
                c.to_dict() for c in self.all_cells if c.entry.origin != "seed_116"
            ],
            "migrations": [
                {
                    "generation": m.generation,
                    "source_island": m.source_island,
                    "target_island": m.target_island,
                    "law_name": m.law_name,
                    "niche": list(m.niche),
                    "quality": m.quality,
                    "replaced_target": m.replaced_target,
                }
                for m in self.migration_history
            ],
        }

    def save_json(self, path: Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2) + "\n")
        return path

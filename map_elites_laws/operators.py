"""Evolutionary and neural-guided variation operators for ExperimentEML laws.

Implements:
  1. Cross-niche / cross-island subtree crossover between parents from DIFFERENT
     algebraic families and/or islands.
  2. Structural motif mutation pushing ``size -> size + 1..2`` while strictly
     avoiding trivial 1-step substitution instances and outer congruence wrappers.
  3. Neural-guided crossover and mutation hooking into
     ``eml.law_proposer.LawProposerModel`` via both ``beam_search_rhs`` and
     ``sample_laws`` conditioned on crossed/mutated LHS prompts from diverse niches.

All operators produce *candidate proposals* only; Lean 4 remains the sole arbiter
of mathematical truth and archive admission.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import random
import sys
from typing import Iterable, Sequence

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from eml.canonical import serialize  # noqa: E402
from eml.corpus import to_tokens, valid_prefix  # noqa: E402
from eml.law_proposer import (  # noqa: E402
    DOMAIN_PROFILES,
    LawEntry,
    LawProposerModel,
    _rewrite_subterms_by_pattern,
    _vars,
    beam_search_rhs,
    canonical_law_key,
    enumerate_small_trees,
    is_substitution_instance,
    peel_common_contexts,
    sample_laws,
    substitute,
    swap_xy,
)
from eml.tree import EML, Leaf, Node, internal_count, is_var  # noqa: E402

from .archive import ArchiveCell, MapElitesArchive, NicheKey  # noqa: E402

ONE = Leaf(0)
X_LEAF = Leaf(1)
Y_LEAF = Leaf(2)
ALL_LEAVES: tuple[Leaf, ...] = (ONE, X_LEAF, Y_LEAF)

# Domain generality rank (higher = broader)
_DOM_RANK: dict[str, int] = {
    "<global>": 3,
    "<strip>": 2,
    "<real>": 1,
    "<pos_real>": 0,
}

# Pre-enumerated small grammar motifs (sizes 1 and 2) over {1, x, y}
_SMALL_SIZE1: tuple[Node, ...] = tuple(
    t for t in enumerate_small_trees(max_size=1, leaves=(0, 1, 2)) if internal_count(t) == 1
)
_SMALL_SIZE2: tuple[Node, ...] = tuple(
    t for t in enumerate_small_trees(max_size=2, leaves=(0, 1, 2)) if internal_count(t) == 2
)

SubtreePath = tuple[int, ...]  # 0 = left child, 1 = right child


# ------------------------------------------------------------------ AST helpers

def is_valid_tree(node: Node) -> bool:
    """Verify exact prefix grammar validity of ``node``."""
    return valid_prefix(to_tokens(node)) == 0


def collect_subtrees(node: Node, prefix: SubtreePath = ()) -> list[tuple[SubtreePath, Node]]:
    """Collect every ``(path, subtree)`` in pre-order."""
    out: list[tuple[SubtreePath, Node]] = [(prefix, node)]
    if isinstance(node, EML):
        out.extend(collect_subtrees(node.left, prefix + (0,)))
        out.extend(collect_subtrees(node.right, prefix + (1,)))
    return out


def replace_at_path(node: Node, path: SubtreePath, replacement: Node) -> Node:
    """Return a copy of ``node`` with the subtree at ``path`` replaced by ``replacement``."""
    if not path:
        return replacement
    if not isinstance(node, EML):
        raise ValueError(f"Cannot descend path {path} into Leaf {node!r}")
    head, tail = path[0], path[1:]
    if head == 0:
        return EML(replace_at_path(node.left, tail, replacement), node.right)
    if head == 1:
        return EML(node.left, replace_at_path(node.right, tail, replacement))
    raise ValueError(f"Invalid path direction: {head!r}")


def intersect_domains(dom_a: str, dom_b: str) -> str:
    """Return the narrower (safer) domain token when combining two parent laws."""
    ra = _DOM_RANK.get(dom_a, 1)
    rb = _DOM_RANK.get(dom_b, 1)
    return dom_a if ra <= rb else dom_b


def is_trivial_wrapper_of(
    lhs: Node,
    rhs: Node,
    parents: Sequence[LawEntry],
) -> bool:
    """True if ``lhs = rhs`` is reflexive, identical to a parent, a 1-step substitution
    instance of any parent, or an outer congruence wrapper around one."""
    if lhs == rhs:
        return True
    key = canonical_law_key(lhs, rhs)
    peeled = peel_common_contexts(lhs, rhs)
    for cl, cr in peeled:
        if cl == cr:
            return True

    for p in parents:
        if key == canonical_law_key(p.lhs, p.rhs):
            return True
        if is_substitution_instance(lhs, rhs, p.lhs, p.rhs):
            return True
        for cl, cr in peeled:
            if canonical_law_key(cl, cr) == canonical_law_key(p.lhs, p.rhs):
                return True
            if is_substitution_instance(cl, cr, p.lhs, p.rhs):
                return True
    return False


# ------------------------------------------------------------------ Proposal Dataclasses

@dataclass(frozen=True)
class PromptSpec:
    lhs: Node
    dom_tok: str
    operator: str
    target_island: int
    source_niches: tuple[NicheKey, ...] = ()


@dataclass(frozen=True)
class CandidateProposal:
    lhs: Node
    rhs: Node
    dom_tok: str
    operator: str
    target_island: int
    source_niches: tuple[NicheKey, ...] = ()
    score: float = 0.0


# ------------------------------------------------------------------ 1. Cross-Niche / Cross-Island Subtree Crossover

def cross_niche_subtree_crossover_lhs(
    parent_a: ArchiveCell,
    parent_b: ArchiveCell,
    rng: random.Random,
    target_min_size: int = 7,
    target_max_size: int = 12,
    n_children: int = 2,
) -> list[PromptSpec]:
    """Subtree crossover producing grammar-valid LHS prompts from two parents
    drawn from DIFFERENT algebraic families and/or islands.

    Splices an interior subtree of ``parent_b`` into a non-root site of ``parent_a``
    (and symmetrically ``parent_a`` into ``parent_b``) so the child tree size lands
    inside ``[target_min_size, target_max_size]``.
    """
    prompts: list[PromptSpec] = []
    seen: set[bytes] = set()
    dom_tok = intersect_domains(parent_a.entry.dom_tok, parent_b.entry.dom_tok)
    # Also allow optimistic <global> exploration half the time when one parent is global
    dom_choices = [dom_tok]
    if "<global>" in (parent_a.entry.dom_tok, parent_b.entry.dom_tok) and dom_tok != "<global>":
        dom_choices.append("<global>")

    src_niches = (parent_a.niche, parent_b.niche)

    for host_cell, donor_cell in ((parent_a, parent_b), (parent_b, parent_a)):
        if len(prompts) >= n_children:
            break
        host_tree = host_cell.entry.lhs
        host_sz = internal_count(host_tree)
        host_sites = [(p, s) for p, s in collect_subtrees(host_tree) if len(p) >= 1]

        # Donor pool: subtrees from donor LHS and RHS (plus variable-swapped variant)
        donor_trees = [donor_cell.entry.lhs]
        if internal_count(donor_cell.entry.rhs) >= 1:
            donor_trees.append(donor_cell.entry.rhs)
        if rng.random() < 0.4:
            donor_trees.append(swap_xy(donor_cell.entry.lhs))

        donor_subs: list[Node] = []
        seen_d: set[bytes] = set()
        for dt in donor_trees:
            for _, sub in collect_subtrees(dt):
                sb = serialize(sub)
                if sb not in seen_d:
                    seen_d.add(sb)
                    donor_subs.append(sub)

        # Find feasible (site, donor_sub) splices landing in [target_min_size, target_max_size]
        feasible: list[tuple[SubtreePath, Node]] = []
        for path, orig_sub in host_sites:
            orig_sz = internal_count(orig_sub)
            for dsub in donor_subs:
                if dsub == orig_sub:
                    continue
                new_sz = host_sz - orig_sz + internal_count(dsub)
                if target_min_size <= new_sz <= target_max_size:
                    feasible.append((path, dsub))

        if not feasible:
            # Fallback: graft an interior donor subtree onto a leaf of host_tree via EML
            leaf_sites = [p for p, s in host_sites if isinstance(s, Leaf)]
            small_donors = [s for s in donor_subs if 1 <= internal_count(s) <= 4]
            if leaf_sites and small_donors:
                for _ in range(8):
                    p = rng.choice(leaf_sites)
                    dsub = rng.choice(small_donors)
                    cand_sub = EML(dsub, ONE) if rng.random() < 0.5 else EML(ONE, dsub)
                    cand = replace_at_path(host_tree, p, cand_sub)
                    sz = internal_count(cand)
                    if target_min_size <= sz <= target_max_size:
                        b = serialize(cand)
                        if b not in seen and is_valid_tree(cand):
                            seen.add(b)
                            prompts.append(PromptSpec(
                                lhs=cand,
                                dom_tok=rng.choice(dom_choices),
                                operator="cross_niche_subtree_crossover",
                                target_island=host_cell.island_id,
                                source_niches=src_niches,
                            ))
                            break
            continue

        rng.shuffle(feasible)
        for path, dsub in feasible[:16]:
            if len(prompts) >= n_children:
                break
            cand = replace_at_path(host_tree, path, dsub)
            b = serialize(cand)
            if b in seen or not is_valid_tree(cand):
                continue
            seen.add(b)
            prompts.append(PromptSpec(
                lhs=cand,
                dom_tok=rng.choice(dom_choices),
                operator="cross_niche_subtree_crossover",
                target_island=host_cell.island_id,
                source_niches=src_niches,
            ))
            break

    return prompts


def cross_niche_algebraic_crossover(
    parent_a: ArchiveCell,
    parent_b: ArchiveCell,
    rng: random.Random,
    target_min_size: int = 7,
    target_max_size: int = 12,
    max_candidates: int = 4,
) -> list[CandidateProposal]:
    """Direct 2-step cross-family algebraic crossover between two parent laws.

    Combines ``parent_a`` and ``parent_b`` across an interior boundary:
      1. Instantiates or wraps ``parent_a`` (yielding ``a1 = a2``) using a donor
         subtree from ``parent_b`` so ``a2`` contains a redex of ``parent_b``.
      2. Rewrites ONE side via ``parent_b`` (forward or backward) to yield ``a1 = c``.
      3. Rejects any candidate that collapses back to a trivial 1-step substitution
         instance or congruence wrapper of either parent.
    """
    pa, pb = parent_a.entry, parent_b.entry
    dom_tok = intersect_domains(pa.dom_tok, pb.dom_tok)
    src_niches = (parent_a.niche, parent_b.niche)

    out: list[CandidateProposal] = []
    seen_keys: set[tuple[bytes, bytes]] = set()

    # Collect donor subtrees from both parents for interior seeding
    donor_subs_b = [
        s for _, s in collect_subtrees(pb.lhs) + collect_subtrees(pb.rhs)
        if 1 <= internal_count(s) <= 3
    ] or list(_SMALL_SIZE1)
    donor_subs_a = [
        s for _, s in collect_subtrees(pa.lhs) + collect_subtrees(pa.rhs)
        if 1 <= internal_count(s) <= 3
    ] or list(_SMALL_SIZE1)

    for base_cell, rw_cell, donors in (
        (parent_a, parent_b, donor_subs_b),
        (parent_b, parent_a, donor_subs_a),
    ):
        if len(out) >= max_candidates:
            break
        base = base_cell.entry
        rw = rw_cell.entry

        rw_dirs: list[tuple[Node, Node]] = []
        for pl, pr in ((rw.lhs, rw.rhs), (rw.rhs, rw.lhs)):
            if not is_var(pl) and _vars(pr) <= _vars(pl):
                rw_dirs.append((pl, pr))
            spl, spr = swap_xy(pl), swap_xy(pr)
            if not is_var(spl) and _vars(spr) <= _vars(spl):
                rw_dirs.append((spl, spr))
        if not rw_dirs:
            continue

        for _ in range(12):
            if len(out) >= max_candidates:
                break
            a, b = (base.lhs, base.rhs) if rng.random() < 0.5 else (base.rhs, base.lhs)
            if rng.random() < 0.35:
                a, b = swap_xy(a), swap_xy(b)

            mode = rng.random()
            if mode < 0.55:
                vset = sorted(_vars(a) | _vars(b))
                if vset:
                    chosen_v = rng.choice(vset) + 1
                    sub = rng.choice(donors)
                    a = substitute(a, {chosen_v: sub})
                    b = substitute(b, {chosen_v: sub})
            else:
                sib = rng.choice(list(ALL_LEAVES) + donors[:8])
                if rng.random() < 0.5:
                    a, b = EML(a, sib), EML(b, sib)
                else:
                    a, b = EML(sib, a), EML(sib, b)

            if max(internal_count(a), internal_count(b)) > target_max_size + 2:
                continue

            pat_l, pat_r = rng.choice(rw_dirs)
            opts: list[Node] = []
            _rewrite_subterms_by_pattern(b, pat_l, pat_r, opts, limit=6)
            if not opts:
                continue
            c = rng.choice(opts)
            lhs, rhs = (a, c) if internal_count(a) >= internal_count(c) else (c, a)
            mx = max(internal_count(lhs), internal_count(rhs))
            if not (target_min_size <= mx <= target_max_size):
                continue
            if not (is_valid_tree(lhs) and is_valid_tree(rhs)):
                continue
            if is_trivial_wrapper_of(lhs, rhs, (pa, pb)):
                continue
            key = canonical_law_key(lhs, rhs)
            if key in seen_keys:
                continue
            seen_keys.add(key)
            out.append(CandidateProposal(
                lhs=lhs,
                rhs=rhs,
                dom_tok=dom_tok,
                operator="cross_niche_algebraic_crossover",
                target_island=base_cell.island_id,
                source_niches=src_niches,
                score=0.0,
            ))

    return out


# ------------------------------------------------------------------ 2. Structural Motif Mutation (+1..+2)

def structural_motif_mutate_lhs(
    tree: Node,
    rng: random.Random,
    delta_choices: tuple[int, ...] = (1, 2),
    max_size: int = 14,
) -> Node:
    """Mutate an EML tree so its internal node count increases by ``+1`` or ``+2``
    via interior structural motif injection (never a trivial outer congruence wrapper).

    Guarantees:
      * Exact EML prefix grammar validity.
      * When ``internal_count(tree) < max_size``, the mutated tree satisfies
        ``old_size + 1 <= internal_count(mutated) <= min(max_size, old_size + 2)``.
    """
    old_sz = internal_count(tree)
    allowed_deltas = [d for d in delta_choices if old_sz + d <= max_size]
    if not allowed_deltas:
        # Already at/above max_size: perform a size-preserving interior structural swap
        sites = [(p, s) for p, s in collect_subtrees(tree) if len(p) >= 1 and isinstance(s, Leaf)]
        if sites:
            p, orig = rng.choice(sites)
            alts = [lf for lf in ALL_LEAVES if lf != orig]
            return replace_at_path(tree, p, rng.choice(alts))
        return tree

    delta = rng.choice(allowed_deltas)
    all_sites = collect_subtrees(tree)
    leaf_sites = [(p, s) for p, s in all_sites if isinstance(s, Leaf)]
    interior_sites = [(p, s) for p, s in all_sites if len(p) >= 1]

    if delta == 1:
        # Either expand ONE specific leaf occurrence into a size-1 motif (+1)
        # or wrap ONE strict interior subtree in an EML layer (+1).
        if interior_sites and rng.random() < 0.5:
            p, sub = rng.choice(interior_sites)
            sib = rng.choice(ALL_LEAVES)
            new_sub = EML(sub, sib) if rng.random() < 0.5 else EML(sib, sub)
            cand = replace_at_path(tree, p, new_sub)
        elif leaf_sites:
            p, orig_leaf = rng.choice(leaf_sites)
            # Prefer a motif retaining orig_leaf so algebraic continuity is preserved
            sib = rng.choice(ALL_LEAVES)
            if rng.random() < 0.7:
                new_sub = EML(orig_leaf, sib) if rng.random() < 0.5 else EML(sib, orig_leaf)
            else:
                new_sub = rng.choice(_SMALL_SIZE1)
            cand = replace_at_path(tree, p, new_sub)
        else:
            cand = EML(tree, ONE)
    else:
        # delta == 2:
        # Mode A: expand ONE leaf occurrence to a size-2 motif (e.g., exp/log kernel)
        # Mode B: wrap ONE strict interior subtree in a size-2 exp-log gauge motif
        mode = rng.random()
        if interior_sites and mode < 0.55:
            p, sub = rng.choice(interior_sites)
            anchor = rng.choice(ALL_LEAVES)
            style = rng.randrange(3)
            if style == 0:
                # eml(anchor, eml(sub, 1)) -> exp(anchor) - log(exp(sub))
                new_sub = EML(anchor, EML(sub, ONE))
            elif style == 1:
                # eml(eml(sub, anchor), 1) -> exp(exp(sub) - log(anchor))
                new_sub = EML(EML(sub, anchor), ONE)
            else:
                # eml(eml(anchor, sub), 1)
                new_sub = EML(EML(anchor, sub), ONE)
            cand = replace_at_path(tree, p, new_sub)
        elif leaf_sites:
            p, orig_leaf = rng.choice(leaf_sites)
            # Filter size-2 motifs containing orig_leaf when possible
            matching = [m for m in _SMALL_SIZE2 if orig_leaf in {s for _, s in collect_subtrees(m)}]
            new_sub = rng.choice(matching if matching else _SMALL_SIZE2)
            cand = replace_at_path(tree, p, new_sub)
        else:
            cand = EML(EML(tree, ONE), ONE)

    assert is_valid_tree(cand), "structural_motif_mutate_lhs produced invalid EML tree"
    assert internal_count(cand) == old_sz + delta, (
        f"Expected size {old_sz + delta}, got {internal_count(cand)}"
    )
    return cand


def structural_motif_mutate_law(
    parent: ArchiveCell,
    donor_pool: Sequence[LawEntry],
    rng: random.Random,
    max_size: int = 14,
) -> list[CandidateProposal]:
    """Mutate a parent law pushing ``max(|lhs|, |rhs|)`` by ``+1..+2`` WITHOUT
    emitting a trivial 1-step substitution instance or outer congruence wrapper.

    Strategies:
      1. Interior motif growth (+1..+2) on ``parent.lhs`` combined with an algebraic
         rewrite from a DIFFERENT donor law on ``parent.rhs`` (or swapped anchor).
      2. Non-uniform single-site motif expansion (+1..+2) on ``lhs`` and a distinct
         structural site on ``rhs`` so uniform variable substitution cannot match it.
    """
    pe = parent.entry
    parent_max = max(internal_count(pe.lhs), internal_count(pe.rhs))
    if parent_max >= max_size:
        return []

    target_lo = parent_max + 1
    target_hi = min(max_size, parent_max + 2)
    out: list[CandidateProposal] = []
    seen_keys: set[tuple[bytes, bytes]] = set()

    # Strategy 1: grow via interior motif + rewrite one side using a distinct donor rule
    other_donors = [d for d in donor_pool if canonical_law_key(d.lhs, d.rhs) != canonical_law_key(pe.lhs, pe.rhs)]
    if other_donors:
        for _ in range(8):
            if len(out) >= 2:
                break
            donor = rng.choice(other_donors)
            # Mutate LHS by +1..+2
            mut_l = structural_motif_mutate_lhs(pe.lhs, rng, delta_choices=(1, 2), max_size=target_hi)
            # Mutate RHS either via donor rewrite or by independent motif mutation
            opts: list[Node] = []
            for pl, pr in ((donor.lhs, donor.rhs), (donor.rhs, donor.lhs)):
                if not is_var(pl) and _vars(pr) <= _vars(pl):
                    _rewrite_subterms_by_pattern(mut_l, pl, pr, opts, limit=4)
            if opts:
                mut_r = rng.choice(opts)
            else:
                mut_r = structural_motif_mutate_lhs(pe.rhs, rng, delta_choices=(1, 2), max_size=target_hi)
            lhs, rhs = (mut_l, mut_r) if internal_count(mut_l) >= internal_count(mut_r) else (mut_r, mut_l)
            mx = max(internal_count(lhs), internal_count(rhs))
            if not (target_lo <= mx <= target_hi):
                continue
            if not (is_valid_tree(lhs) and is_valid_tree(rhs)):
                continue
            if is_trivial_wrapper_of(lhs, rhs, [pe, donor]):
                continue
            key = canonical_law_key(lhs, rhs)
            if key in seen_keys:
                continue
            seen_keys.add(key)
            out.append(CandidateProposal(
                lhs=lhs,
                rhs=rhs,
                dom_tok=pe.dom_tok,
                operator="structural_motif_mutate_law",
                target_island=parent.island_id,
                source_niches=(parent.niche,),
                score=0.0,
            ))

    # Strategy 2: non-uniform interior motif growth on both sides independently
    if not out:
        for _ in range(8):
            delta_l = rng.choice([d for d in (1, 2) if internal_count(pe.lhs) + d <= target_hi] or [1])
            mut_l = structural_motif_mutate_lhs(pe.lhs, rng, delta_choices=(delta_l,), max_size=target_hi)
            # For RHS: either keep compression or grow non-uniformly at a different path
            if internal_count(pe.rhs) < internal_count(pe.lhs) and rng.random() < 0.5:
                mut_r = pe.rhs
            else:
                mut_r = structural_motif_mutate_lhs(pe.rhs, rng, delta_choices=(1, 2), max_size=target_hi)
            lhs, rhs = (mut_l, mut_r) if internal_count(mut_l) >= internal_count(mut_r) else (mut_r, mut_l)
            mx = max(internal_count(lhs), internal_count(rhs))
            if not (target_lo <= mx <= target_hi):
                continue
            if not (is_valid_tree(lhs) and is_valid_tree(rhs)):
                continue
            if is_trivial_wrapper_of(lhs, rhs, [pe]):
                continue
            key = canonical_law_key(lhs, rhs)
            if key in seen_keys:
                continue
            seen_keys.add(key)
            out.append(CandidateProposal(
                lhs=lhs,
                rhs=rhs,
                dom_tok=pe.dom_tok,
                operator="structural_motif_mutate_law",
                target_island=parent.island_id,
                source_niches=(parent.niche,),
                score=0.0,
            ))
            break

    return out


# ------------------------------------------------------------------ 3. Neural-Guided Crossover & Mutation

def _fits_model_len(lhs: Node, max_rhs: int, max_len: int) -> bool:
    """Check whether ``[BOS, DOM, lhs..., '=', rhs...]`` fits inside ``model.max_len``."""
    lhs_tok_len = 2 * internal_count(lhs) + 1
    rhs_tok_len = 2 * max_rhs + 1
    return (2 + lhs_tok_len + 1 + rhs_tok_len) <= max_len


def neural_complete_prompts(
    model: LawProposerModel,
    prompt_specs: Sequence[PromptSpec],
    beam_width: int = 3,
    samples_per_prompt: int = 2,
    max_rhs: int = 12,
    temp_rhs: float = 0.7,
    top_p: float = 0.95,
    seed: int = 0,
) -> list[CandidateProposal]:
    """Condition ``LawProposerModel`` on crossed/mutated LHS prompts via BOTH
    ``beam_search_rhs`` and prompted ``sample_laws``.

    Automatically caps ``max_rhs`` per prompt so token sequences never exceed ``model.max_len``.
    """
    if not prompt_specs:
        return []

    # Group prompts by domain token so beam_search_rhs / sample_laws batch cleanly
    by_dom: dict[str, list[PromptSpec]] = {}
    for ps in prompt_specs:
        if ps.dom_tok not in DOMAIN_PROFILES:
            continue
        by_dom.setdefault(ps.dom_tok, []).append(ps)

    proposals: list[CandidateProposal] = []
    seen_pairs: set[tuple[str, bytes, bytes]] = set()

    for d_idx, (dom_tok, specs) in enumerate(by_dom.items()):
        # Map serialized LHS -> PromptSpec metadata
        meta_by_lhs: dict[bytes, PromptSpec] = {}
        valid_lhs_trees: list[Node] = []
        eff_max_rhs = max_rhs
        for ps in specs:
            lhs_len = 2 * internal_count(ps.lhs) + 1
            avail_rhs_toks = model.max_len - (3 + lhs_len)
            if avail_rhs_toks < 1:
                continue
            eff_max_rhs = min(eff_max_rhs, (avail_rhs_toks - 1) // 2)
            b = serialize(ps.lhs)
            if b not in meta_by_lhs:
                meta_by_lhs[b] = ps
                valid_lhs_trees.append(ps.lhs)

        if not valid_lhs_trees or eff_max_rhs < 0:
            continue

        # (a) Deterministic beam_search_rhs
        if beam_width > 0:
            beam_out = beam_search_rhs(
                model,
                valid_lhs_trees,
                beam_width=beam_width,
                max_rhs=eff_max_rhs,
                dom_tok=dom_tok,
            )
            for dt, lhs_t, rhs_t, lp in beam_out:
                if lhs_t == rhs_t:
                    continue
                ps = meta_by_lhs[serialize(lhs_t)]
                l_out, r_out = (lhs_t, rhs_t) if internal_count(lhs_t) >= internal_count(rhs_t) else (rhs_t, lhs_t)
                k = (dt, serialize(l_out), serialize(r_out))
                if k in seen_pairs:
                    continue
                seen_pairs.add(k)
                rhs_toks = 2 * internal_count(rhs_t) + 1
                proposals.append(CandidateProposal(
                    lhs=l_out,
                    rhs=r_out,
                    dom_tok=dt,
                    operator=f"{ps.operator}+neural_beam",
                    target_island=ps.target_island,
                    source_niches=ps.source_niches,
                    score=lp / max(1, rhs_toks),
                ))

        # (b) Stochastic prompted sample_laws
        if samples_per_prompt > 0:
            n_samp = max(1, len(valid_lhs_trees) * samples_per_prompt)
            min_lhs_sz = min(internal_count(t) for t in valid_lhs_trees)
            max_lhs_sz = max(internal_count(t) for t in valid_lhs_trees)
            samp_out = sample_laws(
                model,
                n_samples=n_samp,
                min_lhs=min_lhs_sz,
                max_lhs=max_lhs_sz,
                min_rhs=0,
                max_rhs=eff_max_rhs,
                dom_tok=dom_tok,
                temp=1.0,
                temp_rhs=temp_rhs,
                top_p=top_p,
                seed=seed + d_idx * 97 + 13,
                lhs_prompts=valid_lhs_trees,
            )
            for dt, lhs_t, rhs_t, lp in samp_out:
                if lhs_t == rhs_t:
                    continue
                ps = meta_by_lhs[serialize(lhs_t)]
                l_out, r_out = (lhs_t, rhs_t) if internal_count(lhs_t) >= internal_count(rhs_t) else (rhs_t, lhs_t)
                k = (dt, serialize(l_out), serialize(r_out))
                if k in seen_pairs:
                    continue
                seen_pairs.add(k)
                rhs_toks = 2 * internal_count(rhs_t) + 1
                proposals.append(CandidateProposal(
                    lhs=l_out,
                    rhs=r_out,
                    dom_tok=dt,
                    operator=f"{ps.operator}+neural_sample",
                    target_island=ps.target_island,
                    source_niches=ps.source_niches,
                    score=lp / max(1, rhs_toks),
                ))

    return proposals


class NeuralEvolutionaryProposer:
    """Combines MAP-Elites cross-niche/cross-island crossover, structural motif mutation,
    and neural-guided completion/sampling via ``LawProposerModel``."""

    def __init__(
        self,
        model: LawProposerModel,
        archive: MapElitesArchive,
    ):
        self.model = model
        self.archive = archive

    def generate_offspring(
        self,
        generation: int,
        rng: random.Random,
        n_crossover_pairs: int = 16,
        n_mutation_parents: int = 16,
        n_uncond_samples: int = 48,
        beam_width: int = 3,
        samples_per_prompt: int = 2,
        min_size: int = 7,
        max_size: int = 12,
        temp: float = 1.0,
        temp_rhs: float = 0.7,
        top_p: float = 0.95,
    ) -> list[CandidateProposal]:
        """Generate a diverse batch of candidate laws across all islands and families."""
        proposals: list[CandidateProposal] = []
        prompt_specs: list[PromptSpec] = []
        all_entries = [c.entry for c in self.archive.all_cells]

        # 1. Cross-niche / cross-island subtree crossover (LHS prompts + direct 2-step algebraic)
        cross_pairs = self.archive.select_cross_niche_parents(n_crossover_pairs, rng)
        for p1, p2 in cross_pairs:
            isl = self.archive.islands[p1.island_id]
            lo = max(min_size, isl.target_min_size)
            hi = min(max_size, isl.target_max_size)
            if lo > hi:
                lo, hi = min_size, max_size
            prompt_specs.extend(
                cross_niche_subtree_crossover_lhs(
                    p1, p2, rng,
                    target_min_size=lo,
                    target_max_size=hi,
                    n_children=2,
                )
            )
            proposals.extend(
                cross_niche_algebraic_crossover(
                    p1, p2, rng,
                    target_min_size=lo,
                    target_max_size=hi,
                    max_candidates=2,
                )
            )

        # 2. Structural motif mutation (size -> size + 1..2) across every island
        for idx in range(n_mutation_parents):
            isl = self.archive.islands[idx % len(self.archive.islands)]
            parent = isl.select_parent(rng)
            if parent is None:
                continue
            hi = min(max_size, isl.target_max_size)
            mut_lhs = structural_motif_mutate_lhs(
                parent.entry.lhs,
                rng,
                delta_choices=(1, 2),
                max_size=hi,
            )
            # If mutated tree is still below min_size, grow one more step (+1..+2)
            while internal_count(mut_lhs) < min_size and internal_count(mut_lhs) < hi:
                mut_lhs = structural_motif_mutate_lhs(
                    mut_lhs, rng, delta_choices=(1, 2), max_size=hi
                )
            if min_size <= internal_count(mut_lhs) <= hi:
                dom_choice = (
                    rng.choice(isl.preferred_domains)
                    if rng.random() < 0.4
                    else parent.entry.dom_tok
                )
                prompt_specs.append(PromptSpec(
                    lhs=mut_lhs,
                    dom_tok=dom_choice,
                    operator="structural_motif_mutation",
                    target_island=isl.island_id,
                    source_niches=(parent.niche,),
                ))
            # Also generate direct non-wrapper structural law mutations
            proposals.extend(
                structural_motif_mutate_law(parent, all_entries, rng, max_size=hi)
            )

        # 3. Neural-guided RHS completion on crossed + mutated prompts
        if prompt_specs:
            proposals.extend(
                neural_complete_prompts(
                    self.model,
                    prompt_specs,
                    beam_width=beam_width,
                    samples_per_prompt=samples_per_prompt,
                    max_rhs=max_size,
                    temp_rhs=temp_rhs,
                    top_p=top_p,
                    seed=generation * 1009 + rng.randrange(1000),
                )
            )

        # 4. Unconditional neural exploration across diverse domains and island target sizes
        if n_uncond_samples > 0:
            dom_schedule = [
                ("<global>", 0.55),
                ("<real>", 0.25),
                ("<strip>", 0.12),
                ("<pos_real>", 0.08),
            ]
            # Cap max_lhs/max_rhs safely within model.max_len
            safe_side = min(max_size, max(min_size, (self.model.max_len - 4) // 4))
            for d_idx, (dom_tok, frac) in enumerate(dom_schedule):
                cnt = max(1, int(round(n_uncond_samples * frac)))
                if cnt <= 0 or min_size > safe_side:
                    continue
                sampled = sample_laws(
                    self.model,
                    n_samples=cnt,
                    min_lhs=min_size,
                    max_lhs=safe_side,
                    min_rhs=0,
                    max_rhs=safe_side,
                    dom_tok=dom_tok,
                    temp=temp,
                    temp_rhs=temp_rhs,
                    top_p=top_p,
                    seed=generation * 2027 + d_idx * 41 + rng.randrange(1000),
                )
                for dt, lhs_t, rhs_t, lp in sampled:
                    if lhs_t == rhs_t:
                        continue
                    l_out, r_out = (
                        (lhs_t, rhs_t) if internal_count(lhs_t) >= internal_count(rhs_t) else (rhs_t, lhs_t)
                    )
                    toks = (2 * internal_count(l_out) + 1) + 1 + (2 * internal_count(r_out) + 1)
                    proposals.append(CandidateProposal(
                        lhs=l_out,
                        rhs=r_out,
                        dom_tok=dt,
                        operator="neural_uncond_sample",
                        target_island=d_idx % len(self.archive.islands),
                        source_niches=(),
                        score=lp / max(1, toks),
                    ))

        return proposals

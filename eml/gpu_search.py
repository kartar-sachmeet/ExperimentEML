"""GPU level-synchronous frontier inverse search (Stage 1).

Device-agnostic: complex128 on CUDA if available, else CPU. Inversion
semantics mirror eml.inverse_search (principal branch):
    invert_left:  b = exp(exp(a) - T)
    invert_right: a = log(T + log(b))
"""
from __future__ import annotations

import torch
from dataclasses import dataclass

from eml.signature import ROUND_DIGITS

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
CDTYPE = torch.complex128


def to_tensor(raw_sigs) -> torch.Tensor:
    return torch.tensor(list(raw_sigs), dtype=CDTYPE, device=DEVICE)


def invert_left_batch(atoms: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    # atoms [A,7], targets [N,7] -> [N,A,7]: exp(exp(a) - T)
    a = atoms.unsqueeze(0)        # [1,A,7]
    t = targets.unsqueeze(1)      # [N,1,7]
    return torch.exp(torch.exp(a) - t)


def invert_right_batch(atoms: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    # atoms (as right child b) [A,7], targets [N,7] -> [N,A,7]: log(T + log(b))
    b = atoms.unsqueeze(0)        # [1,A,7]
    t = targets.unsqueeze(1)      # [N,1,7]
    return torch.log(t + torch.log(b))


def finite_mask(batch: torch.Tensor) -> torch.Tensor:
    # True where every one of the 7 components is finite. Reduces last dim.
    finite = torch.isfinite(batch.real) & torch.isfinite(batch.imag)
    return finite.all(dim=-1)


def hash_keys(batch: torch.Tensor):
    # Flatten leading dims; return one round_key-compatible tuple per row.
    flat = batch.reshape(-1, batch.shape[-1])
    re = torch.round(flat.real, decimals=ROUND_DIGITS).tolist()
    im = torch.round(flat.imag, decimals=ROUND_DIGITS).tolist()
    return [tuple((round(re[r][k], ROUND_DIGITS), round(im[r][k], ROUND_DIGITS)) for k in range(len(re[r])))
            for r in range(len(re))]


import resource
import sys
import time

from eml.inverse_search import build_atoms, build_oracle, round_key, verify_construction
from eml.tree import EML, Leaf, Node
from eml.tree import depth as tree_depth, pretty


@dataclass
class Atoms:
    tensor: "torch.Tensor"
    trees: list
    depths: list


def load_atoms(reg) -> Atoms:
    raw_atoms = build_atoms(reg)                       # list[_Atom(raw, tree, depth)]
    tensor = to_tensor([a.raw for a in raw_atoms])
    return Atoms(tensor=tensor,
                 trees=[a.tree for a in raw_atoms],
                 depths=[a.depth for a in raw_atoms])


def load_oracle(reg) -> dict:
    return build_oracle(reg)                           # {rounded_sig: tree}


@dataclass
class BackRef:
    parent: "int | None"
    atom_index: "int | None"
    direction: "str | None"     # "L": atom is LEFT child; "R": atom is RIGHT child


def reassemble(node_id: int, backrefs: list, atoms, resolved_tree: Node) -> Node:
    """Walk UP the parent chain from a resolved node, folding the construction.
    `resolved_tree` is the known tree for `node_id` (e.g. an oracle hit)."""
    tree = resolved_tree
    node = node_id
    while True:
        br = backrefs[node]
        if br.parent is None:
            return tree
        atom_tree = atoms.trees[br.atom_index]
        tree = EML(atom_tree, tree) if br.direction == "L" else EML(tree, atom_tree)
        node = br.parent


@dataclass
class Guards:
    max_frontier_rows: int = 5_000_000
    max_host_ram_mb: int = 12_000
    wall_clock_s: float = 1800.0


@dataclass
class FrontierResult:
    found: bool
    depth: "int | None"
    tree: "Node | None"
    verified: "bool | None"
    stats: dict
    rejections: list
    ceiling: "dict | None"


_CHUNK = 20000


def _host_ram_mb() -> float:
    ru = resource.getrusage(resource.RUSAGE_SELF)
    return ru.ru_maxrss / (1024 * 1024) if sys.platform == "darwin" else ru.ru_maxrss / 1024


def _row_to_tuple(row) -> tuple:
    return tuple(complex(row[k]) for k in range(row.shape[0]))


def _solve_budget(target_raw, atoms, oracle, budget, guards, t0, stats, rejections):
    backrefs = [BackRef(None, None, None)]
    frontier = [(target_raw, 0)]
    memo = {round_key(target_raw): 0}
    next_id = 1
    for b in range(budget, -1, -1):
        survivors = []
        for raw, nid in frontier:
            ot = oracle.get(round_key(raw))
            if ot is not None and tree_depth(ot) <= b:
                stats["oracle_candidates"] += 1
                cand = reassemble(nid, backrefs, atoms, ot)
                ok, err = verify_construction(cand, target_raw)
                if ok:
                    stats["verified"] += 1
                    return cand, True
                stats["rejected"] += 1
                reason = ("non-finite: " + err) if isinstance(err, str) else f"off-target err={err:.2e}"
                rejections.append({"budget": b, "tree": pretty(cand), "reason": reason})
            else:
                survivors.append((raw, nid))
        frontier = survivors
        stats["memo_size"] = len(memo)
        if b == 0 or not frontier:
            break
        stats["frontier_sizes"].append(len(frontier))
        stats["peak_host_ram_mb"] = max(stats["peak_host_ram_mb"], _host_ram_mb())
        if (len(frontier) > guards.max_frontier_rows
                or _host_ram_mb() > guards.max_host_ram_mb
                or time.monotonic() - t0 > guards.wall_clock_s):
            stats["ceiling_tripped"] = True
            return None, None
        keep = [i for i, d in enumerate(atoms.depths) if d <= b - 1]
        if not keep:
            frontier = []
            break
        atom_tensor = atoms.tensor[keep]
        new_frontier = []
        tripped = False
        for inv, direction in ((invert_left_batch, "L"), (invert_right_batch, "R")):
            for c0 in range(0, len(frontier), _CHUNK):
                chunk = frontier[c0:c0 + _CHUNK]
                targets_tensor = to_tensor([raw for raw, _ in chunk])
                out = inv(atom_tensor, targets_tensor)        # [<=CHUNK, A', 7]
                stats["inversions"] += out.shape[0] * out.shape[1]
                mask = finite_mask(out).reshape(-1).tolist()
                keys = hash_keys(out)
                Aw = out.shape[1]
                for idx, key in enumerate(keys):
                    if not mask[idx]:
                        continue
                    n_i, a_i = divmod(idx, Aw)
                    if key in memo:
                        continue
                    nid = next_id
                    next_id += 1
                    memo[key] = nid
                    backrefs.append(BackRef(parent=chunk[n_i][1],
                                            atom_index=keep[a_i], direction=direction))
                    new_frontier.append((_row_to_tuple(out[n_i, a_i]), nid))
                if len(new_frontier) > guards.max_frontier_rows:
                    stats["ceiling_tripped"] = True
                    tripped = True
                    break
            if tripped:
                break
        if tripped:
            return None, None
        frontier = new_frontier
    return None, None


def frontier_search(target_raw, atoms, oracle, max_depth, guards=None) -> FrontierResult:
    if guards is None:
        guards = Guards()
    t0 = time.monotonic()
    stats = {"frontier_sizes": [], "inversions": 0, "oracle_candidates": 0,
             "verified": 0, "rejected": 0, "memo_size": 0,
             "peak_host_ram_mb": 0.0, "ceiling_tripped": False}
    rejections = []
    last_d = 0
    for d in range(0, max_depth + 1):
        last_d = d
        tree, verified = _solve_budget(target_raw, atoms, oracle, d, guards, t0, stats, rejections)
        if tree is not None:
            stats["wall_clock_s"] = time.monotonic() - t0
            return FrontierResult(True, d, tree, verified, stats, rejections, None)
        if stats["ceiling_tripped"]:
            break
    stats["wall_clock_s"] = time.monotonic() - t0
    ceiling = {"deepest_budget": last_d, "frontier_sizes": stats["frontier_sizes"],
               "ceiling_tripped": stats["ceiling_tripped"]}
    return FrontierResult(False, None, None, None, stats, rejections, ceiling)

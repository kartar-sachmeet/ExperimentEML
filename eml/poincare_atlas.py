"""Disk coordinates and geodesics for the EML law books and named trees."""
from __future__ import annotations

from collections import Counter, defaultdict
import json
import math
from pathlib import Path

from eml.canonical import deserialize
from eml.constants import exp_tree, integer_tree, log_template
from eml.proof_plan import log_argument
from eml.tree import EML, internal_count, one, pretty, var

LAW_DIR = Path(__file__).resolve().parents[1] / "laws"
ALPHA = 0.18
MODES = ("boundary_one", "center_one")
FAMILIES = (
    ("core", "Named trees", "#dceaf5"),
    ("compression", "Global compression", "#57d8c5"),
    ("balanced", "Global balanced / swap", "#83b8ff"),
    ("right_comm", "Right-commutativity", "#be9dff"),
    ("strip", "Strip / branch-sensitive", "#ffa58f"),
    ("real", "Real-line", "#edc875"),
    ("frontier", "Learned frontier · n ≥ 7", "#ef93c7"),
)


def size_radius(n: int, mode: str) -> float:
    if mode == "boundary_one":
        return math.exp(-ALPHA * n)
    if mode == "center_one":
        return math.tanh(ALPHA * n)
    raise ValueError(f"Unknown disk mode: {mode}")


def geodesic(x1, y1, x2, y2):
    """Solve 2*c·p = 1 + |p|² at both endpoints for the orthogonal center."""
    det = x1 * y2 - x2 * y1
    if abs(det) <= 1e-14 * math.hypot(x1, y1) * math.hypot(x2, y2):
        return {"kind": "diameter"}
    a = (1 + x1*x1 + y1*y1) / 2
    b = (1 + x2*x2 + y2*y2) / 2
    cx, cy = (a*y2 - b*y1) / det, (x1*b - x2*a) / det
    # The minor arc lies inside the disk. The cross product gives its sweep.
    return {"kind": "arc", "cx": cx, "cy": cy, "radius": math.hypot(cx-x1, cy-y1),
            "sweep": int((x1-cx)*(y2-y1) - (y1-cy)*(x2-x1) > 0)}


def _right_arguments(tree):
    """Recognize eml(log_template(eml(a, b)), c), with right arguments b, c."""
    if isinstance(tree, EML):
        inner = log_argument(tree.left)
        if isinstance(inner, EML):
            return inner.left, inner.right, tree.right
    return None


def _family(record, source, lhs_tree):
    if source == "proposed" and record["size"] >= 7:
        return "frontier"
    if record["label"] != "global":
        return "real" if record["label"] == "real-line" else "strip"
    if record["size"] > record["rhs_size"]:
        return "compression"
    if lhs_tree is not None and record.get("rhs_hex"):
        args = _right_arguments(lhs_tree)
        if args:
            rhs_tree = deserialize(bytes.fromhex(record["rhs_hex"]))
            base, first, second = args
            if _right_arguments(rhs_tree) == (base, second, first):
                return "right_comm"
    return "balanced"


def _named_nodes():
    x = var("x")
    for name, tree, domain, theorem in (
        ("1", one(), "constant", None), ("x", x, "complex", None), ("y", var("y"), "complex", None),
        ("exp(x)", exp_tree(x), "complex", "EML.ComplexConstants.expTree_eval"),
        ("ln(x)", log_template(x), "complex plane off the nonpositive real axis", "EML.logTree_eval"),
        ("0", integer_tree(0), "constant", "EML.logTree_eval at 1"),
        ("e", exp_tree(one()), "constant", "EML.Compact.eTree_eval"),
    ):
        yield dict(id=f"core/{name}", name=name, source="core", family="core",
                   lhs=pretty(tree), rhs=name, size=internal_count(tree), domain=domain,
                   lean_status="proved" if theorem else "definition", lean_theorem=theorem)


def build_poincare_atlas(mode="boundary_one", law_dir=LAW_DIR):
    rings = [{"size": n, "r": size_radius(n, mode)} for n in range(13)]
    nodes = list(_named_nodes())
    children = {}
    for source, filename in (("seed", "rules_n6_xy.json"), ("proposed", "rules_proposed_lean.json")):
        path = Path(law_dir) / filename
        if source == "proposed" and not path.exists():
            continue
        for record in json.loads(path.read_text(encoding="utf-8")):
            name = record["name"]
            node_id = f"{source}/{name}"
            tree = deserialize(bytes.fromhex(record["lhs_hex"])) if record.get("lhs_hex") else None
            if isinstance(tree, EML):
                children[node_id] = (pretty(tree.left), pretty(tree.right))
            nodes.append(dict(id=node_id, name=name, source=source,
                              family=_family(record, source, tree), size=record["size"],
                              lhs=record["lhs"], rhs=record["rhs"],
                              domain=record.get("lean_domain") or record["label"],
                              lean_theorem=record.get("lean_theorem"),
                              lean_status=record.get("lean_status") or "unrecorded"))

    # Allocate angular space by the busiest ring in each family. Reserve a
    # visible wedge even when the optional frontier has no entries yet.
    groups = defaultdict(list)
    for node in nodes:
        groups[node["family"], node["size"]].append(node)
    weights = {key: max([6] + [len(g) for (f, _), g in groups.items() if f == key])
               for key, _, _ in FAMILIES}
    sectors = []
    total_weight = sum(weights.values())
    offset = 0
    for key, label, color in FAMILIES:
        start = math.tau * offset / total_weight
        offset += weights[key]
        end = math.tau * offset / total_weight
        sectors.append(dict(id=key, label=label, color=color, start=start, end=end))
        for (family, size), group in groups.items():
            if family != key:
                continue
            for i, node in enumerate(group):
                theta = start + (end-start) * (i+0.5) / len(group)
                r = size_radius(size, mode)
                node.update(theta=theta, r=r, x=r*math.cos(theta), y=r*math.sin(theta))

    edges = []
    named = {node["lhs"]: node for node in nodes if node["source"] == "core"}
    law_lhs = {node["lhs"]: node for node in nodes if node["source"] != "core"}
    previous = {}
    for node in nodes:
        if node["source"] == "core":
            continue
        rhs = node["rhs"]
        related = [(named.get(rhs), "named result"), (previous.get(rhs), "shared rhs")]
        for child in dict.fromkeys(children.get(node["id"], ())):
            related.append((law_lhs.get(child), "lhs subtree"))
        for target, relation in related:
            if target:
                edges.append(dict(source=node["id"], target=target["id"], relation=relation,
                                  **geodesic(node["x"], node["y"], target["x"], target["y"])))
        previous[rhs] = node
    sources = Counter(node["source"] for node in nodes)
    return dict(mode=mode, alpha=ALPHA, nodes=nodes, sectors=sectors, rings=rings, edges=edges,
                stats=dict(nodes=len(nodes), edges=len(edges), seed=sources["seed"],
                           proposed=sources["proposed"], core=sources["core"],
                           proved=sum(node["source"] != "core" and node["lean_status"] == "proved" for node in nodes)))

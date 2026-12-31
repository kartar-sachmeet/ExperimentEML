"""Serialize ruler's staircase flat-site guards alongside FSQ admission."""
import json

from eml import ruler
from eml.tree import EML, Leaf
from experiments.eml_math_frontier import egraph_jobs as ej
from experiments.fsq_discovery_experiment.track_b_egraph.classify import HERE


def staircase(n, mode, rules, path):
    assert mode in ("congruent", "both")
    labels = json.loads((HERE / f"labels{n}.json").read_text())
    lines = []
    for row in zip(*(zip(*pair) for pair in ruler.staircase_probe_arrays())):
        lines.append("lift\t" + "\t".join(x for z, sh in row for x in
                                         (ej._hex(z.real), ej._hex(z.imag), "S" if sh else "F")))
    for r in rules:
        label = labels[r.name]
        enabled = label == "CONGRUENT" or (mode == "both" and label == "ROOT_OR_EXP_ONLY")
        sites = []
        for site in r.unmatched_flat_log_sites:
            br = site.node.right
            if not (site.may_hit_sheet_zero and isinstance(br, EML) and
                    isinstance(br.right, Leaf) and br.right.id == 0):
                enabled = False
                break
            sites.append(ej.prefix(br.left))
        dirs = ",".join(f"{ej._unpattern(pid)}>{ej.prefix(b)}" for pid, b in r.dirs) if enabled else ""
        flags = "fp" if label == "ROOT_OR_EXP_ONLY" else "f"
        lhs = ej.prefix(r.lhs)
        lines.append("\t".join(("rule", r.name, str(lhs.count("E")), lhs, ej.prefix(r.rhs),
                                "63", "63", flags, dirs, "-", ",".join(sites))))
    path.write_text("\n".join(lines)+"\n")

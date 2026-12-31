"""Independent n=6 Python decisions. Lift the restricted law into its left context."""
import json
from eml import ruler
from eml.tree import EML, Leaf
from experiments.fsq_discovery_experiment.track_b_egraph.classify import HERE, corpus, classify


def reference():
    recs, rules = corpus(6)
    labels = json.loads((HERE / "labels6.json").read_text())
    for r in rules[:17]:
        assert classify((r.lhs, r.rhs)) == labels[r.name]
    # All goals through size five. The sole smaller restricted law is
    # law_6, whose only direction contracts a four-gate left child.
    pts = ruler.Points.default()
    for slack in (1, 2):
        budget = ruler.Budget(iterations=80, nodes=200000, slack=slack, work=3000000)
        for i, r in enumerate(rules[:17]):
            smaller = [q for j, q in enumerate(rules) if recs[j]["size"] < recs[i]["size"]]
            ok, st = ruler.derivable(r.lhs, r.rhs, r.profile, smaller, budget, pts)
            assert st.stop == "saturated"
            yield slack, "flat", i, ok
            for mode in ("congruent", "both"):
                lifted = []
                for q in smaller:
                    a, b = q.lhs, q.rhs
                    if labels[q.name] == "ROOT_OR_EXP_ONLY":
                        if mode == "congruent":
                            continue
                        assert q.name == "law_6"
                        a, b = EML(a, Leaf(3)), EML(b, Leaf(3))
                    lifted.append(ruler.Rule(a, b, ruler.STAIRCASE_STRATA, name=q.name,
                                             semantics=ruler.SEMANTICS_STAIRCASE))
                ok, st = ruler.derivable_staircase(r.lhs, r.rhs, lifted, budget)
                assert st.stop == "saturated"
                yield slack, mode, i, ok

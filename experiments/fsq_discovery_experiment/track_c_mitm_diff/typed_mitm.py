"""CPU inverse joins. Costs count primitive applications, including deck shifts."""

from collections import Counter, defaultdict
from itertools import product
from time import perf_counter

import mpmath as mp
import numpy as np

from eml.discovery_primitives import PRIMITIVE_SPECS as specs
from eml.discovery_primitives import (
    Sort,
    SubgoalStatus,
    TypedDag,
    eval_dag_mp,
    eval_dag_vec,
    invert_subgoal,
)

S, F, Q = Sort.SHEET, Sort.FLAT, Sort.SCALED
OPS = [
    "EXP",
    "LOG_S",
    "MUL_S",
    "DIV_S",
    "POW_SF",
    "SUB_SS_Q",
    "EML_FS",
    "ADD_F",
    "SUB_F",
    "MUL_F",
    "DIV_F",
]


def quant(*arrays):
    return tuple(
        round(float(x), 7) for a in arrays for z in a for x in (z.real, z.imag)
    )


def probes(seed, n):
    rng = np.random.default_rng(seed)
    return {
        k: (rng.uniform(0.25, 0.75, n) + 1j * rng.uniform(-0.6, 0.6, n), sort)
        for k, sort in zip("xyst", (F, F, S, S))
    }


class TypedMitmDecoder:
    flat = False

    def __init__(self, dag, leaves, env, held):
        self.dag, self.env = dag, env
        self.points = [
            {k: (complex(a[i]), s) for k, (a, s) in batch.items()}
            for batch in (env, held)
            for i in range(len(next(iter(batch.values()))[0]))
        ]
        self.banks = {s: defaultdict(list) for s in Sort}
        self.rows = {s: [] for s in Sort}
        self.values, self.cost = {}, {}
        self.stats = Counter()
        for i in leaves:
            self.insert(i, 0)
        atoms = {s: list(self.rows[s]) for s in Sort}
        for op in OPS:
            for args in product(*(atoms[s] for s in specs[op].arg_sorts)):
                self.insert(dag.add(op, args), 1)
        for i in atoms[S]:
            for k in (-2, -1, 1, 2):
                self.insert(dag.deck(i, k), 1)

    def value(self, i):
        return eval_dag_vec(
            self.dag, i, self.env, compute_jet=True, jet_vars=tuple(self.env)
        )

    def key(self, v):
        if self.flat:
            return quant(v.proj)
        if v.sort == Q:
            return quant(v.w, v.r, *v.jets.values())
        return quant(v.w)

    def insert(self, i, cost):
        v = self.value(i)
        if not v.valid.all() or i in self.cost:
            return
        bucket = self.banks[v.sort][self.key(v)]
        if v.sort == S and any(
            np.max(abs(v.w - self.values[j].w)) > 1e-6 for j in bucket
        ):
            self.stats["aliases"] += 1
        bucket.append(i)
        self.rows[v.sort].append(i)
        self.cost[i], self.values[i] = cost, v

    def coordinate(self, v):
        return np.log(v.proj) if self.flat and v.sort == S else v.w

    def candidates(self, goal):
        d = self.dag
        yield from self.banks[goal.sort].get(self.key(goal), ())
        if goal.sort == Q:
            sub = invert_subgoal("NEG_Q", goal.w, goal.r, 0)
            if sub.status == SubgoalStatus.EXACT:
                key = (
                    quant(-goal.proj)
                    if self.flat
                    else quant(sub.w, sub.r, *(-j for j in goal.jets.values()))
                )
                for j in self.banks[Q].get(key, ()):
                    yield d.neg_q(j)
        if goal.sort == F:
            # Shared-scale log wrapper, including two cost-one exponentials.
            atoms = [
                i for i in self.rows[S] if self.cost[i] == 0 or d.nodes[i].op == "EXP"
            ]
            for a, b in product(atoms, repeat=2):
                if a != b:
                    yield d.log_q(d.sub_ss_q(a, b))
        for op in OPS:
            spec = specs[op]
            if spec.out_sort != goal.sort:
                continue
            for idx, sort in enumerate(spec.arg_sorts):
                others = (
                    [None]
                    if len(spec.arg_sorts) == 1
                    else self.rows[spec.arg_sorts[1 - idx]]
                )
                for j in others:
                    sibling = None
                    if j is not None:
                        v = self.values[j]
                        sibling = self.coordinate(v), v.r
                    if self.flat and op in ("SUB_SS_Q", "MUL_S", "DIV_S"):
                        flat_op = {
                            "SUB_SS_Q": "SUB_F",
                            "MUL_S": "MUL_F",
                            "DIV_S": "DIV_F",
                        }[op]
                        sub = invert_subgoal(
                            flat_op, goal.proj, goal.r, idx, (v.proj, v.r)
                        )
                    else:
                        sub = invert_subgoal(
                            op, self.coordinate(goal), goal.r, idx, sibling
                        )
                    self.stats[sub.status.value] += 1
                    if sub.status == SubgoalStatus.INFEASIBLE:
                        continue
                    if sub.status != SubgoalStatus.EXACT:
                        # The opposite slot may still be exact. No impossibility claim.
                        continue
                    w = sub.w
                    if (
                        self.flat
                        and sort == S
                        and op not in ("SUB_SS_Q", "MUL_S", "DIV_S")
                    ):
                        w = np.exp(w)
                    for i in self.banks[sort].get(quant(w), ()):
                        if 1 + self.cost[i] + self.cost.get(j, 0) <= 3:
                            args = (i,) if j is None else ((j, i) if idx else (i, j))
                            yield d.add(op, args)

    def oracle(self, root, point):
        return eval_dag_mp(self.dag, root, point, dps=120)

    def confirmed(self, root, expected):
        for p, ref in zip(self.points, expected):
            got = self.oracle(root, p)
            for field in ("proj", "log") if ref["sort"] != F else ("proj",):
                a, b = got[field], ref[field]
                if self.flat and field == "log":
                    a = mp.log(got["proj"]) if got["proj"] else None
                if a is None or b is None:
                    if a != b:
                        return False
                elif not mp.isfinite(a) or abs(a - b) > mp.mpf("1e-90") * max(
                    1, abs(b)
                ):
                    return False
        return True

    def candidate_value(self, i):
        return self.values[i] if i in self.values else self.value(i)

    @np.errstate(all="ignore")
    def decode(self, target):
        goal = self.value(target)
        seen = set()
        with mp.workdps(120):
            expected = [eval_dag_mp(self.dag, target, p, dps=120) for p in self.points]
            for i in self.candidates(goal):
                if i in seen:
                    continue
                seen.add(i)
                v = self.candidate_value(i)
                if not v.valid.all() or not np.allclose(
                    v.proj, goal.proj, atol=1e-8, rtol=1e-8
                ):
                    continue
                self.stats["checked"] += 1
                if self.confirmed(i, expected):
                    return i
                self.stats["rejected"] += 1
        return None


class FlatMitmDecoder(TypedMitmDecoder):
    """Principal logarithms on projected wires, with the same operation templates."""

    flat = True

    def principal(self, root):
        d = self.dag
        nodes = {}
        for i in d.topo_order(root):
            n = d.nodes[i]
            a = [nodes[j] for j in n.args]
            if n.op == "VAR_S":
                out = d.proj_s(i)
            elif n.op == "NEG_Q":
                out = d.neg_f(*a)
            elif n.op == "DECK":
                out = a[0]
            elif n.op == "EXP":
                out = d.proj_s(d.exp(*a))
            elif n.op in ("LOG_S", "LOG_Q"):
                out = d.log_f(*a)
            elif n.op == "POW_SF":
                out = d.proj_s(d.exp(d.mul_f(d.log_f(a[0]), a[1])))
            elif n.op == "EML_FS":
                out = d.sub_f(d.proj_s(d.exp(a[0])), d.log_f(a[1]))
            elif a:
                out = d.add(
                    {"SUB_SS_Q": "SUB_F", "MUL_S": "MUL_F", "DIV_S": "DIV_F"}.get(
                        n.op, n.op
                    ),
                    a,
                )
            else:
                out = i
            nodes[i] = out
        return nodes[root]

    def oracle(self, root, point):
        return super().oracle(self.principal(root), point)

    def candidate_value(self, i):
        return self.value(self.principal(i))


def benchmark():
    results = {}
    for cls in (FlatMitmDecoder, TypedMitmDecoder):
        d = TypedDag()
        x, y, s, t = leaves = [d.var_f("x"), d.var_f("y"), d.var_s("s"), d.var_s("t")]
        a, b = d.exp(x), d.exp(y)
        cases = {
            "strip": {
                "exp_sum": d.exp(d.add_f(x, y)),
                "log_product": d.log_s(d.mul_s(s, t)),
                "product": d.mul_s(a, t),
                "ratio": d.div_s(a, t),
                "power": d.pow_sf(a, y),
                "eml": d.eml_fs(x, d.mul_s(s, t)),
                "add": d.add_f(x, d.log_s(t)),
                "sub": d.sub_f(x, d.log_s(s)),
                "mul": d.mul_f(x, d.log_s(s)),
                "div": d.div_f(x, d.log_s(t)),
            },
            "floor": {f"floor{k}": d.mul_s(d.deck(s, k), t) for k in (-2, -1, 1, 2)},
            "scaled": {
                "negative": d.neg_q(d.sub_ss_q(s, t)),
                "log_exp_diff": d.log_q(d.sub_ss_q(a, b)),
                "diff": d.sub_ss_q(a, b),
                "shifted": d.sub_ss_q(d.deck(s, 1), b),
                "log_diff": d.log_q(d.sub_ss_q(s, t)),
                "reverse": d.log_q(d.sub_ss_q(t, s)),
            },
        }
        start = perf_counter()
        dec = cls(d, leaves, probes(42, 5), probes(43, 7))
        build = perf_counter() - start
        hits = {
            group: {name: dec.decode(i) is not None for name, i in tasks.items()}
            for group, tasks in cases.items()
        }
        total = sum(map(len, hits.values()))
        results[cls.__name__] = {
            "hits": hits,
            "solved": sum(sum(g.values()) for g in hits.values()),
            "total": total,
            "build_ms": round(1000 * build, 3),
            "ms_per_target": round(1000 * (perf_counter() - start) / total, 3),
            "sheet_rows": len(dec.rows[S]),
            "collision_pct": 100 * dec.stats["aliases"] / len(dec.rows[S]),
            "stats": dict(dec.stats),
            "floor_recovered": sum(hits["floor"].values()),
            "floor_total": len(hits["floor"]),
        }
    return results

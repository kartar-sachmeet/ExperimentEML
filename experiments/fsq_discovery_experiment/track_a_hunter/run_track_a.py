"""CPU Track A. Run from repository root with PYTHONPATH=. .venv/bin/python."""

import heapq
import json
import random
import time
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch

from eml import dag_formula_hunter as h
from eml import discovery_primitives as d
from eml.covering import Lifted
from eml.tree import internal_count

SEED, STEPS, BATCH, BUDGET, POP_LIMIT = 3629, 500, 24, 100, 320
E, EXP, LOG, ONE, X, Y = map(h.TM_TOK2ID.get, ("E", "M_EXP", "M_LOG1", "1", "x", "y"))
HOLE = h.TM_HOLE_ID
OPS = (E, EXP, LOG, ONE, X, Y)
COST = {E: 1, EXP: 1, LOG: 3, ONE: 0, X: 0, Y: 0, HOLE: 0}
S, F, Q = d.Sort.SHEET, d.Sort.FLAT, d.Sort.SCALED
Status = d.SubgoalStatus
ENV = {k: (np.log(z), S) for k, z in zip("xy", (h.HUNTER_PROBES_X, h.HUNTER_PROBES_Y))}
PROBES = [{k: Lifted.sheet(v[i]) for k, (v, _) in ENV.items()} for i in range(8)]
ONES = np.ones(8, complex)
SPLITS = ("val_1_6", "val_7_12", "ood_13_16")
OUT = Path("docs/research/FSQ_TRACK_A_HUNTER")


@lru_cache(maxsize=16000)
def evaluate(seq):
    dag, root = d.lift_eml_tree_to_dag(h.decode_tree_macro_ids(seq))
    return d.eval_dag_vec(dag, root, ENV)


@dataclass
class Target:
    seq: tuple
    split: str
    size: int
    value: d.VecEvalResult

    @property
    def multi(self):
        return self.value.sort == S and bool(np.any(abs(self.value.w.imag) > np.pi))

    @property
    def additive(self):
        return self.value.sort == Q


def sample(rng, size):
    if size == 0:
        return (rng.choice((X, Y, ONE)),)
    op = rng.choice([E] * 6 + [EXP] * 2 + ([LOG] * 3 if size >= 3 else []))
    if op != E:
        return (op,) + sample(rng, size - COST[op])
    left = rng.choice([0, size - 1, rng.randrange(size)])
    b = sample(rng, size - 1 - left)
    if b == (ONE,):
        b = (rng.choice((X, Y)),)
    return (E,) + sample(rng, left) + b


def dataset():
    rng = random.Random(SEED)
    targets = []
    bank = np.empty((600, 8), complex)
    # Reserve examples from each family before drawing general cases.
    for split, lo, hi, n in zip(
        (*SPLITS, "train"), (1, 7, 13, 1), (6, 12, 16, 12), (24, 24, 24, 480)
    ):
        for i in range(n):
            kind = i % 6
            for _ in range(20000):
                size = rng.randint(lo, hi)
                if kind == 0 and size >= 2:
                    seq = (EXP,) + sample(rng, size - 1)
                elif kind == 1 and size >= 3:
                    a = rng.randrange(size - 2)
                    seq = (E,) + sample(rng, a) + (EXP, EXP) + sample(rng, size - 3 - a)
                elif kind == 2 and size >= 5:
                    seq = (E, rng.choice((X, Y)), EXP, E, rng.choice((X, Y)), EXP, EXP) + sample(
                        rng, size - 5
                    )
                else:
                    seq = sample(rng, size)
                v = evaluate(seq)
                t = Target(seq, split, size, v)
                if kind == 0 and not t.multi or kind == 1 and not t.additive:
                    continue
                if not (v.valid & v.log_valid).all() or not np.isfinite(v.proj).all():
                    continue
                if abs(v.proj).max() > 1e5 or abs(v.proj).min() < 1e-5:
                    continue
                old = bank[: len(targets)]
                scale = np.maximum(1, np.maximum(abs(old), abs(v.proj)))
                if np.any(np.all(abs(old - v.proj) <= 1e-5 * scale, axis=1)):
                    continue
                assert internal_count(h.decode_tree_macro_ids(seq)) == size
                bank[len(targets)] = v.proj
                targets.append(t)
                break
            else:
                raise RuntimeError((split, i))
    return targets


def features(z, log):
    # No sort label, residual or source tokens in target memory.
    return np.arcsinh(
        np.stack(
            [
                z.real,
                z.imag,
                log.real,
                log.imag,
                np.cos(log.imag),
                np.sin(log.imag),
                np.tanh(log.real),
                np.tanh(log.imag),
            ],
            -1,
        )
    ).astype("f")


def memory(t, typed):
    v = t.value
    return features(v.proj, v.log_v) if typed else h.probe_conjugate_tensor(v.proj)


def parse(seq, t, typed, counts):
    if not typed:
        p = h.parse_partial_macro_tree(seq, t.value.proj)
        # Flat execution failure does not establish impossibility on a Sheet.
        if p.dead and any(
            tok != HOLE and not p.eval_ok[i] and all(p.eval_ok[j] for j in p.children[i])
            for i, tok in enumerate(seq)
        ):
            counts["numeric_dead_veto"] += 1
            p.dead = False
        return p
    p = h.parse_partial_macro_tree(seq, use_exec=False)
    n = len(seq)
    p.eval_feat, p.sub_feat = np.zeros((2, n, 64), "f")
    p.eval_ok, p.sub_ok = np.zeros((2, n), bool)
    p.sub_dir = np.zeros(n, np.int64)
    vals = [None] * n
    sorts = [None] * n
    ends = list(range(1, n + 1))
    for i in reversed(range(n)):
        ch = p.children[i]
        if ch:
            ends[i] = ends[ch[-1]]
        if seq[i] == HOLE:
            continue
        if all(vals[j] is not None for j in ch):
            v = evaluate(seq[i : ends[i]])
            vals[i], sorts[i] = v, v.sort
            if v.valid.all() and v.log_valid.all():
                p.eval_feat[i] = features(v.proj, v.log_v).ravel()
                p.eval_ok[i] = True
        elif seq[i] == EXP:
            sorts[i] = S
        elif (
            seq[i] == E
            and (seq[ch[1]] in (X, Y) or sorts[ch[1]] == F)
            or seq[i] == LOG
            and sorts[ch[0]] == F
        ):
            sorts[i] = F

    def inverse(op, g, slot=0, sibling=None):
        r = d.invert_subgoal(
            op, g, ONES, slot, None if sibling is None else (sibling, ONES), tol=1e-5
        )
        counts[r.status.value] += 1
        if r.status == Status.INFEASIBLE:
            p.dead = True
        return r

    def visit(i, z, log=None, direction=1):
        if not np.isfinite(z).all():
            return
        chart = log if log is not None else np.log(np.where(z == 0, 1, z))
        if not np.isfinite(chart).all():
            return
        p.sub_feat[i] = features(z, chart).ravel()
        p.sub_ok[i], p.sub_dir[i] = True, direction
        if direction == 3 or seq[i] == HOLE:
            return
        if log is not None and sorts[i] == F and inverse("LOG_F", log).status != Status.EXACT:
            return
        ch = p.children[i]
        if seq[i] == EXP:
            if log is None and np.any(abs(z) < 1e-12):
                counts["UNKNOWN"] += 1
                return
            r = inverse("EXP", log) if log is not None else inverse("PROJ_S", z)
            if r.status in (Status.EXACT, Status.FAMILY_2PI_I):
                visit(ch[0], r.w, None, 2 if r.status == Status.EXACT else 3)
        elif seq[i] == LOG:
            # Staircase Log, principal only for a definitely flat argument.
            if sorts[ch[0]] == F:
                r = inverse("LOG_F", z)
                if r.status == Status.EXACT:
                    visit(ch[0], r.w, z, 4)
            elif np.max(abs(z.real)) < 30:
                visit(ch[0], np.exp(z), z, 4)
        elif seq[i] == E:
            a, b = ch
            if vals[a] is not None and vals[a].valid.all():
                r = inverse("EML_FS", z, 1, vals[a].proj)
                if r.status == Status.EXACT and np.max(abs(r.w.real)) < 30:
                    visit(b, np.exp(r.w), r.w, 2)
            elif vals[b] is not None and vals[b].log_valid.all():
                w = vals[b].log_v
                # An apparent zero after subtraction can be roundoff.
                if np.any(abs(z + w) <= 1e-8 * np.maximum(1, np.maximum(abs(z), abs(w)))):
                    counts["UNKNOWN"] += 1
                    return
                r = inverse("EML_FS", z, 0, w)
                if r.status == Status.FAMILY_2PI_I:
                    visit(a, r.w, None, 3)

    visit(0, t.value.proj, t.value.log_v)
    return p


def hole(p):
    # Expose both inversion directions. In a right E resolve its log argument first.
    h0 = p.hole_indices[0]
    parent = p.parent[h0]
    if parent >= 0 and p.toks[parent] == E and p.role[parent] == 2:
        other = p.children[parent][1]
        if p.toks[other] == HOLE:
            return other
    return h0


def path(seq):
    gold = h.parse_partial_macro_tree(seq, use_exec=False)
    state, ids = (HOLE,), [0]
    while HOLE in state:
        i = hole(h.parse_partial_macro_tree(state, use_exec=False))
        j = ids[i]
        yield state, i, seq[j]
        ids[i + 1 : i + 1] = gold.children[j]
        state = h.expand_macro_hole(state, i, seq[j])
    assert state == seq


def audit(targets, typed):
    total = wrong = 0
    counts = Counter()
    for t in targets:
        for state, _, _ in path(t.seq):
            total += 1
            if parse(state, t, typed, counts).dead:
                wrong += 1
                print("false prune", t.seq, state, typed)
    return {"prefixes": total, "false_prunes": wrong, "status": dict(counts)}


def forward(model, mem, items):
    bt = h.collate_macro_trees(items, torch.device("cpu"))
    return model.forward_with_mem(
        mem,
        bt["toks"],
        bt["depth"],
        bt["role"],
        bt["scope"],
        bt["path"],
        bt["rel"],
        bt["active"],
        bt["sub_f"],
        bt["sub_ok"],
        bt["sub_dir"],
        bt["eval_f"],
        bt["eval_ok"],
    )


def train(targets, typed):
    torch.manual_seed(SEED)
    rng = random.Random(SEED)
    model = h.DagMacroFormulaHunter(d_model=48, n_heads=4, n_layers=2, dropout=0.0)
    opt = torch.optim.AdamW(model.parameters(), lr=0.002)
    examples = [list(path(t.seq)) for t in targets]
    feats = torch.from_numpy(np.stack([memory(t, typed) for t in targets]))
    cache = {}
    losses = []
    for _ in range(STEPS):
        indices = rng.choices(range(len(targets)), k=BATCH)
        items, holes, labels = [], [], []
        for j in indices:
            state, i, label = rng.choice(examples[j])
            key = j, state
            if key not in cache:
                cache[key] = parse(state, targets[j], typed, Counter())
            items.append(cache[key])
            holes.append(i)
            labels.append(label)
        logits = forward(model, model.encode_probes(feats[indices]), items)
        loss = torch.nn.functional.cross_entropy(logits[range(BATCH), holes], torch.tensor(labels))
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        losses.append(loss.item())
    return model.eval(), {
        "params": sum(p.numel() for p in model.parameters()),
        "last_20_loss": float(np.mean(losses[-20:])),
    }


@lru_cache(maxsize=4096)
def verify(seq, gold):
    candidate = h.decode_tree_macro_ids(seq)
    target = h.decode_tree_macro_ids(gold)
    dag, root = d.lift_eml_tree_to_dag(candidate)
    lowered, meta = d.lower_dag_to_eml(dag, root)
    if meta["dropped_deck_ops"]:
        return False
    for tree in dict.fromkeys([candidate, lowered]):
        res = d.verify_law_fsq_and_jet(tree, target, PROBES, min_valid_probes=8)
        if (
            res["rewrite_safety"] != "CONGRUENT"
            or res["jet_verdict"] != "PASS"
            or res["mp_confirmed_probes"] < 4
        ):
            return False
    return True


@torch.no_grad()
def search(t, typed, model=None):
    counts = Counter()
    if model is not None:
        mem = model.encode_probes(torch.from_numpy(memory(t, typed)[None]))
    queue = [(0.0, 0.0, (HOLE,))]
    pops = tried = dead = rejected = 0
    found = None
    while queue and pops < POP_LIMIT and tried < BUDGET and found is None:
        batch = []
        while queue and pops < POP_LIMIT and tried < BUDGET and len(batch) < 16:
            _, cost, seq = heapq.heappop(queue)
            pops += 1
            if HOLE not in seq:
                tried += 1
                v = evaluate(seq)
                if (
                    (v.valid & v.log_valid).all()
                    and h.probes_match(v.proj, t.value.proj)
                    and h.probes_match(v.log_v, t.value.log_v)
                ):
                    if verify(seq, t.seq):
                        found = seq
                        break
                    rejected += 1
                continue
            p = parse(seq, t, typed, counts)
            if p.dead:
                dead += 1
                continue
            batch.append((p, cost, hole(p)))
        if found or not batch or tried >= BUDGET:
            continue
        if model is not None:
            logits = forward(model, mem.expand(len(batch), -1, -1), [b[0] for b in batch])
            scores = -logits.log_softmax(-1).numpy()
        for j, (p, cost, i) in enumerate(batch):
            size = sum(map(COST.get, p.toks))
            for tok in OPS:
                if size + COST[tok] > 16 or (tok == ONE and p.role[i] == 2):
                    continue
                nxt = h.expand_macro_hole(p.toks, i, tok)
                if model is None:
                    new = cost + 1 + (tok in (EXP, LOG, E)) * 0.7
                    priority = new + nxt.count(HOLE) * 1.5
                else:
                    new = cost + float(scores[j, i, tok])
                    priority = new / (len(nxt) - nxt.count(HOLE)) ** 0.65
                heapq.heappush(queue, (priority, new, nxt))
    return {
        "found": found,
        "tried": tried,
        "pops": pops,
        "dead": dead,
        "rejected": rejected,
        "status": dict(counts),
    }


def summarize(rows):
    ranks = [r["tried"] if r["found"] else np.inf for r in rows]
    med = np.median(ranks)
    return {
        "n": len(rows),
        "solved": sum(bool(r["found"]) for r in rows),
        "median_candidates": float(med) if np.isfinite(med) else None,
        "median_tried": float(np.median([r["tried"] for r in rows])),
        "dead": sum(r["dead"] for r in rows),
        "pops": sum(r["pops"] for r in rows),
        "candidates": sum(r["tried"] for r in rows),
        "pop_limited": sum(not r["found"] and r["tried"] < BUDGET for r in rows),
    }


def run():
    start = time.perf_counter()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    targets = dataset()
    test = [t for t in targets if t.split != "train"]
    training = [t for t in targets if t.split == "train"]
    result = {
        "seed": SEED,
        "steps": STEPS,
        "batch": BATCH,
        "budget": BUDGET,
        "pop_limit": POP_LIMIT,
        "torch": torch.__version__,
        "numpy": np.__version__,
        "train": len(training),
        "targets": [
            {"seq": t.seq, "size": t.size, "split": t.split, "sort": t.value.sort, "multi": t.multi}
            for t in test
        ],
        "arms": {},
    }
    for typed, name in enumerate(("flat", "fsq")):
        arm = result["arms"][name] = {}
        evaluate.cache_clear()
        verify.cache_clear()
        arm["audit"] = audit(targets, typed)
        print(name, arm["audit"], flush=True)
        assert not arm["audit"]["false_prunes"]
        for mode in ("pure", "learned"):
            then = time.perf_counter()
            model = None
            if mode == "learned":
                model, arm["training"] = train(training, typed)
                print(arm["training"], flush=True)
            rows = [search(t, typed, model) for t in test]
            summary = {}
            for group in (*SPLITS, "multi_floor", "additive_Q", "all"):
                summary[group] = summarize(
                    [
                        r
                        for t, r in zip(test, rows)
                        if group in (t.split, "all")
                        or group == "multi_floor"
                        and t.multi
                        or group == "additive_Q"
                        and t.additive
                    ]
                )
            arm[mode] = {
                "summary": summary,
                "rows": rows,
                "seconds": round(time.perf_counter() - then, 2),
            }
            print(name, mode, summary["all"], round(time.perf_counter() - start, 2), flush=True)
    result["seconds"] = round(time.perf_counter() - start, 2)
    OUT.with_suffix(".json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    return result


if __name__ == "__main__":
    with np.errstate(all="ignore"):
        run()

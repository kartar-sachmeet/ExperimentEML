"""Matched DAG denoisers. A prefix is an unfolding of a hash-consed TypedDag."""

import gzip
import json
import random
from collections import Counter, defaultdict
from functools import lru_cache
from time import perf_counter

import numpy as np
import torch
from torch import nn
from torch.nn.utils.rnn import pad_sequence

from eml import dag_expansion_diffusion as dd
from eml import dag_macros as dm
from eml.covering import Lifted, parse_prefix
from eml.discovery_primitives import (
    TypedDag,
    lift_eml_tree_to_dag,
    lower_dag_to_eml,
    verify_law_fsq_and_jet,
)
from eml.law_proposer import domain_token_for_holds
from eml.tree import EML, Leaf, leaf, pretty

FLAT = dm.DAG_VOCAB[: dm.DAG_OUT_VOCAB] + ("i",)
# Each signature is output followed by inputs. A is the equation slot.
SIG = {
    **{"=" + s: "A" + s for s in ("FF", "FS", "FQ", "QQ", "SS")},
    "1": "S",
    "x": "S",
    "y": "S",
    "i": "S",
    "EXP": "SF",
    "PROJ_S": "FS",
    "PROJ_Q": "FQ",
    "EML_FS": "FFS",
    "EXP_MINUS": "FFF",
    "LOG_F": "FF",
    "LOG_Q": "FQ",
    "LOG_S": "FS",
    "SUB_SS_Q": "QSS",
    "SUB_SQ": "QSQ",
}
TYPED = tuple(SIG)
N = len(TYPED)
assert N == len(FLAT)
HOLE, PAD = N, N + 1
LIMIT = 42
MIN = {"S": 1, "F": 2, "Q": 3, "A": 3}


def canonical(a, b):
    """Side and variable permutation invariant, retaining the literal i."""

    def rename(t):
        if isinstance(t, Leaf):
            return Leaf(3 - t.id) if t.id in (1, 2) else t
        return EML(rename(t.left), rename(t.right))

    return min(tuple(sorted(map(pretty, p))) for p in ((a, b), (rename(a), rename(b))))


def typed_tree(t):
    if isinstance(t, Leaf):
        return [pretty(t)]
    gadget = dm._match_gadg(t)
    if gadget:
        u = typed_tree(gadget[1])
        return ["LOG_" + SIG[u[0]][0]] + u
    a = typed_tree(t.left)
    s = SIG[a[0]][0]
    if s != "F":
        a = ["PROJ_" + s] + a
    if t.right == leaf("1"):
        return ["EXP"] + a
    b = typed_tree(t.right)
    if b[:2] == ["EXP", "PROJ_S"]:
        return ["SUB_SS_Q", "EXP"] + a + b[2:]
    if b[:2] == ["EXP", "PROJ_Q"] and b[2 : 4 + len(a)] != ["SUB_SS_Q", "EXP"] + a:
        return ["SUB_SQ", "EXP"] + a + b[2:]
    sort = SIG[b[0]][0]
    if sort == "S":
        return ["EML_FS"] + a + b
    return ["EXP_MINUS"] + a + ["LOG_" + sort] + b


def encode_typed(lhs, rhs):
    a, b = sorted(map(typed_tree, (lhs, rhs)), key=lambda t: SIG[t[0]][0])
    pair = SIG[a[0]][0] + SIG[b[0]][0]
    if pair == "QS":
        a, pair = ["PROJ_Q"] + a, "FS"
    return tuple(TYPED.index(t) for t in ["=" + pair] + a + b)


def encode_flat(r):
    # The two leaf alphabets are disjoint at y/i. Restore i immediately after encoding.
    imag = "i" in r["leaves"]
    a, b = [parse_prefix(r[k].replace("i", "y")) for k in ("lhs", "rhs")]
    tokens = dm.encode_dag_law_tokens(a, b, domain_token_for_holds(r["holds"]))
    return tuple(FLAT.index("i" if imag and t == "y" else t) for t in tokens)


def decode_flat(seq):
    it = iter(FLAT[t] for t in seq)
    if next(it) not in FLAT[:4]:
        raise ValueError("missing domain")

    def read(env):
        t = next(it)
        if t.startswith("LET"):
            val = read(env)
            return read({**env, "REF" + t[-1]: val})
        if t.startswith("REF"):
            return env[t]
        if t in ("1", "x", "y", "i"):
            return leaf(t)
        fn = {
            "=": lambda a, b: (a, b),
            "E": EML,
            "M_LOG1": dm.build_m_log1,
            "M_EXP": dm.build_m_exp,
            "M_GADG": dm.build_m_gadg,
            "M_SUB": dm.build_m_sub,
            "M_GADG_EML": dm.build_m_gadg_eml,
        }[t]
        return fn(*[read(env) for _ in range(dm.TOKEN_ARITY[t])])

    pair = read({})
    if next(it, None) is not None or not isinstance(pair, tuple):
        raise ValueError("bad flat equation")
    return pair


def decode_typed(seq):
    d = TypedDag()
    it = iter(TYPED[t] for t in seq)

    def read(sort):
        op = next(it)
        if SIG[op][0] != sort:
            raise ValueError("wire mismatch")
        args = [read(s) for s in SIG[op][1:]]
        if sort == "A":
            return args
        if not args:
            return d.one() if op == "1" else d.i_unit() if op == "i" else d.var_s(op)
        if op == "EXP_MINUS":
            return d.sub_f(d.proj_s(d.exp(args[0])), args[1])
        if op == "SUB_SQ":
            return d.sub_qq(d.promote_sq(args[0]), args[1])
        return d.add(op, args)

    roots = read("A")
    if next(it, None) is not None:
        raise ValueError("trailing input")
    return d, roots


def arity(tok, typed):
    if typed:
        return len(SIG[TYPED[tok]]) - 1
    return dm.TOKEN_ARITY.get(FLAT[tok], 0)


@lru_cache(maxsize=8192)
def parse(seq, typed):
    # Reuse the reference structural parser via arity-equivalent symbols.
    fake = [0] if typed else [seq[0]]
    for t in seq[0 if typed else 1 :]:
        if t == HOLE:
            fake.append(dd.EXP_HOLE_ID)
        elif typed:
            fake.append(
                dm.DAG_EQ_ID
                if TYPED[t].startswith("=")
                else dm.DAG_TOK2ID[("1", "M_EXP", "E")[arity(t, True)]]
            )
        else:
            fake.append(dm.DAG_TOK2ID["y"] if FLAT[t] == "i" else t)
    p = dd.parse_partial_dag_law(fake)
    if not typed:
        p.toks = seq
        return p, {}
    # Remove synthetic parser header before embedding.
    wires = {}
    for i, t in enumerate(seq):
        s = "A" if i == 0 else SIG[TYPED[seq[p.parent[i + 1] - 1]]][p.role[i + 1] - 1]
        if t == HOLE:
            wires[i] = s
        elif SIG[TYPED[t]][0] != s:
            raise ValueError("invalid sort")
        p.scope[i + 1] = "ASFQ".index(s)
    return dd.ParsedPartialDagLaw(
        seq,
        [j - 1 for j in p.parent[1:]],
        p.depth[1:],
        p.role[1:],
        p.side[1:],
        p.scope[1:],
        p.is_eq_slot[1:],
        p.path[1:],
        list(wires),
    ), wires


def allowed(seq, i, typed, limit=LIMIT):
    p, wires = parse(seq, typed)
    if not typed:
        ids = dd.allowed_tokens_for_hole(p, i, limit)
        return ids if p.is_eq_slot[i] else ids + [FLAT.index("i")]
    free = limit - len(seq) - sum(MIN[s] - 1 for j, s in wires.items() if i != j)
    return [
        j
        for j, sig in enumerate(SIG.values())
        if sig[0] == wires[i] and sum(MIN[s] for s in sig[1:]) <= free
    ]


def corrupt(seq, typed, rng):
    start = 0 if typed else 1
    p, _ = parse(seq, typed)
    children = [[] for _ in seq]
    for i, parent in enumerate(p.parent):
        if parent >= 0:
            children[parent].append(i)
    nodes = [(HOLE, start)]
    for _ in range(rng.randrange(len(seq) - start)):
        j = rng.choice([i for i, (t, _) in enumerate(nodes) if t == HOLE])
        k = nodes[j][1]
        nodes[j : j + 1] = [(seq[k], k)] + [(HOLE, c) for c in children[k]]
    return seq[:start] + tuple(t for t, _ in nodes), {
        i + start: seq[k] for i, (t, k) in enumerate(nodes) if t == HOLE
    }


class TypedLawDiffusion(dd.DagMacroExpansionDiffusion):
    def __init__(self, typed=True):
        super().__init__(d_model=48, n_heads=4, n_layers=2, dropout=0)
        self.typed = typed
        self.tok_emb = nn.Embedding(N + 2, 48, padding_idx=PAD)
        self.head = nn.Linear(48, N)

    def logits(self, batch):
        ps = [parse(s, self.typed)[0] for s in batch]
        size = max(map(len, batch))

        def col(key, pad=0):
            return pad_sequence([torch.tensor(getattr(p, key)) for p in ps], True, pad)

        toks = col("toks", PAD)
        raw = self(
            toks,
            col("depth"),
            col("role"),
            col("side"),
            col("scope"),
            col("path"),
            torch.tensor([dd.build_dag_rel_matrix(p, size) for p in ps]),
            toks != PAD,
        )
        mask = torch.zeros_like(raw, dtype=torch.bool)
        for j, p in enumerate(ps):
            for i in p.hole_indices:
                mask[j, i, allowed(batch[j], i, self.typed)] = True
        return raw.masked_fill(~mask, -torch.inf)

    def fit(self, rows, steps, seed):
        opt = torch.optim.AdamW(self.parameters(), lr=0.003)
        rng, noise = random.Random(seed), random.Random(seed + 1)
        for _ in range(steps):
            batch, labels = zip(
                *(corrupt(s, self.typed, noise) for s in rng.choices(rows, k=24))
            )
            logits = self.logits(batch)
            targets = torch.full(logits.shape[:2], -100)
            for j, holes in enumerate(labels):
                for i, t in holes.items():
                    targets[j, i] = t
            loss = nn.functional.cross_entropy(logits.flatten(0, 1), targets.flatten())
            if not torch.isfinite(loss):
                raise ValueError("training target masked")
            opt.zero_grad()
            loss.backward()
            opt.step()
        return loss.item()

    @torch.no_grad()
    def generate(self, domains, seed):
        rng = random.Random(seed)
        torch.manual_seed(seed)
        batch = [(HOLE,) if self.typed else (d, HOLE) for d in domains]
        while batch:
            logits = self.logits(batch)
            pending = []
            for j, s in enumerate(batch):
                i = rng.choice(parse(s, self.typed)[0].hole_indices)
                ids = allowed(s, i, self.typed)
                t = ids[
                    torch.multinomial((logits[j, i, ids] / 0.85).softmax(0), 1).item()
                ]
                new = s[:i] + (t,) + (HOLE,) * arity(t, self.typed) + s[i + 1 :]
                if HOLE in new:
                    pending.append(new)
                else:
                    yield new
            batch = pending


def lower(seq, typed):
    if typed:
        d, roots = decode_typed(seq)
    else:
        d = TypedDag()
        roots = [lift_eml_tree_to_dag(t, d)[1] for t in decode_flat(seq)]
    return tuple(lower_dag_to_eml(d, i)[0] for i in roots)


def normalize(t):
    if isinstance(t, Leaf):
        return t
    gadget = dm._match_gadg(t)
    if gadget:
        return dm.build_m_log1(normalize(gadget[1]))
    return EML(normalize(t.left), normalize(t.right))


def dataset(seed):
    groups = defaultdict(list)
    with gzip.open("corpus/laws.jsonl.gz", "rt") as f:
        for line in f:
            r = json.loads(line)
            pair = tuple(parse_prefix(r[k]) for k in ("lhs", "rhs"))
            seq = encode_flat(r), encode_typed(*pair)
            if decode_flat(seq[0]) != pair:
                raise ValueError("flat codec mismatch")
            groups[canonical(*lower(seq[1], True))].append((seq, pair))
    keys = sorted(groups)
    random.Random(seed).shuffle(keys)
    train, test, known = [], [], set()
    for i, k in enumerate(keys):
        for row, pair in groups[k]:
            if i % 5:
                train.append(row)
                known.add(k)
                for trees in (pair, lower(row[0], False), lower(row[1], True)):
                    known.add(canonical(*trees))
                    known.add(canonical(*map(normalize, trees)))
            else:
                test.append(row)
    return train, test, known


def law_probes(seed):
    rng = np.random.default_rng(seed)
    return [
        {
            k: Lifted.sheet(rng.uniform(-0.8, 0.2) + 1j * rng.uniform(-r, r))
            for k in "xy"
        }
        for r in (1, 8, 1, 8, 1, 8, 1, 8)
    ]


def score(seqs, typed, known, points):
    counts = Counter()
    unique, novel = set(), set()
    strict, strict_new = set(), set()
    cache = {}
    for s in seqs:
        counts["draws"] += 1
        try:
            pair = lower(s, typed)
        except (ValueError, KeyError, StopIteration, RuntimeError):
            continue
        counts["syntax"] += 1
        if pair[0] == pair[1]:
            counts["reflexive"] += 1
        key = canonical(*pair)
        if pair not in cache:
            with np.errstate(all="ignore"):
                cache[pair] = verify_law_fsq_and_jet(
                    *pair, points, mp_confirm_samples=4, mp_confirm_dps=120
                )
        v = cache[pair]
        if v["proj_verdict"] != "PASS" or v["mp_confirmed_probes"] < 4:
            continue
        counts["all_pass"] += 1
        counts["all_congruent"] += int(v["rewrite_safety"] == "CONGRUENT")
        if pair[0] == pair[1]:
            continue
        counts["pass"] += 1
        if v["rewrite_safety"] == "CONGRUENT":
            counts["congruent"] += 1
        if v["jet_verdict"] != "PASS":
            continue
        norm = canonical(*map(normalize, pair))
        if norm[0] != norm[1]:
            strict.add(norm)
            if norm not in known and key not in known:
                strict_new.add(norm)
                counts["strict_novel"] += 1
        unique.add(key)
        counts["jet_pass"] += 1
        if key not in known:
            counts["novel"] += 1
            novel.add(key)
    for name in (
        "syntax",
        "pass",
        "congruent",
        "jet_pass",
        "novel",
        "strict_novel",
        "all_pass",
        "all_congruent",
    ):
        counts[name + "_pct"] = round(100 * counts[name] / counts["draws"], 4)
        counts[name] += 0
    return dict(
        counts,
        normalized_unique=len(strict),
        normalized_new=sorted(strict_new),
        unique=len(unique),
        unique_novel=len(novel),
        laws=sorted(unique),
        new=sorted(novel),
    )


def benchmark(steps=320, draws=192, seed=73):
    torch.set_num_threads(1)
    start = perf_counter()
    train, test, known = dataset(seed)
    domains = random.Random(seed).choices([r[0][0] for r in train], k=draws)
    results = {"seed": seed, "train": len(train), "heldout": len(test), "steps": steps}
    for typed in (False, True):
        torch.manual_seed(seed)
        model = TypedLawDiffusion(typed)
        t = perf_counter()
        loss = model.fit([r[typed] for r in train], steps, seed)
        elapsed = perf_counter() - t
        metrics = score(model.generate(domains, seed), typed, known, law_probes(seed))
        results["typed" if typed else "flat"] = dict(
            metrics,
            train_s=round(elapsed, 3),
            final_loss=loss,
            params=sum(p.numel() for p in model.parameters()),
        )
    results["seconds"] = round(perf_counter() - start, 3)
    return results

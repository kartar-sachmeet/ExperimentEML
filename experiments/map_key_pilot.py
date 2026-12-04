"""Compare one-key keyboards on exact reconstructions of existing unary recipes.

Run with python -m experiments.map_key_pilot. Search counts spellings in token
length order, including duplicate expansions. No numerical equivalence oracle.
"""
import json
from functools import cache
from pathlib import Path

from eml import compact, ladder, vocab
from eml.tree import one


def targets():
    x = ladder.X
    return {
        "arithmetic": {"reciprocal": compact.reciprocal_tree(x),
                       "square": compact.square_tree(x), "cube": compact.cube_tree(x)},
        "trigonometry": {"cos": ladder.cos_z(x), "sin": ladder.sin_z(x),
                         "arccos": ladder.arccos(x)},
        "phase and Fourier": {"half_pi": ladder.half_pi(), "two_pi_i": ladder.two_pi_i(),
                              "gaussian": ladder.gauss()},
    }


ONE = vocab.from_tree(one())
X = vocab.from_tree(ladder.X)
KEYS = {"base": None, "i": vocab.from_tree(compact.i_compact_tree()),
        "pi": vocab.from_tree(compact.pi_compact_tree()),
        "minus_pi_i": vocab.from_tree(compact.neg_pi_i_tree()), "learned": None}


def fork(left, right):
    return vocab.mk("e", left, right)


def spelling_cost(root, keyboard):
    """Optimal token count for this fixed tree, by matching each allowed root."""
    @cache
    def cost(term):
        children = vocab.kids(term)
        if not children or term == KEYS[keyboard]:
            return 1
        left, right = children
        best = 1 + cost(left) + cost(right)
        inner = vocab.kids(right)
        if keyboard == "learned" and left == ONE and inner and inner[1] == ONE:
            best = min(best, 1 + cost(inner[0]))
        return best

    return cost(root)


def spellings(keyboard):
    """Within a length, emit unary roots first, then binary roots by left length."""
    levels = [[], [ONE, X]]
    if KEYS[keyboard] is not None:
        levels[1].append(KEYS[keyboard])
    yield from levels[1]
    size = 2
    while True:
        level = []
        if keyboard == "learned":
            for child in levels[size - 1]:
                term = fork(ONE, fork(child, ONE))
                yield term
                level.append(term)
        for left_size in range(1, size - 1):
            for left in levels[left_size]:
                for right in levels[size - 1 - left_size]:
                    term = fork(left, right)
                    yield term
                    level.append(term)
        levels.append(level)
        size += 1


def compare(budget=100_000):
    groups = targets()
    terms = {name: vocab.from_tree(tree) for group in groups.values()
             for name, tree in group.items()}
    results = {}
    for keyboard in KEYS:
        hits = {}
        wanted = set(terms.values())
        candidates = spellings(keyboard)
        for rank in range(1, budget + 1):
            term = next(candidates)
            if term in wanted:
                hits.setdefault(term, rank)
        results[keyboard] = {
            name: {"tokens": spelling_cost(term, keyboard), "first_exact_rank": hits.get(term)}
            for name, term in terms.items()
        }
    return {"candidate_budget": budget, "families": {k: list(v) for k, v in groups.items()},
            "results": results}


if __name__ == "__main__":
    output = Path(__file__).with_name("map_key_pilot_summary.json")
    output.write_text(json.dumps(compare(), indent=2) + "\n")

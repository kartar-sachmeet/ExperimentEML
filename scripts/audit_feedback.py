"""Read-only consistency checks on saved discovery rounds. No training or proof admission."""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_growth(rounds, size, added, accumulated):
    require(bool(rounds), 'no rounds')
    initial = rounds[0][size]
    total = 0
    for i, row in enumerate(rounds):
        require(row['round'] == i and row[size] == initial + total and row[accumulated] == total,
                f'{size} mismatch at round {i}')
        if i + 1 < len(rounds):
            total += row[added]
    return [row[size] for row in rounds]


def guard_pool(pool, heldout):
    overlap = set(pool).intersection(heldout)
    require(not overlap, f'{len(overlap)} held-out classes would be reused')
    return len(pool)


def split_audit():
    """Rebuild standard splits on one corpus. Do not equate class IDs across different banks."""
    sys.path.insert(0, str(ROOT))
    import numpy as np
    from experiments.exp11_discover_math import SCALES, build_discovery_splits
    from experiments.exp9_corpus import N_MAX, TRAIN_MAX, splits

    cfg = SCALES['standard']
    require((N_MAX, TRAIN_MAX) == (cfg['n_max'], cfg['train_max']), 'different banks')
    bank, _, train, val, test, pool = build_discovery_splits(
        **{k: cfg[k] for k in ('n_max','train_max','val_n','test_n','pool_n')}, seed=42)
    e9 = splits(bank)
    held = set(bank.cls[test]) | set(bank.cls[val])
    guard_pool(bank.cls[train], held)
    guard_pool(bank.cls[pool], held)
    guard_pool(e9['pool'], e9['test'])
    prompts = bank.cls[np.concatenate([test[:25], pool[:25]])]
    excluded = held | set(e9['test'])
    eligible = [c for c in prompts if c not in excluded]
    return dict(exp11_pool=len(pool), exp11_pool_in_exp9_test=len(set(bank.cls[pool]) & set(e9['test'])),
                exp11_stage2_prompt_count=len(prompts), exp11_test_prompts=len(set(prompts) & set(bank.cls[test])),
                eligible_after_excluding_both_tests_and_exp11_validation=guard_pool(eligible, excluded))


def audit(root=ROOT, headers=False):
    def read(path):
        return json.loads((root/path).read_text())

    decoder = read('experiments/exp9_decoder_summary.json')
    d = decoder['rounds']
    residual = read('experiments/exp11_discover_math_summary.json')['stage1_self_improvement']
    r = residual['rounds']
    result = {
        'decoder_training_rows': check_growth(d, 'training_trees', 'pool_new_solutions', 'self_found_trees'),
        'decoder_budget': decoder['budget'],
        'decoder_test_solved': [row['test']['solved_within'][str(decoder['budget'])] for row in d],
        'residual_training_rows': check_growth(r, 'train_trees', 'pool_new_solved', 'self_discovered'),
        'residual_test_solved': [row['test_ood']['solved'] for row in r],
    }
    seed = read('laws/rules_n6_xy.json')
    proposer = read('experiments/exp9_law_proposer_summary.json')
    total = len(seed)
    require(total == proposer['seed_book_rules'], 'seed size changed')
    for row in proposer['rounds']:
        total += row['lean_accepted']
        require(total == row['book_total_after_round'], 'proposer book growth mismatch')
    proposed = read('laws/rules_proposed_lean.json')
    require(total == len(seed) + len(proposed) == proposer['total_book_rules'], 'proposal count mismatch')
    result['proposer_additions'] = [row['lean_accepted'] for row in proposer['rounds']]
    books = seed + proposed
    for name in ('overnight', 'runpod2h', 'big_dag'):
        books.extend(read(f'laws/rules_{name}_lean.json'))
    result['raw_row_statuses'] = dict(Counter(row['lean_status'] for row in books))
    result['reported_book_size'] = read('experiments/runpod_2h_final/exp39_big_dag_summary.json')[
        'total_lean_proved_book_now']
    require(len(books) == result['reported_book_size'], 'book row count changed; reconcile record identities')
    pending = [row for row in seed if row['lean_status'] == 'conjecture']
    names = Counter(row['name'] for row in pending)
    exp34 = read('experiments/exp34_cracked_conjectures_summary.json')
    parts = sorted((root/'lean/EML/CrackedLaws').glob('Part*.lean'))
    sources = [part.read_text() for part in parts]
    declarations = Counter(name for text in sources for name in re.findall(r'^theorem (\w+) ', text, re.M))
    require(names == Counter(exp34['cracked_names']) == declarations and all(n == 1 for n in names.values()),
            'seed, Experiment 34 summary and Lean theorem names disagree')
    result['matched_names_only'] = len(names)
    result['pending_rows_with_exp_proof'] = sum(row.get('lean_exp_status') == 'proved' for row in pending)
    if headers:
        # Optional project dependencies. Compare generated statements, never edit proof metadata.
        sys.path.insert(0, str(root))
        from eml.canonical import deserialize
        from eml.proof_synthesizer import _header_lines

        for row in pending:
            lhs, rhs = (deserialize(bytes.fromhex(row[key])) for key in ('lhs_hex','rhs_hex'))
            lines, _ = _header_lines(row['name'], lhs, rhs, row['holds'])
            require(sum(text.count('\n'.join(lines)) for text in sources) == 1,
                    f"theorem header mismatch: {row['name']}")
        result['matched_headers'] = len(pending)
    result['scope'] = 'Archived counts and source text only. No Lean kernel or proof dependency audit.'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--headers', action='store_true', help='compare regenerated theorem statements using project dependencies')
    parser.add_argument('--splits', action='store_true', help='rebuild standard class splits and check direct overlaps')
    args = parser.parse_args()
    report = audit(headers=args.headers)
    if args.splits:
        report['current_split_replay'] = split_audit()
    print(json.dumps(report, indent=2))

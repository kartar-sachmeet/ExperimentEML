"""Read-only structural and evidence checks. Execute from the repository root."""
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.transformer_circuits import Inputs, T, build_block, flat
from eml import discovery_pipeline as dp
from eml.canonical import deserialize
from eml.ledger import audit_lean_codebase
from eml.tree import var


def widths():
    for add, arithmetic in [('real', 'compact'), ('total', 'compact'), ('total', 'total')]:
        roots, _ = build_block(Inputs(), random.Random(0), T.Ops(add, arithmetic))
        block = T.Compiled(flat(roots))
        for warm in (False, True):
            depth = Counter()
            for i, (l, r) in enumerate(zip(block.c.left, block.c.right)):
                if l >= 0 and (not warm or block.input_dependent[i]):
                    depth[i] = 1 + max(depth[l], depth[r])
            w = Counter(depth.values())
            steps = {p: sum((n+p-1)//p for n in w.values()) for p in (1, 4, 8, 16, 32, 64)}
            print(add, arithmetic, 'cached', warm, 'depth', len(w), 'peak', max(w.values()), steps)


def lean():
    print(audit_lean_codebase())
    files = {'.'.join(f.relative_to('lean').with_suffix('').parts): f
             for f in Path('lean/EML').rglob('*.lean')}

    def imports(path):
        return re.findall(r'^import (EML\.[\w.]+)', path.read_text(), re.M)

    def closure(keys):
        seen = set()
        while keys:
            k = keys.pop()
            if k not in seen and k in files:
                seen.add(k)
                keys.extend(imports(files[k]))
        return seen

    root = Path('lean/EML.lean')
    ci = Path('.github/workflows/ci.yml').read_text().split('lake build ')[1].splitlines()[0]
    print('CI targets and dependencies', len(closure(ci.split())))
    print('Direct omissions', sorted(p.stem for p in root.parent.joinpath('EML').glob('*.lean')
                                     if f'import EML.{p.stem}' not in root.read_text()))
    print('Outside root import graph', sorted(files.keys() - closure(imports(root))))


def evidence():
    x = var('x')
    with patch.object(dp.Circuit, 'evaluate_ball', side_effect=RuntimeError):
        print('Injected failure', dp.verify_arb_100digits(x, x, ['generic']))
    data = json.loads(Path('experiments/exp11_discover_math_summary.json').read_text())
    for rec in data['stage4_certified']['records']:
        lhs, rhs = [deserialize(bytes.fromhex(rec[key])) for key in ('lhs_hex', 'rhs_hex')]
        print('Archived', rec['arb'], 'current', dp.verify_arb_100digits(lhs, rhs, rec['holds']))
        c = dp.Circuit()
        a, b = c.from_tree(lhs), c.from_tree(rhs)
        outcomes = Counter()
        for pt in dp._domain_points(rec['holds']):
            try:
                vals, sites = c.evaluate_ball(256, env={1: complex(pt['x']), 2: complex(pt['y'])})
                outcomes[('zero enclosed', (vals[a]-vals[b]).contains(0), 'passes cut guard', c.cut_sites_safe([a, b], sites), 'cut sites', len(sites))] += 1
            except Exception as exc:
                outcomes[(type(exc).__name__, str(exc))] += 1
        print(outcomes)


if __name__ == '__main__':
    widths()
    lean()
    evidence()

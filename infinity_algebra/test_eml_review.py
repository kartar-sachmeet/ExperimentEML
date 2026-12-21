"""Exact symbolic boundary oracles and replay of the supplemental balls."""
import gzip
import json
import unittest

from branch_eml import (
    Atom, EML, Kind, Mode, ZERO, add, evaluate, leaf, neg, phase, unit,
)
from check_eml_review import OUT, checks
from search_eml import FILE


class ReviewTests(unittest.TestCase):
    def test_negative_real_parity(self):
        # Explicit odd and even offsets. Expected signs do not call exp or split.
        real = ((Atom("R1"), 1),)
        positive = ((Atom("exp", real), 1),)
        for k in (-101, -5, -3, -1, 1, 3, 5, 101):
            with self.subTest(k=k):
                h = add(real, phase(k))
                principal = unit(h, Mode.PRINCIPAL)
                lifted = unit(h, Mode.LIFT)
                self.assertEqual(principal.value, neg(positive))
                self.assertEqual(lifted.value, neg(positive))
                self.assertEqual(principal.log, add(real, phase(1)))
                self.assertEqual(lifted.log, h)
        for k in (-100, -4, -2, 0, 2, 4, 100):
            principal = unit(add(real, phase(k)), Mode.PRINCIPAL)
            self.assertEqual((principal.value, principal.log), (positive, real))

    def test_real_recovery_groups(self):
        data = json.loads(gzip.decompress(FILE.read_bytes()))
        ids = {tuple(t): i for i, t in enumerate(data["trees"]) if isinstance(t, list)}
        one = leaf("1")
        for family, offsets in (("cut", (-1, 1, 3)), ("shifted", (2, -4, 6))):
            groups = data["runs"]["principal"][family]["groups"]
            for j, symbol in enumerate("1xyz"):
                b = leaf(symbol)
                core = ((Atom(f"R{j}"), 1),) if j else ZERO
                # For b<0 the second principal Log uses +pi, giving -pi in R.
                expected = add(core, phase(-1)) if family == "cut" and j else core
                induced = add(core, phase(offsets[j-1])) if j else ZERO
                group = []
                for i, name in enumerate("1xyz"):
                    a = leaf(name)
                    tree = EML(a, EML(EML(a, b), one))
                    group.append(ids[i, ids[ids[i, j], 0]])
                    for mode, want in ((Mode.PRINCIPAL, expected), (Mode.LIFT, induced)):
                        with self.subTest(family=family, a=name, b=symbol, mode=mode):
                            result = evaluate(tree, family, mode)
                            self.assertEqual((result.kind, result.value), (Kind.EXACT, want))
                self.assertIn(sorted(group), groups)

    def test_present_witness_counts(self):
        data = json.loads(gzip.decompress(FILE.read_bytes()))
        for mode, families in data["runs"].items():
            for family, run in families.items():
                present = [g for g in run["states"]
                           if all(run["rows"][i][3] is not None for i in g)]
                self.assertEqual(len(present), 1 if (mode, family) == ("principal", "free") else 4)

    def test_supplemental_balls(self):
        self.assertEqual(checks(), json.loads(OUT.read_text()))

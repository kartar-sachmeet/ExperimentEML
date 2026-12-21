"""Exp 9 corpus export of the Exp 8 rulebooks: only current-verifier rules get a positive probe grade."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eml import laws                                   # noqa: E402
from eml.corpus import from_hex                        # noqa: E402
from experiments import exp9_corpus                    # noqa: E402

# The four {1,x,i} rules that flagged probes refute (see tests/test_laws.py).
REFUTED_XI = (("ffffff0001ffffff0001080000", "ffff0801ffffff0801ff080000"),
              ("ff00ffff0808ffffff08080100", "ff00ffff0801ffffff08010100"),
              ("ff01ffff0808ffffff08080100", "ff01ffff0801ffffff08010100"),
              ("ff08ffff0808ffffff08080100", "ff08ffff0801ffffff08010100"))


def _toks(h):
    return " ".join(from_hex(h))


class LawExportTests(unittest.TestCase):
    def test_refuted_xi_rules_are_not_exported(self):
        recs, _ = exp9_corpus.law_records()
        exported = {(r["lhs"], r["rhs"]) for r in recs}
        for lh, rh in REFUTED_XI:
            self.assertNotIn((_toks(lh), _toks(rh)), exported)

    def test_every_filtered_rule_is_stamped_and_alive(self):
        recs, _ = exp9_corpus.law_records()
        for r in recs:
            self.assertTrue(r["evidence"].startswith(("lean(", "probes(", "none (")))
            if r["grade"] == "probes-full":
                self.assertEqual(r["verifier"], laws.VERIFIER_VERSION)
                self.assertTrue(r["holds"])

    def test_unstamped_rulebook_is_downgraded(self):
        import tempfile
        old = [{"lhs_hex": lh, "rhs_hex": rh, "size": 6, "holds": ["pos_real"],
                "label": "real-line", "lean_status": "conjecture", "name": f"xi_{k}"}
               for k, (lh, rh) in enumerate(REFUTED_XI)]
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "rules.json"
            p.write_text(json.dumps(old))
            recs, counts = exp9_corpus.law_records([("1,x,i", p)])
        self.assertEqual({r["grade"] for r in recs}, {"stale-unverified"})
        self.assertEqual(counts["1,x,i stale-unverified"], 4)


if __name__ == "__main__":
    unittest.main()

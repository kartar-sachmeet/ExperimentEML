import hashlib
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from eml.canonical import serialize
from eml.dashboard import DashboardService, _static_path
from eml.lean_verify import render_candidate
from eml.tree import EML, Leaf


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.db = self.root / "registry.db"
        self.proofs = self.root / "proofs"
        self.proofs.mkdir()
        self.tree_a = Leaf(0)
        self.tree_b = EML(Leaf(1), Leaf(2))
        with closing(sqlite3.connect(self.db)) as conn:
            conn.execute("CREATE TABLE tokens (token_id TEXT PRIMARY KEY, canonical_bytes BLOB NOT NULL, signature_json TEXT NOT NULL, name TEXT, depth INTEGER NOT NULL, node_count INTEGER NOT NULL, class_size INTEGER NOT NULL, source_experiment TEXT NOT NULL, created_at TEXT NOT NULL)")
            conn.executemany("INSERT INTO tokens VALUES (?,?,?,?,?,?,?,?,?)", [
                ("999999999999999999999999999999999999999999999999", serialize(self.tree_a), "[]", "one", 0, 1, 1, "fixture", "2026-01-01"),
                ("123456789012345678901234567890123456789012345678", serialize(self.tree_b), "[]", None, 1, 3, 1, "fixture", "2026-01-02"),
                ("3", serialize(Leaf(3)), "[]", "zed", 0, 1, 1, "fixture", "2026-01-03"),
            ])
            conn.commit()
        self.service = DashboardService(self.db, self.proofs)
        self.conjectures = self.root / "conjectures"
        self.conjectures.mkdir()
        self.service.conjecture_dir = self.conjectures

    def tearDown(self): self.tmp.cleanup()

    def write_proof(self, filename, tree, status="verified", *, source="theorem sample", axioms=None, digest=None, domain="all_complex", obligations=None, diagnostics=""):
        item = {"status": status, "target": "x", "domain": domain, "tree_hex": serialize(tree).hex(),
                "source_sha256": digest or hashlib.sha256(source.encode()).hexdigest(), "source": source,
                "axioms": [] if axioms is None else axioms, "obligations": [] if obligations is None else obligations,
                "diagnostics": diagnostics}
        (self.proofs / filename).write_text(json.dumps(item))

    def write_conjecture(self, lhs=None, rhs=None, status="counterexample", **changes):
        lhs = self.tree_a if lhs is None else lhs
        rhs = self.tree_b if rhs is None else rhs
        lhs_hex, rhs_hex, domain = serialize(lhs).hex(), serialize(rhs).hex(), "all_complex"
        source = render_candidate(lhs, rhs, domain)
        proof = {"status": "verified", "target": "tree:" + rhs_hex, "domain": domain,
                 "tree_hex": lhs_hex, "source": source, "source_sha256": hashlib.sha256(source.encode()).hexdigest(),
                 "axioms": [], "diagnostics": "ok", "obligations": []} if status == "verified" else None
        record = {"schema_version": 1, "kind": "eml_conjecture",
                  "id": hashlib.sha256((lhs_hex + "\0" + rhs_hex + "\0" + domain).encode()).hexdigest(),
                  "lhs_tree_hex": lhs_hex, "rhs_tree_hex": rhs_hex, "lhs_expression": "x", "rhs_expression": "y",
                  "domain": domain, "status": status, "evidence": {"discovery_samples": 5, "holdout_samples": 2, "max_relative_error": 0.0},
                  "proof": proof, "provenance": {"seed_source_sha256": [], "method": "bounded_composition"},
                  "created_at": "2026-01-01T00:00:00Z"}
        record.update(changes)
        (self.conjectures / (record["id"] + ".json")).write_text(json.dumps(record))
        return record

    def test_read_only_and_arbitrary_size_ids(self):
        result = self.service.tokens({"named": ["all"], "q": ["999999999999999999999999999999999999999999999999"]})
        self.assertEqual(result["items"][0]["token_id"], "999999999999999999999999999999999999999999999999")
        with self.assertRaises(sqlite3.OperationalError):
            with self.service.connect() as conn: conn.execute("CREATE TABLE forbidden(x)")
        self.assertFalse(Path(str(self.db) + "-wal").exists())

    def test_proof_requires_exact_tree_and_valid_digest_status_and_axioms(self):
        self.write_proof("good.json", self.tree_a)
        self.write_proof("bad-digest.json", self.tree_b, digest="0" * 64)
        self.write_proof("bad-axiom.json", self.tree_b, axioms=["sorryAx"])
        self.write_proof("bad-status.json", self.tree_b, status="verified-ish")
        result = self.service.tokens({"named": ["all"], "proof": ["verified"]})
        self.assertEqual([x["token_id"] for x in result["items"]], ["999999999999999999999999999999999999999999999999"])
        self.assertEqual(result["items"][0]["proof_status"], "verified")

    def test_filters_total_before_pagination_and_detail_tree(self):
        self.write_proof("one.json", self.tree_a)
        result = self.service.tokens({"named": ["all"], "proof": ["unverified"], "limit": ["1"], "offset": ["1"]})
        self.assertEqual(result["total"], 2)
        self.assertEqual(len(result["items"]), 1)
        detail = self.service.token("123456789012345678901234567890123456789012345678")
        self.assertEqual(detail["tree"], {"kind": "eml", "left": {"kind": "leaf", "symbol": "x"}, "right": {"kind": "leaf", "symbol": "y"}})
        self.assertEqual(detail["proof_status"], "numerical")

    def test_overview_domains_and_proof_counts(self):
        self.write_proof("valid.json", self.tree_a)
        self.write_proof("failure.json", self.tree_b, status="unproven")
        data = self.service.overview()
        self.assertEqual(data["registry"]["total"], 3)
        self.assertEqual(data["proofs"]["verified_tokens"], 1)
        self.assertEqual(data["proofs"]["verified_records"], 1)
        self.assertEqual(data["proofs"]["unproven_records"], 1)

    def test_proof_list_maps_sparse_tokens_and_retains_standalone_record(self):
        obligations = [{"claim": "x", "assumption": "h"}]
        standalone = EML(self.tree_b, Leaf(0))
        self.write_proof("matched.json", self.tree_a, obligations=obligations, diagnostics="Lean audit passed")
        self.write_proof("standalone.json", standalone, domain="x_gt_one", obligations=obligations)
        listing = self.service.proof_list()
        self.assertEqual(listing["total"], 2)
        matched = next(item for item in listing["items"] if item["token_id"] is not None)
        self.assertEqual(matched["token_id"], "999999999999999999999999999999999999999999999999")
        self.assertEqual(matched["diagnostics"], "Lean audit passed")
        self.assertEqual(matched["obligations"], obligations)
        new_proof = next(item for item in listing["items"] if item["token_id"] is None)
        self.assertEqual(new_proof["depth"], 2)
        self.assertEqual(new_proof["node_count"], 5)
        self.assertEqual(new_proof["obligations"], obligations)

    def test_conjectures_validate_bindings_and_include_tree_summaries(self):
        good = self.write_conjecture(status="verified")
        false_verified = self.write_conjecture(lhs=self.tree_b, status="verified", id="f" * 64)
        bad_binding = self.write_conjecture(lhs=EML(Leaf(1), Leaf(3)), status="verified")
        bad_binding["proof"]["tree_hex"] = serialize(self.tree_a).hex()
        (self.conjectures / (bad_binding["id"] + ".json")).write_text(json.dumps(bad_binding))
        stale_source = self.write_conjecture(lhs=EML(Leaf(1), Leaf(3)), rhs=Leaf(0), status="verified")
        alternate = render_candidate(Leaf(0), EML(Leaf(1), Leaf(2)), "all_complex")
        stale_source["proof"]["source"] = alternate
        stale_source["proof"]["source_sha256"] = hashlib.sha256(alternate.encode()).hexdigest()
        (self.conjectures / (stale_source["id"] + ".json")).write_text(json.dumps(stale_source))
        result = self.service.conjectures({})
        self.assertEqual(result["total"], 1)
        item = result["items"][0]
        self.assertEqual(item["id"], good["id"])
        self.assertEqual(item["lhs"]["canonical"], "1")
        self.assertEqual(item["rhs"]["node_count"], 3)
        self.assertEqual(result["counts"], {"verified": 1})
        self.assertIsNone(self.service.conjecture(false_verified["id"]))

    def test_conjecture_filters_pagination_and_standalone_counterexample(self):
        first = self.write_conjecture(status="counterexample")
        second = self.write_conjecture(lhs=self.tree_b, rhs=Leaf(3), status="numerical_candidate",
                                       lhs_expression="exp(x)", created_at="2026-02-01T00:00:00Z")
        all_items = self.service.conjectures({"status": ["all"], "q": ["exp"], "limit": ["1"], "offset": ["0"]})
        self.assertEqual(all_items["total"], 1)
        self.assertEqual(all_items["items"][0]["id"], second["id"])
        counterexample = self.service.conjectures({"status": ["counterexample"]})
        self.assertEqual(counterexample["total"], 1)
        self.assertEqual(counterexample["items"][0]["id"], first["id"])
        self.assertEqual(self.service.conjecture(first["id"])["status"], "counterexample")
        overview = self.service.overview()["conjectures"]
        self.assertEqual(overview["total"], 2)
        self.assertEqual(overview["by_status"], {"counterexample": 1, "numerical_candidate": 1})

    def test_static_root_is_contained(self):
        static = self.root / "static"
        static.mkdir()
        (static / "index.html").write_text("safe")
        (static / "asset.css").write_text("body{}")
        outside = self.root / "secret.txt"
        outside.write_text("secret")
        root = static.resolve()
        self.assertEqual(_static_path(root, "/").read_text(), "safe")
        self.assertEqual(_static_path(root, "/dashboard/asset.css").read_text(), "body{}")
        self.assertIsNone(_static_path(root, "/../secret.txt"))
        self.assertIsNone(_static_path(root, "/missing.js"))

    def test_known_roundtrips_are_hidden_by_default(self):
        x, one = Leaf(1), Leaf(0)
        exp_x = EML(x, one)
        log_exp_x = EML(one, EML(EML(one, exp_x), one))
        self.write_conjecture(lhs=log_exp_x, rhs=x, status="numerical_candidate")
        hidden = self.service.conjectures({})
        self.assertEqual(hidden["total"], 0)
        self.assertEqual(hidden["hidden_known_rewrites"], 1)
        visible = self.service.conjectures({"novelty": ["all"]})
        self.assertEqual(visible["total"], 1)
        self.assertEqual(visible["items"][0]["novelty"], "known_rewrite")


if __name__ == "__main__": unittest.main()

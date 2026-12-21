"""Offline checks for discovery paths that previously escaped the inventory."""
import csv
import io
import re
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote

from scripts import tool_index as idx


class IndexTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.groups, cls.texts, cls.imports = idx.collect()
        cls.graph = idx.edges(cls.rows, cls.texts, cls.imports)

    def test_onboarding(self):
        guide = idx.ROOT / "START_HERE.md"
        for name in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "README.md", "HANDOFF.md",
                     "docs/TOOL_INVENTORY.md"):
            entry = idx.ROOT / name
            link = "../START_HERE.md" if entry.parent != idx.ROOT else "START_HERE.md"
            self.assertIn(f"]({link})", entry.read_text()[:500], name)
        text = guide.read_text()
        for target in re.findall(r"\]\(([^)]+)\)", text):
            path, _, anchor = unquote(target).partition("#")
            file = idx.ROOT / path
            self.assertTrue(file.is_file(), target)
            if anchor:
                headings = re.findall(r"^#+ (.+)$", file.read_text(), re.M)
                self.assertIn(anchor, [h.lower().replace(" ", "-") for h in headings], target)
        table = text.split("| Index routes |", 1)[1].split("\n\n", 1)[0]
        routes = set(re.findall(r"`([a-z0-9-]+)`", table))
        self.assertTrue({"foundation", "mitm", "byte-lm", "compiler"} <= routes)
        self.assertFalse(routes - self.groups.keys() - idx.OPTIONAL)
        for key in ("verified-rewrites", "hardware-feedback", "mining-feedback"):
            self.assertIn(key, self.groups)
            self.assertIn(f"`{key}`", text)

    def test_parallel_routes(self):
        for query in ('wavefront', 'parallelism', 'simultaneity'):
            paths = set(idx.search(query, self.rows))
            for path in (
                'eml/compiler_pipeline.py', 'eml-core-rs/src/gpu.rs',
                'hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v',
                'hardware/eml_fpga/champion_v2_afi/vectors.py',
                'hardware/eml_fpga/fixtures/wavefront_programs.json',
                'hardware/r1_control/control.sv',
            ):
                self.assertIn(path, paths, query)
        self.assertIn('hardware/eml_fpga/champion_v2_afi/cxxrtl.json',
                      idx.search('wavefront FPGA', self.rows))
        self.assertNotEqual(self.groups['r1']['status'], self.groups['compiler']['status'])
        self.assertIn('hardware/eml_fpga/champion_v2_afi/vectors.py',
                      {r[0] for r in idx.references('wavefront_programs.json', self.texts)})

    def test_dependencies(self):
        links = {(a, kind, b) for a, _, kind, b in self.graph}
        for link in (
            ('tests/test_compiler_pipeline.py', 'imports', 'eml/compiler_pipeline.py'),
            ('eml/tree_n.py', 'imports', 'eml-core-rs/eml_core_rs.py'),
            ('eml-core-rs/eml_core_rs.py', 'binds eml_gpu_eval_dagn_batch', 'eml-core-rs/src/gpu.rs'),
            ('lean/EML.lean', 'imports', 'lean/EML/Basic.lean'),
            ('hardware/r1_system/system.sv', 'possible instance', 'hardware/r1_control/control.sv'),
        ):
            self.assertIn(link, links)
        self.assertTrue(all(1 <= n <= self.texts[p].count('\n')+1 for p,n,_,_ in self.graph))

    def test_live_calls(self):
        sites = idx.call_sites(self.texts)
        self.assertTrue(any(name == 'eval_dagn_batch' and p.endswith('run_gr_toroidal_bounce_discovery.py')
                            and b == "'vulkan'" for name,p,_,b in sites))
        self.assertEqual(idx.call_sites({'a.py': 'from eml.tree_n import rollout_dagn as run\nrun(x)'}),
                         [('rollout_dagn', 'a.py', 2, '-')])

    def test_routes_fail_closed(self):
        available, _, _ = idx.inventory(idx.ROOT)
        with self.assertRaisesRegex(ValueError, 'wavefront_programs'):
            idx.routes(idx.ROOT, available - {'hardware/eml_fpga/fixtures/wavefront_programs.json'})
        if 'r1-local' in self.groups:
            with self.assertRaisesRegex(ValueError, 'r1-local'):
                idx.routes(idx.ROOT, available - {'tests/test_r1_local.py'})
        optional = {p for k in idx.OPTIONAL if k in self.groups
                    for field in ('implementation', 'checks', 'evidence')
                    for p in self.groups[k][field].split('|')}
        groups, _ = idx.routes(idx.ROOT, available - optional)
        self.assertFalse(idx.OPTIONAL.intersection(groups))

    def test_snapshot_and_staleness(self):
        self.assertNotIn('.env', self.rows)
        self.assertNotIn(idx.INDEX, self.rows)
        self.assertFalse(any(p.startswith('.worktrees/') for p in self.rows))
        content = idx.snapshot(self.rows)
        self.assertEqual(idx.snapshot({r['path']: r for r in csv.DictReader(
            io.StringIO(content), delimiter='\t')}), content)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'docs').mkdir()
            (root/idx.INDEX).write_text(content)
            self.assertEqual(idx.check(self.rows, root), [])
            changed = self.rows.copy()
            changed['eml/tree.py'] = dict(changed['eml/tree.py'], sha256='changed')
            self.assertEqual(idx.check(changed, root), [])
            changed.pop('eml/tree_n.py')
            changed['eml/tree.py']['selected_symbols'] = 'new_symbol'
            self.assertEqual(set(idx.check(changed, root)), {'deleted: eml/tree_n.py', 'changed: eml/tree.py'})

    def test_symbol_extraction(self):
        for p, symbol in [('lean/EML/Substitution.lean', 'eval_subst'),
                          ('experiments/eml_lm_scaling/qwen_signed.cc', 'signed_dot'),
                          ('eml-core-rs/src/gpu.rs', 'WavefrontDag')]:
            self.assertIn(symbol, self.rows[p]['selected_symbols'].split())

    def test_feedback_routes(self):
        for row in self.groups.values():
            self.assertIn(row['feedback_loop'], idx.FEEDBACK)
            self.assertTrue(all(row[key].strip() for key in ('output', 'consumer', 'opportunity')))
        self.assertIn('eml/law_proposer.py', idx.search('closed retraining', self.rows))
        self.assertEqual(self.groups['compiler']['feedback_loop'], 'handoff')
        self.assertEqual(self.groups['strategy']['feedback_loop'], 'closed')
        self.assertNotIn('closed', self.rows['hardware/r1_control/control.sv']['feedback_loop'])

    def test_saved_round_feedback(self):
        from scripts.audit_feedback import audit, check_growth, guard_pool
        self.assertEqual(guard_pool([1, 2], {3}), 2)
        with self.assertRaisesRegex(ValueError, 'held-out'):
            guard_pool([1, 2], {2})
        record = audit()
        self.assertGreater(record['matched_names_only'], 0)
        with self.assertRaisesRegex(ValueError, 'round 1'):
            check_growth([dict(round=0, size=10, added=3, total=0),
                          dict(round=1, size=11, total=3)], 'size', 'added', 'total')

    def test_source_path_with_spaces(self):
        path = 'EML-based Products/eml-fast-bilinear/eml_fast_bilinear.py'
        self.assertIn(path, idx.search('bilinear C99', self.rows))
        self.assertTrue(self.rows[path]['selected_symbols'])

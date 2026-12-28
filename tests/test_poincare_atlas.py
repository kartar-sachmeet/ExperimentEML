"""Law-book, disk geometry, and HTTP contract tests for the Poincaré atlas."""
import json
import math
from pathlib import Path
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

from eml.atlas_server import make_handler
from eml.poincare_atlas import LAW_DIR, MODES, build_poincare_atlas, geodesic


class PoincareAtlasTests(unittest.TestCase):
    def test_radial_views_and_sectors(self):
        for mode in MODES:
            with self.subTest(mode=mode):
                atlas = build_poincare_atlas(mode)
                rings = atlas["rings"]
                self.assertEqual([r["size"] for r in rings], list(range(13)))
                inward = mode == "boundary_one"
                self.assertEqual(rings[0]["r"], 1 if inward else 0)
                for a, b in zip(rings, rings[1:]):
                    self.assertTrue(a["r"] > b["r"] if inward else a["r"] < b["r"])
                sectors = {s["id"]: s for s in atlas["sectors"]}
                self.assertEqual(atlas["sectors"][0]["start"], 0)
                self.assertAlmostEqual(atlas["sectors"][-1]["end"], math.tau)
                for a, b in zip(atlas["sectors"], atlas["sectors"][1:]):
                    self.assertEqual(a["end"], b["start"])
                for node in atlas["nodes"]:
                    angle = node["theta"]
                    self.assertLessEqual(sectors[node["family"]]["start"], angle)
                    self.assertLess(angle, sectors[node["family"]]["end"])
                    t = atlas["alpha"] * node["size"]
                    radius = math.hypot(node["x"], node["y"])
                    self.assertLessEqual(radius, 1)
                    self.assertAlmostEqual(radius, math.exp(-t) if inward else math.tanh(t))
                named = {n["name"]: n for n in atlas["nodes"] if n["source"] == "core"}
                self.assertEqual(set(named), {"1", "x", "y", "0", "e", "ln(x)", "exp(x)"})
                self.assertEqual(named["1"]["r"], rings[0]["r"])
                self.assertEqual(named["ln(x)"]["size"], 3)

    def test_diameters_and_orthogonal_arcs(self):
        for coords in [(0, 0, 0.4, 0.6), (0.3, -0.4, -0.6, 0.8)]:
            self.assertEqual(geodesic(*coords)["kind"], "diameter")
        quarter = geodesic(1, 0, 0, 1)
        self.assertEqual((quarter["cx"], quarter["cy"], quarter["radius"]), (1, 1, 1))
        self.assertEqual(quarter["sweep"], 0)
        for mode in MODES:
            atlas = build_poincare_atlas(mode)
            nodes = {n["id"]: n for n in atlas["nodes"]}
            arcs = [e for e in atlas["edges"] if e["kind"] == "arc"]
            self.assertTrue(arcs)
            for edge in arcs:
                a, b = nodes[edge["source"]], nodes[edge["target"]]
                cx, cy, radius = (edge[k] for k in ("cx", "cy", "radius"))
                self.assertTrue(all(math.isfinite(v) for v in (cx, cy, radius)))
                self.assertAlmostEqual(cx*cx + cy*cy, radius**2 + 1)
                for p in (a, b):
                    self.assertAlmostEqual(math.hypot(p["x"]-cx, p["y"]-cy), radius)
                start, end = [math.atan2(p["y"]-cy, p["x"]-cx) for p in (a, b)]
                turn = math.remainder(end-start, math.tau)
                self.assertEqual(edge["sweep"], int(turn > 0))
                mid = start + turn/2
                self.assertLess(math.hypot(cx + radius*math.cos(mid), cy + radius*math.sin(mid)), 1)

    def test_optional_law_book_is_live(self):
        seeds = json.loads((LAW_DIR / "rules_n6_xy.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "rules_n6_xy.json").write_text(json.dumps(seeds))
            before = build_poincare_atlas(law_dir=directory)
            self.assertEqual(before["stats"]["seed"], len(seeds))
            self.assertEqual(before["stats"]["proposed"], 0)
            self.assertEqual({n["family"] for n in before["nodes"]},
                             {"core", "compression", "right_comm", "balanced", "real", "strip"})
            lhs = "x"
            for _ in range(7):
                lhs = f"eml({lhs}, 1)"
            proposal = dict(name="law_0", lhs=lhs, rhs="y", size=7, rhs_size=0,
                            label="real-line", lean_domain="positive reals", lean_status="conjecture")
            (directory / "rules_proposed_lean.json").write_text(json.dumps([proposal]))
            after = build_poincare_atlas(law_dir=directory)
            nodes = {n["id"]: n for n in after["nodes"]}
            self.assertEqual(len(nodes), before["stats"]["nodes"] + 1)
            self.assertEqual(after["stats"]["proposed"], 1)
            self.assertEqual(after["stats"]["proved"], before["stats"]["proved"])
            added = nodes["proposed/law_0"]
            self.assertEqual(added["family"], "frontier")
            self.assertEqual(added["domain"], proposal["lean_domain"])
            self.assertEqual(added["lean_status"], proposal["lean_status"])

    def test_http_and_viewer(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), make_handler({})) as server:
            worker = threading.Thread(target=server.serve_forever)
            worker.start()
            root = f"http://127.0.0.1:{server.server_port}"
            try:
                for query, mode in [("", "boundary_one"), ("?mode=center_one", "center_one")]:
                    with urlopen(root + "/api/poincare-atlas" + query, timeout=10) as response:
                        self.assertEqual(response.headers.get_content_type(), "application/json")
                        body = json.load(response)
                        self.assertEqual(body["mode"], mode)
                        self.assertEqual(len(body["nodes"]), body["stats"]["nodes"])
                with self.assertRaises(HTTPError) as error:
                    urlopen(root + "/api/poincare-atlas?mode=unknown", timeout=10)
                self.assertEqual(error.exception.code, 400)
                with urlopen(root + "/workbench", timeout=10) as response:
                    self.assertIn(b'id="disk-plot"', response.read())
            finally:
                server.shutdown()
                worker.join()

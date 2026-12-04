import http.client
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
import threading
import unittest

from eml.dashboard import DashboardService, make_handler


class DashboardHTTPTests(unittest.TestCase):
    def test_read_only_discovery_routes_and_static_delivery(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            static = root / "dashboard"
            static.mkdir()
            (static / "index.html").write_text("<title>EML Observatory</title>")
            service = DashboardService(root / "registry.db", root / "proofs")
            server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(service, static))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            conn = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
            try:
                for route in ("/api/conjectures", "/api/pi-discoveries", "/api/constants"):
                    conn.request("GET", route)
                    response = conn.getresponse()
                    self.assertEqual(response.status, 200)
                    self.assertEqual(json.loads(response.read())["total"], 0)
                conn.request("GET", "/")
                response = conn.getresponse()
                self.assertEqual(response.status, 200)
                self.assertIn(b"EML Observatory", response.read())
                conn.request("GET", "/api/math-workbench")
                response = conn.getresponse()
                self.assertEqual(response.status, 200)
                self.assertEqual(len(json.loads(response.read())["recipes"]), 12)
                conn.request("GET", "/api/calculate?operation=addition&x=0&y=1")
                response = conn.getresponse()
                self.assertEqual(response.status, 200)
                self.assertAlmostEqual(json.loads(response.read())["numeric_value"]["real"], 1)
                conn.request("POST", "/api/conjectures", body=b"{}")
                response = conn.getresponse()
                self.assertEqual(response.status, 405)
                response.read()
                self.assertFalse((root / "registry.db").exists())
            finally:
                conn.close()
                server.shutdown()
                thread.join()
                server.server_close()

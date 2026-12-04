"""Read-only local discovery dashboard for the EML registry."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
from urllib.parse import parse_qs, unquote, urlsplit

from eml.canonical import deserialize
from eml.lean_verify import ALLOWED_AXIOMS, DOMAINS, render_candidate
from eml.novelty import classify_relationship
from eml.tree import EML, LEAF_SYMBOLS, Leaf, depth as tree_depth, node_count, pretty

_HEX = re.compile(r"^[0-9a-f]+$")


def _json_bytes(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()


class DashboardService:
    """Query data for a dashboard. Every database handle is opened read-only."""

    def __init__(self, db_path: str | Path, proof_dir: str | Path, experiments_dir: str | Path | None = None,
                 conjecture_dir: str | Path | None = None):
        self.db_path = Path(db_path).resolve()
        self.proof_dir = Path(proof_dir).resolve()
        self.experiments_dir = Path(experiments_dir).resolve() if experiments_dir else self.db_path.parent / "experiments"
        self.conjecture_dir = Path(conjecture_dir).resolve() if conjecture_dir else self.db_path.parent / "conjectures"

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.db_path.as_uri() + "?mode=ro", uri=True, timeout=3)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA query_only=ON")
            yield conn
        finally:
            conn.close()

    def proof_records(self) -> dict[str, list[dict]]:
        """Return only well-formed records keyed by exact canonical tree bytes."""
        result: dict[str, list[dict]] = defaultdict(list)
        try:
            paths = sorted(self.proof_dir.glob("*.json"))
        except OSError:
            return result
        for path in paths:
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(raw, dict):
                    continue
                source, digest, status, tree_hex, domain = (raw.get(k) for k in ("source", "source_sha256", "status", "tree_hex", "domain"))
                if not isinstance(source, str) or not isinstance(digest, str) or hashlib.sha256(source.encode()).hexdigest() != digest:
                    continue
                if status not in {"verified", "unproven", "unavailable", "timeout", "error"}:
                    continue
                if not isinstance(domain, str) or domain not in DOMAINS:
                    continue
                if not isinstance(tree_hex, str) or not tree_hex or len(tree_hex) % 2 or not _HEX.fullmatch(tree_hex):
                    continue
                try:
                    tree = deserialize(bytes.fromhex(tree_hex))
                except (ValueError, RecursionError):
                    continue
                axioms = raw.get("axioms", [])
                if not isinstance(axioms, (list, tuple)) or any(not isinstance(a, str) for a in axioms):
                    continue
                if not set(axioms) <= ALLOWED_AXIOMS:
                    continue
                result[tree_hex].append({
                    "status": status, "target": str(raw.get("target", "")), "domain": domain,
                    "source_sha256": digest, "axioms": list(axioms), "obligations": raw.get("obligations", []),
                    "source": source, "diagnostics": str(raw.get("diagnostics", "")),
                    "tree_hex": tree_hex, "canonical": pretty(tree),
                    "depth": tree_depth(tree), "node_count": node_count(tree),
                })
            except (OSError, UnicodeError, json.JSONDecodeError, TypeError):
                continue
        return result

    def conjecture_records(self) -> list[dict]:
        """Load validated, read-only conjecture records from the configured directory."""
        records = []
        try:
            paths = sorted(self.conjecture_dir.glob("*.json"))
        except OSError:
            return records
        statuses = {"numerical_candidate", "verified", "unproven", "unavailable", "timeout", "error", "counterexample"}
        for path in paths:
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(record, dict) or record.get("schema_version") != 1 or record.get("kind") != "eml_conjecture":
                    continue
                lhs_hex, rhs_hex = record.get("lhs_tree_hex"), record.get("rhs_tree_hex")
                status, domain = record.get("status"), record.get("domain")
                if status not in statuses or domain not in DOMAINS:
                    continue
                if any(not isinstance(h, str) or not h or len(h) % 2 or not _HEX.fullmatch(h) for h in (lhs_hex, rhs_hex)):
                    continue
                lhs, rhs = deserialize(bytes.fromhex(lhs_hex)), deserialize(bytes.fromhex(rhs_hex))
                if record.get("id") != hashlib.sha256((lhs_hex + "\0" + rhs_hex + "\0" + domain).encode()).hexdigest():
                    continue
                if not isinstance(record.get("lhs_expression"), str) or not isinstance(record.get("rhs_expression"), str):
                    continue
                if not isinstance(record.get("created_at"), str):
                    continue
                evidence, provenance = record.get("evidence"), record.get("provenance")
                if not isinstance(evidence, dict) or not isinstance(provenance, dict):
                    continue
                seeds = provenance.get("seed_source_sha256")
                if provenance.get("method") != "bounded_composition" or not isinstance(seeds, list) or any(
                    not isinstance(d, str) or not re.fullmatch(r"[0-9a-f]{64}", d) for d in seeds
                ):
                    continue
                proof = record.get("proof")
                if status == "verified":
                    if not isinstance(proof, dict) or proof.get("status") != "verified":
                        continue
                    source, digest, axioms = proof.get("source"), proof.get("source_sha256"), proof.get("axioms")
                    if not isinstance(source, str) or not isinstance(digest, str) or hashlib.sha256(source.encode()).hexdigest() != digest:
                        continue
                    if not isinstance(axioms, list) or any(not isinstance(a, str) for a in axioms) or not set(axioms) <= ALLOWED_AXIOMS:
                        continue
                    if (proof.get("tree_hex") != lhs_hex or proof.get("target") != "tree:" + rhs_hex
                            or proof.get("domain") != domain):
                        continue
                    if source != render_candidate(lhs, rhs, domain):
                        continue
                record = dict(record)
                record.update(classify_relationship(lhs, rhs, domain))
                record["lhs"] = {"canonical": pretty(lhs), "depth": tree_depth(lhs), "node_count": node_count(lhs)}
                record["rhs"] = {"canonical": pretty(rhs), "depth": tree_depth(rhs), "node_count": node_count(rhs)}
                record.update({"lhs_pretty": pretty(lhs), "lhs_depth": tree_depth(lhs), "lhs_node_count": node_count(lhs),
                               "rhs_pretty": pretty(rhs), "rhs_depth": tree_depth(rhs), "rhs_node_count": node_count(rhs),
                               "lhs_tree": _tree_json(lhs), "rhs_tree": _tree_json(rhs)})
                records.append(record)
            except (OSError, UnicodeError, json.JSONDecodeError, TypeError, ValueError, RecursionError):
                continue
        return records

    def conjectures(self, query: dict[str, list[str]]) -> dict:
        statuses = {"numerical_candidate", "verified", "unproven", "unavailable", "timeout", "error", "counterexample"}
        status = query.get("status", ["all"])[0]
        novelty = query.get("novelty", ["unexplained"])[0]
        if novelty not in {"all", "unexplained", "known_rewrite"}:
            raise ValueError("invalid novelty filter")
        if status != "all" and status not in statuses:
            raise ValueError("invalid conjecture status")
        try:
            offset = max(0, int(query.get("offset", ["0"])[0]))
            limit = min(100, max(1, int(query.get("limit", ["50"])[0])))
        except ValueError as exc:
            raise ValueError("invalid pagination") from exc
        q = query.get("q", [""])[0].strip().casefold()
        records = self.conjecture_records()
        hidden = sum(r["novelty"] == "known_rewrite" for r in records) if novelty == "unexplained" else 0
        if novelty != "all":
            records = [r for r in records if r["novelty"] == novelty]
        items = records
        if status != "all": items = [r for r in items if r["status"] == status]
        if q:
            items = [r for r in items if q in " ".join((r["id"], r["lhs_expression"], r["rhs_expression"], r["domain"])).casefold()]
        items.sort(key=lambda r: (r["created_at"], r["id"]), reverse=True)
        counts = dict(Counter(r["status"] for r in records))
        return {"items": items[offset:offset + limit], "total": len(items), "offset": offset, "limit": limit,
                "counts": counts, "hidden_known_rewrites": hidden}

    def conjecture(self, conjecture_id: str) -> dict | None:
        return next((r for r in self.conjecture_records() if r["id"] == conjecture_id), None)

    def pi_discoveries(self) -> dict:
        """Constant-only branch observations; certificates prove a projection."""
        items = []
        def constant_only(tree):
            return tree.id == 0 if isinstance(tree, Leaf) else constant_only(tree.left) and constant_only(tree.right)
        proof_path = Path(__file__).resolve().parent.parent / "lean/EML/PiDiscovery.lean"
        for path in sorted((self.db_path.parent / "pi_discoveries").glob("*.json")):
            try:
                record = json.loads(path.read_text())
                if record.get("kind") != "eml_pi_discovery" or record.get("scope") != "imaginary_component":
                    continue
                tree = deserialize(bytes.fromhex(record["tree_hex"]))
                negative = deserialize(bytes.fromhex(record["negative_arg_hex"]))
                if not constant_only(tree) or not constant_only(negative):
                    continue
                value = record["numeric_value"]
                if not all(math.isfinite(value[k]) for k in ("real", "imag")):
                    continue
                proof = record.get("proof")
                if proof:
                    source = proof.get("source")
                    valid = (proof.get("status") == "verified" and isinstance(source, str)
                             and hashlib.sha256(source.encode()).hexdigest() == proof.get("source_sha256")
                             and proof.get("tree_hex") == record["tree_hex"] == "ff00ff00ffffff00000000"
                             and proof.get("scope") == "imaginary_component"
                             and isinstance(proof.get("axioms"), list)
                             and set(proof["axioms"]) <= ALLOWED_AXIOMS
                             and proof_path.is_file() and source == proof_path.read_text())
                    if not valid:
                        proof = None
                comparisons = record.get("reference_comparisons", {})
                items.append({**record, "proof": proof, "id": record["tree_hex"],
                              "expression": pretty(tree), "negative_expression": pretty(negative),
                              "depth": tree_depth(tree), "node_count": node_count(tree),
                              "reference_error": comparisons.get("theta_minus_pi_error"),
                              "euler_residual": comparisons.get("exp_i_theta_minus_neg_one_error")})
            except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError):
                continue
        return {"items": items, "total": len(items)}

    def constants(self) -> dict:
        from eml.certify_constants import CONSTANTS, render_constant
        from eml.canonical import serialize
        items = []
        for path in sorted((self.db_path.parent / "constant_discoveries").glob("*.json")):
            try:
                record = json.loads(path.read_text())
                label = record.get("label")
                if record.get("kind") != "eml_constant_construction" or label not in CONSTANTS:
                    continue
                tree = CONSTANTS[label][0]()
                if record.get("tree_hex") != serialize(tree).hex():
                    continue
                proof = record.get("proof")
                if proof and proof.get("status") == "verified":
                    source = render_constant(label)
                    valid = (proof.get("source") == source
                             and proof.get("source_sha256") == hashlib.sha256(source.encode()).hexdigest()
                             and proof.get("tree_hex") == record["tree_hex"]
                             and proof.get("target") == label and proof.get("domain") == "all_complex"
                             and isinstance(proof.get("axioms"), list)
                             and set(proof["axioms"]) <= ALLOWED_AXIOMS)
                    if not valid:
                        proof = None
                items.append({**record, "scope": "exact_constant", "proof": proof,
                              "expression": pretty(tree), "depth": tree_depth(tree), "node_count": node_count(tree)})
            except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError):
                continue
        return {"items": items, "total": len(items)}

    def math_workbench(self) -> dict:
        """Keep kernel certificates and sampled benchmark evidence separate."""
        from eml.certify_functions import RECIPES, recipe_tree, render_function
        from eml.certify_trigonometry import RECIPES as TRIG_RECIPES, render_trigonometry
        from eml.canonical import serialize
        recipes = []
        specs = [(label, recipe_tree(label), target,
                  "all_real_including_zero" if domain == "real" else "positive_real",
                  "All real inputs, including zero" if domain == "real" else "Positive real inputs",
                  render_function) for label, (_, _, target, _, domain) in RECIPES.items()]
        specs.extend((label, build(), target, "real_unit_interval", "Real x ∈ [0,1], including zero", render_trigonometry)
                     for label, (build, _, _, target) in TRIG_RECIPES.items())
        for label, tree, target, expected_domain, domain_text, render in specs:
            tree_hex = serialize(tree).hex()
            proof = None
            try:
                record = json.loads((self.db_path.parent / "function_proofs" / (label + ".json")).read_text())
                candidate = record.get("proof", {})
                expected_source = render(label)
                if (record.get("kind") == "eml_function_construction" and record.get("label") == label
                    and candidate.get("source") == expected_source
                    and candidate.get("source_sha256") == hashlib.sha256(expected_source.encode()).hexdigest()
                    and candidate.get("tree_hex") == tree_hex and candidate.get("target") == label
                    and candidate.get("domain") == expected_domain
                    and candidate.get("status") in {"verified", "unproven", "unavailable", "timeout", "error"}
                    and isinstance(candidate.get("axioms"), list)
                    and all(isinstance(a, str) for a in candidate["axioms"])
                    and set(candidate["axioms"]) <= ALLOWED_AXIOMS):
                    proof = candidate
            except (OSError, ValueError, TypeError, AttributeError):
                pass
            recipes.append({"label": label, "target": target,
                            "domain": domain_text,
                            "node_count": node_count(tree), "depth": tree_depth(tree), "proof": proof})
        benchmarks = None
        try:
            benchmarks = json.loads((self.db_path.parent / "math_benchmarks" / "latest.json").read_text())
        except (OSError, ValueError):
            pass
        return {"recipes": recipes, "benchmarks": benchmarks}

    def calculate(self, params: dict) -> dict:
        from eml.certify_functions import RECIPES
        from eml.certify_trigonometry import RECIPES as TRIG_RECIPES
        from eml.numeric import eval_tree
        from eml.tree import var
        label = params.get("operation", ["addition"])[0]
        if label not in RECIPES and label not in TRIG_RECIPES:
            raise ValueError("unknown operation")
        x = float(params.get("x", ["0"])[0])
        y = float(params.get("y", ["0"])[0])
        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError("inputs must be finite real numbers")
        if label in RECIPES:
            build, _, _, arity, domain = RECIPES[label]
            if domain == "positive" and (x <= 0 or (arity == 2 and y <= 0)):
                raise ValueError("this recipe requires positive real inputs")
            tree = build(*[var(v) for v in ("x", "y")[:arity]])
        else:
            if not 0 <= x <= 1:
                raise ValueError("the certified angle domain is 0 ≤ x ≤ 1")
            tree = TRIG_RECIPES[label][0]()
        recipe = next(item for item in self.math_workbench()["recipes"] if item["label"] == label)
        result = {"operation": label, "inputs": {"x": x, "y": y}, "domain": recipe["domain"],
                  "function_proof_status": recipe["proof"]["status"] if recipe["proof"] else "pending",
                  "numeric_status": "inconclusive", "numeric_value": None,
                  "note": "Raw floating EML evaluation. The function certificate does not certify rounding error; complex branch cuts may be unstable."}
        try:
            value = eval_tree(tree, {"x": x, "y": y})
            if math.isfinite(value.real) and math.isfinite(value.imag):
                result.update(numeric_status="evaluated", numeric_value={"real": value.real, "imag": value.imag})
            else:
                result["note"] += " The evaluator produced a non-finite value."
        except (ArithmeticError, ValueError, RecursionError) as exc:
            result["note"] += f" {type(exc).__name__}: {exc}"
        return result

    def proof_list(self, status: str = "all", limit: int = 100) -> dict:
        if status not in {"all", "verified", "unproven"}:
            raise ValueError("invalid proof status")
        limit = min(100, max(1, int(limit)))
        proofs = self.proof_records()
        items = []
        for tree_hex, records in proofs.items():
            for record in records:
                if status == "verified" and record["status"] != "verified": continue
                if status == "unproven" and record["status"] == "verified": continue
                items.append({**record, "token_id": None})
        # Proofs are sparse; look up only their canonical trees instead of scanning
        # the full registry (which may contain hundreds of thousands of rows).
        proof_hexes = {item["tree_hex"] for item in items}
        token_by_tree: dict[str, str] = {}
        if proof_hexes:
            keys_all = list(proof_hexes)
            with self.connect() as conn:
                for start in range(0, len(keys_all), 500):
                    keys = keys_all[start:start + 500]
                    marks = ",".join("?" for _ in keys)
                    for row in conn.execute(f"SELECT token_id,canonical_bytes FROM tokens WHERE canonical_bytes IN ({marks})", [bytes.fromhex(h) for h in keys]):
                        token_by_tree[bytes(row["canonical_bytes"]).hex()] = str(row["token_id"])
        for item in items:
            item["token_id"] = token_by_tree.get(item["tree_hex"])
        items.sort(key=lambda p: (p["target"], p["domain"], p["tree_hex"], p["source_sha256"]))
        total = len(items)
        return {"items": items[:limit], "total": total, "limit": limit}

    @staticmethod
    def _verified(records: list[dict]) -> bool:
        return any(p["status"] == "verified" for p in records)

    def overview(self) -> dict:
        with self.connect() as conn:
            total, named = conn.execute("SELECT COUNT(*), COUNT(name) FROM tokens").fetchone()
            max_depth = conn.execute("SELECT COALESCE(MAX(depth),0) FROM tokens").fetchone()[0]
            by_depth = [{"depth": int(d), "count": int(c), "named": int(n)} for d, c, n in conn.execute("SELECT depth,COUNT(*),COUNT(name) FROM tokens GROUP BY depth ORDER BY depth")]
        proofs = self.proof_records()
        verified_hex = {h for h, ps in proofs.items() if self._verified(ps)}
        verified_bytes = [bytes.fromhex(h) for h in verified_hex]
        if verified_bytes:
            marks = ",".join("?" for _ in verified_bytes)
            with self.connect() as conn:
                verified_tokens = conn.execute(f"SELECT COUNT(*) FROM tokens WHERE canonical_bytes IN ({marks})", verified_bytes).fetchone()[0]
        else: verified_tokens = 0
        records = [p for ps in proofs.values() for p in ps]
        by_domain: Counter[str] = Counter(p["domain"] for p in records if p["status"] == "verified")
        recent = []
        if self.experiments_dir.exists():
            for p in sorted(self.experiments_dir.glob("*summary.json"), key=lambda p: p.stat().st_mtime, reverse=True)[:10]:
                try:
                    data = json.loads(p.read_text(encoding="utf-8"))
                    recent.append({"name": p.stem, "path": p.name, "summary": data})
                except (OSError, ValueError):
                    continue
        conjectures = self.conjecture_records()
        return {"registry": {"total": total, "named": named, "unnamed": total - named, "max_depth": max_depth, "by_depth": by_depth},
                "proofs": {"verified_tokens": verified_tokens, "verified_records": sum(p["status"] == "verified" for p in records),
                           "unproven_records": sum(p["status"] != "verified" for p in records), "by_domain": dict(by_domain)},
                "conjectures": {"total": len(conjectures), "by_status": dict(Counter(r["status"] for r in conjectures))},
                "recent_runs": recent}

    def tokens(self, query: dict[str, list[str]]) -> dict:
        q = query.get("q", [""])[0].strip()
        named = query.get("named", ["named"])[0]
        depth = query.get("depth", ["all"])[0]
        proof = query.get("proof", ["all"])[0]
        sort = query.get("sort", ["depth"])[0]
        if named not in {"all", "named", "unnamed"} or proof not in {"all", "verified", "unverified"} or sort not in {"depth", "name", "nodes"}:
            raise ValueError("invalid filter")
        try:
            offset = max(0, int(query.get("offset", ["0"])[0]))
            limit = min(100, max(1, int(query.get("limit", ["50"])[0])))
            depth_value = None if depth == "all" else int(depth)
        except ValueError as exc:
            raise ValueError("invalid pagination or depth") from exc
        if depth_value is not None and depth_value < 0:
            raise ValueError("invalid depth")
        where, args = [], []
        if named == "named": where.append("name IS NOT NULL")
        if named == "unnamed": where.append("name IS NULL")
        if depth_value is not None: where.append("depth=?"); args.append(depth_value)
        if q:
            # Prefix matching is parameterized and treats %/_ as ordinary characters.
            where.append("(token_id=? OR substr(token_id,1,length(?))=? OR substr(COALESCE(name,''),1,length(?))=?)")
            args.extend((q, q, q, q, q))
        proofs = self.proof_records()
        if proof != "all":
            verified_bytes = [bytes.fromhex(h) for h, ps in proofs.items() if self._verified(ps)]
            if verified_bytes:
                marks = ",".join("?" for _ in verified_bytes)
                where.append(("canonical_bytes IN (" if proof == "verified" else "canonical_bytes NOT IN (") + marks + ")")
                args.extend(verified_bytes)
            elif proof == "verified":
                where.append("0")
        sql = "SELECT token_id,name,depth,node_count,class_size,source_experiment,created_at,canonical_bytes FROM tokens"
        clause = " WHERE " + " AND ".join(where) if where else ""
        order = {"depth": "depth DESC", "name": "(name IS NULL), name COLLATE NOCASE ASC", "nodes": "node_count DESC"}[sort]
        order += ", length(token_id), token_id"
        with self.connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM tokens" + clause, args).fetchone()[0]
            rows = conn.execute(sql + clause + " ORDER BY " + order + " LIMIT ? OFFSET ?", [*args, limit, offset]).fetchall()
        items = []
        for row in rows:
            tid = str(row["token_id"]); ps = proofs.get(bytes(row["canonical_bytes"]).hex(), [])
            is_verified = self._verified(ps)
            items.append({"token_id": tid, "name": row["name"], "depth": row["depth"], "node_count": row["node_count"],
                          "class_size": row["class_size"], "source_experiment": row["source_experiment"], "created_at": row["created_at"],
                          "proof_status": "verified" if is_verified else "numerical", "proof_domains": sorted({p["domain"] for p in ps if p["status"] == "verified"})})
        return {"items": items, "total": total, "offset": offset, "limit": limit}

    def token(self, token_id: str) -> dict | None:
        if not token_id.isdecimal(): return None
        with self.connect() as conn: row = conn.execute("SELECT * FROM tokens WHERE token_id=?", (token_id,)).fetchone()
        if row is None: return None
        tree = deserialize(bytes(row["canonical_bytes"]))
        ps = self.proof_records().get(bytes(row["canonical_bytes"]).hex(), [])
        verified = self._verified(ps)
        return {"token_id": str(row["token_id"]), "name": row["name"], "depth": row["depth"], "node_count": row["node_count"],
                "class_size": row["class_size"], "source_experiment": row["source_experiment"], "created_at": row["created_at"],
                "proof_status": "verified" if verified else "numerical", "proof_domains": sorted({p["domain"] for p in ps if p["status"] == "verified"}),
                "canonical": pretty(tree), "tree": _tree_json(tree), "tree_hex": bytes(row["canonical_bytes"]).hex(), "proofs": ps}


def _tree_json(tree):
    if isinstance(tree, Leaf): return {"kind": "leaf", "symbol": LEAF_SYMBOLS[tree.id]}
    return {"kind": "eml", "left": _tree_json(tree.left), "right": _tree_json(tree.right)}


def _static_path(root: Path, path: str) -> Path | None:
    if path.startswith("/dashboard/"):
        path = path[len("/dashboard/"):]
    relative = "index.html" if path == "/" else path.lstrip("/")
    target = (root / relative).resolve()
    return target if target.is_relative_to(root) and target.is_file() else None


def make_handler(service: DashboardService, static_dir: str | Path):
    root = Path(static_dir).resolve()
    class Handler(BaseHTTPRequestHandler):
        server_version = "EMLDashboard/1"
        def log_message(self, *_): pass
        def send_data(self, status: int, data: bytes, content_type: str):
            self.send_response(status); self.send_header("Content-Type", content_type); self.send_header("Content-Length", str(len(data))); self.send_header("X-Content-Type-Options", "nosniff"); self.end_headers(); self.wfile.write(data)
        def send_json(self, status, value): self.send_data(status, _json_bytes(value), "application/json; charset=utf-8")
        def do_GET(self):
            parsed = urlsplit(self.path); path = unquote(parsed.path)
            try:
                if path == "/api/overview": self.send_json(200, service.overview()); return
                if path == "/api/pi-discoveries": self.send_json(200, service.pi_discoveries()); return
                if path == "/api/constants": self.send_json(200, service.constants()); return
                if path == "/api/math-workbench": self.send_json(200, service.math_workbench()); return
                if path == "/api/calculate": self.send_json(200, service.calculate(parse_qs(parsed.query))); return
                if path == "/api/conjectures": self.send_json(200, service.conjectures(parse_qs(parsed.query))); return
                if path.startswith("/api/conjectures/"):
                    value = service.conjecture(path[len("/api/conjectures/"):])
                    self.send_json(200, value) if value else self.send_json(404, {"error": "conjecture not found"}); return
                if path == "/api/tokens": self.send_json(200, service.tokens(parse_qs(parsed.query))); return
                if path == "/api/domains":
                    self.send_json(200, [{"id": k, "assumption": v} for k, v in DOMAINS.items()]); return
                if path == "/api/proofs":
                    params = parse_qs(parsed.query)
                    self.send_json(200, service.proof_list(params.get("status", ["all"])[0], int(params.get("limit", ["100"])[0]))); return
                if path.startswith("/api/tokens/"):
                    value = service.token(path[len("/api/tokens/"):])
                    self.send_json(200, value) if value else self.send_json(404, {"error": "token not found"}); return
                target = _static_path(root, path)
                if target is None: self.send_json(404, {"error": "not found"}); return
                mime = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png"}.get(target.suffix.lower(), "application/octet-stream")
                self.send_data(200, target.read_bytes(), mime)
            except (ValueError, sqlite3.Error, OSError) as exc:
                self.send_json(400, {"error": str(exc)})
        def do_POST(self): self.send_json(405, {"error": "GET only"})
        do_PUT = do_POST
        do_DELETE = do_POST
    return Handler


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1"); parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--db", default="registry.db"); parser.add_argument("--proof-dir", default="proofs")
    parser.add_argument("--conjecture-dir", help="Conjecture records directory (defaults beside the database)")
    parser.add_argument("--static-dir", default="dashboard")
    args = parser.parse_args(argv)
    server = ThreadingHTTPServer((args.host, args.port), make_handler(DashboardService(args.db, args.proof_dir, conjecture_dir=args.conjecture_dir), args.static_dir))
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()


if __name__ == "__main__": main()

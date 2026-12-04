"""Recheck the scoped Lean theorem for the constant-only branch observation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from eml.lean_verify import ALLOWED_AXIOMS, LEAN_PROJECT


def verify_component(tree_hex, lake="lake", timeout=60):
    if tree_hex != "ff00ff00ffffff00000000":
        return {"status": "unproven", "diagnostics": "This scoped theorem covers a different tree."}
    path = LEAN_PROJECT / "EML/PiDiscovery.lean"
    source = path.read_text()
    fields = {"source": source, "source_sha256": hashlib.sha256(source.encode()).hexdigest(),
              "tree_hex": tree_hex, "scope": "imaginary_component", "axioms": []}
    try:
        proc = subprocess.run([lake, "env", "lean", str(path)], cwd=LEAN_PROJECT,
                              capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError as exc:
        return {**fields, "status": "unavailable", "diagnostics": str(exc)}
    except subprocess.TimeoutExpired:
        return {**fields, "status": "timeout", "diagnostics": "Scoped π proof timed out"}
    output = proc.stdout + proc.stderr
    matches = [re.search(re.escape(name) + r"' depends on axioms:\s*\[([^\]]*)\]", output)
               for name in ("EML.PiDiscovery.pi_component_identity", "EML.PiDiscovery.pi_tree_euler_link")]
    axioms = sorted({a.strip() for m in matches if m for a in m[1].split(",") if a.strip()})
    verified = proc.returncode == 0 and all(matches) and set(axioms) <= ALLOWED_AXIOMS
    return {**fields, "status": "verified" if verified else "unproven", "axioms": axioms,
            "diagnostics": output}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path,
                        default=Path("pi_discoveries/ff00ff00ffffff00000000.json"))
    parser.add_argument("--lake", default=os.environ.get("EML_LAKE", "lake"))
    args = parser.parse_args()
    record = json.loads(args.record.read_text())
    record["proof"] = verify_component(record["tree_hex"], args.lake)
    args.record.write_text(json.dumps(record, indent=2) + "\n")
    print(record["proof"]["status"])
    raise SystemExit(0 if record["proof"]["status"] == "verified" else 1)


if __name__ == "__main__":
    main()

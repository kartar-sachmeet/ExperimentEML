"""Run with lake env python3 ../scripts/audit_standalone.py from lean/."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "EML-based Products/eml-safety-foundry/SafetyCertificates.lean": 18,
    "infinity_algebra/BoundedEML.lean": 5,
    "infinity_algebra/ExpLimits.lean": 3,
    "infinity_algebra/Separation.lean": 2,
    "universal_tokenization/Alignment.lean": 3,
}


def check_coverage(paths):
    outside = {path for path in paths if path and not path.startswith("lean/")}
    if outside != EXPECTED.keys():
        raise ValueError(f"Standalone Lean manifest mismatch: {sorted(outside ^ EXPECTED.keys())}")


def check_report(report, expected):
    if report["violations"]:
        raise ValueError(f"Forbidden dependencies: {report['violations']}")
    counts = {name: row["theorems"] for name, row in report["user_facing_by_module"].items()}
    if counts != expected or set(report["modules"]) != expected.keys():
        raise ValueError(f"Standalone module or theorem counts changed: {counts} != {expected}")


def audit():
    paths = subprocess.check_output(["git", "ls-files", "-z", "*.lean"], cwd=ROOT, text=True)
    check_coverage(paths.split("\0"))
    with tempfile.TemporaryDirectory() as directory:
        temp = Path(directory)
        (temp / "Standalone").mkdir()
        env = dict(os.environ, LEAN_PATH=directory + os.pathsep + os.environ["LEAN_PATH"])
        expected = {"Standalone": 0}

        def compile_module(path):
            subprocess.run(["lean", "-DwarningAsError=true", "--root", directory,
                            "-o", path.with_suffix(".olean"), path], env=env, check=True)

        imports = []
        for source, count in EXPECTED.items():
            path = temp / "Standalone" / Path(source).name
            module = f"Standalone.{path.stem}"
            path.write_bytes((ROOT / source).read_bytes())
            compile_module(path)
            expected[module] = count
            imports.append(f"import {module}")
        aggregate = temp / "Standalone.lean"
        aggregate.write_text("\n".join(imports) + "\n")
        compile_module(aggregate)
        result = subprocess.run(["lean", "--run", "scripts/AxiomAudit.lean", "Standalone"],
                                env=env, text=True, stdout=subprocess.PIPE)
        print(result.stdout, end="")
        result.check_returncode()
        check_report(json.loads(result.stdout), expected)


if __name__ == "__main__":
    audit()

"""Build ``EML.Tropical``, check ``WilkieMagma.lean`` and list the axioms used.

    python experiments/eml_math_frontier/check_lean.py    # writes lean_results.json
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[1] / "lean"
MAGMA = HERE / "WilkieMagma.lean"
TROPICAL = LEAN / "EML" / "Tropical.lean"
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}


def theorems(path: Path) -> list[str]:
    """Fully qualified names of every theorem in ``path``."""
    ns, out = [], []
    for line in path.read_text().splitlines():
        if m := re.match(r"(namespace|end) (\S+)$", line):
            ns.append(m[2]) if m[1] == "namespace" else (ns and ns[-1] == m[2] and ns.pop())
        elif m := re.match(r"theorem (\S+)", line):
            out.append(".".join([*ns, m[1]]))
    return out


def _lean(path: Path) -> str:
    r = subprocess.run(["lake", "env", "lean", str(path)], cwd=LEAN, capture_output=True, text=True)
    text = r.stdout + r.stderr
    if r.returncode or re.search(r"\b(error|warning):", text):
        raise RuntimeError(f"{path.name}:\n{text}")
    return text


def axioms(names: list[str], preamble: str) -> dict[str, list[str]]:
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "Audit.lean"
        f.write_text(preamble + "\n" + "\n".join(f"#print axioms {n}" for n in names) + "\n")
        text = _lean(f)
    out = {n: [] for n in re.findall(r"'(\S+)' does not depend on any axioms", text)}
    for n, ax in re.findall(r"'(\S+)' depends on axioms: \[([^\]]*)\]", text):
        out[n] = [a.strip() for a in ax.split(",")]
    if set(out) != set(names):
        raise RuntimeError(f"no axiom report for {set(names) - set(out)}")
    return out


def check() -> dict:
    r = subprocess.run(["lake", "build", "EML.Tropical"], cwd=LEAN, capture_output=True, text=True)
    text = r.stdout + r.stderr
    if r.returncode or "EML/Tropical.lean" in text:      # any message about the file
        raise RuntimeError(text)
    out = {"EML.Tropical": axioms(theorems(TROPICAL), "import EML.Tropical"),
           "EML.WilkieMagma": axioms(theorems(MAGMA), MAGMA.read_text())}
    bad = {n: ax for m in out.values() for n, ax in m.items() if not set(ax) <= ALLOWED}
    if bad:
        raise RuntimeError(f"unexpected axioms: {bad}")
    return {"toolchain": (LEAN / "lean-toolchain").read_text().strip(), "warnings": 0, "sorry": 0,
            "allowed_axioms": sorted(ALLOWED), "axioms": out}


if __name__ == "__main__":
    res = check()
    (HERE / "lean_results.json").write_text(json.dumps(res, indent=1) + "\n")
    print({m: len(t) for m, t in res["axioms"].items()}, "theorems, axioms within", res["allowed_axioms"])

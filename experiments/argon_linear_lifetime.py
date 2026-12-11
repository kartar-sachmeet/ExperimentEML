"""Measure local force linearity and test refresh schedules in the Exp23 liquid."""
import json
from pathlib import Path
import subprocess
import tempfile

from .exp23_argon_fg_respa import C_SOURCE, HEADER_PATH

if __name__ == "__main__":
    bench = Path(__file__).with_suffix(".cpp")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "exp23.c").write_text(C_SOURCE)
        exe = root / "bench"
        subprocess.run(["c++", "-O3", "-march=native", "-std=c++17", "-Werror=format", "-I", td, "-I",
                        str(HEADER_PATH.parent), str(bench), "-o", exe], check=True)
        rows = [json.loads(s) for s in subprocess.check_output([exe], text=True).splitlines()]
    print(json.dumps({"atoms": 108, "duration": 10, "reference_dt": .001,
                      "force_metric": "relative L2 over 324 components",
                      "lifetime": [r for r in rows if "lag" in r],
                      "trajectories": [r for r in rows if "lag" not in r]}, indent=2, allow_nan=False))

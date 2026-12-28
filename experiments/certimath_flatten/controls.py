"""Planted-fault controls. For gate and output faults Lean proves that the faulty file IS a valid
netlist and then that the specification check on it is `false`. The port fault is caught at parsing."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from experiments.certimath_flatten import flatcert as fc  # noqa: E402
from experiments.certimath_flatten import sim  # noqa: E402

EXACT = {  # reference values in output ULPs, for locating a failing chunk only
    "exp16": (lambda x: np.exp(-x / 2.0**12) * 2.0**16, 49 / 64),
    "exp24": (lambda x: np.exp(-x / 2.0**20) * 2.0**24, 2.0),
    "rsqrt16": (lambda x: 2.0**16 / np.sqrt((1 + (x % 32768) / 32768) * np.where(x < 32768, 1, 2)), 1.0),
}


def run(tag: str, spec: str, aag: Path) -> dict:
    s = fc.SPECS[spec]
    ni, no = s["ni"], s["no"]
    good = sim.exhaustive(aag)
    x = np.arange(1 << ni, dtype=np.float64)
    f, tol = EXACT[spec]
    exact = f(x)
    res = {}
    for kind, text in fc.mutate(aag.read_text()).items():
        name = f"{tag}_Bad{kind}"
        p = fc.BUILD / f"{name}.src"
        p.write_text(text)
        if kind == "port":
            (fc.BUILD / f"{name}.aag").write_text(text)
            r = fc.lean(name, f"import {tag}_Def\n{fc.HDR}namespace {name}\n\n"
                        f'def aag : String := include_str "{name}.aag"\n'
                        f"theorem rejected : isNet aag {tag}.net {tag}.want = false := by krfl\n\nend {name}\n\n"
                        f"#print axioms {name}.rejected\n")
            res[kind] = dict(caught_by="port symbols", cpu_s=r["cpu_s"], axioms=r["out"])
            continue
        y = sim.exhaustive(p)
        err = np.abs(y.astype(np.float64) - exact)
        bad = np.flatnonzero(err > tol)
        assert len(bad), f"{name}: fault stays inside the tolerance"
        hi = int(bad[0]) >> 16
        runs, _ = fc.write_net(name, p, ni, no)
        r = fc.lean(name, f"import {name}_Net\nimport {name}_Dag\n{fc.HDR}namespace {name}\n\n"
                    f"theorem rejected : {spec}Chunk dag {hi} = false := by krfl\n\nend {name}\n\n"
                    f"#print axioms {name}.rejected\n#print axioms {name}.parsed\n#print axioms {name}.dag_eq\n")
        res[kind] = dict(caught_by=f"specification check, chunk {hi}", changed_outputs=int((y != good).sum()),
                         inputs_out_of_spec=len(bad), max_error_ulp=round(float(err.max()), 3),
                         cpu_s=round(r["cpu_s"] + sum(q["cpu_s"] for q in runs), 1), axioms=r["out"])
    (fc.BUILD / f"{tag}.controls.json").write_text(json.dumps(res, indent=1))
    print(tag, json.dumps(res, indent=1), flush=True)
    return res


if __name__ == "__main__":
    fc.build_libs()
    run(sys.argv[1], sys.argv[2], Path(sys.argv[3]))

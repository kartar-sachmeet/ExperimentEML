"""Verify the full EML mathematical map: Quaternions (H) and non-elementary
special functions via ``eml.math_map`` and ``eml.apply``.

    .venv/bin/python experiments/math_map_all.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import math_map as MM, operators as O, transformer as T  # noqa: E402

HERE = Path(__file__).resolve().parent


def main():
    t0 = time.time()
    out = {"quaternions": {}, "special_functions": []}

    # Quaternions: multiplication, rotation, exp, log, basis substitutions
    p, q, v = MM.Quat.vars("p"), MM.Quat.vars("q"), MM.Quat.vars("v")
    rot = q.rotate(v)
    env = {"p0": 1.2, "p1": -0.4, "p2": 0.7, "p3": 0.9,
           "q0": 0.5, "q1": 0.5, "q2": 0.5, "q3": 0.5,
           "v0": 0.0, "v1": 1.0, "v2": 0.0, "v3": 0.0}
    rot_balls, cp_rot = MM.eval_quat(rot, env, prec=256)
    # q = (1 + i + j + k)/2 rotates i -> j -> k -> i
    rot_vals = [round(complex(b.mid()).real, 12) for b in rot_balls]
    qs = [T.inp(i) for i in range(4)]
    _, exp_gates = MM.quat_exp_trees(tuple(qs))
    _, log_gates = MM.quat_log_trees(tuple(qs))
    out["quaternions"] = {
        "rotation_gates": cp_rot.gates,
        "rotate_i_by_(1+i+j+k)/2": rot_vals,
        "quat_exp_gates": exp_gates,
        "quat_log_gates": log_gates,
    }
    print(f"Quaternions: rotate_i -> {rot_vals} ({cp_rot.gates:,} gates); "
          f"q_exp {exp_gates:,} gates; q_log {log_gates:,} gates", flush=True)

    # Special functions via apply programs
    cases = [
        ("Lambert W(1) = Omega", MM.lambert_w_program(8), 1.0, lambda x: mp.lambertw(x).real),
        ("Lambert W(2.5)", MM.lambert_w_program(8), 2.5, lambda x: mp.lambertw(x).real),
        ("erf(1.2)", MM.erf_program(24), 1.2, lambda x: mp.erf(x)),
        ("zeta(3)", MM.zeta_program(50), 3.0, lambda x: mp.zeta(x)),
        ("Bessel J_0(1.5)", MM.bessel_j_program(0, 18), 1.5, lambda x: mp.besselj(0, x)),
        ("Bessel J_1(1.5)", MM.bessel_j_program(1, 18), 1.5, lambda x: mp.besselj(1, x)),
        ("Elliptic K(0.5) [AGM]", MM.elliptic_k_program(8), 0.5, lambda x: mp.ellipk(x)),
    ]
    with mp.workdps(50):
        for label, prog, xval, ref_fn in cases:
            mx = mp.mpf(str(xval))
            ball, _ = prog.run({MM.PARAM_ID: mx}, 512)
            got = mp.mpf(ball.real.mid().str(45, radius=False))
            want = mp.mpf(ref_fn(mx))
            rel_err = float(abs(got - want) / max(mp.mpf(1), abs(want)))
            rec = {
                "function": label,
                "description_gates": prog.description_size(),
                "step_gates": prog.step_gates(),
                "executed_gates": prog.executed_gates(),
                "value_25d": mp.nstr(got, 25),
                "rel_err_vs_mpmath": rel_err,
            }
            out["special_functions"].append(rec)
            print(f"  {label:24s} desc={rec['description_gates']:>4} gates, "
                  f"exec={rec['executed_gates']:>6,} gates, err={rel_err:.1e}", flush=True)

    out["seconds"] = round(time.time() - t0, 2)
    out_path = HERE / "math_map_all_summary.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote {out_path} ({out['seconds']}s)")


if __name__ == "__main__":
    main()

"""Benchmark: arithmetic steps vs geometric steps, and mirrored quaternion tree iteration.

    .venv/bin/python experiments/geom_and_quat_trees.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eml import geom_step as GS, math_map as MM, operators as O, quat_tree as QT  # noqa: E402
from eml import ladder as LD  # noqa: E402
from eml.apply import Program  # noqa: E402
from eml.tree import Leaf  # noqa: E402

HERE = Path(__file__).resolve().parent


def main():
    t0 = time.time()
    out = {"infinite_problem": [], "feasibility_problem": [], "mirrored_quaternions": {}}

    with mp.workdps(55):
        # 1. "Infinite" problem: arithmetic step programs vs geometric step programs
        # 1a. Gamma(2.5): arithmetic Euler product (1,024 steps) vs geometric Stirling+log-shift (20 steps)
        # Note: ladder.gamma_seq uses unary natTree, so compare apply_compression's gamma_step vs gamma_geom_program
        from experiments.apply_compression import gamma_program as arith_gamma_program
        g_arith = arith_gamma_program(1024)
        g_geom = GS.gamma_geom_program(20, 10)
        want_gam = mp.gamma(mp.mpf("2.5"))
        for label, prog, pid in (("arithmetic Euler product (1024 steps)", g_arith, GS.T.inp(0).id),
                                 ("geometric log-shift + Stirling (20+10)", g_geom, MM.PARAM_ID)):
            ball, _ = prog.run({pid: mp.mpf("2.5")}, 512)
            got = mp.mpf(ball.real.mid().str(45, radius=False))
            err = float(abs(got - want_gam) / want_gam)
            rec = {
                "target": "Gamma(2.5)",
                "method": label,
                "steps": prog.count,
                "description_gates": prog.description_size(),
                "executed_gates": prog.executed_gates(),
                "rel_err": err,
            }
            out["infinite_problem"].append(rec)
            print(f"[Gamma] {label:42s} exec={rec['executed_gates']:>7,} err={err:.2e}")

        # 1b. zeta(s): arithmetic Euler-Maclaurin (50 steps, s>1 only) vs Borwein geometric (28 steps, all s!=1)
        z_arith = MM.zeta_program(50)
        z_geom = GS.zeta_geom_program(28)
        for label, prog, s_val in (
            ("arithmetic EM zeta(3) (50 steps)", z_arith, mp.mpf("3.0")),
            ("geometric Borwein zeta(3) (28 steps)", z_geom, mp.mpf("3.0")),
            ("geometric Borwein zeta(0.5) [strip!]", z_geom, mp.mpf("0.5")),
            ("geometric Borwein zeta(-1) [-1/12]", z_geom, mp.mpf("-1.0")),
        ):
            ball, _ = prog.run({MM.PARAM_ID: s_val}, 512)
            got = mp.mpf(ball.real.mid().str(45, radius=False))
            want = mp.zeta(s_val)
            err = float(abs(got - want) / max(mp.mpf(1), abs(want)))
            rec = {
                "target": f"zeta({s_val})",
                "method": label,
                "steps": prog.count,
                "description_gates": prog.description_size(),
                "executed_gates": prog.executed_gates(),
                "rel_err": err,
            }
            out["infinite_problem"].append(rec)
            print(f"[Zeta]  {label:42s} exec={rec['executed_gates']:>7,} err={err:.2e}")

        # 1c. pi: Gauss-Legendre AGM (5 steps, geometric p -> 2p)
        p_pi = GS.pi_agm_program(5)
        b_pi, _ = p_pi.run({}, 512)
        got_pi = mp.mpf(b_pi.real.mid().str(45, radius=False))
        err_pi = float(abs(got_pi - mp.pi) / mp.pi)
        rec_pi = {
            "target": "pi",
            "method": "Gauss-Legendre AGM (5 steps)",
            "steps": p_pi.count,
            "description_gates": p_pi.description_size(),
            "executed_gates": p_pi.executed_gates(),
            "rel_err": err_pi,
        }
        out["infinite_problem"].append(rec_pi)
        print(f"[pi]    {'Gauss-Legendre AGM (5 steps)':42s} exec={rec_pi['executed_gates']:>7,} err={err_pi:.2e}")

    # 2. "Not feasible" problem: O(N) arithmetic execution vs O(log N) geometric squaring
    r = O.var("r")
    for n, m in ((64, 6), (1024, 10)):
        g_expr = GS.geom_series_doubling(r, m)
        balls, cp, _ = O.evaluate([g_expr], {"r": 0.75}, prec=256)
        with mp.workdps(50):
            want = (1 - mp.mpf("0.75") ** n) / (1 - mp.mpf("0.75"))
            got = mp.mpf(balls[0].real.mid().str(45, radius=False))
            err = float(abs(got - want) / want)
        rec = {
            "target": f"sum_{{k=0}}^{{{n - 1}}} r^k",
            "arithmetic_steps": n,
            "geometric_steps": m,
            "compiled_gates": cp.gates,
            "rel_err": err,
        }
        out["feasibility_problem"].append(rec)
        print(f"[GeomSum N={n}] arith_steps={n}, geom_steps={m}, gates={cp.gates:,}, err={err:.2e}")

    f100 = GS.fibonacci_geom(100)
    b_f, cp_f, _ = O.evaluate([f100], {}, prec=256)
    rec_f = {
        "target": "Fibonacci(100)",
        "arithmetic_steps": 100,
        "geometric_steps": 7,
        "compiled_gates": cp_f.gates,
        "value": str(round(float(b_f[0].real.mid()))),
    }
    out["feasibility_problem"].append(rec_f)
    print(f"[Fib(100)]     geom_steps=7, gates={cp_f.gates:,}, value={rec_f['value']}")

    # 3. Mirrored quaternion tree iteration
    i_op = QT.pure_i_pair()
    j_op = QT.pure_j_mirror()
    k_op = i_op @ j_op
    nk_op = j_op @ i_op
    u, v = 0.3 + 0.7j, -0.4 + 0.2j
    ku, kv = k_op.eval_branches(u, v)
    nku, nkv = nk_op.eval_branches(u, v)
    p1000 = QT.QuatSpinor.from_components(0.5, 0.5, 0.5, 0.5).geom_pow(1000)
    b_p1000, cp_p1000 = p1000.evaluate({}, prec=256)
    out["mirrored_quaternions"] = {
        "pure_pair_gates": {"I": i_op.gates(), "J_mirror": j_op.gates(),
                            "I@J (K)": k_op.gates(), "J@I (-K)": nk_op.gates()},
        "exact_eval_I_at_J": [str(ku[0]), str(kv[0])],
        "exact_eval_J_at_I": [str(nku[0]), str(nkv[0])],
        "geom_pow_q1000_gates": cp_p1000.gates,
        "geom_pow_q1000_value": [round(float(b.real.mid()), 12) for b in b_p1000],
    }
    out["seconds"] = round(time.time() - t0, 2)
    out_path = HERE / "geom_and_quat_trees_summary.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote {out_path} ({out['seconds']}s)")


if __name__ == "__main__":
    main()

from types import SimpleNamespace

import numpy as np
import pytest

from eml import compiler_pipeline as compiler
from eml import hardware_feedback as hw
from eml import math_ir as ir
from eml import verified_rewrites as vr


@pytest.mark.parametrize(
    "kwargs",
    [{"backend": "auto"}, {"pairs": 7}, {"bits": 53}, {"z": []}, {"y": [np.nan]}],
)
def test_invalid_batch(kwargs):
    args = {"x": [1], "y": [1], "z": [1]}
    with pytest.raises(ValueError):
        hw.ProfileBatch(**(args | kwargs))


def test_explicit_activation():
    p = hw.ProfileBatch([1], [1], [1])
    with pytest.raises(ValueError, match="verified_rewrites"):
        compiler.compile_algebraic_program(ir.one(), profile=p)
    with pytest.raises(ValueError, match="verified_rewrites"):
        compiler.compile_and_mine_suite([], profile=p)


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("ok", "faster"),
        ("slow", "insufficient speedup"),
        ("noise", "insufficient speedup"),
        ("keys", "discovery keys changed"),
        ("phase", "phase changed"),
        ("flags", "flags changed"),
        ("invalid", "invalid output"),
        ("values", "values changed"),
        ("fallback", "backend"),
        ("unstable", "Unstable"),
    ],
)
def test_native_choice(monkeypatch, case, reason):
    # Isolate selection from Lean and device latency. Real proof checks live in test_verified_rewrites.
    def trial(a):
        b, steps = vr._optimize(a, vr._candidates())
        return b, vr.RewriteAudit("test", "test", (), steps)

    monkeypatch.setattr(compiler, "rewrite", trial)
    calls = []
    clock = [0]

    def evaluate(forest, *vectors, backend):
        assert backend == "cpu_soa"
        small = len(forest[0]) == 3
        calls.append(small)
        gates = 1 if small else 5
        slow = case == "slow" or (case == "noise" and calls.count(True) % 3 == 0)
        clock[0] += (101 if slow else 80) if small else 100
        val = 1.25
        if small:
            if case == "keys":
                val += 9e-13
            if case == "values" or (case == "unstable" and len(calls) > 2):
                val += 1
        return (
            np.array([[val + 0j]]),
            np.array([[int(case == "phase" and small)]]),
            np.array(
                [[1 if case == "invalid" else 2 * int(case == "flags" and small)]]
            ),
            {
                "dag_gates": gates,
                "wavefront_levels": gates,
                "max_level_width": 1,
                "backend_used": 2 if case == "fallback" else 3,
            },
        )

    monkeypatch.setattr(
        hw, "_native", lambda: SimpleNamespace(gpu_eval_dag_batch=evaluate)
    )
    monkeypatch.setattr(hw, "perf_counter_ns", lambda: clock[0])
    batch = hw.ProfileBatch([1], [2], [3], backend="cpu_soa", pairs=6)
    expr = ir.var("x").exp().log_l().eml(ir.var("y"))

    def run():
        return compiler.compile_algebraic_program(
            expr, verified_rewrites=True, profile=batch
        )

    if case in ("fallback", "unstable"):
        with pytest.raises(RuntimeError, match=reason):
            run()
        return
    r = run()
    assert calls == [False, True] + [False, True, True, False] * 3
    assert r.rewrite_audit.measurement.reason == reason
    assert bool(r.rewrite_audit.steps) == (case == "ok")
    assert bool(r.rewrite_audit.rejected_steps) == (case != "ok")
    assert r.dag_size == (1 if case == "ok" else 5)
    assert r.verified
    calls.clear()
    result = compiler.compile_and_mine_suite(
        [("nested", "scalar", expr)], verified_rewrites=True, profile=batch
    )
    assert result["schedule"] == r.schedule
    assert result["commonalities"].overall.joint_dag_size == r.dag_size
    assert result["receipts"]["nested"].outputs == r.outputs

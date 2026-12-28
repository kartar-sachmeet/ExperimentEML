import json
from pathlib import Path
from statistics import median

import numpy as np
import pytest
import torch

import benchmark_wall_clock as bench
from eml_integrators import verify_order_float


@pytest.mark.parametrize("scheme", [bench.BM, bench.OMF])
def test_published_splits(scheme):
    assert verify_order_float(scheme)["order_residual_f64"] < 5e-15


@pytest.mark.parametrize("name", bench.CLASSICAL)
def test_actual_work_and_accuracy(monkeypatch, name):
    forces = backwards = 0
    grad = torch.autograd.grad

    def counted(*args, **kwargs):
        nonlocal backwards
        backwards += 1
        return grad(*args, **kwargs)

    def energy(x):
        nonlocal forces
        forces += 1
        return .5 * x.square().sum()

    monkeypatch.setattr(torch.autograd, "grad", counted)
    plan = bench.plan(name, 31)
    q, p = bench.propagate(name, torch.ones(1, dtype=torch.float64), torch.zeros(1, dtype=torch.float64),
                           energy, 1., plan["steps"])
    assert forces == plan["force_calls"] <= 31
    assert backwards - forces == plan["hvp_calls"]
    np.testing.assert_allclose([q.item(), p.item()], [np.cos(1), -np.sin(1)], atol=2e-4)


def test_warmup_order_and_fronts():
    log = []
    runs = bench.measure({k: lambda k=k: log.append(k) for k in "ab"}, repeats=2)
    assert "".join(log) == "ababba"
    assert all(len(t["trials_s"]) == 2 for _, _, t in runs)
    rows = [dict(scheme=n, seconds=t, error=e, force_calls=f)
            for n, t, e, f in [("a", 1, 2, 4), ("b", 2, 2, 3), ("a", 3, 1, 5)]]
    summary = bench.summarize(rows, "force_calls", [1, 2])
    assert summary["best_seconds_at_target"] == {"1": {"a": 3, "b": None}, "2": {"a": 1, "b": 2}}
    assert not rows[1]["pareto_seconds"] and rows[1]["pareto_force_calls"]


def test_seeded_chain():
    first = bench.chain("FG-4A", 10, 2, 11)
    second = bench.chain("FG-4A", 10, 2, 11)
    assert first[0].shape == (10, 16)
    np.testing.assert_array_equal(first[0], second[0])
    assert first[1] == second[1]


def test_saved_measurements():
    data = json.loads(Path(bench.__file__).with_name("wall_clock.json").read_text())
    for workload in ("oscillator", "heisenberg", "gaussian"):
        rows = data[workload]["rows"]
        assert {r["scheme"] for r in rows} == set(
            bench.QUANTUM if workload == "heisenberg" else bench.CLASSICAL)
        for row in rows:
            assert row["seconds"] == median(row["trials_s"]) > 0
            if workload == "gaussian":
                assert row["ess_per_second"] == pytest.approx(row["min_ess"] / row["seconds"])
            else:
                assert row.get("layers", row.get("force_calls")) <= row["cap"]

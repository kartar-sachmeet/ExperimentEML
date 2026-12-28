"""Reproduce the independent study without importing compiler or Torch dependencies."""

import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

path = (
    Path(__file__).resolve().parents[1]
    / "experiments/quant_rewrite_study/codex_study.py"
)
spec = importlib.util.spec_from_file_location("codex_study", path)
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


@pytest.fixture(scope="module")
def data():
    return s.study()


def test_codec():
    cutoff = 2**-16.75
    x = np.array(
        [
            [1, -0.5, 2**-15.75, -cutoff, np.nextafter(cutoff, 0), 0],
            [0] * 6,
            [-4, 2, 1, 0.5, 0, 0],
        ]
    )
    codes, peak = s.encode(x)
    np.testing.assert_array_equal(
        codes, [[1, 137, 127, 255, 0, 0], [0] * 6, [129, 9, 17, 25, 0, 0]]
    )
    np.testing.assert_array_equal(peak[:, 0], [1, 1, 4])
    x[0, 3:5] = [-(2**-15.75), 0]
    np.testing.assert_allclose(s.log8(x), x)


def test_scalar(data):
    assert set(data["scalar"]) == {
        "law_9",
        "law_17",
        "law_32",
        "proposed_law_23",
        "proposed_law_43",
    }
    for name, _, trees in s.rules():
        x, y = s.scalar_inputs(name)
        a, b = [s.scalar(t, x, y)[0] for t in trees]
        np.testing.assert_allclose(a, b, rtol=1e-11, atol=1e-12)
        for w in data["scalar"][name]["witnesses"].values():
            for t, value, error in zip(trees, w["outputs"], w["absolute_errors"]):
                actual = s.scalar(t, np.array(w["x"]), np.array(w["y"]), True)[0][
                    w["lane"]
                ]
                assert actual == pytest.approx(value)
                assert abs(actual - w["reference"]) == pytest.approx(error)
    law = data["scalar"]["law_9"]
    assert [c["gates"] for c in law["candidates"]] == [5, 1]
    assert (law["worse"], law["better"]) == (131, 581)
    before, after = law["witnesses"]["worst"]["absolute_errors"]
    assert after - before > 0.065
    before, after = law["witnesses"]["best"]["absolute_errors"]
    assert before - after > 0.24
    first, second = data["scalar"]["proposed_law_23"]["candidates"]
    assert first["gates"] > second["gates"] and first["mae"] < second["mae"]


def test_sweep(data):
    assert (
        s.PJ,
        data["energy"]["sdf_pj_per_mac"],
        data["energy"]["approx_glitch_pj_per_mac"],
    ) == (1.5319, 3.6243, 2.545)
    for task, study in data["vectors"].items():
        for case, result in study["cases"].items():
            rows = result["rows"]
            assert result["sweep"][0]["winner"] == "identity"
            if case in ("uniform", "single", "moved"):
                assert all(p["winner"] == "identity" for p in result["sweep"])
            for name, r in rows.items():
                assert r["max_float64_gap"] < 1e-11
                assert r["energy_pj"] == pytest.approx(r["gates"] * s.PJ)
                assert r["extra_pj"] == pytest.approx(s.EXTRA[name][0] * s.PJ)
                # Here depth and energy increase strictly with gates.
                dominated = any(
                    other["gates"] < r["gates"] and other["error"] <= r["error"]
                    for other in rows.values()
                )
                assert (name in result["pareto"]) == (not dominated)
            for p in result["sweep"]:
                a, b, g, d = p["weights"]
                costs = {
                    k: (a + d) * r["gates"] / 32768
                    + b * r["depth"] / 6
                    + g * r["error"]
                    for k, r in rows.items()
                }
                assert p["costs"] == pytest.approx(costs)
                assert min(costs, key=costs.get) == p["winner"] in result["pareto"]
        transfer = study["transfer"][1]
        assert transfer["frozen"] == ("center8" if task == "attention" else "smooth")
        assert transfer["oracle"] == ("mean" if task == "attention" else "identity")
        assert transfer["regret"] > (70 if task == "attention" else 0.27)


def test_spike(data):
    cases = data["vectors"]["attention"]["cases"]
    clean, sink = [
        s.evaluate("attention", "identity", *s.inputs("attention", c, s.SEED + 2), None)
        for c in ("paired", "sink")
    ]
    np.testing.assert_allclose(clean, sink, atol=1e-14)
    assert cases["paired"]["rows"]["center8"]["error"] < 0.013
    rows = cases["sink"]["rows"]
    assert rows["center8"]["error"] > 6 * rows["identity"]["error"]
    assert rows["median"]["error"] < rows["mean"]["error"] < 0.065
    assert cases["sink"]["sweep"][3]["winner"] == "median"


def test_saved_measurements(data):
    def check(actual, saved):
        if isinstance(actual, dict):
            assert actual.keys() == saved.keys()
            for k in actual:
                check(actual[k], saved[k])
        elif isinstance(actual, (tuple, list)):
            for a, b in zip(actual, saved, strict=True):
                check(a, b)
        elif isinstance(actual, float):
            assert actual == pytest.approx(saved, rel=1e-10, abs=1e-11)
        else:
            assert actual == saved

    check(data, json.loads(s.OUTPUT.read_text()))

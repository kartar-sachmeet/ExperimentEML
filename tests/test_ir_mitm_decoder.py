import json
import math
from time import perf_counter

import numpy as np
import pytest

from eml import godel, keys, tree
from eml.ir_mitm_decoder import Layer2GpuMitmDecoder, native
from experiments.run_step3_math_and_physics_decoder import CONTROLS, MATH, OUTPUT, PHYSICS, probes


@pytest.fixture(scope="module")
def data():
    rng = np.random.default_rng(321)
    train, held = probes(rng, 4), probes(rng, 6)
    return Layer2GpuMitmDecoder(*train, bank_max_cost=1), train, held


@pytest.mark.parametrize("target", [
    lambda x,y,z: np.exp(1j*x),
    lambda x,y,z: np.sqrt(x*x+y*y),
    lambda x,y,z: np.sqrt(x*z/y),
])
def test_probe_only_recovery(data, target):
    decoder, train, held = data
    result = decoder.decode(target(*train), target(*held), *held)
    assert result.solved and result.max_rel_err <= 1e-9
    assert result.ir_box_count > 0 and result.candidates_checked > 0
    assert godel.dag_godel_encode(result.dag) == result.dag_godel_id
    assert result.eml_tree_internals == tree.internal_count(result.dag)
    assert result.dagn_godel_bits == result.dag_godel_id.bit_length()
    assert result.eml_dag_size == godel.dag_size_of_tree(result.dag)


def test_reject_heldout_near_miss():
    rng = np.random.default_rng(77)
    x,y,_ = probes(rng, 5)
    hx,hy,_ = probes(rng, 4)
    decoder = Layer2GpuMitmDecoder(x,y, bank_max_cost=0)
    wrong = hx.copy()
    wrong[-1] *= 1+2e-8
    r = decoder.decode(x, wrong, hx, hy)
    assert r.candidates_checked > 0 and not r.solved and not r.impossible


@pytest.mark.parametrize("name", [*CONTROLS, math.erf])
def test_impossible_without_search(name, monkeypatch):
    d = Layer2GpuMitmDecoder([1], [2])
    monkeypatch.setattr(d, "build_bank", lambda: pytest.fail("unexpected bank access"))
    start = perf_counter()
    r = d.decode(None, None, None, None, descriptor=name)
    assert perf_counter()-start < .001
    assert not r.solved and r.impossible and r.reason and r.candidates_checked == 0
    if name == "bring_quintic_root":
        assert "CONDITIONAL" in r.reason


def test_vulkan_key_parity():
    rng = np.random.default_rng(720)
    rows = rng.normal(size=(103,7)) + 1j*rng.normal(size=(103,7))
    rows[:3] *= 1e-15
    np.testing.assert_array_equal(native.gpu_value_keys(rows, bits=34, tiny=1e-10, backend="vulkan"),
                                  keys.value_keys(rows, bits=34, tiny=1e-10))


def test_summary_integrity():
    report = json.loads(OUTPUT.read_text())
    assert report["gpu_backend_used"] == "vulkan" and "NAVI14" in report["device"]
    assert report["bank_build_ms"] > 0 and report["bank_size"] > 10
    for suite, targets in (("math", MATH), ("physics", PHYSICS)):
        records = report[suite]
        assert len(records) == len(targets) == 16
        assert {r["name"] for r in records} == set(targets)
        assert report[suite+"_solve_pct"] == 100
        for r in records:
            assert r["solved"] and not r["impossible"] and r["max_rel_err"] <= 1e-9
            assert r["ir"] and r["decode_ms"] > 0
            dag = godel.CanonicalDag.decode(int(r["dag_godel_id"],16))
            assert dag.size == r["eml_dag_size"]
            assert tree.internal_count(dag.to_tree()) == r["eml_tree_internals"]
    assert {r["name"] for r in report["controls"]} == set(CONTROLS)
    assert all(r["impossible"] and not r["candidates_checked"] and r["decode_ms"] < 1
               for r in report["controls"])
    records = report["math"] + report["physics"]
    assert report["max_eml_tree_internals"] == max(r["eml_tree_internals"] for r in records)
    assert report["max_eml_dag_size"] == max(r["eml_dag_size"] for r in records)
    assert report["mean_decode_ms"] == pytest.approx(np.mean([r["decode_ms"] for r in records]))

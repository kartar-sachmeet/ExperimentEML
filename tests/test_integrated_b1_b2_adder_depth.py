"""Local structural comparison for the two actual trainer adder implementations."""
from pathlib import Path

import pytest


@pytest.fixture(scope="module")
def depth():
    import importlib.util
    path = Path(__file__).resolve().parents[1] / "hardware/eml_training/integrated_b1_b2"
    spec = importlib.util.spec_from_file_location("adder_depth", path / "adder_depth.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not module.yosys_path():
        pytest.skip("native Yosys with ABC required")
    return module


def test_split_reduces_worst_lut_depth_and_preserves_stream(depth):
    report = depth.compare(depth.yosys_path())
    assert report["sat_checked_steps"] == [3, 4]
    mapped = report["generic_lut6"]
    # Compare against the original one-cycle mapping only on the measured build.
    if report["yosys"][1].startswith("9f75ca1f"):
        assert mapped["trainer_add1"]["levels"] < 34
        assert mapped["trainer_add1"]["luts"] <= 630
    assert all(row["luts"] > 0 for row in mapped.values())
    assert 0 < mapped["b1i_add2"]["levels"] < min(
        mapped[name]["levels"] for name in ("trainer_add1", "b1i_add_comb"))


def test_unfilled_pipeline_is_not_equivalent(depth):
    # Initial registers are unconstrained. A proof before fill must fail.
    log = depth.run(depth.yosys_path(), "prep -flatten -top trainer_add_miter; "
                    "sat -seq 2 -prove-skip 1 -prove same 1 -show-inputs")
    assert "SAT proof finished - model found: FAIL!" in log

"""Exercise the Vivado reader on real local reports from other designs."""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "experiments/aws_f2_results"


@pytest.fixture
def reader(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "hardware/eml_training/integrated_b1_b2"))
    import routed_paths
    return routed_paths


@pytest.mark.parametrize("name,design,wns", [
    ("champion_n4", "ARCH_ENSEMBLE_BARREL_SIMD_EML", 0.118),
    ("champion_n16", "ARCH_ENSEMBLE_BARREL_SIMD_EML", -0.202),
    ("axi_neon_n16", "eml_f2_axi_wrapper", -2.267),
    ("claude_lns_1c", "eml_lns_top", 0.749),
])
def test_report_identity_and_worst_setup(reader, name, design, wns):
    raw = (REPORTS / name / "vu47p_timing_summary.rpt").read_bytes()
    with pytest.raises(ValueError, match="expected eml_hbm2"):
        reader.extract(raw)
    report = reader.extract(raw, design)
    paths = report["setup_paths"]
    assert len(paths) == 10
    assert report["wns_ns"] == paths[0]["slack_ns"] == wns
    assert all(p["requirement_ns"] == 4 for p in paths)
    if name == "champion_n4":
        assert report["whs_ns"] == -0.022
        assert paths[0]["source"] == "lanes[3].math/er1_reg[12]__0/C"
        assert paths[0]["destination"] == "lanes[3].math/xm_reg[31]/D"
        assert paths[0]["primitives"]["CARRY8"] == 7
        assert (paths[0]["logic_ns"], paths[0]["route_ns"]) == (1.531, 2.182)


def test_reject_unrouted_or_incomplete_summary(reader):
    raw = (REPORTS / "champion_n4/vu47p_timing_summary.rpt").read_bytes()
    fixture = raw.replace(b"ARCH_ENSEMBLE_BARREL_SIMD_EML", reader.TOP.encode())
    assert reader.extract(fixture)["design"] == reader.TOP
    with pytest.raises(ValueError, match="not a routed"):
        reader.extract(fixture.replace(b"Routed", b"Synthesized"))
    with pytest.raises(ValueError, match="worst setup"):
        reader.extract(fixture.split(b"Slack (MET)")[0])
    with pytest.raises(ValueError, match="mismatch"):
        reader.extract(fixture.replace(b"0.118ns", b"0.119ns"))

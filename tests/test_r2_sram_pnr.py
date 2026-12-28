"""Offline physical evidence checks and optional local Icarus replay."""

import itertools
import json
import os
import subprocess
from pathlib import Path

import pytest

from hardware.r2_tile.sram_system_compare import ARTIFACT, MODE, RESULT, compare

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def result():
    return json.loads(RESULT.read_text())


def test_routed_tile(result):
    assert result["mul_macc"] == 0 and result["icg"] == 138
    assert result["routed"] and result["drc"] == 0
    assert result["connected"] == ["VDD", "VSS"]
    assert result["wire_um"] > 0 and result["vias"] > 0
    assert result["period_ns"] == 10
    assert result["slack_ns"]["max"] > 0
    assert result["sha256"]["route.spef"] != result["sha256"]["drc.rpt"]
    assert result["macro_area_um2"] == pytest.approx(152.57 * 113.4)
    macros = result["macros"]
    assert len(macros) == 16
    for b in (0, 1):
        bank = [m for m in macros if m["bank"] == b]
        assert sorted(m["slice"] for m in bank) == list(range(8))
        assert {m["orientation"] for m in bank} == {("FN", "N")[b]}
        assert len({m["x_um"] for m in bank}) == 1
        ys = sorted(m["y_um"] for m in bank)
        assert min(y - x for x, y in itertools.pairwise(ys)) > 113.4
    assert "dots=4096" in result["rtl"][0] and "dots=512" in result["rtl"][1]


def test_power_and_capacity(result):
    assert set(result["power"]) == {"issue", "overlap"}
    for phase in result["power"].values():
        assert phase["annotated"] > 500000 and not phase["unannotated"]
        assert len(phase["macro_mW"]) == 16
        for row in phase["mW"].values():
            assert sum(row[:3]) == pytest.approx(row[3], rel=2e-6)
        assert phase["mW"]["Macro"][2] == pytest.approx(16 * 0.823237)
    system = result["system"]
    assert system == compare(
        result["power"], result["cell_area_um2"], result["macro_area_um2"]
    )
    v2 = json.loads(ARTIFACT.read_text())["v2"]["system"][MODE]
    assert system["macro_equivalents"] * 4096 == v2["sram_bytes"]
    assert system["baseline_mJ_token"] == pytest.approx(18.0703, abs=5e-5)
    scenarios = system["scenarios"]
    assert scenarios["fakeram"]["full_sram_mW"] == pytest.approx(
        0.823237 * system["macro_equivalents"]
    )
    for scenario in scenarios.values():
        costs = scenario["pJ"]
        assert scenario["mJ_token"] == pytest.approx(sum(costs.values()) / 1e9)
        assert costs["dram"] == v2["pJ"]["dram"]
        assert costs["vector"] == v2["pJ"]["vector"]
        assert costs["memory_leakage"] == pytest.approx(
            scenario["full_sram_mW"] * system["elapsed_ns"]
        )
        for op in ["read", "write"]:
            key = "sram_" + op
            assert costs[key] == pytest.approx(
                v2["pJ"][key] - system["bank_accesses"][op] * 80
            )
            assert costs["bank_" + op] == pytest.approx(
                system["bank_accesses"][op] * system["bank_pJ_512b"][op]
            )


@pytest.mark.skipif(
    "R2_FIXTURES" not in os.environ, reason="set R2_FIXTURES for Docker Icarus"
)
def test_both_depths(tmp_path, result):
    from hardware.r2_tile.report import digest
    from hardware.r2_tile.sram_vectors import generate

    generate(Path(os.environ["R2_FIXTURES"]), tmp_path)
    for trace in ("issue.txt", "overlap.txt", "depth512.txt"):
        assert digest(tmp_path / trace) == result["sha256"][trace]
    subprocess.run(
        ["bash", "hardware/r2_tile/run_sram_pnr.sh", "verify"],
        env=dict(os.environ, WORK=str(tmp_path)),
        cwd=ROOT,
        check=True,
    )
    assert (tmp_path / "verify.log").read_text().splitlines() == result["rtl"]

"""Verification tests for Milestone R3-1 Unified R3 PE RTL & Post-Route Nangate45 P&R."""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from experiments.r3_complex_log8.formats import R3Tile
from hardware.r3_complex_pe.gen_vectors import (
    Int8ComplexGoldenCycleModel,
    R3GoldenCycleModel,
    generate_all_vectors,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
HW_DIR = REPO_ROOT / "hardware/r3_complex_pe"
REPORT_JSON = REPO_ROOT / "docs/research/R3_1_PE_PHYSICAL_PNR.json"
REPORT_MD = REPO_ROOT / "docs/research/R3_1_PE_PHYSICAL_PNR.md"
DOCKER_IMAGE = "ghcr.io/librelane/librelane:3.0.17"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _docker_image_available() -> bool:
    if shutil.which("docker") is None:
        return False
    res = subprocess.run(
        ["docker", "image", "inspect", DOCKER_IMAGE],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    return res.returncode == 0


def test_r3_1_report_files_and_source_sha256_integrity() -> None:
    """Verify R3-1 JSON/MD artifacts exist and match current RTL & P&R flow SHA256 digests."""
    assert REPORT_JSON.exists(), f"Missing {REPORT_JSON}"
    assert REPORT_MD.exists(), f"Missing {REPORT_MD}"

    report = json.loads(REPORT_JSON.read_text(encoding="utf-8"))
    assert report["milestone"] == "R3-1"
    assert report["epistemic_tag"] == "MEASURED_POST_ROUTE_NANGATE45"
    assert report["toolchain"]["docker_image"] == DOCKER_IMAGE

    recorded_hashes = report["toolchain"]["rtl_and_flow_sha256"]
    expected_files = {
        "pe_r3_unified.sv",
        "pe_int8_complex.sv",
        "tb_r3_pe.sv",
        "gen_vectors.py",
        "pnr.tcl",
        "run_pnr.sh",
        "collect_report.py",
    }
    assert set(recorded_hashes.keys()) == expected_files
    for fname, digest in recorded_hashes.items():
        fpath = HW_DIR / fname
        assert fpath.exists(), f"Missing hardware file {fpath}"
        assert _sha256(fpath) == digest, f"SHA256 drift for {fname}: re-run collect_report.py / run_pnr.sh"


def test_r3_1_zero_mul_zero_drc_zero_unannotated_and_fmax_signoff() -> None:
    """Verify physical signoff gates: 0 $mul/$macc on R3, 0 DRC, 0 limits, 0 unannotated pins, >=150 MHz."""
    report = json.loads(REPORT_JSON.read_text(encoding="utf-8"))
    r3 = report["designs"]["pe_r3_unified"]
    i8 = report["designs"]["pe_int8_complex"]

    # Mandatory 0 $mul / $macc on pe_r3_unified vs 4 muls on pe_int8_complex
    assert r3["inferred_mul_macc_cells"] == 0
    assert i8["inferred_mul_macc_cells"] == 4

    for design in (r3, i8):
        assert design["drc_violations"] == 0
        assert design["antenna_violations"] == {"net": 0, "pin": 0}
        assert design["electrical_limit_violations"] == []
        assert design["power_grid_connected"] == ["VDD", "VSS"]
        assert design["spef_partially_unannotated_drivers"] == 0
        assert 35.0 <= design["core_utilization_pct"] <= 55.0

        # Timing closure at 200 MHz (5.0 ns) and Fmax >= 150 MHz
        tim = design["timing"]
        assert tim["target_clock_period_ns"] == pytest.approx(5.0)
        assert tim["target_clock_freq_MHz"] == pytest.approx(200.0)
        assert tim["fmax_reg2reg_MHz"] >= 150.0
        assert tim["fmax_incl_ports_MHz"] >= 150.0
        assert tim["wns_setup_ns"] > 0.0
        assert tim["whs_hold_ns"] > 0.0
        assert tim["tns_setup_ns"] == pytest.approx(0.0)
        assert tim["tns_hold_ns"] == pytest.approx(0.0)

        # RTL and post-route gate-level simulation must both have 3 PASS traces
        assert len(design["verification"]["rtl_sim"]) == 3
        assert len(design["verification"]["post_route_gate_level_sim"]) == 3
        assert all(line.startswith("PASS ") for line in design["verification"]["rtl_sim"])
        assert all(line.startswith("PASS ") for line in design["verification"]["post_route_gate_level_sim"])

        # Power: 0 unannotated VCD pins across both Mode 1 and Mode 0 512-cycle traces
        for mode_key, expected_ops in (("mode1_complex_mac", 1), ("mode0_dual_real_mac", 2)):
            pm = design["power"][mode_key]
            assert pm["unannotated_pins"] == 0
            assert pm["annotated_pins"] > 5000
            assert pm["vcd_active_cycles"] == 512
            assert pm["ops_per_cycle"] == expected_ops

            tot = pm["groups_mW"]["Total"]
            assert math.isclose(
                tot["internal_mW"] + tot["switching_mW"], tot["dynamic_mW"], rel_tol=1e-4, abs_tol=2e-6
            )
            assert math.isclose(
                tot["dynamic_mW"] + tot["leakage_mW"], tot["total_mW"], rel_tol=1e-4, abs_tol=2e-6
            )

            epj = pm["energy_pJ_per_op"]
            scale = pm["clock_period_ns"] / float(expected_ops)
            assert epj["total_pJ"] == pytest.approx(tot["total_mW"] * scale, abs=2e-4)
            assert epj["dynamic_pJ"] == pytest.approx(tot["dynamic_mW"] * scale, abs=2e-4)
            assert epj["leakage_pJ"] == pytest.approx(tot["leakage_mW"] * scale, abs=2e-4)


def test_r3_1_derived_ratios_and_honest_kill_test_gate_evaluation() -> None:
    """Recompute every derived ratio in R3_1_PE_PHYSICAL_PNR.json and verify honest gate verdict."""
    report = json.loads(REPORT_JSON.read_text(encoding="utf-8"))
    r3 = report["designs"]["pe_r3_unified"]
    i8 = report["designs"]["pe_int8_complex"]
    cmp = report["head_to_head_comparison"]
    abl = report["synthesis_ablations_d5000ps"]
    gate = report["r3_1_kill_test_gate"]
    audit = report["r3_0_projection_audit"]

    # Area, instance, die, wirelength, via ratios
    exp_routed_ratio = i8["routed_cell_area_um2"] / r3["routed_cell_area_um2"]
    exp_mapped_ratio = i8["yosys_mapped_area_um2"] / r3["yosys_mapped_area_um2"]
    exp_leaf_ratio = (
        abl["pe_int8_complex_24b_leaf_reg_inputs_0_um2"]
        / abl["pe_r3_unified_q10_24b_leaf_reg_inputs_0_um2"]
    )
    assert cmp["routed_cell_area_ratio_int8_over_r3"] == pytest.approx(exp_routed_ratio, abs=1e-4)
    assert cmp["routed_cell_area_reduction_pct"] == pytest.approx(
        100.0 * (1.0 - 1.0 / exp_routed_ratio), abs=1e-2
    )
    assert cmp["yosys_mapped_area_ratio_int8_over_r3"] == pytest.approx(exp_mapped_ratio, abs=1e-4)
    assert cmp["leaf_pe_no_input_reg_area_ratio_int8_over_r3"] == pytest.approx(exp_leaf_ratio, abs=1e-4)
    assert cmp["die_area_ratio_at_matched_41pct_util"] == pytest.approx(
        i8["die_area_um2"] / r3["die_area_um2"], abs=1e-4
    )
    assert cmp["routed_instance_count_ratio"] == pytest.approx(
        i8["routed_component_count"] / r3["routed_component_count"], abs=1e-4
    )
    assert cmp["wirelength_ratio_int8_over_r3"] == pytest.approx(
        i8["wirelength_um"] / r3["wirelength_um"], abs=1e-4
    )
    assert cmp["via_count_ratio_int8_over_r3"] == pytest.approx(i8["vias"] / r3["vias"], abs=1e-4)

    # Energy & power ratios
    r3_m1 = r3["power"]["mode1_complex_mac"]["energy_pJ_per_op"]
    i8_m1 = i8["power"]["mode1_complex_mac"]["energy_pJ_per_op"]
    r3_m0 = r3["power"]["mode0_dual_real_mac"]["energy_pJ_per_op"]
    i8_m0 = i8["power"]["mode0_dual_real_mac"]["energy_pJ_per_op"]

    exp_m1_tot_ratio = i8_m1["total_pJ"] / r3_m1["total_pJ"]
    exp_m1_dyn_ratio = i8_m1["dynamic_pJ"] / r3_m1["dynamic_pJ"]
    exp_m1_comb_ratio = i8_m1["combinational_total_pJ"] / r3_m1["combinational_total_pJ"]
    exp_leak_ratio = i8_m1["leakage_pJ"] / r3_m1["leakage_pJ"]
    exp_m0_tot_ratio = i8_m0["total_pJ"] / r3_m0["total_pJ"]
    exp_m0_dyn_ratio = i8_m0["dynamic_pJ"] / r3_m0["dynamic_pJ"]

    assert cmp["mode1_complex_mac_total_energy_ratio_int8_over_r3"] == pytest.approx(
        exp_m1_tot_ratio, abs=2e-4
    )
    assert cmp["mode1_complex_mac_dynamic_energy_ratio_int8_over_r3"] == pytest.approx(
        exp_m1_dyn_ratio, abs=2e-4
    )
    assert cmp["mode1_complex_mac_combinational_energy_ratio_int8_over_r3"] == pytest.approx(
        exp_m1_comb_ratio, abs=2e-4
    )
    assert cmp["leakage_power_ratio_int8_over_r3"] == pytest.approx(exp_leak_ratio, abs=2e-4)
    assert cmp["mode0_real_mac_total_energy_ratio_int8_over_r3"] == pytest.approx(
        exp_m0_tot_ratio, abs=2e-4
    )
    assert cmp["mode0_real_mac_dynamic_energy_ratio_int8_over_r3"] == pytest.approx(
        exp_m0_dyn_ratio, abs=2e-4
    )

    # Operand-isolation check: Mode 0 must reduce R3 combinational power vs Mode 1
    assert cmp["r3_mode0_logtrig33_isolation_comb_power_reduction_pct"] > 15.0

    # Honest kill-test gate check (TRUST_BOUNDARY.md):
    # R3 genuinely beats INT8x2 (> 1.3x area and energy), but < 2.0x must NOT be reported as PASS!
    assert exp_routed_ratio > 1.30
    assert exp_m1_tot_ratio > 1.30
    if exp_routed_ratio < 2.0 or exp_m1_tot_ratio < 2.0:
        assert audit["projection_2x_falsified"] is True
        assert gate["strict_2x_hard_gate_verdict"] == "STOP"
        assert gate["verdict"] in ("CONDITIONAL", "STOP")
        assert gate["checks"]["routed_area_ge_2_0x"] == (exp_routed_ratio >= 2.0)
        assert gate["checks"]["routed_energy_ge_2_0x"] == (exp_m1_tot_ratio >= 2.0)


@pytest.mark.parametrize("frac_bits", [10, 14])
def test_golden_cycle_models_match_r3tile_formats_py(frac_bits: int) -> None:
    """Verify cycle-accurate Python golden models match R3Tile (formats.py) and NumPy int64."""
    tile = R3Tile(acc_frac_bits=frac_bits, lut_arch="decomposed_logtrig")
    r3_m = R3GoldenCycleModel(frac_bits=frac_bits, reg_inputs=False)
    r3_m.step(1, 0, 0, 0, 0, 0, 0)

    # Mode 1 dot product of 16 complex pairs without max-shift
    rng = np.random.default_rng(100 + frac_bits)
    ua = rng.integers(0, 256, size=16, dtype=np.int32)
    ta = rng.integers(0, 256, size=16, dtype=np.int32)
    ub = rng.integers(0, 256, size=16, dtype=np.int32)
    tb = rng.integers(0, 256, size=16, dtype=np.int32)

    nz = (ua > 0) & (ub > 0)
    k = np.where(nz, ua + ub - 2, 0)
    th = np.where(nz, (ta + tb) & 0xFF, 0)
    ref_re, ref_im = tile.lut.decode_polar_terms(k, th, nz, subdiv=16)

    for idx in range(16):
        a16 = (int(ua[idx]) << 8) | int(ta[idx])
        b16 = (int(ub[idx]) << 8) | int(tb[idx])
        got_re, got_im, _, _ = r3_m.step(0, int(idx == 0), 1, 1, 0, a16, b16)

    mask = (1 << (24 if frac_bits == 10 else 32)) - 1
    assert got_re == (int(np.sum(ref_re)) & mask)
    assert got_im == (int(np.sum(ref_im)) & mask)

    # INT8x2 cycle model check
    acc_bits = 24 if frac_bits == 10 else 32
    i8_m = Int8ComplexGoldenCycleModel(acc_bits=acc_bits, reg_inputs=False)
    i8_m.step(1, 0, 0, 0, 0, 0, 0)
    ar = rng.integers(-128, 128, size=16, dtype=np.int64)
    ai = rng.integers(-128, 128, size=16, dtype=np.int64)
    br = rng.integers(-128, 128, size=16, dtype=np.int64)
    bi = rng.integers(-128, 128, size=16, dtype=np.int64)
    for idx in range(16):
        a16 = ((int(ar[idx]) & 0xFF) << 8) | (int(ai[idx]) & 0xFF)
        b16 = ((int(br[idx]) & 0xFF) << 8) | (int(bi[idx]) & 0xFF)
        got_i8_re, got_i8_im = i8_m.step(0, int(idx == 0), 1, 1, 0, a16, b16)
    exp_i8_re = int(np.sum(ar * br - ai * bi)) & mask
    exp_i8_im = int(np.sum(ar * bi + ai * br)) & mask
    assert got_i8_re == exp_i8_re
    assert got_i8_im == exp_i8_im


def test_rtl_bit_exact_simulation_and_zero_mul_yosys_gate(tmp_path: Path) -> None:
    """Run live RTL bit-exact verification (Q10 & Q14) + Yosys 0-$mul/$macc check locally or via Docker."""
    vec_q10 = tmp_path / "vec_q10"
    vec_q14 = tmp_path / "vec_q14"
    counts_q10 = generate_all_vectors(vec_q10, frac_bits=10)
    counts_q14 = generate_all_vectors(vec_q14, frac_bits=14)
    assert counts_q10["r3_verify_cycles"] > 1500
    assert counts_q14["mode1_vcd_active_cycles"] == 512

    has_local_iverilog = shutil.which("iverilog") is not None and shutil.which("vvp") is not None
    has_docker = _docker_image_available()
    if not (has_local_iverilog or has_docker):
        pytest.skip("Neither local iverilog nor ghcr.io/librelane/librelane:3.0.17 Docker is available")

    if has_local_iverilog:
        subprocess.run(
            [
                "iverilog",
                "-g2012",
                "-DFRAC_BITS=10",
                "-s",
                "tb_r3_pe",
                "-o",
                str(tmp_path / "sim_r3_q10"),
                str(HW_DIR / "pe_r3_unified.sv"),
                str(HW_DIR / "tb_r3_pe.sv"),
            ],
            check=True,
        )
        out = subprocess.check_output(
            ["vvp", str(tmp_path / "sim_r3_q10"), f"+vec={vec_q10 / 'r3_verify.vec'}"],
            text=True,
        )
        assert "PASS vec=" in out
    else:
        script = (
            "set -euo pipefail\n"
            "iverilog -g2012 -DFRAC_BITS=10 -s tb_r3_pe -o /work/sim_r3_q10 "
            "/repo/hardware/r3_complex_pe/pe_r3_unified.sv /repo/hardware/r3_complex_pe/tb_r3_pe.sv\n"
            "vvp /work/sim_r3_q10 +vec=/work/vec_q10/r3_verify.vec\n"
            "vvp /work/sim_r3_q10 +vec=/work/vec_q10/r3_mode1.vec\n"
            "vvp /work/sim_r3_q10 +vec=/work/vec_q10/r3_mode0.vec\n"
            "iverilog -g2012 -DFRAC_BITS=14 -s tb_r3_pe -o /work/sim_r3_q14 "
            "/repo/hardware/r3_complex_pe/pe_r3_unified.sv /repo/hardware/r3_complex_pe/tb_r3_pe.sv\n"
            "vvp /work/sim_r3_q14 +vec=/work/vec_q14/r3_verify.vec\n"
            "iverilog -g2012 -DDUT_INT8 -DFRAC_BITS=10 -s tb_r3_pe -o /work/sim_int8 "
            "/repo/hardware/r3_complex_pe/pe_int8_complex.sv /repo/hardware/r3_complex_pe/tb_r3_pe.sv\n"
            "vvp /work/sim_int8 +vec=/work/vec_q10/int8_verify.vec\n"
            "yosys -q -p 'read_verilog -sv /repo/hardware/r3_complex_pe/pe_r3_unified.sv; "
            "hierarchy -check -top pe_r3_unified; proc; opt; check -assert; "
            "select -assert-none t:$mul t:$macc'\n"
        )
        out = subprocess.check_output(
            [
                "docker",
                "run",
                "--rm",
                "--network",
                "none",
                "-v",
                f"{REPO_ROOT}:/repo:ro",
                "-v",
                f"{tmp_path}:/work",
                "--entrypoint",
                "bash",
                DOCKER_IMAGE,
                "-c",
                script,
            ],
            text=True,
        )
        assert out.count("PASS vec=") == 5

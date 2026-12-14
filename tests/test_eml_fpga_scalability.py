"""Round-2 (claude-1) FPGA audit, formal Gate-0 proof and scalability roofline.

Fast: reads the committed artifacts and recomputes the cheap parts. Regenerate the artifacts with
    .venv/bin/python hardware/eml_fpga/formal/r2_witnesses.py
    .venv/bin/python hardware/eml_fpga/formal/run_formal.py
    .venv/bin/python hardware/eml_fpga/scalability_model.py --emit
"""
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
FPGA = ROOT / "hardware" / "eml_fpga"
FORMAL = FPGA / "formal"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SM = _load("eml_fpga_scalability_model", FPGA / "scalability_model.py")
W = _load("eml_fpga_r2_witnesses", FORMAL / "r2_witnesses.py")


@pytest.fixture(scope="module")
def roof():
    return SM.roofline()


@pytest.fixture(scope="module")
def wit():
    return json.loads((FORMAL / "r2_witnesses.json").read_text())


@pytest.fixture(scope="module")
def formal():
    return json.loads((FORMAL / "formal_summary.json").read_text())


# ------------------------------------------------------------------ roofline
def test_every_row_has_an_allowed_grade(roof):
    assert roof["rows"]
    for r in roof["rows"]:
        assert r["grade"] in SM.ALLOWED_GRADES
        assert r["GEML_s"] > 0


def test_measured_rows_match_their_sources(roof):
    by = {r["name"]: r for r in roof["rows"]}
    assert by["RunPod RTX 4090 CUDA NVRTC fp32 SFU, 1080p"]["GEML_s"] == pytest.approx(27.93, abs=0.01)
    assert by["AMD Radeon Navi14 native fp32 SFU tiled"]["GEML_s"] == pytest.approx(4.983, abs=0.001)
    assert by["RunPod RTX 4090 CUDA NVRTC fp32 SFU, 1080p"]["GEML_s_per_usd_hr"] == pytest.approx(27.93 / 0.89, rel=1e-3)
    gpt = by["ECP5-85F GPT 1 core @ routed Fmax (8 contexts)"]
    assert gpt["MHz"] == pytest.approx(44.23, abs=0.01) and gpt["grade"] == "MEASURED_EDA_PNR_AND_CXXRTL"
    neon = by["ECP5-85F Neon 8 lanes, peak"]
    assert neon["GEML_s"] == pytest.approx(0.2702, abs=1e-4)
    sustained = by["ECP5-85F Neon 8 lanes, sustained rtx (G+7L barriers)"]["GEML_s"]
    assert sustained == pytest.approx(0.207, abs=1e-3)


def test_power_is_never_graded_measured_unless_metered(roof):
    for r in roof["rows"]:
        if r["power_grade"].startswith("MEASURED"):
            assert "Navi14" in r["name"]          # the only metered wattage in the repo (GPU PPT sensor)


def test_vu47p_slr_budgets_and_shell():
    d = SM.VU47P
    assert d["RAMB18_per_SLR"] * 3 == 4032 and d["URAM288_per_SLR"] * 3 == 960
    assert abs(d["LUT6_per_SLR"] * 3 - 1.304e6) < 1e3 and d["DSP48E2_used"] == 0
    b = SM.slr_budgets()
    assert b[0]["RAMB18"] < b[2]["RAMB18"] and b[1]["LUT"] < b[2]["LUT"]   # shell eats SLR0/SLR1 only
    assert d["PCIe_gen4_x16_GB_s_per_direction"] == pytest.approx(31.5, abs=0.1)


def test_f2_lane_counts_respect_every_resource(roof):
    for row in roof["f2_designs"]:
        per = row["per_lane"]
        for slr, b in zip(row["vu47p_lanes"]["per_SLR"], SM.slr_budgets()):
            n = slr["lanes"]
            assert n * per["LUT"] <= b["LUT"] + 1e-6
            assert n * per["RAMB18"] <= b["RAMB18"] + 1e-6
            assert n * per["URAM288"] <= b["URAM"] + 1e-6


def test_arithmetic_intensity_and_no_memory_wall(roof):
    ai = roof["arithmetic_intensity"]
    assert ai["prompt_36B"]["EML_gates_per_byte"] == pytest.approx(509.6, abs=0.1)
    for k in ("prompt_36B", "origin_dir_6xfp32_in_4xfp32_out_40B"):      # scene resident on the card
        assert ai[k]["HBM2_headroom"] > 1000
        assert ai[k]["PCIe_gen4_x16_per_direction_headroom"] > 100
    worst = ai["all_49_inputs_4_outputs_fp32_212B"]                      # every input streamed per ray
    assert 100 < worst["HBM2_headroom"] < 1000 and worst["PCIe_gen4_x16_per_direction_headroom"] > 10


def test_asic_energy_bookkeeping():
    for a in SM.asic_rows():
        assert a["GEML_J"] == pytest.approx(1000.0 / a["pJ_per_EML_gate_incl_leakage"], rel=1e-9)
        assert a["lanes_per_25mm2_chiplet"] > 0


def test_fp32_rows_are_never_called_trap_free(roof):
    for r in roof["rows"]:
        if r["precision_class"] == "fp64":
            assert r["rtx_spurious_traps_per_ray"] == 0
        elif r["tier"] in (4, 5):
            assert r["rtx_spurious_traps_per_ray"] not in (0, None) or "jepa" in r["name"]


# ------------------------------------------------------------------ CA-1
def test_ca1_reproduces_gpt_witness_values_in_fp64(wit):
    c = wit["CA-1_rtx_sign_flip"]
    assert c["fp64_reproduces_gpt_witness_fp64_rhs"]
    assert c["smallest_fp64_ln_argument"] == pytest.approx(2.0**-45, rel=1e-12)
    assert min(c["smallest_true_ln_arguments_mp60"]) > 0


def test_ca1_no_format_below_33_bits_is_trap_free(wit):
    c = wit["CA-1_rtx_sign_flip"]
    assert c["spurious_traps_at"]["gpt_20bit_ideal_rne"] > 0
    assert c["spurious_traps_at"]["p27_rne"] > 0 and c["spurious_traps_at"]["p32_rne"] > 0   # 27-32 bits is not enough
    assert c["min_bits_zero_spurious_traps"]["float_rne_p_explicit"] == 33
    assert c["min_bits_zero_spurious_traps"]["lns_frac_bits"] == 33
    assert c["bits_needed_at_worst_producer_alone"] == 33


def test_ca1_rounding_model_is_exact_at_full_precision():
    x = np.array([1.0, math.pi, -2.5e-9, 7.0e12])
    assert np.array_equal(W.rnd_float(x, 52, "rne"), x)
    assert abs(W.rnd_float(np.array([1 + 2**-21]), 20, "rne")[0] - 1.0) == 0.0


# ------------------------------------------------------------------ CA-3
def test_ca3_neon_interpolation_worst_case_reproduced_on_the_spot():
    lw = W.load_words("log2_lut.hex")
    m = np.array([622591], dtype=np.int64)                 # index 75, rem 8191
    rtl = W.interp_rtl(lw, m)[0]
    exact = math.log2(1 + 622591 / 2**23) * 2**23
    assert abs(rtl - exact) > 250                          # > 250 ulp of 2^-23


def test_ca3_fix_reduces_error(wit):
    c = wit["CA-3_neon_csd_interpolation"]
    for k in ("log2_1p", "exp2_m1"):
        assert c[k]["rtl_max_abs_err_ulp23"] > 250
        assert c[k]["fixes"]["csd7_free_shifts_0_15"]["max_abs_err_ulp23"] < 8
        assert c[k]["decomposition_ulp23"]["chord_sag_exact_slope_max"] < 2
    a = c["rtx_attribution"]
    assert a["model_with_rtl_csd3_tables"]["max_abs_err"] == pytest.approx(3.734e-4, rel=0.15)


# ------------------------------------------------------------------ CA-4
def test_ca4_barrier_model_matches_cxxrtl_and_barrel_removes_bubbles():
    for name, prog in W.FIX.items():
        r = W.barrel_cycles(prog, 8, 8)
        assert r["bubbles"] == 0
        assert W.barrel_cycles(prog, 1, 8)["bubbles"] > 0
    rows = W.ca4_barrier()
    for name in ("jepa_dim4", "transformer_s3", "rtx_spheres5"):
        assert rows[name]["model_matches_measured"]
    assert rows["transformer_s3"]["bubble_fraction_measured"] == pytest.approx(0.599, abs=1e-3)


# ------------------------------------------------------------------ formal
def test_formal_theorems_pass_and_mutants_are_killed(formal):
    assert formal["gate0_pipeline_prove"]["status"] == "PASS"
    assert formal["reachability_cover"]["status"] == "PASS"
    assert any("successful proof by k-induction" in l for l in formal["gate0_pipeline_prove"]["log_excerpt"])
    assert all(m["status"] == "FAIL" for m in formal["mutation_tests"].values())
    assert formal["all_pass"]


def test_formal_trees_exhaustive_and_multiplier_free(formal):
    t = formal["tree_exhaustive_cxxrtl"]
    assert t["exp_tree_inputs_checked"] == 2 * 93032664 + 1 and t["exp_tree_mismatches"] == 0
    assert t["ln_tree_inputs_checked"] == 2**28 and t["ln_tree_mismatches"] == 0
    assert t["exp_tree_monotonicity_violations"] == 0
    cells = formal["synthesis_cell_counts"]
    assert cells["zero_multipliers"]
    assert cells["ecp5"].get("MULT18X18D", 0) == 0 and cells["xcup"].get("DSP48E2", 0) == 0


def test_overflow_threshold_is_128_ln2():
    k = round(math.log2(math.e) * 2**20)
    x_ov = -(-(2**47) // k)
    assert x_ov == 93032665
    # log2(e) is quantised to 2^-20 (relative 1e-7), which moves the threshold by 2.4e-5 = 25 Q.20 LSB
    assert x_ov / 2**20 == pytest.approx(128 * math.log(2), abs=3e-5)
    src = (FORMAL / "eml_gate0_formal.v").read_text()
    assert "32'sd93032665" in src and "-32'sd93032665" in src


def test_rtl_has_no_star_outside_formal_blocks():
    import re
    src = (FORMAL / "eml_gate0_formal.v").read_text()
    body = re.sub(r"`ifdef FORMAL.*?`endif", "", src, flags=re.S)
    code = "\n".join(line.split("//")[0] for line in body.splitlines())
    assert "*" not in code.replace("(*", "").replace("*)", "")


# ------------------------------------------------------------------ debate record
def test_debate_record_complete():
    d = json.loads((FPGA / "debate" / "round2_claude_audit_and_scalability.json").read_text())
    assert d["round"] == 2 and d["auditor_model_family"] == "claude"
    assert [c["id"] for c in d["counterarguments"]] == ["CA-1", "CA-2", "CA-3", "CA-4"]
    assert d["formal_gate0"]["gate0_pipeline_prove"]["status"] == "PASS"
    tiers = {r["tier"] for r in d["scalability_roofline"]["rows"]}
    assert tiers == {1, 2, 3, 4, 5, 6}

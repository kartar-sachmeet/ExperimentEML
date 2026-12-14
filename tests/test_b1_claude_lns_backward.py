"""B1 (Claude, round 1): signed-LNS forward + tape + reverse-adjoint EML core and
shift-only AdamW. Checks the golden model, the RTL invariants, bit-exact CXXRTL
agreement and the recorded synthesis / training artifacts."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
B1 = ROOT / "hardware/eml_training/b1_claude_lns_backward"
sys.path.insert(0, str(B1))

import lns_oracle as O  # noqa: E402
import workload as WL  # noqa: E402

PY = str(ROOT / ".venv/bin/python")


def _json(name):
    return json.loads((B1 / name).read_text())


def test_rtl_has_no_multiply_divide_operators():
    r = subprocess.run([PY, str(B1 / "invariants.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_tables_exact_at_one():
    assert int(O.flog2(np.array([O.f36_from_float(1.0)]))[0][0]) == 0
    assert O.f36_to_float(O.fexp2(np.array([0]))[0])[0] == 1.0


def test_primitive_accuracy():
    rng = np.random.default_rng(0)
    x = np.exp(rng.uniform(-30, 30, 4000))
    w = np.array([O.f36_from_float(v) for v in x])
    L, _, _ = O.flog2(w)
    assert np.max(np.abs(L / 2**24 - np.log2(O.f36_to_float(w)))) < 8e-8
    Lr = rng.integers(-100 << 24, 100 << 24, 4000)
    e, _, _ = O.fexp2(Lr)
    assert np.max(np.abs(O.f36_to_float(e) / np.exp2(Lr / 2**24) - 1)) < 3e-8


def test_backward_cell_is_log_domain_exact_to_1e7():
    rng = np.random.default_rng(1)
    xs, ys, gs = rng.uniform(-4, 4, 3000), rng.uniform(0.01, 40, 3000), rng.normal(size=3000)
    X = np.array([O.f36_from_float(v) for v in xs])
    Y = np.array([O.f36_from_float(v) for v in ys])
    G = np.array([O.f36_from_float(v) for v in gs])
    _, Le, Ly, g0, _ = O.eml_fwd(X, Y)
    dl, dr, _ = O.eml_bwd(G, Le, Ly, g0)
    xv, yv, gv = O.f36_to_float(X), O.f36_to_float(Y), O.f36_to_float(G)
    assert np.max(np.abs(O.f36_to_float(dl) / (gv * np.exp(xv)) - 1)) < 1e-7
    assert np.max(np.abs(O.f36_to_float(dr) / (-gv / yv) - 1)) < 1e-7


def test_gate0_and_zero_adjoint_clamp():
    one = O.f36_from_float(1.0)
    for y in (0.0, -2.0):
        z, Le, Ly, g0, _ = O.eml_fwd(np.array([one]), np.array([O.f36_from_float(y) if y else 0]))
        assert bool(g0[0]) and np.isfinite(O.f36_to_float(z)[0])
        dl, dr, _ = O.eml_bwd(np.array([one]), Le, Ly, g0)
        assert int(dr[0]) == 0 and O.f36_to_float(dl)[0] == pytest.approx(math.e, rel=1e-7)
    dl, dr, _ = O.eml_bwd(np.array([0]), np.array([0]), np.array([0]), np.array([False]))
    assert int(dl[0]) == 0 and int(dr[0]) == 0


def test_compiler_layout():
    P = WL.make_problem()
    c = P["comp"]
    assert len(c["gates"]) >= 64 and P["nw"] >= 16
    assert c["nslots"] <= 340
    for word in c["prog"]:
        d = O.decode(word)
        assert d["op"] == O.OP_SEED or d["left"] != d["right"]


def test_golden_gradient_matches_fp64_autograd():
    P = WL.make_problem()
    m, hist = WL.golden_train(P, 1)
    lv, g = WL.torch_loss_grad(P, O.f36_to_float(hist[0]["W_before"]))
    hg = O.f36_to_float(hist[0]["G"])
    assert np.linalg.norm(hg - g) / np.linalg.norm(g) < 1e-5
    assert np.max(np.abs(O.f36_to_float(hist[0]["loss_words"]) - lv) / np.abs(lv)) < 1e-4


def test_primitives_bit_exact_in_cxxrtl():
    r = subprocess.run(["bash", str(B1 / "build.sh"), "prim"], cwd=str(ROOT), capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stdout + r.stderr
    res = _json("prim_test/prim_check.json")
    assert res["vectors"] >= 60000
    assert all(v == 0 for k, v in res.items() if k != "vectors")


@pytest.fixture(scope="module")
def bench():
    b = B1 / "train_bench"
    if not b.exists():
        r = subprocess.run(["bash", str(B1 / "build.sh"), "sim"], cwd=str(ROOT), capture_output=True, text=True, timeout=1800)
        assert r.returncode == 0, r.stderr
    return b


def test_cxxrtl_training_steps_bit_exact(bench, tmp_path):
    out = tmp_path / "r.json"
    r = subprocess.run([PY, str(B1 / "run_b1.py"), "--steps", "3", "--out", str(out)], cwd=str(B1),
                       capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stderr
    res = json.loads(out.read_text())
    assert all(v == 0 for v in res["bit_exact"]["word_mismatches"].values())
    assert res["cycles"]["fwd"] == res["cycles"]["bwd"]


def test_cxxrtl_stress_bit_exact(bench):
    r = subprocess.run([PY, str(B1 / "stress_fb.py")], cwd=str(B1), capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stdout[-2000:]
    res = _json("stress_result.json")
    assert res["all_pass"]
    flags = {k.rsplit("_", 1)[0]: (v["fwd_flags_rtl"], v["bwd_flags_rtl"]) for k, v in res.items() if k != "all_pass"}
    assert flags["clean"] == (0, 0) and flags["gate0only"] == (1, 5) and flags["ovfonly"] == (2, 10)


def test_recorded_40_step_training_run():
    res = _json("train_result.json")
    assert res["bit_exact"]["steps"] >= 25
    assert all(v == 0 for v in res["bit_exact"]["word_mismatches"].values())
    t = res["training"]
    assert t["loss_ratio_first_over_step25"] > 5.0 and t["monotone_decreasing"] and t["flags_last"] == 0
    f = res["fp64"]
    assert f["max_grad_normwise_rel_err"] < 1e-4
    assert f["max_grad_rel_err_significant"] < 1e-4
    assert f["max_batch_loss_rel_err"] < 1e-4
    w = res["workload"]
    assert w["gates"] >= 64 and w["trainable_weights"] >= 16


def test_synthesis_zero_multiplier_blocks():
    x = _json("synth/xcup_l1.json")["design"]["num_cells_by_type"]
    assert x.get("DSP48E2", 0) == 0
    assert x.get("URAM288", 0) == 24
    e = _json("synth/ecp5_stat.json")["design"]["num_cells_by_type"]
    assert e.get("MULT18X18D", 0) == 0 and e.get("ALU54B", 0) == 0
    route = _json("synth/ecp5_route.json")
    assert any(v["achieved"] > 0 for v in route["fmax"].values())

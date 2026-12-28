"""Arithmetic and evidence checks for the 16-term v2 array."""
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess

import numpy as np
import pytest

from hardware.r1_tile.v2_fixture import generate

ROOT = Path(__file__).resolve().parents[1]
RTL = ROOT/"hardware/r1_tile"
CUTS = [112, 96, 88, 80, 72, 64, 56]


def test_cutoff_avx2():
    torch = pytest.importorskip("torch")
    if not shutil.which("g++") or not Path("/proc/cpuinfo").exists() or "avx2" not in Path("/proc/cpuinfo").read_text():
        pytest.skip("requires AVX2 and g++")
    from hardware.r1_tile.cutoff import Counter, q
    counter = Counter()
    # Every byte pair occurs once per column. Include both zero signs.
    a = np.arange(256, dtype=np.int32)
    x = torch.from_numpy(np.repeat(a[:,None], 32, axis=1).astype(np.uint8))
    w = q.pack_weights(x, "Log8")
    k = (a[:,None] & 127) + (a & 127) - 2
    valid = ((a[:,None] & 127) != 0) & ((a & 127) != 0)
    coeff = np.rint(16384 * 2.**(-(k%8)/8)).astype(int)
    mag = coeff >> (k.clip(min=0)//8)
    sign = np.where((a[:,None]^a) & 128, -1, 1)
    for cut in CUTS:
        counter.reset(cut)
        got = counter(x, w, "Log8").numpy()
        keep = valid & (k <= cut)
        np.testing.assert_array_equal(got, keep*mag*sign*32)
        assert counter.skipped == 32*np.count_nonzero(~keep)
        assert counter.total == 32*65536


@pytest.mark.skipif(not shutil.which("iverilog"), reason="requires Icarus")
def test_v2_rtl(tmp_path):
    def run(*args, cwd=tmp_path):
        return subprocess.check_output(args, cwd=cwd, text=True)
    run("iverilog", "-g2012", "-s", "pe_v2_tb", "-o", "pairs", RTL/"pe_v2.sv", RTL/"pe_v2_tb.sv")
    assert "PASS 65536" in run("vvp", "pairs")
    tb = (RTL/"array_tb.sv").read_text().replace("r1_array #(.FORMAT(FORMAT))", "r1_array_v2")
    (tmp_path/"tb.sv").write_text(tb)
    run("iverilog", "-g2012", "-s", "array_tb", "-o", "sim", RTL/"pe_v2.sv", RTL/"array_v2.sv", "tb.sv")
    rows = np.random.default_rng(713).uniform(-0.01, 0.01, (544,16)).astype(np.float32)
    rows[:3] = [[1]*16, [-1]*16, [0]*16]
    rows[32:35] = [[1]*16, [1/256]*16, [0]*16]
    np.save(tmp_path/"197.npy", rows)
    generate(tmp_path, "v2", 0, 80)
    for trace in ("uniform", "real"):
        assert "rows_checked=16384" in run("vvp", tmp_path/"sim", cwd=tmp_path/"v2"/trace)


def test_sweep():
    data = json.loads((ROOT/"docs/research/R1_ARRAY_V2_LOG_NATIVE.json").read_text())
    assert set(data["models"]) == {"197", "225", "97"}
    for name, model in data["models"].items():
        assert model["projections"] == int(name)
        assert model["targets"] == sum(len(ids)-1 for ids in model["ids"]) == 256
        tag = {"197": "FULL", "225": "SMOLLM2", "97": "PYTHIA"}[name]
        published = (ROOT/f"docs/research/R1_Q14_{tag}.json").read_text()
        assert model["checkpoint"] in published
        for seq in model["ids"]:
            ids = np.asarray(seq, dtype="<i4")
            if tag == "FULL":
                assert ids[0] == 151643
                ids[0] = 151646  # Original study used tokenizer BOS.
            assert hashlib.sha256(ids.tobytes()).hexdigest() in published
        runs = model["runs"]
        assert [r["cut"] for r in runs] == [None, *CUTS]
        assert runs[0]["nll"] == runs[1]["nll"]
        for row in runs:
            assert row["total"] == runs[0]["total"] > 0
            assert 0 <= row["fraction"] == row["gated"]/row["total"] <= 1
            assert math.isclose(row["ppl"], math.exp(row["nll"]))


def test_matched_activity():
    data = json.loads((ROOT/"docs/research/R1_ARRAY_V2_LOG_NATIVE.json").read_text())
    arrays = data["arrays"]
    assert set(arrays) == {"v2", "log8", "int8", "bf16"}
    for trace in ("uniform", "real"):
        for design in arrays.values():
            assert design["area_um2"] > 0
            r = design[trace]
            assert r["annotated"] > 800000 and r["unannotated"] == 0
            assert math.isclose(sum(r["mW"][:3]), r["mW"][3], rel_tol=1e-6)
            assert math.isclose(r["pJ_dot"], r["mW"][3]*785*5/8192)
        for key in ("weights.hex", "vectors.hex"):
            assert arrays["log8"][trace]["sha256"][key] == arrays["v2"][trace]["sha256"][key]
    original = json.loads((RTL/"array_activity.json").read_text())
    original["bf16"] = json.loads((ROOT/"docs/research/R1_ARRAY_ACTIVITY_BF16.json").read_text())
    for mode, study in original.items():
        for key in ("weights.hex", "vectors.hex", "golden.hex"):
            assert study["sha256"][key] == arrays[mode]["uniform"]["sha256"][key]
    assert data["trace_gated"]["real"]["80"] == 41434
    assert data["trace_gated"]["uniform"]["80"] == 6096
    assert data["tile_products"] == 131072
    assert data["liberty"] == "8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1"

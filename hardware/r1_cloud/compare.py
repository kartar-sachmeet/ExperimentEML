"""Check the archived board and GPU measurements and the weight traffic bounds."""
import json
import math
import re
import statistics
from pathlib import Path


BASE = Path(__file__).resolve().parents[2]
DOC = BASE / "docs/research"


def compare():
    gpu = json.loads((DOC / "r1_runpod.json").read_text())
    assert gpu["sha256"] == json.loads((DOC / "r1_system.json").read_text())["checkpoint"]
    assert gpu["parameters"] == 1777088000 and gpu["batch"] == 1
    assert gpu["dtype"] == "bfloat16" and gpu["gpu"] == "NVIDIA GeForce RTX 4090"
    assert gpu["training"]["input"] == [[151646, 692, 151649]]
    assert gpu["lm_head_changes"] > 0 and gpu["tokens_match"]
    for key, count in [("two_decisions", 15), ("full_step", 7)]:
        row = gpu[key]
        assert len(row["samples_ms"]) == len(row["outputs"]) == count
        assert all(math.isfinite(x) and x > 0 for x in row["samples_ms"])
        assert statistics.median(row["samples_ms"]) == row["median_ms"]
    assert all(math.isfinite(x) and x >= 0 for x in gpu["full_step"]["outputs"])
    plan = json.loads((DOC / "r1_f2_plan.json").read_text())
    assert plan["expected_tokens"] == [692, 151649]
    assert gpu["two_decisions"]["outputs"] == [[plan["expected_tokens"]]] * 15
    assert plan["weight_beats"] == 169027168
    rtl = BASE / "hardware/r1_f2"
    assert ".BUFGCE_DIVIDE(3)" in (rtl / "crossing.sv").read_text()
    assert "assign valid = phase==DATA && m_rvalid && !rst ? 6'b1<<index : 0;" in (
        rtl / "bridge.sv").read_text()
    bounds = {}
    for name in ("div3", "ref", "half"):
        folder = DOC / "r1_shell" / name
        info = dict(line.split() for line in (folder / "core.txt").read_text().splitlines())
        tick_ns = float(info["Period_ns"])
        assert tick_ns > 0 and info["R1_DSPs"] == "0"
        ms = plan["weight_beats"] * tick_ns / 1e6
        bounds[name] = dict(period_ns=tick_ns, weight_floor_ms=ms,
                            min_ratio=ms / gpu["two_decisions"]["median_ms"],
                            setup_hold_pass=min(float(info[k]) for k in ("setup", "hold")) >= 0)
    raw = (DOC / "r1_shell/half/board.txt").read_text()
    samples = []
    for name in ("first", "second", "third"):
        block = raw.split(f"=== {name}.status\n")[1].split("===")[0]
        regs = {int(addr, 16): int(value, 16)
                for addr, value, decimal in (line.split() for line in block.splitlines())
                if int(value, 16) == int(decimal)}
        assert regs[0x51c] == 0x52313634
        assert [regs[0x504], regs[0x508]] == plan["expected_tokens"]
        assert regs[0x514] + (regs[0x518] << 32) == plan["weight_beats"]
        status = regs[0x500]
        assert status in (0x2f, 0xaf)
        cycles = regs[0x50c] + (regs[0x510] << 32)
        assert cycles >= plan["weight_beats"]
        samples.append(dict(cycles=cycles, status=hex(status), control_pass=status == 0x2f,
                            core_ms=cycles * bounds["half"]["period_ns"] / 1e6))
    upload, verify, elapsed = map(float, re.findall(
        r"upload_ms ([0-9.]+) verify_ms ([0-9.]+) launch_to_done_ms ([0-9.]+)", raw)[0])
    assert elapsed >= samples[-1]["core_ms"] and upload > 0 and verify > 0
    board = dict(core_samples=samples, median_core_ms=statistics.median(
        r["core_ms"] for r in samples), third_upload_ms=upload, third_verify_ms=verify,
        third_launch_to_done_ms=elapsed, wall_ratio=elapsed / gpu["two_decisions"]["median_ms"])
    return dict(board=board, gpu_inference_ms=gpu["two_decisions"]["median_ms"],
                gpu_full_step_ms=gpu["full_step"]["median_ms"], bounds=bounds)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    print(json.dumps(compare(), indent=2))

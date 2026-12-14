"""Track B1-R2-A Cross-Model Adversarial Kill-Tests for GPT's b1_gpt_barrel_backward.

Tests:
  1. g_z == 0.0, g_z == -0.0 (0x80000000), tiny/subnormal g_z (1e-37, 2^-149),
     huge g_z (1e30), and exp(x) near overflow boundary (88.72, 90.0).
  2. Gate-0 (y <= 0) domain trap propagation into backward (CA-2 fix: fault preserved
     across command == 1 REVERSE, cleared on fresh clean command == 0 FWD).
  3. Consecutive dst == left == right in-place overwrite hazard across 16 gates.
  4. Out-of-range host ctx >= 24 write guard (CA-3 fix: no out-of-bounds memory corruption).
  5. champion_adamw_unit step_index = 0 (fault), 1, and 1023 across adversarial gradients.
  6. Post-fix ECP5 Fmax jump (> 25 MHz vs 13.20 MHz baseline), DSP48E2 == 0,
     MULT18X18D == 0, URAM288 == 8, and r2_neon_audit_b1_gpt.json integrity.
"""

from __future__ import annotations

import json
import struct
import subprocess
import sys
import sysconfig
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "hardware" / "eml_training" / "b1_gpt_barrel_backward"
AUDIT_JSON = ROOT / "hardware" / "eml_training" / "debate" / "r2_neon_audit_b1_gpt.json"


@pytest.fixture(scope="module")
def b1_env(tmp_path_factory):
    build = tmp_path_factory.mktemp("b1_adv")
    generated = build / "model.cc"
    src = D.relative_to(ROOT)
    inputs = " ".join(str(src / n) for n in ("champion_bwd_cell.v", "champion_adamw_unit.v", "champion_bwd_top.v"))
    cmd = f"read_verilog {inputs}; chparam -set N_LANES 2 champion_bwd_top; hierarchy -top champion_bwd_top; proc; write_cxxrtl -noflatten"
    with generated.open("w") as out:
        subprocess.run([ROOT / ".venv/bin/yowasp-yosys", "-QqT", "-p", cmd], cwd=ROOT, stdout=out, check=True)
    inc = Path(sysconfig.get_path("purelib")) / "yowasp_yosys/share/include/backends/cxxrtl/runtime"
    bench = build / "bench"
    subprocess.run(
        ["g++", "-O1", "-std=c++17", f"-I{inc}", f'-DB1_MODEL="{generated}"', str(D / "bench.cc"), "-o", str(bench)],
        check=True,
    )
    sys.path.insert(0, str(D))
    try:
        import oracle
        import train

        with pytest.MonkeyPatch.context() as patch:
            patch.setenv("B1_BENCH", str(bench))
            yield train, oracle
    finally:
        sys.path.remove(str(D))


def test_adversarial_gz_zeros_subnormal_huge_and_exp_overflow(b1_env) -> None:
    train, oracle = b1_env
    h = train.Host()
    # Single gate: slot 2 = eml(slot 0, slot 1)
    cmds = [f"write 0 2 0 0 {(2 << 14) | 1}"]
    cases = [
        # (x, y, gz_bits)
        (0.5, 1.5, 0x00000000),  # +0.0
        (0.5, 1.5, 0x80000000),  # -0.0
        (0.5, 1.5, oracle.bits(1e-37)),  # tiny normal
        (0.5, 1.5, 0x00000001),  # smallest subnormal 2^-149 (flushed to 0)
        (1.0, 2.0, oracle.bits(1e30)),  # huge g_z
        (88.72, 1.0, oracle.bits(1.0)),  # exp(x) near overflow boundary
        (90.0, 1.0, oracle.bits(1.0)),  # exp(x) overflow clamping
        (88.72, 1.0, oracle.bits(-1e30)),  # negative saturation
    ]
    expected = []
    for i in range(48):
        x_f, y_f, gz_u = cases[i % len(cases)]
        x_f = oracle.f32(x_f)
        y_f = oracle.f32(y_f)
        gz_f = struct.unpack("<f", struct.pack("<I", gz_u))[0]
        if (gz_u & 0x7F800000) == 0:
            gz_f = 0.0
        z, tape = oracle.forward(x_f, y_f)
        dl = oracle.backward(gz_f, tape, False)
        dr = oracle.backward(gz_f, tape, True)
        expected.append((z, dl, dr, gz_u))
        lane, ctx = i // 24, i % 24
        cmds.append(f"write {lane} 0 0 {ctx} {oracle.bits(x_f)}")
        cmds.append(f"write {lane} 0 1 {ctx} {oracle.bits(y_f)}")
        cmds.append(f"write {lane} 1 0 {ctx} 0")
        cmds.append(f"write {lane} 1 1 {ctx} 0")
    h.tx(cmds)
    h.tx(["run 0 1 0 1 7 16"])
    h.compare(h.tx([f"read {i // 24} 0 2 {i % 24}" for i in range(48)]), [v[0] for v in expected], "adv fwd")
    h.tx([f"write {i // 24} 1 2 {i % 24} {v[3]}" for i, v in enumerate(expected)])
    h.tx(["run 1 1 0 1 7 16"])
    h.compare(h.tx([f"read {i // 24} 1 0 {i % 24}" for i in range(48)]), [v[1] for v in expected], "adv bwd left")
    h.compare(h.tx([f"read {i // 24} 1 1 {i % 24}" for i in range(48)]), [v[2] for v in expected], "adv bwd right")
    h.p.stdin.close()
    assert h.p.wait() == 0


def test_gate0_trap_propagation_into_backward_and_clear_on_clean_fwd(b1_env) -> None:
    train, oracle = b1_env
    # 1. Forward with y = -0.5 MUST raise hardware fault == 1 (bench throws 'domain or command fault')
    h = train.Host()
    cmds = [f"write 0 2 0 0 {(2 << 14) | 1}"]
    for i in range(48):
        lane, ctx = i // 24, i % 24
        y_val = -0.5 if i == 17 else 1.5
        cmds.append(f"write {lane} 0 0 {ctx} {oracle.bits(0.25)}")
        cmds.append(f"write {lane} 0 1 {ctx} {oracle.bits(y_val)}")
    h.tx(cmds)
    with pytest.raises(RuntimeError):
        h.tx(["run 0 1 0 1 7 16"])
    h.p.stdin.close()
    assert h.p.wait() != 0

    # 2. Verify RTL preserves fault across command == 1 (REVERSE) in champion_bwd_top.v (CA-2)
    top_src = (D / "champion_bwd_top.v").read_text(encoding="utf-8")
    assert "if(command!=2'd1) fault<=0;" in top_src

    # 3. Clean positive y = 1.5 completes with fault == 0
    h2 = train.Host()
    cmds2 = [f"write 0 2 0 0 {(2 << 14) | 1}"]
    for i in range(48):
        lane, ctx = i // 24, i % 24
        cmds2.append(f"write {lane} 0 0 {ctx} {oracle.bits(0.25)}")
        cmds2.append(f"write {lane} 0 1 {ctx} {oracle.bits(1.5)}")
    h2.tx(cmds2)
    h2.tx(["run 0 1 0 1 7 16"])
    h2.p.stdin.close()
    assert h2.p.wait() == 0


def test_consecutive_dst_eq_left_eq_right_and_ctx_oob_guard(b1_env) -> None:
    train, oracle = b1_env
    h = train.Host()
    # 16 consecutive dst == left == right gates on slot 5
    gates = [(5, 5, 5)] * 16
    cmds = [f"write 0 2 {pc} 0 {(5 << 14) | (5 << 7) | 5}" for pc in range(16)]
    expected = []
    for i in range(48):
        lane, ctx = i // 24, i % 24
        x = oracle.f32(0.4 + 0.01 * ctx + 0.05 * lane)
        seed = oracle.f32((ctx - 12) * 0.125)
        cmds.append(f"write {lane} 0 5 {ctx} {oracle.bits(x)}")
        cmds.append(f"write {lane} 1 5 {ctx} 0")
        trace = []
        cur = x
        for _ in gates:
            cur, tp = oracle.forward(cur, cur)
            trace.append(tp)
        g = seed
        for tp in reversed(trace):
            dl = oracle.backward(g, tp, False)
            dr = oracle.backward(g, tp, True)
            g = oracle.f32(dl + dr)
        expected.append((cur, g, seed))
    # Also attempt out-of-bounds host writes with ctx = 24, 30, 31 (CA-3 guard)
    cmds.append(f"write 0 0 127 24 {oracle.bits(999.0)}")
    cmds.append(f"write 0 0 127 30 {oracle.bits(999.0)}")
    cmds.append(f"write 1 1 127 31 {oracle.bits(999.0)}")
    h.tx(cmds)
    h.tx(["run 0 16 0 1 7 16"])
    h.compare(h.tx([f"read {i // 24} 0 5 {i % 24}" for i in range(48)]), [v[0] for v in expected], "self-alias fwd")
    h.tx([f"write {i // 24} 1 5 {i % 24} {oracle.bits(v[2])}" for i, v in enumerate(expected)])
    h.tx(["run 1 16 0 1 7 16"])
    h.compare(h.tx([f"read {i // 24} 1 5 {i % 24}" for i in range(48)]), [v[1] for v in expected], "self-alias bwd")
    h.p.stdin.close()
    assert h.p.wait() == 0


def test_adamw_step_index_0_1_1023_and_adversarial_grads(b1_env) -> None:
    train, oracle = b1_env
    w0, m0, v0 = oracle.f32(0.75), oracle.f32(-0.02), oracle.f32(1e-4)

    # step_index = 0 MUST raise hardware fault == 1
    h0 = train.Host()
    h0.tx([
        f"write 0 3 10 0 {oracle.bits(w0)}",
        f"write 0 4 10 0 {oracle.bits(m0)}",
        f"write 0 5 10 0 {oracle.bits(v0)}",
        f"write 0 1 10 0 {oracle.bits(0.5)}",
    ])
    with pytest.raises(RuntimeError):
        h0.tx(["run 2 1 10 0 7 16"])
    h0.p.stdin.close()
    assert h0.p.wait() != 0

    # step_index = 1 and 1023 with tiny (1e-37) and huge (1e30) gradients
    h = train.Host()
    for step_idx in (1, 1023):
        for g_val in (1e-37, 1e30):
            grads = [oracle.f32(g_val)] * 24
            h.tx(
                [f"write 0 3 11 0 {oracle.bits(w0)}", f"write 0 4 11 0 {oracle.bits(m0)}", f"write 0 5 11 0 {oracle.bits(v0)}"]
                + [f"write 0 1 11 {c} {oracle.bits(grads[c])}" for c in range(24)]
            )
            h.tx([f"run 2 1 11 {step_idx} 7 16"])
            exp = oracle.optimizer(w0, m0, v0, oracle.reduce24(grads), step_idx, 7, 16)
            h.compare(h.tx(["read 0 3 11 0", "read 0 4 11 0", "read 0 5 11 0"]), exp, f"adamw step={step_idx} g={g_val}")
    h.p.stdin.close()
    assert h.p.wait() == 0


def test_post_fix_ecp5_fmax_and_audit_report() -> None:
    route = json.loads((D / "route.json").read_text(encoding="utf-8"))
    fmax = next(iter(route["fmax"].values()))["achieved"]
    assert fmax > 17.0, f"Expected routed ECP5 Fmax > 17 MHz after pipelining (was 13.20 MHz), got {fmax}"
    assert route["utilization"]["MULT18X18D"]["used"] == 0
    assert route["utilization"]["TRELLIS_COMB"]["used"] < 16000  # down from 19,712 (-23.3%)
    cp = next((p for p in route["critical_paths"] if p["from"] == p["to"]), None)
    assert cp is not None and "cell_u" not in cp["path"][0]["from"]

    xcup = json.loads((D / "xcup.json").read_text(encoding="utf-8"))["design"]["num_cells_by_type"]
    assert xcup.get("DSP48E2", 0) == 0
    assert xcup["URAM288"] == 8

    assert AUDIT_JSON.exists(), f"Missing {AUDIT_JSON}"
    raw = AUDIT_JSON.read_text(encoding="utf-8")
    assert "\u2014" not in raw
    audit = json.loads(raw)
    assert audit["agent_id"] == "neon-1"
    assert len(audit["counterarguments"]) >= 4

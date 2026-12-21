"""Public pilot regression checks, independent of frozen study machinery."""
import json
from pathlib import Path
import subprocess
import sys

import flint
import pytest

import pilot

HERE = Path(__file__).resolve().parent


@pytest.mark.parametrize("limit,status,label", [
    ("5e-4", 0, "pass"), ("0.00045", 1, "fail"), ("0.000475", 2, "unresolved")
])
def test_shell_gate(limit, status, label):
    run = subprocess.run([sys.executable, str(HERE / "pilot.py"), "--numeric-only",
                          "--case", "gelu", "--budget", limit], capture_output=True, text=True)
    report = json.loads(run.stdout)
    assert run.returncode == report["exit"] == status
    assert "timing_ns_per_batch" not in report
    check, = report["numeric"]["gelu"]["checks"]
    assert check["verdict"] == label
    assert ("counterexample" in check) == (status == 1)


def test_replay_public_report():
    report = json.loads((HERE / "pilot_report.json").read_text())
    assert report["exit"] == 1
    assert report["sha256"] == pilot.SOURCE_SHA
    for name, limits in pilot.BUDGETS.items():
        record = report["numeric"][name]
        assert pilot.verify(name, limits) == record
        for check in record["checks"]:
            if check["verdict"] != "fail":
                continue
            point = check["counterexample"]
            assert -6 <= point["x"] <= 6
            with flint.ctx.workprec(512):
                x = flint.arb(point["x"])
                if name == "gelu":
                    target = x * (1 + (x / flint.arb(2).sqrt()).erf()) / 2
                    candidate = x * (1 + ((2 / flint.arb.pi()).sqrt() *
                                           (x + 44715 * x**3 / 1000000)).tanh()) / 2
                else:
                    target = x.exp() / (1 + x.exp())
                    candidate = min(1, max(0, (x + 3) / 6))
                error = abs(target - candidate)
                lo, hi = point["abs_error"]
                assert flint.arb(check["budget"]) < flint.arb(lo) <= error <= flint.arb(hi)
        for stats in report["timing_ns_per_batch"][name].values():
            assert len(stats["raw"]) == 10
            assert 0 < min(stats["raw"]) <= stats["median"] <= max(stats["raw"])


def test_fail_closed():
    assert pilot.gate(["pass", "unresolved"]) == 2
    assert pilot.gate(["unresolved", "fail"]) == 1
    assert pilot.decide("x", [], None, "1")["verdict"] == "unresolved"
    for value in ("-1", "inf", "NaN", "bad"):
        with pytest.raises(SystemExit) as exc:
            pilot.main(["--case", "gelu", "--budget", value])
        assert exc.value.code == 2

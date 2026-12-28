import json
from pathlib import Path
import shutil
import subprocess

import pytest

import audit_customer_kernel as audit


@pytest.fixture
def run(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("brief.md").write_text("private example")
    Path("base.py").write_text("def kernel(x): return x")
    shutil.copy(audit.__file__, tmp_path)

    def invoke(code, status, *options, budget="0", name="new kernel.py"):
        Path(name).write_text(code)
        argv = ["--brief", "brief.md", "--baseline", "base.py", "--candidate", name,
                "--domain", "-1", "1", "--points", "5", "--rounds", "4",
                "--budget", budget, "--out", "bundle", *options]
        assert audit.main(argv) == status
        cert = json.loads(Path("bundle/certificate.json").read_text())
        verdict = ["GO", "NO-GO", "UNRESOLVED"][status]
        assert cert["verdict"] == verdict
        report = Path("bundle/report.md").read_text()
        assert verdict in report and "| CPU batch |" in report
        assert "private example" not in report
        assert len(cert["sha256"]) == 3
        return cert, Path("bundle/kernel-audit.yml").read_text()
    return invoke


def test_ci_live_replay(run):
    cert, yaml = run("def kernel(x): return x", 0)
    for row in cert["timing_ns"].values():
        assert len(row["raw"]) == 4 and row["minimum"] <= row["median"] <= row["maximum"]
    command = json.loads(next(line.split("run: ")[1] for line in yaml.splitlines() if "run: " in line))
    assert subprocess.run(["bash", "-c", command]).returncode == 0
    Path("new kernel.py").write_text("def kernel(x): return x*x")
    assert subprocess.run(["bash", "-c", command]).returncode == 1
    assert json.loads(Path("audit-results/certificate.json").read_text())["worst"]["x"] == -1


def test_c99_decimal_boundary(run):
    code = "double kernel(double x) { return x + 0.125; }"
    run(code, 0, name="new.c", budget="0.125")
    cert, _ = run(code, 1, name="new.c", budget="0.124999999999999999999")
    assert cert["worst"]["absolute_error_exact"] == "1/8"


def test_torch(run):
    pytest.importorskip("torch")
    cert, yaml = run("def kernel(x): return x.clone()", 0, "--candidate-kind", "torch")
    assert "torch" in cert["candidate"] and "install torch" in yaml
    run("def kernel(x): return x.sum()", 2, "--candidate-kind", "torch")


@pytest.mark.parametrize("code,budget", [
    ("def kernel(x): return float('nan')", "1"),
    ("def kernel(x): return x", "inf"),
    ("def kernel(x): return x", "-1"),
    ("def kernel(x): return 1/x", "0"),
    ("other = 42", "0"),
])
def test_fail_closed(run, code, budget):
    cert, _ = run(code, 2, budget=budget)
    assert cert["error"] and "timing_ns" not in cert


def test_wrong_c_abi_is_unresolved(run):
    run("float kernel(float x) { return x; }", 2, name="new.c")

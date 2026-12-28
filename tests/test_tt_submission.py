"""Standalone TT submission checks. Live tests require the local LibreLane image."""

import io
import json
import random
import runpy
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from hardware.r1_chip import host, host_reuse
from hardware.tt_r1_log8_reuse.host import protocol

ROOT = Path(__file__).resolve().parents[1]
TT = ROOT / "hardware/tt_r1_log8_reuse"


def test_template():
    info = yaml.safe_load((TT / "info.yaml").read_text())
    project = info["project"]
    assert info["yaml_version"] == 6
    assert project["tiles"] == "1x1"
    assert project["clock_hz"] == 25_000_000
    assert project["top_module"] == "tt_um_r1_log8_reuse"
    assert set(info["pinout"]) == {
        f"{p}[{i}]" for p in ("ui", "uo", "uio") for i in range(8)
    }
    assert all(info["pinout"].values())
    assert json.loads((TT / "src/config.json").read_text())["CLOCK_PERIOD"] == 40
    originals = [
        ROOT / "hardware/r1_local/pe.sv",
        ROOT / "hardware/r1_chip/tt_um_r1_log8_reuse.sv",
    ]
    assert project["source_files"] == [p.name for p in originals]
    for path in originals:
        assert (TT / "src" / path.name).read_bytes() == path.read_bytes()


def test_pin_trace_and_tails():
    rng = random.Random(713)
    banks = [rng.randbytes(8) for _ in range(3)]
    xs = [rng.randbytes(4) for _ in range(5)]
    matrices = [[b[:4], b[4:]] for b in banks]
    cycles = host_reuse.encode_batch(matrices, xs)
    trace = list(protocol.transactions(banks, [xs] * 3))
    assert trace == [(c.ui_in, c.uio_in, c.rst_n) for c in cycles]
    with protocol.Driver() as d:
        assert list(d.exchange(trace)) == host_reuse.reference(cycles)
        assert d.run(banks, [xs] * 3) == host_reuse.decode_batch(
            cycles, host_reuse.reference(cycles)
        )
        weights = [rng.randbytes(17) for _ in range(5)]
        x = rng.randbytes(17)
        assert (
            d.project(weights, x)
            == protocol.oracle(weights, x)
            == [host.dot_oracle(0, x, row, exact_len=17) for row in weights]
        )
        with pytest.raises(ValueError):
            d.run(banks, [[b"bad"]] * 3)


def test_usb_bridge(monkeypatch):
    """Exercise both sides of the ASCII wire protocol with fake TT pins."""
    events = []
    reg = lambda: SimpleNamespace(value=0)
    project = SimpleNamespace(enable=lambda: True)
    board = SimpleNamespace(
        shuttle=SimpleNamespace(tt_um_r1_log8_reuse=project),
        pins=SimpleNamespace(project_clk_driven_by_RP2=lambda enabled: None),
        clock_project_stop=lambda: None,
        reset_project=lambda reset: events.append(reset),
        ui_in=reg(),
        uio_in=reg(),
        uio_oe_pico=reg(),
        uo_out=reg(),
    )

    def clock(high):
        if high:
            events.append((board.ui_in.value, board.uio_in.value))
            board.uo_out.value = board.ui_in.value

    board.clk = clock
    monkeypatch.setitem(
        sys.modules,
        "ttboard.mode",
        SimpleNamespace(RPMode=SimpleNamespace(ASIC_RP_CONTROL=1)),
    )
    serve = runpy.run_path(str(TT / "host/rp2040_bridge.py"))["serve"]

    class USB:
        def write(self, request):
            output = io.StringIO()
            with monkeypatch.context() as m:
                m.setattr(sys, "stdin", io.StringIO(request.decode()))
                m.setattr(sys, "stdout", output)
                serve(board)
            self.reply = output.getvalue().encode()

        def readline(self):
            return self.reply

        def close(self):
            pass

        def reset_input_buffer(self):
            pass

    monkeypatch.setitem(
        sys.modules, "serial", SimpleNamespace(Serial=lambda *a, **kw: USB())
    )
    with protocol.Driver("rp2040", "mock") as d:
        assert d.exchange([(0, 0, 0), (255, 3, 1), (12, 0x84, 1)]) == bytes(
            [0, 255, 12]
        )
    assert events == [True, (0, 0), False, (255, 3), (12, 0x84)]
    assert board.uio_oe_pico.value == 0


def test_standalone(tmp_path):
    dest = tmp_path / "tt"
    export = [TT / "scripts/export_tt_repo.sh", dest]
    subprocess.run(export, check=True)
    assert subprocess.run(export, check=False).returncode != 0
    assert (dest / ".github/workflows/gds.yaml").exists()
    assert not (dest / "test/sim_build").exists()
    for name, args, expected in [
        ("run_tiny_llm", [], "bit-exact logits=64 tokens=[6, 4, 1, 2]"),
        ("verify_deepseek_slice", ["--fixture"], "cycles=2084 differing_bits=0"),
    ]:
        output = subprocess.check_output(
            [sys.executable, f"host/{name}.py", *args], cwd=dest, text=True, timeout=90
        )
        assert expected in output

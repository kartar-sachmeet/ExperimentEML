"""Verilated command sequencing with backpressure, cache isolation and argmax."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest
import torch

from experiments.eml_lm_scaling.r1_control import Controller


@pytest.fixture(scope="module")
def lib(tmp_path_factory):
    if os.environ.get("R1_CONTROL_SO"):
        return Path(os.environ["R1_CONTROL_SO"])
    if not shutil.which("verilator"):
        pytest.skip("Verilator required")
    out = tmp_path_factory.mktemp("control")
    subprocess.run(["hardware/r1_control/build.sh", out], check=True)
    return out / "control.so"


@pytest.mark.parametrize(
    "prompt,steps", [(0, 1), (1, 0), (9, 1), (8, 2), (65535, 65535)]
)
def test_invalid(lib, prompt, steps):
    with pytest.raises(ValueError, match="control fault"):
        Controller(lib, prompt, steps).command()


def test_execution_failure(lib):
    ctrl = Controller(lib, 1, 1)
    ctrl.ack(fail=True)
    with pytest.raises(ValueError, match="control fault"):
        ctrl.command()


@pytest.mark.parametrize("prompt,steps,period", [(1, 1, 0), (5, 4, 3), (8, 1, 7)])
def test_control(lib, prompt, steps, period):
    ctrl = Controller(lib, prompt, steps, period)

    def expect(op, layer=0):
        actual, meta = ctrl.command()
        assert actual == op and meta[:4] == (layer, step, length, batch)
        return meta

    def execute(op, layer=0):
        meta = expect(op, layer)
        ctrl.ack()
        return meta

    token = 0
    for step in range(steps):
        length = prompt + step
        batch = prompt if step == 0 else 1
        assert execute(1)[6] == token
        for layer in range(28):
            for op in range(2, 8):
                execute(op, layer)
            words = torch.arange(length * 512) + layer * 10000
            expect(8, layer)
            ctrl.ack(words[-batch * 512 :])
            expect(9, layer)
            fetched = torch.empty_like(words)
            ctrl.ack(fetched)
            assert torch.equal(words, fetched)
            for pos in range(length - batch, length):
                for head in range(12):
                    assert execute(10, layer)[4:6] == (head, pos)
            for op in range(11, 19):
                execute(op, layer)
        execute(19, 27)
        execute(20, 27)
        expect(21, 27)
        logits = torch.full((151936,), -(1 << 63))
        token = [151935, 0, 45678, 1][step]
        logits[token] = -1
        logits[-1] = -1
        ctrl.ack(logits)
        assert execute(22, 27)[6] == token
    done, meta = ctrl.command()
    assert done == 0 and bool(meta[-1]) == bool(period)

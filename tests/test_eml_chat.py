import json
from pathlib import Path

import pytest
import torch

from experiments.eml_lm_scaling.eml_chat import FrozenProjection, prepare
from experiments.eml_lm_scaling.models import LogMuP_Sinh2


def test_freeze_only_for_eval():
    model = torch.nn.Sequential(LogMuP_Sinh2(16, 8))
    with pytest.raises(ValueError):
        prepare(model)
    model.eval()
    with torch.no_grad():
        model[0].weights.reshape(-1)[:2] = torch.tensor([-20.0, 20.0])
        x = torch.randn(2, 9, 16)
        y = model(x)
        prepare(model)
        assert isinstance(model[0], FrozenProjection)
        assert torch.equal(model(x), y)
        assert torch.equal(prepare(model)(x), y)


def test_greeting_report():
    report = json.loads(
        (
            Path(__file__).resolve().parents[1] / "docs/research/eml_chat.json"
        ).read_text()
    )
    first, second = report["original"], report["prepared"]
    assert first["prompt"] == second["prompt"] == report["qwen"]["prompt"] == "hi"
    assert (
        first["checkpoint"] == second["checkpoint"] == report["benchmark"]["checkpoint"]
    )
    assert first["assistant_reply"] == second["assistant_reply"]
    assert first["stopped_on_end_token"] and second["stopped_on_end_token"]
    for field in ("prompt_ids", "generated_ids"):
        assert report["qwen"][field] == report["dense"][field]

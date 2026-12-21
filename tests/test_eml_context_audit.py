import json

import numpy as np
import pytest
import torch

from experiments.eml_lm_scaling.assistant_and_100m_campaign import (
    generate_assistant_reply, load_corpus_npz,
)
from experiments.eml_lm_scaling.context_audit import audit


class Recorder(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.windows = []

    def forward(self, x):
        self.windows.append(bytes(x[0].tolist()))
        out = torch.zeros(1, x.shape[1], 256)
        out[:, :, ord("A")] = 1
        return out


def test_long_prompt_and_explicit_legacy_window():
    model = Recorder()
    prompt = "first fact " + "界" * 180
    result = generate_assistant_reply(model, prompt, max_new_bytes=2)
    assert result["prefix_bytes_evicted"] == 0
    assert result["context_window_bytes"] == 2048
    prefix = model.windows[0]
    assert prompt.encode() in prefix and model.windows[1] == prefix + b"A"
    short = generate_assistant_reply(model, prompt, context_window=256, max_new_bytes=2)
    assert short["prefix_bytes_evicted"] == len(prefix) + 1 - 256
    assert model.windows[-1] == (prefix + b"A")[-256:]
    with pytest.raises(ValueError):
        generate_assistant_reply(model, prompt, context_window=0)


def test_pack_length_must_match_requested_and_physical_width(tmp_path):
    path = tmp_path / "corpus.npz"
    for width in (129, 128):
        np.savez(path, manifest_json=json.dumps({"context": 128}),
                 **{f"frames_{s}": np.zeros((2, width), dtype=np.uint8) for s in ("test", "val", "train")})
        with pytest.raises(ValueError, match="requested context"):
            load_corpus_npz(path, expected_context=512)
        if width == 129:
            assert load_corpus_npz(path, expected_context=128).manifest["context"] == 128
        else:
            with pytest.raises(ValueError, match="frame width"):
                load_corpus_npz(path)


def test_historical_audit_counts_and_scope():
    report = audit()
    assert report["binding_probe"]["max_before_second_digit"] < 256
    train = report["generated_dialogues"]["train"]
    assert train["over_257_bytes"] == train["over_257_by_category"]["architecture_qa"] == 259

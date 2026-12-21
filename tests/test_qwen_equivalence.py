import json
from pathlib import Path

import torch

from experiments.eml_lm_scaling.qwen_audit import primitives
from experiments.eml_lm_scaling.qwen_equivalence import PAIRS, SHA, Dot, pack, signed


def test_prefix_isolation():
    texts = [[1, 2, 3, 4], [1, 2, 8, 4], [1, 2], [1, 2, 3, 4]]
    ids, pos, mask, ends = pack(texts)
    assert len(ids) == 6
    for seq, end in zip(texts, ends, strict=True):
        assert ids[mask[end].isfinite()].tolist() == seq
        assert int(pos[end]) == len(seq) - 1
    assert ends[0] == ends[-1]


def test_magnitudes_and_zeros(tmp_path):
    x = torch.tensor(
        [[1.0, -2.0, 0.0, 3.5], [0.0, 0.0, 0.0, 0.0], [-0.2, 0.3, 0.1, -0.4]],
        dtype=torch.double,
    )
    w = torch.tensor(
        [[0.0, 2.0, -3.0, -1.0], [-1.0, 0.0, 0.0, 1.0]], dtype=torch.double
    )
    dot = Dot(tmp_path, 1)
    torch.testing.assert_close(dot(x, w), x @ w.T, atol=1e-13, rtol=0)
    torch.testing.assert_close(signed(x, x), x * x, atol=1e-13, rtol=0)
    assert dot.terms == 24
    dot.capture(x, w)
    assert dot.samples[0][-1].prod() == (x[:, None, :] * w[None, :, :]).abs().max()


def test_primitives():
    assert max(primitives()["errors"].values()) < 1e-12


def test_saved_comparison():
    root = Path(__file__).resolve().parents[1] / "docs/research"
    result = json.loads((root / "qwen_equivalence.json").read_text())
    assert result["sha256"] == SHA
    assert result["layers"] == 24
    assert result["dense_eml"]["max_abs"] < 1e-8
    assert result["lane"]["projections"] == 24 * 7 + 1
    assert len(result["results"]) == len(PAIRS)
    for row, (name, _, _, answers) in zip(result["results"], PAIRS, strict=True):
        assert row["name"] == name and row["target"] == list(answers)
        assert row["hf"] == row["dense"] == row["eml"]
    seq = json.loads((root / "qwen_sequences.json").read_text())
    assert all(score["disagree"] == 0 for score in seq["scores"].values())
    assert seq["steps"] > len(seq["results"])
    for row in seq["results"]:
        assert row["hf"] == row["dense"] == row["eml"]
        assert row["hf_eos"] and row["dense_eos"] and row["eml_eos"]
    assert result["lane"]["direct"]["saturated"] > 0
    assert result["lane"]["rescaled"]["saturated"] == 0

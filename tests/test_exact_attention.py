import math

import pytest
import torch

from experiments.eml_lm_scaling.attention_parity import audit, circuit_head
from experiments.eml_lm_scaling.models import (
    LogMuP_ExactAttention_LM,
    LogMuP_PureEML_LM,
    Shape,
    eml_center,
)


def test_attention_math():
    report = audit()
    example = report["example"]
    assert example["relative_gap"] == pytest.approx(0.14615789280878533)
    for key in ("corrected", "circuit"):
        assert example[key] == pytest.approx(0.8175744761936437, abs=1e-12)
    assert report["signed_masked_circuit"]["max_abs_error"] < 1e-11
    assert max(report["torch_max_abs_error"].values()) < 1e-11


@torch.no_grad()
def test_model_passes_raw_context_to_output_projection():
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(42)
        model = LogMuP_ExactAttention_LM(Shape(8, 16, 1, 2)).double()
    block = model.blocks[0]
    ids = torch.tensor([[17, 29]])
    captured = []
    handle = block.o.register_forward_pre_hook(lambda _, args: captured.append(args[0]))
    try:
        model(ids)
    finally:
        handle.remove()
    z = eml_center(model.embedding(ids))
    bias = torch.tensor([[0.0, -torch.inf], [-math.log(2), 0.0]], dtype=z.dtype)
    for head in range(2):
        cols = slice(4 * head, 4 * head + 4)
        qkv = [p(z)[0, :, cols] for p in (block.q, block.k, block.v)]
        expected, _ = circuit_head(*qkv, bias)
        torch.testing.assert_close(
            captured[0][0, :, cols], expected, atol=1e-11, rtol=0
        )


def test_strict_checkpoint_separation():
    shape = Shape(8, 16, 1, 2)
    old = LogMuP_PureEML_LM(shape)
    new = LogMuP_ExactAttention_LM(shape)
    for a, b in ((old, new), (new, old)):
        with pytest.raises(RuntimeError, match="raw_qkv_sdpa_v1"):
            a.load_state_dict(b.state_dict())

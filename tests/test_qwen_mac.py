"""Bit-level tests for the HBM MAC reference without checkpoint files."""

import pytest
import torch

from experiments.eml_lm_scaling.qwen_integer import UNIT
from experiments.eml_lm_scaling.qwen_mac import mac_codes, mac_dot


def test_mac_codes_bit_boundaries():
    values = [0, 1, -1, 2**63 - 1]
    for n in range(1, 63):
        values.extend([2**n - 1, -(2**n), 2**n + 1, -(2**n - 1)])
    x = torch.tensor(values).reshape(4, -1).T
    expected = []
    for v in values:
        ea = abs(v).bit_length()
        ma = (abs(v) << 26) >> ea
        expected.append(((v == 0) << 33) | ((v < 0) << 32) | (ea << 26) | ma)
    codes = mac_codes(x)
    assert codes.dtype == torch.int64
    assert torch.equal(codes, torch.tensor(expected).reshape(4, -1).T)


def test_mac_codes_invalid_inputs():
    with pytest.raises(TypeError):
        mac_codes(torch.tensor([1.0]))
    with pytest.raises(OverflowError):
        mac_codes(torch.tensor([-(2**63)]))


def test_signs_zero_and_weight_mantissa():
    codes = mac_codes(torch.tensor([-UNIT, UNIT, 0, UNIT]))
    one = 33 << 7
    negative = 1 << 13
    weights = torch.tensor([[negative | one | 64, negative | one, one, negative | 127]])
    assert mac_dot(codes, weights, torch.tensor([0])).item() == UNIT // 2


@pytest.mark.parametrize("depth,base", [(896, 49), (4864, 46)])
def test_per_row_term_rounding(depth, base):
    # At fraction 24 the extra activation bit is exactly half a unit.
    x = torch.zeros(depth, dtype=torch.int64)
    x[0] = UNIT + 128
    weights = torch.zeros((3, depth), dtype=torch.int64)
    weights[:, 0] = 33 << 7
    weights[1, 0] |= 1 << 13
    peaks = torch.tensor([base - 24, base - 24, base - 25]) << 18
    assert mac_dot(mac_codes(x), weights, peaks).tolist() == [
        UNIT + 256,
        -UNIT - 256,
        UNIT + 128,
    ]


def test_round_after_accumulation_and_cancellation():
    codes = mac_codes(torch.tensor([UNIT // 2, -UNIT // 4]))
    tiny = 1 << 7
    weights = torch.tensor([[tiny, 0], [tiny | (1 << 13), 0], [tiny, tiny]])
    peaks = torch.full((3,), -32 << 18)
    assert mac_dot(codes, weights, peaks).tolist() == [1, -1, 0]

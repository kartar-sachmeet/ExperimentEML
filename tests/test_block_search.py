import pytest
import torch

from experiments.eml_lm_scaling.block_search import BlockIndex


def check(index, keys, q, k=32):
    ids, stats = index.search(q, k)
    expected = torch.argsort(keys.double() @ q.double(), descending=True, stable=True)[
        :k
    ]
    assert ids.dtype == torch.long and ids.ndim == 1 and ids.device.type == "cpu"
    assert torch.equal(ids, expected)
    assert 0 <= stats["keys_scored"] <= len(keys)
    assert stats["blocks_scored"] >= stats["leaves_scored"]
    return stats


@pytest.mark.parametrize(
    "n,b", [(0, 128), (1, 128), (17, 1), (65, 7), (255, 19), (513, 128)]
)
def test_exact_reusable(n, b):
    g = torch.Generator().manual_seed(17)
    x = torch.randn(24, n, generator=g).T
    index = BlockIndex(x, b)
    for k in (0, 1, 32, n + 1):
        check(index, x, torch.randn(24, generator=g), k)


def test_rare_outlier_and_cluster_pruning():
    g = torch.Generator().manual_seed(73)
    x = torch.randn(4096, 24, generator=g) * 0.005
    x[::16, 0] += 5
    x[731, 0] = 100
    q = torch.eye(24)[0]
    index = BlockIndex(x)
    assert index.search(q)[0][0] == 731
    assert check(index, x, q)["keys_scored"] < len(x) // 4
    check(index, x, -q)


def test_duplicates_ties_snapshot():
    x = torch.eye(24).repeat(20, 1)
    original = x.clone()
    index = BlockIndex(x, 9)
    x.zero_()
    assert check(index, original, torch.ones(24))["keys_scored"] <= 24
    check(index, original, torch.zeros(24))
    check(index, original, -torch.arange(24.0))


def test_bad_arguments():
    with pytest.raises(ValueError):
        BlockIndex(torch.zeros(5, 23))
    with pytest.raises(ValueError):
        BlockIndex(torch.zeros(5, 24), 0)
    index = BlockIndex(torch.zeros(5, 24))
    with pytest.raises(ValueError):
        index.search(torch.zeros(1, 24))
    with pytest.raises(ValueError):
        index.search(torch.ones(24), -1)

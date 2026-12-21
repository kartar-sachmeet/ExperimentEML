import pytest
import torch

from experiments.eml_lm_scaling.block_search import BlockIndex
from experiments.eml_lm_scaling.byte_patches import BytePatcher
from experiments.eml_lm_scaling.context_bench import document, KINDS
from experiments.eml_lm_scaling.context_routes import PatchIndex
from experiments.eml_lm_scaling.context_short import forward
from experiments.eml_lm_scaling.selective_context import Prefix, StreamingTopK
from experiments.eml_lm_scaling.transfer_memory import LocalLM


@pytest.fixture
def model():
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(73)
        yield LocalLM(8).eval()


@pytest.mark.parametrize("length", [2, 9, 33, 257])
def test_prefix_overlap_and_query_reuse(model, length):
    text = bytes(torch.randint(256, (length - 1,)).tolist())
    prefix = Prefix(model, text, chunk=7)
    for query in (13, 255):
        x = torch.tensor([list(text) + [query]])
        torch.testing.assert_close(prefix.ask(query)[0], model.recall(x)[0])
        for opts in (dict(k=4), dict(k=32), dict(k=512), dict(temperature=0.5)):
            out = forward(model, x, **opts)
            torch.testing.assert_close(
                prefix.ask(query, **opts)[0], out[0, -1], atol=2e-6, rtol=1e-5
            )
            if length > 2:
                torch.testing.assert_close(
                    out[:, :-1], forward(model, x[:, :-1], **opts)
                )


@pytest.mark.parametrize(
    "index,opts", [(BlockIndex, {}), (StreamingTopK, dict(chunk=11))]
)
def test_routing_parity(model, index, opts):
    p = Prefix(model, bytes(range(256)))
    p.build(index, **opts)
    for k in (1, 32, 512):
        wanted, ids, _ = p.ask(15, k=k, local=8)
        got, selected, stats = p.ask(15, k=k, local=8, routed=True)
        torch.testing.assert_close(wanted, got)
        assert set(ids.tolist()) == set(selected.tolist())
        assert stats["keys_scored"] <= 256


def test_patch_rerank(model):
    text = bytes(range(128))
    p = Prefix(model, text)
    p.build(PatchIndex, text=text, patcher=BytePatcher.fit(text), budget=256)
    torch.testing.assert_close(p.ask(3, k=32, routed=True)[0], p.ask(3, k=32)[0])
    index = PatchIndex(p.k[1], text, BytePatcher.fixed(6), budget=1)
    ids, _ = index.search(p.k[1, -1], k=1)
    assert len(ids) == 1 and 0 <= ids[0] < len(text)


@pytest.mark.parametrize("kind", [*KINDS, "decoys32"])
def test_paired_documents(kind):
    (x, q), (y, r) = document(2048, kind, 1)
    assert sorted(x) == sorted(y) and x[-1:] == y[-1:] == b"?"
    assert len(x) == 2047 and sum(a != b for a, b in zip(x, y)) == 6
    assert len(q) == len(r) == 6
    for (k, a, p), (other, b, pos) in zip(q, r):
        assert other == k and p == pos and x[p] == a != b == y[p]
        assert x.rindex(bytes([k])) < p


def test_invalid(model):
    with pytest.raises(ValueError):
        Prefix(model, b"")
    p = Prefix(model, b"abc")
    for opts in (dict(routed=True), dict(local=0), dict(temperature=0), dict(k=0)):
        with pytest.raises(ValueError):
            p.ask(65, **opts)


def test_rehearsal_pair_changes_only_the_two_digits():
    import random
    from experiments.eml_lm_scaling.context_adapt import training_pair

    rng = random.Random(78)
    for hard in (False, True):
        for _ in range(10):
            (a, x), (b, y) = training_pair(rng, hard)
            assert len(a) == len(b) == 256
            assert a[-2:] == b[-2:] and a[-2] == ord("?")
            assert x != y
            assert sorted((i, j) for i, j in zip(a, b) if i != j) == sorted(
                [(x, y), (y, x)]
            )

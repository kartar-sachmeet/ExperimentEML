"""CPU tests against the original, unmodified full-prefix model."""
import pytest
import torch

from experiments.eml_lm_scaling.cached_decode import CachedDecoder, generate_bytes
from experiments.eml_lm_scaling.models import (
    LogMuP_ExactAttention_LM, LogMuP_PureEML_LM, LogMuP_PureEML_LM_ShiftAdamW, PureEMLLM, Shape,
)


@pytest.fixture(autouse=True)
def local_cpu():
    threads = torch.get_num_threads()
    torch.set_num_threads(min(2, threads))
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(31)
        yield
    torch.set_num_threads(threads)


@pytest.mark.parametrize("architecture", [LogMuP_ExactAttention_LM, LogMuP_PureEML_LM, LogMuP_PureEML_LM_ShiftAdamW, PureEMLLM])
@pytest.mark.parametrize("window", [1, 9, 65])
@torch.inference_mode()
def test_recency_and_overflow(architecture, window):
    model = architecture(Shape(16, 32, 2, 4)).double().eval()
    decoder = CachedDecoder(model, window)
    seq = torch.randint(256, (1, window + 4))
    first = max(1, window - 3)
    for n in range(first, window + 5):
        actual = decoder.prefill(seq[:, :n]) if n == first else decoder.step(seq[0, n-1])
        expected = model(seq[:, max(0, n-window):n])[0, -1]
        torch.testing.assert_close(actual, expected, atol=1e-12, rtol=1e-12)
        assert actual.argmax() == expected.argmax()
        assert decoder.rebuilds == decoder.evicted == max(0, n - window)
    reset = decoder.prefill(seq)
    torch.testing.assert_close(reset, expected, atol=1e-12, rtol=1e-12)
    assert decoder.evicted == 4 and decoder.rebuilds == 0


def test_kv_reuse_and_memory():
    model = LogMuP_PureEML_LM(Shape(16, 32, 2, 4)).eval()
    decoder = CachedDecoder(model, 8)
    counts = []
    hook = model.blocks[1].k.register_forward_hook(lambda m, args, out: counts.append(out.shape[1]))
    try:
        decoder.prefill(b"hello")
        prior = decoder.kv[..., :5, :].clone()
        decoder.step(0)
        decoder.step(255)
        assert torch.equal(decoder.kv[..., :5, :], prior)
        assert counts == [5, 1, 1]
        assert decoder.kv_bytes == 2 * 2 * 8 * 16 * 4
        assert decoder.cache_bytes == decoder.kv_bytes + (8 + 4) * 8
    finally:
        hook.remove()


@torch.inference_mode()
def test_greedy_bytes_and_stop():
    model = LogMuP_PureEML_LM_ShiftAdamW(Shape(32, 64, 3, 4)).eval()
    buf = bytearray(b"hello")
    for _ in range(15):
        dist = model(torch.tensor([list(buf[-12:])]))[0, -1].softmax(-1)
        buf.append(int(dist.argmax()))
    expected = bytes(buf[5:])
    assert generate_bytes(model, b"hello", context_window=12, max_new_bytes=15) == expected
    assert generate_bytes(model, b"hello", stop=expected[:3]) == expected[:3]
    assert generate_bytes(model, b"hello", max_new_bytes=0) == b""


def test_invalid_stream():
    model = LogMuP_PureEML_LM(Shape(16, 32, 2, 4))
    with pytest.raises(ValueError):
        CachedDecoder(model, 0)
    decoder = CachedDecoder(model, 5)
    for prefix in (b"", [-1], [256], [1.5], [[1], [2]]):
        with pytest.raises(ValueError):
            decoder.prefill(prefix)
    for byte in (-1, 256):
        with pytest.raises(ValueError):
            decoder.step(byte)

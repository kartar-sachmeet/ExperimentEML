import torch
from torch.nn import functional as F

from experiments.eml_lm_scaling.equivalence_circuit import replay, tail_bound
from experiments.eml_lm_scaling.equivalence_eval import far_pair
from experiments.eml_lm_scaling.equivalence_report import balanced
from experiments.eml_lm_scaling.equivalent import EquivalentLM, gelu, norm, product
from experiments.eml_lm_scaling.models import Shape, StandardTransformerLM


def test_series_and_components():
    x = torch.linspace(-4, 4, 257, dtype=torch.double, requires_grad=True)
    assert tail_bound(4, 80) < 1e-50
    for actual, ref in [
        (product(x, x), x * x),
        (gelu(x), F.gelu(x)),
        (norm(x), F.layer_norm(x, x.shape)),
    ]:
        torch.testing.assert_close(actual, ref, atol=1e-11, rtol=0)
        da, db = [torch.autograd.grad(t, x, x.detach())[0] for t in (actual, ref)]
        torch.testing.assert_close(da, db, atol=1e-10, rtol=0)
    a, b = balanced(x)
    torch.testing.assert_close(a.exp() - b.exp(), x, atol=1e-14, rtol=0)


def test_equivalent_model_and_chunk_boundary():
    shape = Shape(8, 16, 2, 2)
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(31)
        a, b = StandardTransformerLM(shape).double(), EquivalentLM(shape).double()
        ids = torch.randint(256, (1, 35))
    b.load_state_dict(a.state_dict())
    y, z = a(ids), b(ids)
    torch.testing.assert_close(z, y, atol=1e-11, rtol=0)
    torch.testing.assert_close(b(ids, last=True), y[:, -1:], atol=1e-11, rtol=0)
    for m, t in [(a, y), (b, z)]:
        F.cross_entropy(t[0], ids[0]).backward()
    for p, q in zip(a.parameters(), b.parameters()):
        torch.testing.assert_close(p.grad, q.grad, atol=1e-11, rtol=0)


def test_compiled_circuit():
    result = replay()
    assert result["max_abs_error"] < 1e-11
    assert result["tail"] < 1e-20


def test_distant_pair():
    x, y = far_pair()
    assert x.shape == (2, 4096)
    assert (x[0] != x[1]).nonzero().flatten().tolist() == [32, 72]
    assert torch.equal(x[:, 32], y)
    assert torch.equal(x[0].sort().values, x[1].sort().values)

import torch
from experiments.eml_lm_scaling import copy_attention as ca


def test_no_name_overlap_and_counterfactual_pairs():
    assert not (set(ca.unseen_names()) & (set(ca.random_names(931)) | set(ca.NAMES)))
    rows = ca.examples(405, 120, heldout=True, count=6, template=3, names=ca.unseen_names())
    for (a,x),(b,y) in zip(rows[::2],rows[1::2]):
        assert x != y and a.replace(x, y) == b


def test_padding_and_anchor():
    model = ca.CopyAttention()
    rows = [("Find alpha? Given alpha = 17.", "17"), ("Given gamma = 81, beta = 12, find beta?", "12")]
    x, lengths, labels = ca.encode(rows)
    plain = model(x, lengths)
    anchor = model(x, lengths, question_anchor=True)
    torch.testing.assert_close(plain[1], anchor[1])
    assert not torch.allclose(plain[0], anchor[0])
    assert plain[0, lengths[0]-1:].isneginf().all()
    single = model(x[:1, :lengths[0]], lengths[:1])
    torch.testing.assert_close(plain[:1, :single.size(1)], single)
    loss = ca.loss_for(plain, x, labels)
    loss.backward()
    assert torch.isfinite(loss) and all(p.grad.isfinite().all() for p in model.parameters())


def test_marginalize_duplicate_spans():
    tokens, _, labels = ca.encode([("1212", "12")])
    loss = ca.loss_for(torch.zeros(1, 3), tokens, labels)
    torch.testing.assert_close(loss.exp(), torch.tensor(1.5))

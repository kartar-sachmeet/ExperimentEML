"""Independent FP32 device replay, one seed. Time synchronized training, evaluate on CPU."""
import json
from hashlib import sha256
from time import perf_counter

import torch
from torch.nn import functional as F

from .joint_local import ADAM, ROOT, load_pinned_corpus, make_model, stream, validate, frame_hash


def replay(arm, training, test):
    model = make_model(3, arm, 7).to("cuda")
    opt = torch.optim.AdamW(model.parameters(), **{**ADAM, "lr": .003}, foreach=False)
    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()
    start = perf_counter()
    for i,(x,y,a) in enumerate(training, 1):
        opt.zero_grad(set_to_none=True)
        logits = model(x.to("cuda"))
        lm = F.cross_entropy(logits[:4].flatten(0,1), y.to("cuda").flatten())
        aux = F.cross_entropy(logits[4:, -1], a.to("cuda"))
        (lm+.5*aux).backward()
        norm = torch.nn.utils.clip_grad_norm_(model.parameters(),1.,foreach=False)
        opt.step()
        if i in (8,128):
            torch.cuda.synchronize()
            if i == 8:
                warm = perf_counter()
            else:
                end = perf_counter()
            if not torch.isfinite(norm):
                raise ArithmeticError("nonfinite gradient")
    model.cpu()
    ROOT.mkdir(exist_ok=True, parents=True)
    torch.save(model.state_dict(), ROOT/f"device_{arm}.pt")
    return dict(arm=arm, seed=7, scale=3, steps=i, train_s=end-start, warm_steps_per_sec=120/(end-warm),
                peak_allocated_bytes=torch.cuda.max_memory_allocated(),test_nll=validate(model,test))


if __name__ == "__main__":
    torch.set_num_threads(1)
    corpus = load_pinned_corpus()
    data = list(stream(corpus,7))
    digest = sha256()
    for tensors in data:
        for t in tensors:
            digest.update(t.byte().numpy().tobytes())
    test = tuple(corpus.batches("test",8192,4,73))
    for arm in ("mixed_pair", "transformer", "eml"):
        print(json.dumps(dict(torch_version=str(torch.__version__),device=torch.cuda.get_device_name(),
                             data_hash=digest.hexdigest(), test_hash=frame_hash(test),
                             **replay(arm,data,test))),flush=True)

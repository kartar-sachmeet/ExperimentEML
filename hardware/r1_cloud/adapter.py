"""Run in a disposable AWS worktree with a freshly built integrated RTL bench."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import torch
import torch.nn.functional as F

root = Path.cwd()
sys.path.insert(0, str(root / "hardware/eml_training/integrated_b1_b2"))
sys.path.insert(0, str(root))
import ref_trainer as ref
import board
from verify import generate
from experiments.eml_lm_scaling.models import LogMuP_PureEML_LM, ladder

torch.set_num_threads(1)
torch.manual_seed(17)
raw = Path("rows.bin").read_bytes()
assert len(raw) == 24 * 1536 * 2
rows = torch.frombuffer(bytearray(raw), dtype=torch.bfloat16).reshape(24, 1536).float()
summary = dict(rows_sha256=hashlib.sha256(raw).hexdigest(), torch=torch.__version__,
               ids=[151646, 692, 151649, *range(21)], input_shape=list(rows.shape))

# Frozen byte LM, train a linear input adapter on synthetic next-byte labels.
# The hook replaces lookup outputs, so byte IDs here are placeholders only.
shape = ladder()[0]
lm = LogMuP_PureEML_LM(shape).eval().requires_grad_(False)
layer = torch.nn.Linear(1536, shape.width, bias=False)
x = F.layer_norm(rows, (1536,)).reshape(3, 8, 1536)
placeholder = torch.zeros((3, 8), dtype=torch.long)
labels = torch.arange(24).view(3, 8)
hook = lm.embedding.register_forward_hook(lambda *_: layer(x))
opt = torch.optim.AdamW(layer.parameters(), lr=0.001)
losses = []
before = layer.weight.detach().clone()
for step in range(17):
    opt.zero_grad(set_to_none=True)
    logits = lm(placeholder)
    loss = F.cross_entropy(logits.flatten(0, 1), labels.flatten())
    losses.append(float(loss.detach()))
    if step == 16:
        break
    loss.backward()
    if step == 0:
        initial_grad = layer.weight.grad.norm().item()
    opt.step()
hook.remove()
assert initial_grad > 0 and not torch.equal(before, layer.weight)
assert all(p.grad is None for p in lm.parameters())
summary["lm"] = dict(width=shape.width, projection_parameters=layer.weight.numel(),
                     logits=list(logits.shape), loss=losses, first_grad_norm=initial_grad,
                     changed=int((layer.weight != before).sum()), frozen_body=True)

# Compress each embedding to ONE bounded scalar for the independent chain
# regressor. Reuse its existing teacher, oracle, and AdamW descriptors.
original = ref.init_state
values = 1 + 0.13 * torch.tanh(x.flatten(0, 1)[:, 0])


def adapted():
    prog, weights, _, teacher = original()
    return prog, weights, values.tolist(), teacher


ref.init_state = adapted
out = root / "output"
generate(out)
subprocess.run(["./bench"], cwd=out, check=True,
               env=dict(os.environ, B2_TRACE="trace.bin"))
cycles = json.loads((out / "cycles.json").read_text())
oracle = json.loads((out / "reference.json").read_text())
assert len(cycles) == 16
for event, expected in zip(cycles, oracle["loss"], strict=True):
    assert event["word_mismatches"] == event["protocol_violations"] == 0
    assert abs(event["loss"] - expected) < 1e-6
summary["chain"] = dict(oracle=oracle, cycles=cycles, scalar_inputs=values.tolist())
with (out / "trace.bin").open("rb") as stream:
    summary["trace"] = board.check(stream)
Path("adapter.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
print("PASS", losses[0], losses[-1], oracle["loss_drop"], sum(e["cycles"] for e in cycles))

"""Small remote CUDA comparison for the R1 two-decision fixture and full SGD."""
import json
import statistics
import time
from pathlib import Path

import torch
import transformers
from transformers import AutoModelForCausalLM

from experiments.eml_lm_scaling.deepseek_r1 import SHA, check

root = Path("checkpoint")
check(root)

torch.manual_seed(123)
report = dict(gpu=torch.cuda.get_device_name(), torch=torch.__version__,
              cuda=torch.version.cuda, transformers=transformers.__version__,
              sha256=SHA, dtype="bfloat16", batch=1, attention="sdpa")
model = AutoModelForCausalLM.from_pretrained(
    root, torch_dtype=torch.bfloat16, attn_implementation="sdpa",
    local_files_only=True, use_safetensors=True).cuda().eval()
report["parameters"] = sum(p.numel() for p in model.parameters())
bos = torch.tensor([[151646]], device="cuda")


@torch.inference_mode()
def infer():
    a = model(bos, use_cache=True)
    first = a.logits[:, -1].argmax(-1, keepdim=True)
    b = model(first, past_key_values=a.past_key_values, use_cache=True)
    second = b.logits[:, -1].argmax(-1, keepdim=True)
    return torch.cat([first, second], 1)


def measure(name, fn, warmup, count):
    for _ in range(warmup):
        fn()
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    times, outputs = [], []
    for _ in range(count):
        start = time.perf_counter_ns()
        result = fn()
        torch.cuda.synchronize()
        times.append((time.perf_counter_ns() - start) / 1e6)
        outputs.append(result.tolist())
    report[name] = dict(warmup=warmup, samples_ms=times, median_ms=statistics.median(times),
                        outputs=outputs, peak_allocated_bytes=torch.cuda.max_memory_allocated())
    print(json.dumps(report, allow_nan=False), flush=True)
    return outputs


tokens = measure("two_decisions", infer, 3, 15)
report["tokens_match"] = all(row == [[692, 151649]] for row in tokens)
model.train()
opt = torch.optim.SGD(model.parameters(), lr=1e-4, foreach=False)
# Three inputs yield two supervised next-token predictions.
seq = torch.tensor([[151646, 692, 151649]], device="cuda")
report["training"] = dict(input=seq.tolist(), optimizer="SGD", lr=1e-4,
                          momentum=0, master_weights=False, input_positions=3,
                          supervised_positions=2)


def step():
    opt.zero_grad(set_to_none=True)
    loss = model(seq, labels=seq, use_cache=False).loss
    loss.backward()
    opt.step()
    return loss.detach()


before = model.lm_head.weight[[692, 151649]].detach().clone()
measure("full_step", step, 2, 7)
report["lm_head_changes"] = (model.lm_head.weight[[692, 151649]] != before).sum().item()
if not report["lm_head_changes"]:
    raise ValueError("no observed update")
Path("result.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")

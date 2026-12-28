"""B3: one bf16 query permanently downgrades an fp32 RoPE table, so later fp32 queries are wrong.

vllm/model_executor/layers/rotary_embedding/base.py:126-132: `self.cos_sin_cache = cos_sin_cache` stores the
query-dtype copy; the next fp32 query upcasts the already rounded table. Reached by forward_native, forward_cpu,
forward_xpu, and forward_cuda when the table is on another device.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import torch  # noqa: E402

import native  # noqa: E402

rope = native.rope["RotaryEmbedding"](64, 64, 4096, 10000.0, True, torch.float32)
pos = torch.arange(4080, 4096)
torch.manual_seed(0)
q = torch.randn(16, 64)
before = rope.forward_native(pos, q)[0]
rope.forward_native(pos, q.to(torch.bfloat16))
after = rope.forward_native(pos, q)[0]
err = float((after - before).abs().max())
print(f"same module, same fp32 query, before and after one bf16 query: max |difference| = {err:.3g}")
print("vLLM fp32 tolerance: atol 1e-5, rtol 1.3e-6")
print("REPRODUCED" if err > 1e-4 else "NOT REPRODUCED")
raise SystemExit(err <= 1e-4)

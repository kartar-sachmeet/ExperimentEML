"""B1/B5: native fp16 RoPE with YaRN's attention factor returns inf where the rotation is finite.

vllm/ir/ops/rotary_embedding.py:27-28 multiplies in fp16; YaRN tables hold values above 1
(yarn_scaling_rope.py:82-83), so |x| above about 57,500 overflows one product at factor 4. The CUDA kernel
(csrc/pos_encoding_kernels.cu:29-32) computes in fp32 and stays finite.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import torch  # noqa: E402

import native  # noqa: E402

rope = native.rope["YaRNScalingRotaryEmbedding"](4, 4, 4096, 10000.0, True, 4, torch.float16)
x = torch.tensor([[60000.0, 1.0, 60000.0, 1.0]], dtype=torch.float16)
out = rope.forward_native(torch.tensor([19]), x)[0][0, 0]
c, s = (float(v[0]) for v in rope.cos_sin_cache[19].chunk(2))
exact = 60000 * c - 60000 * s
print(f"position 19, cos = {c:.4f}, sin = {s:.4f}\n  native fp16: {float(out)}\n  fp32 (as the CUDA kernel): {float(torch.tensor(exact).half())}\n  exact:       {exact:.2f}")
ok = bool(out.isinf()) and abs(exact) < 65504
print("REPRODUCED" if ok else "NOT REPRODUCED")
raise SystemExit(not ok)

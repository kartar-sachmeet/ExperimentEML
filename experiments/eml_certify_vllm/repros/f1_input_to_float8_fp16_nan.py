"""B1: input_to_float8 returns NaN and scale 0 for small or all-zero fp16 tensors.

vllm/model_executor/layers/quantization/utils/fp8_utils.py:77-80. In fp16 the floor 1e-12 rounds to 0
and 448 / amax overflows once amax < 0.00684, so zeros become 0 * inf = NaN and the rest saturate.
quant_utils.py:537-539 (scaled_quantize) has the same lines when compute_dtype is None.
"""
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import native  # noqa: E402

f = native.fp8_utils["input_to_float8"]
x = torch.tensor([0.0, 0.005, -0.0025, 0.001])
for dt in (torch.float32, torch.bfloat16, torch.float16):
    q, s = f(x.to(dt), torch.float8_e4m3fn)
    print(f"{str(dt):15} q = {q.float().tolist()}  scale = {float(s):.3g}")
z, zs = f(torch.zeros(4, dtype=torch.float16), torch.float8_e4m3fn)
print("all-zero fp16   q =", z.float().tolist(), " scale =", float(zs))
ok = bool(q[0].isnan()) and float(s) == 0 and bool(z.isnan().all())
print("REPRODUCED" if ok else "NOT REPRODUCED")
raise SystemExit(not ok)

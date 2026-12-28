"""F5: Q3_K and Q6_K turn finite weights near FLT_MAX into zeros that pass validation; Q4_K gives NaN, which is rejected."""
from _lib import lib, np, verdict

from family_b import unit_block

x = (unit_block() * 3.4e38).astype(np.float32)
res = {}
for q in ("q3_K", "q6_K", "q4_K", "q2_K"):
    b = lib.quantize(q, x)
    y = lib.dequantize(q, b)
    res[q] = (bool(y.any()), lib.valid(q, b))
    print(f"{q}: {'all zeros' if not y.any() else 'non-finite' if not np.isfinite(y).all() else 'finite'}; validator accepts: {res[q][1]}")
verdict(res["q3_K"] == res["q6_K"] == (False, True) and not res["q4_K"][1], "finite huge weights silently became zeros")

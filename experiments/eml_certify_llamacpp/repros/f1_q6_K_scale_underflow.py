"""F1: Q6_K turns a 256-weight super-block with max|w| below ~1.2e-4 into zeros; Q2_K keeps it; the format could hold it."""
from _lib import lib, np, verdict

from family_b import encode_q6_K, relrms, unit_block

x = (unit_block() * 1e-4).astype(np.float32)
rows = {"q6_K": lib.quantize("q6_K", x), "q2_K": lib.quantize("q2_K", x), "q6_K, re-encoded by hand": encode_q6_K(x)}
err = {}
for name, blob in rows.items():
    q = name[:4]
    y = lib.dequantize(q, blob)
    err[name] = relrms(y, x)
    print(f"{name:26s} nonzero outputs {int((y != 0).sum()):3d}/256  relative rms error {err[name]:.3f}  validator accepts {lib.valid(q, blob)}")
z = (unit_block() * 1e-5).astype(np.float32)
y4 = lib.roundtrip("q4_K", z)
print(f"q4_K at max|w| = 1e-5: {len(np.unique(y4))} distinct outputs, relative rms error {relrms(y4, z):.2f} (zeros would give 1.00)")
verdict(err["q6_K"] == 1.0 and err["q2_K"] < 0.4 and err["q6_K, re-encoded by hand"] < 0.05 and lib.valid("q6_K", rows["q6_K"]) and relrms(y4, z) > 1.5,
        "Q6_K erased a finite, representable super-block and the validator accepted it")

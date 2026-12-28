"""F6: CPU RoPE multiplies the angle up in fp32, so its error grows with position. Tracked: issue #34497."""
from _lib import lib, verdict

from family_d import arb_cache, direct_f32_cache, err, ggml_cache

e = {}
for p in (511, 32767, 131071, 1048576):
    ex = arb_cache([p], 128, 1e4)
    e[p] = err(ggml_cache(lib, [p], 128, 1e4), ex)
    print(f"position {p:8d}: ggml max |cos/sin error| = {e[p]:.2e}   direct fp32 formula = {err(direct_f32_cache([p], 128, 1e4), ex):.2e}")
verdict(e[131071] > 0.005 and e[1048576] > 0.05, "RoPE table error exceeds 5e-3 at position 131071")

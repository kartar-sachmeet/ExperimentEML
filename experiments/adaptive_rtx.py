"""Run with python -m experiments.adaptive_rtx on local Radeon Vulkan."""
import json
from statistics import median
from time import perf_counter

import numpy as np

from experiments.run_exp3_continuous_rtx_tiled import build_32_gaussian_crystal_helix_scene, emlrs


def main():
    device = emlrs.gpu_info()
    print(json.dumps(device), flush=True)
    if device["active_backend"] != "vulkan":
        raise RuntimeError("Vulkan unavailable")
    scene = build_32_gaussian_crystal_helix_scene()
    tolerances = (0.01, 0.03, 0.1)
    cases = {5: dict(top_k=5), 12: dict(top_k=12), 32: dict(top_k=32),
             **{f"adaptive_{t}": dict(adaptive_tolerance=t) for t in tolerances}}
    for camera in [(0., 0., -3.2), (0.45, -0.25, -3.0)]:
        times = {key: [] for key in cases}
        frames, stats = {}, {}
        for trial in range(-1, 4):
            for key in (cases if trial < 0 or trial % 2 == 0 else reversed(cases)):
                start = perf_counter()
                frame, info = emlrs.continuous_rtx_tiled_render(
                    scene, width=64, height=64, cam_pos=camera,
                    precision_mode="gpu_fp32_sfu", **cases[key])
                elapsed = (perf_counter() - start) * 1000
                if not np.isfinite(frame).all():
                    raise ValueError("nonfinite frame")
                if trial >= 0:
                    times[key].append(elapsed)
                    frames[key], stats[key] = frame, info
        print(json.dumps(dict(camera=camera, mode="gpu_fp32_sfu", size=64,
                              warmup=1, repeats=4)), flush=True)
        for key in cases:
            err = np.abs(frames[key] - frames[32])
            print(json.dumps(dict(k=key, stats=stats[key], wall_ms=times[key], median_ms=median(times[key]),
                                  rgba_mae=float(err.mean()), max_abs=float(err.max()))), flush=True)
        for t in tolerances:
            frame = frames[f"adaptive_{t}"]
            matches = [np.all(frame == frames[k], axis=2) for k in (5, 12, 32)]
            if not np.any(matches, axis=0).all():
                raise ValueError("adaptive pixels differ from all fixed renders")


if __name__ == "__main__":
    main()

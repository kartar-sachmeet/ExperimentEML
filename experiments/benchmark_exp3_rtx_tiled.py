"""Local Exp 3 benchmark. Run python -m experiments.benchmark_exp3_rtx_tiled.

Print JSON only. "all" retains the renderer's initial ray candidate filter.
fp32_sfu is the CPU hardware-mode evaluator, not a GPU dispatch.
"""
from __future__ import annotations

import argparse
import json
from statistics import median
from time import perf_counter_ns

import numpy as np


def errors(image, reference):
    delta = image - reference
    return {
        "rgba_mae": float(np.mean(np.abs(delta))),
        "rgba_max_abs": float(np.max(np.abs(delta))),
        "rgb_rmse": float(np.sqrt(np.mean(delta[..., :3] ** 2))),
    }


def timings(samples):
    return {"samples_ms": samples, "median_ms": median(samples),
            "min_ms": min(samples), "max_ms": max(samples)}


def benchmark(scene, render, device, size=16, repeats=6, warmups=1, gpu_only=False, top_k=5):
    if size < 1 or warmups < 1 or repeats < 2 or repeats % 2:
        raise ValueError("Require positive size and warmups, and positive even repeats")
    if not 0 < top_k < len(scene):
        raise ValueError("top_k must be between 1 and the scene size minus one")
    label_top = f"top{top_k}"
    modes = ["cpu_fp64", "fp32_sfu"]
    # Both GPU mode IDs use Backend::select(0), which can resolve to CPU.
    if device["active_backend"] in ("cuda", "vulkan"):
        modes.extend(["gpu_fp64", "gpu_fp32_sfu"])
    if gpu_only:
        modes = [m for m in modes if m.startswith("gpu_")]
        if not modes:
            raise RuntimeError("GPU requested but no GPU backend is active")
    cases = [(mode, k) for mode in modes for k in (top_k, len(scene))]
    wall = {case: [] for case in cases}
    native = {case: [] for case in cases}
    frames = {}
    for trial in range(-warmups, repeats):
        # Reverse the entire sequence so each pair leads equally often.
        for mode, k in (cases if trial < 0 or trial % 2 == 0 else reversed(cases)):
            start = perf_counter_ns()
            frame, stats = render(scene, width=size, height=size, top_k=k, precision_mode=mode)
            elapsed = (perf_counter_ns() - start) / 1e6
            if frame.shape != (size, size, 4) or not np.isfinite(frame).all():
                raise ValueError(f"Invalid frame for {mode}, k={k}")
            if trial >= 0:
                case = mode, k
                wall[case].append(elapsed)
                native[case].append(stats["elapsed_ms"])
                frames[case] = frame

    results = {}
    for mode in modes:
        top, full = (mode, top_k), (mode, len(scene))
        result = {
            f"paired_wall_speedup_all_over_{label_top}": median(
                a / b for a, b in zip(wall[full], wall[top])
            ),
            f"{label_top}_vs_all": errors(frames[top], frames[full]),
        }
        for label, case in ((label_top, top), ("all", full)):
            k = case[1]
            entry = {
                "k": k,
                "wall": timings(wall[case]),
                "renderer": timings(native[case]),
            }
            if not gpu_only:
                entry["vs_cpu_fp64"] = errors(frames[case], frames["cpu_fp64", k])
            if mode == "gpu_fp32_sfu":
                entry["vs_gpu_fp64"] = errors(frames[case], frames["gpu_fp64", k])
                if not gpu_only:
                    entry["vs_cpu_fp32_sfu"] = errors(frames[case], frames["fp32_sfu", k])
            result[label] = entry
        results[mode] = result
    return {
        "scene": "crystal_helix", "gaussians": len(scene), "resolution": [size, size],
        "device": device, "warmups_per_case": warmups, "repeats_per_case": repeats,
        "order": f"listed modes, {label_top} then all, reversed on alternate measured rounds",
        "error_source": "last measured raw frame at matching resolution",
        "modes": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, default=16)
    parser.add_argument("--repeats", type=int, default=6)
    parser.add_argument("--warmups", type=int, default=1)
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--gpu-only", action="store_true")
    args = parser.parse_args()
    if __package__:
        from . import run_exp3_continuous_rtx_tiled as exp3
    else:
        import run_exp3_continuous_rtx_tiled as exp3

    report = benchmark(exp3.build_32_gaussian_crystal_helix_scene(),
                       exp3.emlrs.continuous_rtx_tiled_render,
                       exp3.emlrs.gpu_info(), **vars(args))
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

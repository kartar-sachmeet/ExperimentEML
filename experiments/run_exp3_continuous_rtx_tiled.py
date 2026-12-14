"""Exp 3: Tile-Culled High-Res (256x256, 32 Continuous 3D Gaussians) Multiplication-Free EML-RTX
on Radeon Vulkan fp64 GPU vs Hardware fp32-SFU Transcendental Pipeline.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "eml-core-rs"))

import eml_core_rs as emlrs  # noqa: E402


def build_32_gaussian_crystal_helix_scene() -> np.ndarray:
    """Build 32 continuous 3D Gaussian radiance primitives: double-helix jewel ring + glowing core."""
    spheres = []
    # 1. Central warm-gold and cyan binary core (4 overlapping Gaussians)
    spheres.extend([
        [-0.22,  0.02, 0.25, 1.85, 0.90,  2.4,  1.2, -1.2],
        [ 0.22, -0.02, 0.35, 1.85, 0.90, -1.2,  1.6,  2.5],
        [ 0.00,  0.24, 0.50, 2.00, 0.80,  2.0, -0.8,  2.1],
        [ 0.00, -0.26, 0.45, 1.95, 0.85, -0.9,  2.2,  0.6],
    ])
    # 2. Outer double-helix orbital crown of 28 continuous 3D Gaussian gems
    for k in range(28):
        theta = 2.0 * np.pi * k / 14.0
        strand = 1.0 if k < 14 else -1.0
        radius = 0.78 if k < 14 else 1.05
        cx = radius * np.cos(theta + (0.25 if strand < 0 else 0.0))
        cy = radius * np.sin(theta + (0.25 if strand < 0 else 0.0))
        cz = 0.20 + 0.55 * np.sin(2.0 * theta) * strand + (0.35 if strand < 0 else 0.0)
        log_sharp = 2.35 if k < 14 else 2.15
        log_dens = 0.75 if k < 14 else 0.62
        # Continuous spectral hue rotation around the ring
        col_r = 2.1 * np.cos(theta)
        col_g = 2.1 * np.cos(theta - 2.0 * np.pi / 3.0)
        col_b = 2.1 * np.cos(theta - 4.0 * np.pi / 3.0)
        spheres.append([cx, cy, cz, log_sharp, log_dens, col_r, col_g, col_b])
    return np.asarray(spheres, dtype=np.float64)


def save_ppm(path: Path, rgba: np.ndarray) -> None:
    h, w, _ = rgba.shape
    rgb = np.clip(rgba[:, :, :3], 0.0, 1.0)
    trans = np.clip(rgba[:, :, 3:4], 0.0, 1.0)
    # Subtle deep-space gradient backdrop weighted by continuous transmittance
    ys = np.linspace(0.0, 1.0, h)[:, None, None]
    bg = np.concatenate(
        [
            0.03 + 0.03 * (1.0 - ys),
            0.04 + 0.04 * (1.0 - ys),
            0.09 + 0.07 * (1.0 - ys),
        ],
        axis=2,
    )
    comp = np.clip(rgb + trans * bg, 0.0, 1.0) ** (1.0 / 2.2)
    u8 = np.rint(comp * 255.0).astype(np.uint8)
    with path.open("wb") as f:
        f.write(f"P6\n{w} {h}\n255\n".encode("ascii"))
        f.write(u8.tobytes())


def main() -> None:
    import os
    out_dir = Path(os.environ.get("EML_OUT_DIR", str(REPO_ROOT / "experiments")))
    out_dir.mkdir(parents=True, exist_ok=True)
    spheres = build_32_gaussian_crystal_helix_scene()

    # 1. Measure unculled vs tile-culled speedup at 64x64 on Radeon Vulkan fp64 GPU
    t0 = time.perf_counter()
    rgba_64_culled, st_64_culled = emlrs.continuous_rtx_tiled_render(
        spheres, width=64, height=64, top_k=5, precision_mode="gpu_fp64"
    )
    ms_64_culled = (time.perf_counter() - t0) * 1000.0

    t1 = time.perf_counter()
    rgba_64_full, st_64_full = emlrs.continuous_rtx_tiled_render(
        spheres, width=64, height=64, top_k=32, precision_mode="gpu_fp64"
    )
    ms_64_full = (time.perf_counter() - t1) * 1000.0
    culling_err_mae = float(np.mean(np.abs(rgba_64_culled - rgba_64_full)))
    culling_speedup = ms_64_full / max(ms_64_culled, 1e-6)

    # 2. High-Resolution 256x256 (65,536 continuous 3D rays!) 32-Gaussian Render:
    #    Compare Exact Vulkan GPU fp64 vs Hardware fp32-SFU (ex2.approx.f32 / lg2.approx.f32)!
    rgba_256_gpu, st_256_gpu = emlrs.continuous_rtx_tiled_render(
        spheres, width=256, height=256, top_k=5, precision_mode="gpu_fp64"
    )
    rgba_256_sfu, st_256_sfu = emlrs.continuous_rtx_tiled_render(
        spheres, width=256, height=256, top_k=5, precision_mode="gpu_fp32_sfu"
    )

    diff = rgba_256_gpu - rgba_256_sfu
    mse_sfu = float(np.mean(diff[:, :, :3] ** 2))
    psnr_sfu_db = float(-10.0 * np.log10(max(mse_sfu, 1e-16)))
    max_abs_sfu = float(np.max(np.abs(diff)))

    ppm_path = out_dir / "exp3_rtx_256x256_32gaussians.ppm"
    save_ppm(ppm_path, rgba_256_gpu)

    gpu_meta = emlrs.gpu_info()
    rays_256 = 256 * 256
    mops_gpu_256 = (st_256_gpu["active_dag_gates"] * rays_256) / (st_256_gpu["elapsed_ms"] * 1000.0)
    mops_sfu_256 = (st_256_sfu["active_dag_gates"] * rays_256) / (st_256_sfu["elapsed_ms"] * 1000.0)

    summary = {
        "experiment": "exp3_continuous_rtx_tiled_256x256_and_fp32_sfu",
        "zero_multiplications_in_eml_circuit": True,
        "gpu": gpu_meta,
        "scene": {
            "total_3d_gaussians": int(len(spheres)),
            "top_k_per_ray": 5,
            "resolution": [256, 256],
            "total_continuous_rays": rays_256,
        },
        "culling_validation_64x64": {
            "full_32_dag_gates_per_ray": st_64_full["active_dag_gates"],
            "culled_top5_dag_gates_per_ray": st_64_culled["active_dag_gates"],
            "gate_reduction_factor": round(st_64_full["active_dag_gates"] / st_64_culled["active_dag_gates"], 3),
            "full_32_gpu_ms": round(ms_64_full, 2),
            "culled_top5_gpu_ms": round(ms_64_culled, 2),
            "measured_speedup": round(culling_speedup, 3),
            "culling_vs_full_mae": culling_err_mae,
        },
        "render_256x256_vulkan_fp64": {
            **st_256_gpu,
            "throughput_mega_eml_gates_per_sec": round(mops_gpu_256, 2),
            "rendered_ppm": str(ppm_path),
        },
        "render_256x256_fp32_sfu": {
            **st_256_sfu,
            "mode": "gpu_fp32_sfu_native",
            "throughput_mega_eml_gates_per_sec": round(mops_sfu_256, 2),
            "vs_fp64_mse": mse_sfu,
            "vs_fp64_psnr_db": round(psnr_sfu_db, 2),
            "vs_fp64_max_abs_err": max_abs_sfu,
        },
    }
    if os.environ.get("EML_RTX_1080P", "0") == "1":
        rgba_1080p, st_1080p = emlrs.continuous_rtx_tiled_render(
            spheres, width=1920, height=1080, top_k=5, precision_mode="gpu_fp32_sfu"
        )
        ppm_1080p = out_dir / "exp3_rtx_1080p_32gaussians.ppm"
        save_ppm(ppm_1080p, rgba_1080p)
        rays_1080 = 1920 * 1080
        mops_1080 = (st_1080p["active_dag_gates"] * rays_1080) / (st_1080p["elapsed_ms"] * 1000.0)
        summary["render_1080p_gpu_fp32_sfu"] = {
            **st_1080p,
            "resolution": [1920, 1080],
            "rays": rays_1080,
            "throughput_mega_eml_gates_per_sec": round(mops_1080, 2),
            "rendered_ppm": str(ppm_1080p),
        }
    summary_path = out_dir / "exp3_continuous_rtx_tiled_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

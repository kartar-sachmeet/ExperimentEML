"""Contract tests and an opt-in cross-implementation oracle for local GPU runs."""

import json
import os
from pathlib import Path

import numpy as np
import pytest

from experiments import benchmark_graphics_killtest as bench


def test_trajectory_order_quality_and_memory():
    calls = []

    def render(arm, pos):
        calls.append((arm, pos))
        i = (len(calls) - 1) // 2
        frame = np.full((1, 1, 4), i / 10)
        if arm == "eml":
            frame[..., :3] += 0.1
            frame[..., 3] += 0.2 * i
        return frame, (100 if not i else i) * (2 if arm == "eml" else 1), i, "fake", {}

    report = bench.measure(4, 1, render)
    assert [a for a, _ in calls] == ["eml", "direct", "direct", "eml"] * 2 + [
        "eml",
        "direct",
    ]
    assert [p for _, p in calls[::2]] == [p for _, p in calls[1::2]]
    assert len({p for _, p in calls[2:]}) == 4
    assert report["direct"]["p95_ms"] == pytest.approx(3.85)
    assert report["eml"]["peak_rss_kib"] == 4
    assert report["median_paired_speedup"] == 0.5
    assert report["rgb_psnr_db"] == pytest.approx(20)
    assert report["worst_channel"] == pytest.approx(0.8)
    assert report["flicker_rms"] == pytest.approx(0.1)


def test_guards_and_scenes():
    for frames, warmups in [(3, 1), (0, 1), (2, 0)]:
        with pytest.raises(ValueError):
            bench.measure(frames, warmups, None)
    with pytest.raises(ValueError, match="32"):
        bench.run("field", 256, 8, 8, "adaptive", 2, 1)
    for name in bench.SEEDS:
        data = bench.scene(name, 4096)
        assert data.shape == (4096, 8)
        np.testing.assert_array_equal(data, bench.scene(name, 4096))
    assert not np.array_equal(bench.scene("field", 32), bench.scene("clusters", 32))


@pytest.mark.skipif(
    os.getenv("GRAPHICS_ORACLE") != "1", reason="requires native Rust and EGL"
)
def test_direct_against_full_native_fp64():
    from experiments.run_exp3_continuous_rtx_tiled import emlrs

    direct, _ = bench.direct_renderer()
    for name in bench.SEEDS:
        data = bench.scene(name, 32)
        pos = bench.camera(3, 20)
        actual, _ = direct(data, 13, 9, pos)
        expected, _ = emlrs.continuous_rtx_tiled_render(
            data, width=13, height=9, cam_pos=pos, top_k=32, precision_mode="cpu_fp64"
        )
        oracle = reference(data, pos, 13, 9)
        np.testing.assert_allclose(actual, oracle, atol=2e-5, rtol=0)
        # Native pads empty slots with a Gaussian of finite optical depth.
        padding = 32 * np.sqrt(2 * np.pi) * np.exp(-14 - 1.8 / 2)
        np.testing.assert_allclose(expected, oracle, atol=padding + 1e-7, rtol=0)

    # Odd supersampling preserves the original rays at block centers.
    # This exercises strip offsets and a final partial strip.
    large, _ = direct(data, 13 * 13, 9 * 13, pos)
    np.testing.assert_allclose(large[6::13, 6::13], actual, atol=2e-5, rtol=0)

    overflow = np.zeros((257, 8))
    frame, _ = direct(overflow, 1, 1, (0, 0, -3))
    assert np.isnan(frame).all()


def test_evidence_recomputes():
    folder = Path(bench.__file__).parent / "graphics_results"
    for suite in ("scale", "hd"):
        cases = json.loads((folder / f"killtest_{suite}.json").read_text())
        expected = {
            (name, n, mode, 64, 64)
            for name in bench.SEEDS
            for n in (32, 256, 1024, 4096)
            for mode in ("5", "12")
        }
        expected.update((name, 32, "adaptive", 64, 64) for name in bench.SEEDS)
        expected.add(("field", 4096, "5", 160, 90))
        if suite == "hd":
            expected = {("field", 4096, "5", 1920, 1080)}
        assert len(cases) == len(expected)
        for case in cases:
            expected.remove(
                tuple(case[k] for k in ("scene", "n", "mode", "width", "height"))
            )
            assert case["seed"] == bench.SEEDS[case["scene"]]
            assert len(case["samples"]) == (20 if suite == "scale" else 2)
            for i, row in enumerate(case["samples"]):
                assert row["first"] == ("direct", "eml")[i % 2]
                np.testing.assert_allclose(
                    row["camera"], bench.camera(i, len(case["samples"])), atol=1e-14
                )
            for key, value in bench.summarize(case["samples"]).items():
                if key != "samples":
                    assert case[key] == pytest.approx(value)


def reference(data, pos, width, height, cap=None):
    """Small FP64 oracle using vectorized optical depths and prefix sums."""
    y, x = np.mgrid[:height, :width]
    rays = np.stack(
        (
            (2 * (x + 0.5) / width - 1) * bench.FOV,
            (1 - 2 * (y + 0.5) / height) * bench.FOV,
            np.ones_like(x),
        ),
        axis=-1,
    )
    rays /= np.linalg.norm(rays, axis=-1, keepdims=True)
    m = data[:, :3] - pos
    result = []
    for ray in rays.reshape(-1, 3):
        t = m @ ray
        normal = t[:, None] * ray - m
        b2 = (normal**2).sum(axis=1)
        sharp = np.exp(data[:, 3])
        tau = np.sqrt(2 * np.pi / sharp) * np.exp(data[:, 4] - sharp * b2 / 2)
        ids = np.flatnonzero((t > -2) & (sharp * b2 <= 28))
        if cap:
            ids = ids[np.argsort(-tau[ids], kind="stable")[:cap]]
        ids = ids[np.argsort(t[ids], kind="stable")]
        cosine = normal[ids] @ bench.LIGHT / np.sqrt(b2[ids] + 0.25)
        diffuse = 0.18 + 0.5 * np.logaddexp(0, cosine)
        spec = 0.45 / (1 + np.exp(-cosine)) ** 4
        shaded = diffuse[:, None] * np.logaddexp(0, data[ids, 5:]) + spec[:, None]
        trans = np.exp(-np.cumsum(np.r_[0.0, tau[ids]]))
        result.append(np.r_[-np.expm1(np.diff(trans) @ shaded), trans[-1]])
    return np.array(result).reshape(height, width, 4)


@pytest.mark.skipif(os.getenv("GRAPHICS_ORACLE") != "1", reason="requires EGL")
def test_direct_at_scale():
    direct, _ = bench.direct_renderer()
    for name in bench.SEEDS:
        for n in (32, 256, 1024, 4096):
            data = bench.scene(name, n)
            pos = bench.camera(0, 20)
            actual, _ = direct(data, 13, 9, pos)
            np.testing.assert_allclose(
                actual, reference(data, pos, 13, 9), atol=5e-5, rtol=0
            )


if __name__ == "__main__":
    # Untimed diagnostic. Separate truncation from evaluation of retained rays.
    from experiments.run_exp3_continuous_rtx_tiled import emlrs

    direct, device = bench.direct_renderer()
    rows = []
    for name in bench.SEEDS:
        for n in (32, 256, 1024, 4096):
            data = bench.scene(name, n)
            pos = bench.camera(0, 20)
            full = reference(data, pos, 13, 9)
            capped = reference(data, pos, 13, 9, 5)
            row = {
                "scene": name,
                "n": n,
                "pruning_only": float(abs(full - capped).max()),
                "direct": float(abs(direct(data, 13, 9, pos)[0] - full).max()),
            }
            for mode in ("cpu_fp64", "gpu_fp32_sfu"):
                im, _ = emlrs.continuous_rtx_tiled_render(
                    data, width=13, height=9, cam_pos=pos, top_k=5, precision_mode=mode
                )
                row[mode] = (
                    float(abs(im - capped).max()) if np.isfinite(im).all() else None
                )
            rows.append(row)
    print(json.dumps(rows, indent=2, allow_nan=False))

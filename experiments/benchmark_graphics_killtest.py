"""Local Radeon preview comparison. See docs/research/GRAPHICS_KILLTEST.md."""

import argparse
import json
import math
import multiprocessing as mp
import resource
import traceback
from pathlib import Path
from time import perf_counter_ns

import numpy as np

FOV = 0.58
LIGHT = np.array([0.55, 0.70, -0.65])
LIGHT /= np.linalg.norm(LIGHT)
SEEDS = {"field": 314159, "clusters": 271828}


def scene(name, n):
    rng = np.random.default_rng(SEEDS[name])
    xyz = rng.uniform(-1.55, 1.55, (n, 3))
    if name == "clusters":
        centers = rng.uniform(-1, 1, (6, 3))
        xyz = centers[rng.integers(6, size=n)] + rng.normal(0, 0.32, (n, 3))
    xyz[:, 2] *= 0.6
    # Shrink projected area with N while retaining on-axis optical depth.
    sharp = np.log(n) + rng.uniform(-0.4, 0.4, n)
    density = 0.5 * sharp + rng.uniform(-1.8, -0.4, n)
    return np.column_stack((xyz, sharp, density, rng.uniform(-2, 2, (n, 3))))


def camera(i, frames):
    angle = math.tau * i / frames
    return (
        0.35 * math.cos(angle),
        0.22 * math.sin(angle),
        -3.2 + 0.1 * math.sin(angle),
    )


def direct_renderer():
    import moderngl

    ctx = moderngl.create_standalone_context(backend="egl", require=430)
    program = ctx.compute_shader(
        Path(__file__).with_name("graphics_direct.comp").read_text()
    )

    def render(data, width, height, pos):
        src = ctx.buffer(data.astype("f4"))
        src.bind_to_storage_buffer(0)
        program["size"].value = width, height
        program["camera"].value = pos
        program["light"].value = tuple(LIGHT)
        program["fov"].value = FOV
        # Keep large dispatches below the desktop GPU watchdog limit.
        rows = height if width * height <= 16384 else 8
        dst = ctx.buffer(reserve=width * rows * 16)
        dst.bind_to_storage_buffer(1)
        frame = np.empty((height, width, 4))
        for y in range(0, height, rows):
            program["firstRow"].value = y
            program.run((width + 7) // 8, (min(rows, height - y) + 7) // 8)
            ctx.memory_barrier()
            strip = np.frombuffer(dst.read(), "f4").reshape(rows, width, 4)
            frame[y : y + rows] = strip[: height - y]
        src.release()
        dst.release()
        return frame, {}

    return render, ctx.info["GL_RENDERER"]


def worker(pipe, mode, name, n, width, height):
    # Fresh process per arm and case isolates Linux RSS high water marks.
    try:
        data = scene(name, n)
        if mode == "direct":
            render, device = direct_renderer()
        else:
            from experiments.run_exp3_continuous_rtx_tiled import emlrs

            info = emlrs.gpu_info()
            if info["active_backend"] != "vulkan":
                raise RuntimeError(info)
            device = info["device_name"]
            options = (
                {"adaptive_tolerance": 0.01}
                if mode == "adaptive"
                else {"top_k": int(mode)}
            )

            def render(data, width, height, pos):
                return emlrs.continuous_rtx_tiled_render(
                    data,
                    width=width,
                    height=height,
                    cam_pos=pos,
                    fov=FOV,
                    light_dir=LIGHT,
                    precision_mode="gpu_fp32_sfu",
                    **options,
                )

        if "navi14" not in device.lower():
            raise RuntimeError(f"Expected NAVI14, got {device}")
        while (pos := pipe.recv()) is not None:
            start = perf_counter_ns()
            image, stats = render(data, width, height, pos)
            ms = (perf_counter_ns() - start) / 1e6
            if image.shape != (height, width, 4) or not np.isfinite(image).all():
                raise ValueError("Invalid frame or direct hit list overflow")
            pipe.send(
                (
                    image,
                    ms,
                    resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                    device,
                    stats,
                )
            )
            del image
    except Exception:  # noqa: BLE001 - forward worker failures with their traceback
        pipe.send(traceback.format_exc())


def measure(frames, warmups, render):
    if frames < 2 or frames % 2 or warmups < 1:
        raise ValueError("Require even frames >= 2 and at least one warmup")
    rows = []
    previous = None
    for i in range(-warmups, frames):
        pos = camera(i, frames)
        order = ("direct", "eml") if i % 2 == 0 else ("eml", "direct")
        pair = {arm: render(arm, pos) for arm in order}
        if i < 0:
            continue
        delta = pair["eml"][0] - pair["direct"][0]
        mse = float(np.mean(delta[..., :3] ** 2))
        rows.append(
            dict(
                camera=pos,
                first=order[0],
                rgb_mse=mse,
                max_abs=float(np.abs(delta).max()),
                flicker_mse=None
                if previous is None
                else float(np.mean((delta - previous) ** 2)),
                **{
                    arm: {"ms": ms, "rss_kib": rss, "device": device, "stats": stats}
                    for arm, (_, ms, rss, device, stats) in pair.items()
                },
            )
        )
        previous = delta
    return summarize(rows)


def summarize(rows):
    mse = np.mean([r["rgb_mse"] for r in rows])
    result = {
        "samples": rows,
        "rgb_psnr_db": None if mse == 0 else -10 * math.log10(mse),
        "worst_channel": max(r["max_abs"] for r in rows),
        "flicker_rms": math.sqrt(np.mean([r["flicker_mse"] for r in rows[1:]])),
    }
    for arm in ("direct", "eml"):
        times = [r[arm]["ms"] for r in rows]
        result[arm] = {
            "p50_ms": float(np.median(times)),
            "p95_ms": float(np.percentile(times, 95)),
            "peak_rss_kib": max(r[arm]["rss_kib"] for r in rows),
        }
    result["median_paired_speedup"] = float(
        np.median([r["direct"]["ms"] / r["eml"]["ms"] for r in rows])
    )
    return result


def run(name, n, width, height, mode, frames, warmups):
    if mode == "adaptive" and n != 32:
        raise ValueError("Native adaptive requires 32 primitives")
    ctx = mp.get_context("spawn")
    pipes = {}
    processes = []
    try:
        for arm, variant in (("direct", "direct"), ("eml", mode)):
            pipes[arm], child = ctx.Pipe()
            process = ctx.Process(
                target=worker, args=(child, variant, name, n, width, height)
            )
            process.start()
            child.close()
            processes.append(process)

        def render(arm, pos):
            pipes[arm].send(pos)
            result = pipes[arm].recv()
            if isinstance(result, str):
                raise RuntimeError(result)  # noqa: TRY004 - remote traceback
            return result

        return dict(
            scene=name,
            seed=SEEDS[name],
            n=n,
            width=width,
            height=height,
            mode=mode,
            warmups=warmups,
            **measure(frames, warmups, render),
        )
    finally:
        for pipe in pipes.values():
            try:
                pipe.send(None)
            except BrokenPipeError:
                pass
            pipe.close()
        for process in processes:
            process.join()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--suite", choices=["scale", "hd"], default="scale")
    args = parser.parse_args()
    cases = [
        (name, n, 64, 64, mode, 20, 2)
        for name in SEEDS
        for n in (32, 256, 1024, 4096)
        for mode in (("adaptive", "5", "12") if n == 32 else ("5", "12"))
    ]
    cases.append(("field", 4096, 160, 90, "5", 20, 2))
    if args.suite == "hd":
        cases = [("field", 4096, 1920, 1080, "5", 2, 1)]
    results = []
    for case in cases:
        result = run(*case)
        results.append(result)
        args.output.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
        print(case, {k: v for k, v in result.items() if k != "samples"}, flush=True)


if __name__ == "__main__":
    main()

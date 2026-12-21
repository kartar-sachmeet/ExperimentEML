"""Local CPU comparison. Run python -m experiments.eml_lm_scaling.cached_decode_benchmark."""
import argparse
import json
import resource
from dataclasses import asdict
from pathlib import Path
from statistics import median
from time import perf_counter_ns

import torch

from .cached_decode import CachedDecoder
from .models import LogMuP_PureEML_LM_ShiftAdamW, ladder


@torch.inference_mode()
def benchmark(model, prefix, steps, window, repeats=4):
    """Time complete greedy continuations, including setup and first prediction."""
    def run(cached):
        t0 = perf_counter_ns()
        decoder = CachedDecoder(model, window) if cached else None
        buf = bytearray(prefix)
        history = []
        for i in range(steps):
            if decoder is None:
                logits = model(torch.tensor([list(buf[-window:])], dtype=torch.long))[0, -1]
            else:
                logits = decoder.step(buf[-1]) if i else decoder.prefill(prefix)
            buf.append(int(logits.float().softmax(-1).argmax()))
            history.append(logits.clone())
            if not i:
                first = perf_counter_ns()
        finish = perf_counter_ns()
        return (bytes(buf[len(prefix):]), torch.stack(history), (first-t0)/1e6,
                (finish-first)/1e6, (finish-t0)/1e6, decoder)

    full = run(False)
    cached = run(True)
    torch.testing.assert_close(full[1], cached[1], atol=1e-5, rtol=1e-5)
    diff = (full[1] - cached[1]).abs()
    decoder = cached[-1]
    samples = {"full": [], "cached": []}
    for trial in range(repeats):
        for name in (samples if trial % 2 == 0 else reversed(samples)):
            result = run(name == "cached")
            if result[0] != full[0]:
                raise AssertionError("greedy bytes differ")
            samples[name].append(result[2:5])
    timing = {}
    for name, rows in samples.items():
        first, rest, total = map(median, zip(*rows))
        timing[name] = dict(first_byte_ms=first, incremental_ms=rest, total_ms=total,
                            total_ms_samples=[r[2] for r in rows],
                            bytes_per_second=1000 * steps / total,
                            incremental_bytes_per_second=1000 * (steps - 1) / rest)
    return dict(context_window=window, prefix_bytes=len(prefix), generated_bytes=steps,
                greedy_bytes_equal=full[0] == cached[0], max_abs_logit_error=diff.max().item(),
                mean_abs_logit_error=diff.mean().item(), rebuilds=decoder.rebuilds,
                kv_reserved_bytes=decoder.kv_bytes, cache_reserved_bytes=decoder.cache_bytes,
                kv_used_bytes=decoder.kv_bytes * decoder.length // window,
                timing=timing, speedup=timing["full"]["total_ms"]/timing["cached"]["total_ms"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    torch.manual_seed(7)
    shape = ladder()[2]
    model = LogMuP_PureEML_LM_ShiftAdamW(shape).eval()
    prompt = b"<|user|>\nExplain the recency bias in byte attention.\n<|assistant|>\n" * 10
    report = dict(model=type(model).__name__, shape=asdict(shape), seed=7, trained=False,
                  parameters=shape.total, model_bytes=sum(p.nbytes for p in model.parameters()),
                  dtype="float32", torch_version=torch.__version__, threads=torch.get_num_threads(),
                  device="cpu", warmups=1, repeats=4, order="alternating full/cached",
                  summary="median wall times including prefill and allocation, incremental excludes first byte",
                  cases=[benchmark(model, prompt[:n], steps, window)
                         for n, steps, window in [(96, 32, 128), (480, 32, 512), (128, 8, 128)]],
                  process_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024)
    data = json.dumps(report, indent=2, allow_nan=False)
    if args.output:
        args.output.write_text(data + "\n")
    print(data)


if __name__ == "__main__":
    main()

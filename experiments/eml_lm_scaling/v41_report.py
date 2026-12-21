"""Reproduce V41 results from a local, flattened HF source snapshot."""
import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path

import torch

from . import v41_atomic
from .v41_reference import RELEASED, REVISION, SOURCE_URL, SOURCES, V41, init_params, tiny


def verify_source(directory):
    for name, digest in SOURCES.items():
        path = directory / name.replace("/", "_")
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Snapshot mismatch for {name}")
    config = json.loads((directory / "inference_config.json").read_text())
    config["compress_ratio_counts"] = Counter(map(str, config["compress_ratios"]))
    for key, value in RELEASED.items():
        if config[key] != value:
            raise ValueError(f"Released configuration mismatch for {key}")


def compare(seed=41):
    args = tiny()
    params = init_params(args, seed)
    tokens = torch.arange(26).reshape(2, 13)
    split = 5
    models = [V41(args, params, backend) for backend in ("dense", "signed_log")]
    errors = defaultdict(float)
    exact = Counter()

    def check(name, a, b):
        if a.is_floating_point():
            torch.testing.assert_close(a, b, atol=1e-10, rtol=0)
            finite = a.isfinite()
            if finite.any():
                errors[name] = max(errors[name], float((a[finite] - b[finite]).abs().max()))
        else:
            torch.testing.assert_close(a, b, atol=0, rtol=0)
            exact[name] += a.numel()

    # Compare the complete trace before each incremental step overwrites it.
    history = []
    for pos in [0, *range(split, tokens.size(1))]:
        chunk = tokens[:, :split] if pos == 0 else tokens[:, pos:pos + 1]
        outputs = []
        for model in models:
            model.trace.clear()
            h, taps = model.encode(chunk, pos)
            logits = model.decode(h)
            ids = logits.argmax(-1)
            draft = model.forward_spec(ids[:, -1], taps, pos)
            result = dict(states=h, taps=taps, logits=logits, greedy_ids=ids)
            if draft is not None:
                result.update(draft_ids=draft[0], draft_logits=draft[1], confidence=draft[2])
            outputs.append(result)
        history.append(outputs[1])
        for left, right in (outputs, [m.trace for m in models]):
            if left.keys() != right.keys():
                raise AssertionError("Trace keys differ")
            for key in left:
                check(key.split(".")[-1], left[key], right[key])

    for backend in ("dense", "signed_log"):
        full = V41(args, params, backend)
        h, taps = full.encode(tokens)
        logits = full.decode(h)
        for name, value in (("states", h), ("logits", logits), ("taps", taps)):
            check(f"cached_vs_full_{backend}_{name}", torch.cat([x[name] for x in history], 1), value)
        changed = tokens.clone()
        changed[:, split:] += 1
        h2, taps2 = V41(args, params, backend).encode(changed)
        for name, before, after in (("states", h, h2), ("taps", taps, taps2), ("logits", logits, full.decode(h2))):
            check(f"prefix_{backend}_{name}", before[:, :split], after[:, :split])

    dense, eml = models
    for cache in ("window", "ckv", "k_cache"):
        for layer, value in getattr(dense, cache).items():
            check(cache, value, getattr(eml, cache)[layer])
    if dense.stats != eml.stats:
        raise AssertionError("Execution counts differ")
    return dict(seed=seed, args=asdict(args), tokens=tokens.tolist(), prefill=split,
                max_abs_error=dict(errors), exact_elements=dict(exact), work=dict(eml.stats),
                signed_log_terms=dict(eml.ar.terms))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("/tmp/v41_hf/src"))
    opts = parser.parse_args()
    verify_source(opts.source)
    result = dict(revision=REVISION, source_url=SOURCE_URL, sha256=SOURCES,
                  torch=torch.__version__, threads=torch.get_num_threads(),
                  runs=[compare(seed) for seed in (41, 42)], atomic=v41_atomic.run_all())
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

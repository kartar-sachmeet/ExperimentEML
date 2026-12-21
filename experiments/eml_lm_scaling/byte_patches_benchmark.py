"""Run .venv/bin/python -m experiments.eml_lm_scaling.byte_patches_benchmark"""

from hashlib import sha256
import json
from statistics import mean
from time import perf_counter

import torch
from torch import nn
from torch.nn import functional as F

from .byte_patches import BytePatcher
from .campaign4_paired import CORPUS_SHA256, load_pinned_corpus
from .hybrid_scale import frame_hash


def layout(patcher, x):
    """Each slot stores an exclusive end. Slot zero means no completed patch."""
    ends = [patcher.offsets(row, include_tail=False) for row in x.tolist()]
    slots = nn.utils.rnn.pad_sequence(
        [torch.tensor(row) for row in ends],
        batch_first=True,
        padding_value=x.size(1) + 1,
    )
    position = torch.arange(1, x.size(1) + 1).expand_as(x).contiguous()
    active = torch.searchsorted(slots, position, right=True) - 1
    return slots.clamp_max(x.size(1)), active


class PatchLM(nn.Module):
    """Local byte bigram plus a shared MLP over two successive completed means."""

    def __init__(self, width=32):
        super().__init__()
        self.embed = nn.Embedding(256, width)
        self.patch = nn.Sequential(
            nn.Linear(width * 2, width), nn.GELU(), nn.Linear(width, width)
        )
        self.readout = nn.Sequential(
            nn.Linear(width * 3, width * 2), nn.GELU(), nn.Linear(width * 2, 256)
        )

    def forward(self, x, ends, active):
        z = self.embed(x)

        def select(values, indices):
            return values.gather(1, indices.unsqueeze(-1).expand(-1, -1, z.size(-1)))

        sums = select(F.pad(z.cumsum(1), (0, 0, 1, 0)), ends).diff(dim=1)
        pooled = sums / ends.diff(dim=1).clamp_min(1).unsqueeze(-1)
        previous = F.pad(pooled, (0, 0, 1, 0))[:, :-1]
        context = self.patch(torch.cat([previous, pooled], -1))
        visible = select(F.pad(context, (0, 0, 1, 0)), active)
        local = F.pad(z, (0, 0, 1, 0))[:, :-1]
        return self.readout(torch.cat([local, z, visible], -1))


def prepare(patcher, batches):
    start = perf_counter()
    ready = [(x, y, *layout(patcher, x)) for x, y in batches]
    elapsed = perf_counter() - start
    x = torch.cat([b[0] for b in ready])
    active = torch.cat([b[3] for b in ready])
    closed = F.pad(active, (1, 0)).diff().bool()
    spaces = torch.isin(x, torch.tensor(list(b" \t\r\n")))
    aligned = int((spaces & closed).sum())
    tails = int((~closed[:, -1]).sum())
    count = int(closed.sum())
    positions = torch.arange(1, x.size(1) + 1)
    age = positions - (positions * closed).cummax(1).values
    lengths = (age + 1)[:, :-1][closed[:, 1:]]
    return ready, dict(
        input_bytes=x.numel(),
        completed=count,
        incomplete_tails=tails,
        bytes_per_patch=x.numel() / (count + tails),
        padded_patch_slots=sum(b[0].size(0) * (b[2].size(1) - 1) for b in ready),
        end_after_whitespace_fraction=aligned / count,
        whitespace_closed_fraction=aligned / int(spaces.sum()),
        mean_bytes_since_close=age.float().mean().item(),
        completed_length_p95=int(torch.quantile(lengths.float(), 0.95)),
        max_completed_length=int(lengths.max()),
        layout_seconds=elapsed,
    )


def train(seed, training, heldout):
    torch.manual_seed(seed)
    model = PatchLM()
    opt = torch.optim.AdamW(model.parameters(), lr=0.006)
    start = perf_counter()
    for x, y, ends, active in training:
        opt.zero_grad(set_to_none=True)
        loss = F.cross_entropy(model(x, ends, active).flatten(0, 1), y.flatten())
        loss.backward()
        opt.step()
    seconds = perf_counter() - start
    model.eval()
    with torch.inference_mode():
        start = perf_counter()
        logits = torch.cat([model(x, ends, active) for x, _, ends, active in heldout])
        elapsed = perf_counter() - start
        y = torch.cat([b[1] for b in heldout])
        nll = F.cross_entropy(logits.flatten(0, 1).double(), y.flatten()).item()
    return dict(
        seed=seed,
        nats_per_byte=nll,
        bits_per_byte=nll / 0.6931471805599453,
        accuracy=float((logits.argmax(-1) == y).float().mean()),
        train_seconds=seconds,
        eval_seconds=elapsed,
    )


def main():
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    corpus = load_pinned_corpus()
    assert (
        sha256(corpus.frames["test"].tobytes()).hexdigest()
        == corpus.manifest["splits"]["test"]["bytes_sha256"]
    )
    batches = {
        split: list(corpus.batches(split, size, 16, 73))
        for split, size in [("train", 131072), ("test", 16384)]
    }
    start = perf_counter()
    dynamic = BytePatcher.fit(
        [bytes(row) for x, _ in batches["train"] for row in x.tolist()]
    )
    report = dict(
        fit_seconds=perf_counter() - start,
        threshold_bits=dynamic.threshold,
        bigram_table_bytes=dynamic.costs.nbytes,
        corpus_sha256=CORPUS_SHA256,
        frames_sha256={s: frame_hash(b) for s, b in batches.items()},
        stream_seed=73,
        batch=16,
        threads=2,
        torch_version=torch.__version__,
        parameters=sum(p.numel() for p in PatchLM().parameters()),
        model="byte bigram plus MLP over last two completed mean embeddings",
        timing="layout separate, training and evaluation reuse precomputed layouts",
        target=6,
        arms={},
    )
    ready = {}
    for name, patcher in [("fixed", BytePatcher.fixed()), ("dynamic", dynamic)]:
        arm = report["arms"][name] = dict(runs=[])
        ready[name] = []
        for split, rows in batches.items():
            data, arm[split] = prepare(patcher, rows)
            ready[name].append(data)
    train(0, ready["fixed"][0][:2], ready["fixed"][1][:1])
    for i, seed in enumerate((7, 31, 59, 83)):
        for name in ready if i % 2 == 0 else reversed(ready):
            report["arms"][name]["runs"].append(train(seed, *ready[name]))
    for arm in report["arms"].values():
        arm["mean"] = {
            k: mean(row[k] for row in arm["runs"])
            for k in arm["runs"][0]
            if k != "seed"
        }
    report["paired_dynamic_minus_fixed_bpb"] = [
        a["bits_per_byte"] - b["bits_per_byte"]
        for a, b in zip(
            report["arms"]["dynamic"]["runs"], report["arms"]["fixed"]["runs"]
        )
    ]
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

"""Replay the width-64 hybrid experiment with half the heads distance-neutral."""
import json
from pathlib import Path

import torch
from .hybrid_scale import SHAPES, frame_hash, load_pinned_corpus, train


def main():
    torch.set_num_threads(1)
    corpus = load_pinned_corpus()
    training = tuple(corpus.batches("train", 65536, 4, 73))
    validation = tuple(corpus.batches("val", 4096, 4, 73))
    rows = []
    for seed in (7, 31, 59):
        rows.extend(train(SHAPES[0], "hybrid", seed, training, validation,
                          (16384, 65536), mixed_distance=True))
    report = dict(mixed_distance=True, width=SHAPES[0].width, rows=rows,
                  ordered_frames_sha256=dict(train=frame_hash(training), val=frame_hash(validation)))
    Path(__file__).with_suffix(".json").write_text(json.dumps(report, indent=2)+"\n")


if __name__ == "__main__":
    main()

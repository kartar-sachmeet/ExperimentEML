"""Read-only Experiment 9 CPU scoring comparison. Run from the repo root."""
import hashlib
from pathlib import Path
import statistics
import sys
import time

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from eml import rankers
from experiments.exp9_corpus import N_MAX, AllTrees, splits


@torch.inference_mode()
def main():
    torch.set_num_threads(4)
    checkpoint = Path("corpus/ranker_tree.pt")
    print(torch.__version__, hashlib.sha256(checkpoint.read_bytes()).hexdigest())
    model = rankers.Ranker(rankers.TreeEncoder())
    model.load_state_dict(torch.load(checkpoint, map_location="cpu", weights_only=True))
    model.eval()
    trees = AllTrees.build(N_MAX)
    targets = splits(trees)["test"]
    bank = model.trees(trees, N_MAX)
    hits = [trees.cls == c for c in targets]
    features = torch.as_tensor(rankers.target_features(trees.vals[[h.argmax() for h in hits]]))
    print(bank.shape, len(hits))

    def measure(batch):
        ranks, winners = [], []
        start = time.perf_counter()
        for i in range(0, len(hits), batch):
            block = model.scores(bank, features[i:i+batch]).double().numpy()
            for j, scores in enumerate(block, i):
                ranks.append(rankers.expected_rank(scores, hits[j]))
                winners.append(scores.argmax())
        return time.perf_counter()-start, np.array(ranks), np.array(winners)

    _, reference, best = measure(1)
    times = {1: [], 8: [], 16: []}
    for order in [(1,8,16), (8,16,1), (16,1,8)]:
        for size in order:
            elapsed, ranks, winners = measure(size)
            times[size].append(elapsed)
            print(size, round(elapsed, 4), 'median rank', np.median(ranks),
                  'rank changes', sum(ranks != reference), 'max delta', max(abs(ranks-reference)),
                  'top changes', sum(winners != best))
    print({k: statistics.median(v) for k,v in times.items()})


if __name__ == "__main__":
    main()

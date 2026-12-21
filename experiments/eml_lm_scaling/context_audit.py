"""Read-only audit of Campaign III windowing and the saved assistant. No training."""
import json
from pathlib import Path
from hashlib import sha256

import torch
from .assistant_and_100m_campaign import generate_assistant_episodes
from .binding_probe import SOURCE, cases
from .models import LogMuP_PureEML_LM_ShiftAdamW, Shape


def lengths(rows):
    return [len(r["formatted"].encode()) for r in rows]


def audit():
    sft = generate_assistant_episodes(n_train=4800, n_val=480, seed=20261214)
    before_pack = generate_assistant_episodes(n_train=4096, n_val=512)["train"]
    pre = {r["formatted"] for r in before_pack}
    windows = {}
    seen = {r["formatted"] for r in sft["train"]}
    for split, rows in sft.items():
        sizes = lengths(rows)
        windows[split] = dict(rows=len(rows), unique=len(set(r["formatted"] for r in rows)),
                              min_bytes=min(sizes), max_bytes=max(sizes),
                              over_257_bytes=sum(n > 257 for n in sizes),
                              over_257_by_category={c:sum(n > 257 and r["category"] == c for r,n in zip(rows,sizes))
                                                    for c in sorted({r["category"] for r in rows})},
                              exact_matches_to_sft_train=sum(r["formatted"] in seen for r in rows),
                              also_in_pretraining_inputs_before_packing=sum(r["formatted"] in pre for r in rows))
    sizes = [len(r["prefix"].encode()) for r in cases()]
    return dict(generated_dialogues=windows, binding_probe=dict(rows=len(sizes), min_prefix_bytes=min(sizes),
                max_prefix_bytes=max(sizes), max_before_second_digit=max(sizes)+1))


@torch.inference_mode()
def checkpoint():
    shard, = SOURCE.glob("shard*.json")
    meta = json.loads(shard.read_text())["assistant_sft"]
    path = SOURCE / "checkpoints" / Path(meta["checkpoint_path"]).name
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != meta["checkpoint_sha256"]:
        raise ValueError("checkpoint hash mismatch")
    data = torch.load(path, map_location="cpu", weights_only=True)
    model = LogMuP_PureEML_LM_ShiftAdamW(Shape(**data["shape"])).eval()
    model.load_state_dict(data["state_dict"])
    w = model.output.weights
    eff = w.clamp(-10.,3.3).exp()
    groups = eff[0] - eff[1]
    # Rank at float32 tolerance for the two independent readout weight matrices.
    result = dict(sha256=digest, output_shape=list(w.shape), clamped_weights=int(((w > 3.3)|(w < -10)).sum()),
                  weights=w.numel(), group_ranks=[int(torch.linalg.matrix_rank(g)) for g in groups],
                  finite_forward_only={})
    for n in (128,256,512,1024,2048):
        logits = model((torch.arange(n) % 256)[None])
        result["finite_forward_only"][n] = list(logits.shape) if torch.isfinite(logits).all() else False
    # Insert unrelated text after the assignments, before the question.
    # Compare the two possible first digits with the full context on both sides.
    # One pair per name, rotating the target position. A probe, not a benchmark.
    rows = [r for r in cases() if r["pair"] % 3 == (r["pair"] // 3) % 3]
    result["counterfactual"] = {}
    for filler in (0, 384):
        prompts = [r["prefix"].replace(", what", "," + " Notes. "*(filler//8) + " what").encode() for r in rows]
        logits = []
        for start in range(0, len(rows), 4):
            batch = prompts[start:start+4]
            xx = torch.nn.utils.rnn.pad_sequence([torch.tensor(list(p)) for p in batch], batch_first=True)
            logits.extend(model(xx)[torch.arange(len(batch)), [len(p)-1 for p in batch]])
        preferred, both, exact, same = 0, 0, 0, 0
        for i in range(0,len(rows),2):
            a,b = [ord(r["expected"][0]) for r in rows[i:i+2]]
            assert a != b
            x,y = logits[i:i+2]
            preferred += int(x[a]>x[b]) + int(y[b]>y[a])
            both += int(bool(x[a]>x[b]) and bool(y[b]>y[a]))
            exact += int(x.argmax()==a) + int(y.argmax()==b)
            same += int(prompts[i][-256:] == prompts[i+1][-256:])
        result["counterfactual"][filler] = dict(rows=len(rows), pairs=len(rows)//2,
            correct_greedy_first_byte=exact, correct_first_byte_among_two=preferred,
            pairs_both_correct_among_two=both, identical_pair_suffixes_at_256=same,
            prompt_length=[min(map(len,prompts)),max(map(len,prompts))])
    return result


if __name__ == "__main__":
    torch.set_num_threads(4)
    print(json.dumps(dict(**audit(), assistant=checkpoint()), indent=2))

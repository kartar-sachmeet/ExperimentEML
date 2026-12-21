"""Change one held-out binding and decode the first two requested bytes."""
from hashlib import sha256
import json
from pathlib import Path
import random

import torch
from .assistant_and_100m_campaign import USER_TAG, ASSISTANT_TAG
from .models import LogMuP_PureEML_LM_ShiftAdamW, Shape

ROOT = Path(__file__).parent
SOURCE = ROOT / "results_campaign3_100m_assistant/c3-100m-shiftadamw-assistant"
NAMES = ("alpha", "beta", "gamma", "delta", "theta", "kappa", "omega", "sigma")


def cases():
    rng = random.Random(127)
    for i, target in enumerate(NAMES):
        for position in range(3):
            names = rng.sample([n for n in NAMES if n != target], 2)
            names.insert(position, target)
            options = {n: [v for v in range(11, 89) if (NAMES.index(n) + v) % 7 == 3] for n in names}
            values = {n: rng.choice(options[n]) for n in names}
            low = rng.choice([v for v in options[target] if v <= 46])
            for value in (low, low + 42):
                values[target] = value
                bindings = ", ".join(f"{n} = {values[n]}" for n in names)
                prompt = f"Given {bindings}, what value is bound to {target}?"
                prefix = f"{USER_TAG}{prompt}\n{ASSISTANT_TAG}From the bindings, {target} is assigned "
                yield dict(pair=3*i+position, position=position+1, prefix=prefix, expected=str(value))


@torch.inference_mode()
def decode(model, rows):
    # Right padding is invisible to each last real token under causal attention.
    seqs = [list(row["prefix"].encode()) for row in rows]
    for _ in range(2):
        lengths = [len(s) for s in seqs]
        tokens = torch.tensor([s + [0]*(max(lengths)-len(s)) for s in seqs])
        logits = model(tokens)[torch.arange(len(rows)), torch.tensor(lengths)-1]
        for seq, token in zip(seqs, logits.argmax(-1).tolist()):
            seq.append(token)
    return [bytes(s[-2:]).decode(errors="replace") for s in seqs]


def main():
    torch.set_num_threads(4)
    shard, = SOURCE.glob("shard*.json")
    meta = json.loads(shard.read_text())["assistant_sft"]
    path = SOURCE / "checkpoints" / Path(meta["checkpoint_path"]).name
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != meta["checkpoint_sha256"]:
        raise ValueError("assistant checkpoint hash mismatch")
    ckpt = torch.load(path, map_location="cpu", weights_only=True)
    model = LogMuP_PureEML_LM_ShiftAdamW(Shape(**ckpt["shape"])).eval()
    model.load_state_dict(ckpt["state_dict"])
    rows = list(cases())
    for i in range(0, len(rows), 8):
        batch = rows[i:i+8]
        for row, prediction in zip(batch, decode(model, batch), strict=True):
            row.update(predicted=prediction, correct=prediction == row["expected"])
    pairs = list(zip(rows[::2], rows[1::2], strict=True))
    summary = dict(checkpoint_sha256=digest, prompts=len(rows), correct=sum(r["correct"] for r in rows),
                   pairs=len(pairs), both_correct=sum(a["correct"] and b["correct"] for a,b in pairs),
                   unchanged=sum(a["predicted"] == b["predicted"] for a,b in pairs))
    print(json.dumps(dict(summary=summary, rows=rows), indent=2))


if __name__ == "__main__":
    main()

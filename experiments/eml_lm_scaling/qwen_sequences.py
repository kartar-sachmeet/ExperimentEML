"""Verify greedy continuations by replaying each reference prefix independently."""

import hashlib
import json
import sys
from pathlib import Path

import torch

from .qwen_equivalence import SHA, Dot, compare, forward, pack

QUESTIONS = [
    ("What is 17 + 25?", "42"),
    ("What is 17 + 35?", "52"),
    (
        "I have 3 bags with 6 marbles each. I give away 4 marbles. How many remain?",
        "14",
    ),
    (
        "I have 3 bags with 6 marbles each. I give away 6 marbles. How many remain?",
        "12",
    ),
]


@torch.inference_mode()
def greedy_prefixes(model, tok):
    prefixes = []
    spans = []
    reference = []
    for q, _ in QUESTIONS:
        seq = tok.apply_chat_template(
            [
                {"role": "system", "content": "Give only the final number."},
                {"role": "user", "content": q},
            ],
            tokenize=True,
            add_generation_prompt=True,
        )
        start = len(prefixes)
        cache = None
        for _ in range(32):
            prefixes.append(seq.copy())
            inputs = seq if cache is None else seq[-1:]
            out = model(
                torch.tensor([inputs]),
                past_key_values=cache,
                use_cache=True,
                logits_to_keep=1,
            )
            cache = out.past_key_values
            reference.append(out.logits[0, -1])
            token = int(reference[-1].argmax())
            seq.append(token)
            if token == tok.eos_token_id:
                break
        spans.append(slice(start, len(prefixes)))
    return prefixes, spans, torch.stack(reference)


@torch.inference_mode()
def run(folder):
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.set_num_threads(5)
    with (folder / "model.safetensors").open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("checkpoint hash mismatch")
    tok = AutoTokenizer.from_pretrained(folder, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        folder, dtype=torch.float64, attn_implementation="eager", local_files_only=True
    ).eval()
    prefixes, spans, ref = greedy_prefixes(model, tok)
    batch = pack(prefixes)
    dense, _ = forward(model, batch)
    dot = Dot(folder, 5)
    eml, _ = forward(model, batch, dot)
    scores = {
        "hf_dense": compare(ref, dense),
        "hf_eml": compare(ref, eml),
        "dense_eml": compare(dense, eml),
    }
    rows = []
    for (q, want), span in zip(QUESTIONS, spans, strict=True):
        row = {"question": q, "target": want}
        for name, logits in [("hf", ref), ("dense", dense), ("eml", eml)]:
            ids = logits[span].argmax(-1).tolist()
            row[name] = tok.decode(ids, skip_special_tokens=True)
            row[name + "_eos"] = ids[-1] == tok.eos_token_id
        rows.append(row)
    result = {"steps": len(prefixes), "scores": scores, "results": rows}
    print(result)
    (folder / "sequences.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))

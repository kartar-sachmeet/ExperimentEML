"""Free-running, isolated KV-cache checks. Never use a reference token as input."""

import json
import sys
from pathlib import Path

import torch

from .qwen_integer import (
    SHA,
    UNIT,
    Integer,
    coefficients,
    comparison,
    model_and_tokenizer,
    quant,
)
from .qwen_sequences import QUESTIONS


@torch.inference_mode()
def run(folder):
    torch.set_num_threads(4)
    model, tok = model_and_tokenizer(folder)
    engine = Integer(4)
    rows = []
    for question, target in QUESTIONS:
        ids = tok.apply_chat_template(
            [
                {"role": "system", "content": "Give only the final number."},
                {"role": "user", "content": question},
            ],
            tokenize=True,
            add_generation_prompt=True,
        )
        cache = {}
        hf_cache = None
        choices = []
        decisions = []
        for _ in range(32):
            start = len(ids) - 1 if cache else 0
            inputs = torch.tensor(ids[start:])
            pos = torch.arange(start, len(ids))
            visible = (pos[:, None] >= torch.arange(len(ids))).byte()
            ref = model(
                inputs[None], past_key_values=hf_cache, use_cache=True, logits_to_keep=1
            )
            hf_cache = ref.past_key_values
            x = quant(model.model.embed_tokens.weight[inputs])
            coeff = coefficients(pos)
            for i, layer in enumerate(model.model.layers):
                x = engine.block(layer, x, coeff, visible, cache, i)
            z = engine.rms(x[-1:], quant(model.model.norm.weight))
            output = torch.cat(
                [
                    engine.dot(z, quant(w), "head")
                    for w in model.lm_head.weight.split(4096)
                ],
                1,
            )
            scores = comparison(ref.logits[:, -1], output.double() / UNIT)
            token = scores["decisions"][0]
            decisions.append(scores)
            choices.append(token)
            ids.append(token)
            print(question, len(choices), token, scores["changed"], flush=True)
            if token == tok.eos_token_id:
                break
        rows.append(
            {
                "question": question,
                "target": target,
                "generated": tok.decode(choices, skip_special_tokens=True),
                "eos": choices[-1] == tok.eos_token_id,
                "decisions": decisions,
            }
        )
    (folder / "qwen_cached_integer.json").write_text(
        json.dumps({"checkpoint": SHA, "rows": rows}, indent=2) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))

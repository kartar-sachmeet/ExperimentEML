"""Check prefill and one KV-cached decode through the Verilated arithmetic stream."""

import hashlib
import json
import time
from pathlib import Path

import torch

from .qwen_equivalence import forward, pack
from .qwen_integer import (
    SHA,
    UNIT,
    Integer,
    coefficients,
    comparison,
    model_and_tokenizer,
    quant,
)


class IsolatedAttention(Integer):
    """Run only causal attention on the simulator and all other ops on CPU."""

    def __init__(self, folder):
        super().__init__()
        self.stream = Integer(rtl=folder / "stream.so")

    def attention(self, q, k, v, visible):
        return self.stream.attention(q, k, v, visible)

    def counters(self):
        return self.stream.counters()


@torch.inference_mode()
def run(folder, prompt="2+3=", *, isolated=False):
    torch.set_num_threads(4)
    model, tok = model_and_tokenizer(folder)
    # This second pass recomputes each masked attention product after gathering
    # only visible inputs. Compare hashes with the full-stream pass afterwards.
    engines = (
        [Integer(), IsolatedAttention(folder)]
        if isolated
        else [
            Integer(packed_scale=True),
            Integer(rtl=folder / "stream.so", packed_scale=True),
        ]
    )
    caches = [{}, {}]
    ids = tok.encode(prompt, add_special_tokens=False)
    report = {"checkpoint": SHA, "prompt": prompt, "steps": []}
    for phase in ["prefill", "decode"]:
        ref, _ = forward(model, pack([ids]))
        start = time.perf_counter()
        before = engines[1].counters()
        pos = torch.arange(0 if phase == "prefill" else len(ids) - 1, len(ids))
        visible = (pos[:, None] >= torch.arange(len(ids))).byte()
        coeff = coefficients(pos)
        x = quant(model.model.embed_tokens.weight[torch.tensor(ids)[pos]])
        hashes = []
        for i, layer in enumerate(model.model.layers):
            a, b = [
                e.block(layer, x, coeff, visible, c, i) for e, c in zip(engines, caches)
            ]
            if (
                not torch.equal(a, b)
                or any(
                    not torch.equal(u, v) for u, v in zip(caches[0][i], caches[1][i])
                )
                or engines[1].counters()[1]
            ):
                raise ArithmeticError((i, (a - b).abs().max(), engines[1].counters()))
            x = b
            hashes.append(hashlib.sha256(x.numpy().tobytes()).hexdigest())
            print(
                phase, i, engines[1].counters(), time.perf_counter() - start, flush=True
            )

        def head(e, x=x):
            z = e.rms(x[-1:], quant(model.model.norm.weight))
            return torch.cat(
                [e.dot(z, quant(w), "head") for w in model.lm_head.weight.split(4096)],
                1,
            )

        a, b = map(head, engines)
        cycles, faults, terms = [u - v for u, v in zip(engines[1].counters(), before)]
        if faults or not torch.equal(a, b):
            raise ArithmeticError("head")
        comp = comparison(ref, b.double() / UNIT)
        token = comp["decisions"][0]
        print(phase, comp, tok.decode([token]), flush=True)
        report["steps"].append(
            {
                "phase": phase,
                "ids": ids.copy(),
                "cycles": cycles,
                "faults": faults,
                "dot_terms": terms,
                "layer_sha256": hashes,
                "logits_sha256": hashlib.sha256(b.numpy().tobytes()).hexdigest(),
                "comparison": comp,
                "token": tok.decode([token]),
                "simulation_seconds": time.perf_counter() - start,
            }
        )
        name = "qwen_isolated_attention.json" if isolated else "qwen_rtl.json"
        (folder / name).write_text(json.dumps(report, indent=2) + "\n")
        ids.append(token)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("prompt", nargs="?", default="2+3=")
    parser.add_argument("--isolated", action="store_true")
    run(**vars(parser.parse_args()))

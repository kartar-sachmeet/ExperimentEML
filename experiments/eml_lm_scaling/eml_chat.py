"""One-turn local greedy chat. Default to the project's own 100M checkpoint."""

import argparse
import hashlib
import json
import time
from pathlib import Path

import torch


class FrozenProjection(torch.nn.Module):
    """CPU inference only. Materialize the trained pair difference just once."""

    def __init__(self, proj):
        super().__init__()
        self.din, self.dout = proj.din, proj.dout
        w = proj.weights.detach().clamp(-10.0, 3.3)
        self.register_buffer("effective", torch.exp(w[0]) - torch.exp(w[1]))
        self.register_buffer("bias", proj.bias.detach())

    def forward(self, x):
        from .models import eml_squash

        grouped = eml_squash(x).reshape(-1, 2, self.din // 2)
        features = torch.exp(grouped) - torch.exp(-grouped)
        out = torch.einsum("bgk,gok->bgo", features, self.effective)
        return out.transpose(-1, -2).reshape(*x.shape[:-1], self.dout) + self.bias


def prepare(model):
    from .models import LogMuP_Sinh2

    if model.training:
        raise ValueError("Only prepare an evaluation copy")
    for name, child in list(model.named_children()):
        if isinstance(child, LogMuP_Sinh2):
            setattr(model, name, FrozenProjection(child).eval())
        else:
            prepare(child)
    return model


def native_load():
    from .binding_probe import SOURCE, LogMuP_PureEML_LM_ShiftAdamW, Shape

    (shard,) = SOURCE.glob("shard*.json")
    meta = json.loads(shard.read_text())["assistant_sft"]
    path = SOURCE / "checkpoints" / Path(meta["checkpoint_path"]).name
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
        if digest != meta["checkpoint_sha256"]:
            raise ValueError("assistant checkpoint hash mismatch")
        f.seek(0)
        ckpt = torch.load(f, map_location="cpu", weights_only=True)
    model = LogMuP_PureEML_LM_ShiftAdamW(Shape(**ckpt["shape"])).eval()
    model.load_state_dict(ckpt["state_dict"])
    return model, digest


def native(model, prompt, limit):
    from .assistant_and_100m_campaign import generate_assistant_reply

    return generate_assistant_reply(model, prompt, max_new_bytes=limit)


@torch.inference_mode()
def qwen(engine, tok, prompt, limit):
    # Qwen2.5-Instruct's system and user framing, greedy decoding.
    encoded = tok.encode(
        "<|im_start|>system\nYou are Qwen, created by Alibaba Cloud. You are a helpful assistant.<|im_end|>\n<|im_start|>user\n"
        + prompt
        + "<|im_end|>\n<|im_start|>assistant\n",
        add_special_tokens=False,
    ).ids
    cache = {}
    ids = []
    stop = tok.token_to_id("<|im_end|>")
    for _ in range(limit):
        logits, _ = engine.step(encoded if not cache else ids[-1:], cache)
        ids.append(int(logits.argmax()))
        if ids[-1] == stop:
            break
    return {
        "assistant_reply": tok.decode(ids, skip_special_tokens=True),
        "prompt_ids": encoded,
        "generated_ids": ids,
        "stopped_on_end_token": ids[-1] == stop,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("prompt", nargs="?")
    p.add_argument(
        "--image",
        type=Path,
        help="Use a prepacked Qwen image instead of the native model",
    )
    p.add_argument(
        "--limit", type=int, help="Maximum new bytes (native) or tokens (Qwen)"
    )
    p.add_argument(
        "--original",
        action="store_true",
        help="Recompute the native effective weights each byte for comparison",
    )
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    if args.limit is not None and args.limit < 1:
        p.error("positive limit required")
    torch.set_num_threads(3)
    if args.image and args.original:
        p.error("--original applies only to the native model")
    if args.image:
        from tokenizers import Tokenizer

        from .qwen_prepacked import Prepacked

        engine = Prepacked()
        engine.packed_scale = False
        digest = engine.load(args.image)["checkpoint"]
        tok = Tokenizer.from_file(str(args.image / "tokenizer.json"))
        label = "Qwen2.5-0.5B-Instruct on integer EML"
    else:
        engine, digest = native_load()
        if not args.original:
            engine = prepare(engine)
        label = "Native 100M EML-LM"
    while True:
        try:
            prompt = args.prompt if args.prompt is not None else input("You > ")
        except EOFError:
            break
        if args.prompt is None and prompt.strip() in ("/quit", "/exit"):
            break
        start = time.perf_counter()
        result = (
            qwen(engine, tok, prompt, args.limit or 32)
            if args.image
            else native(engine, prompt, args.limit or 180)
        )
        result.update(
            model=label,
            checkpoint=digest,
            prompt=prompt,
            seconds=time.perf_counter() - start,
        )
        print(
            json.dumps(result, indent=2)
            if args.json
            else f"{label} > {result['assistant_reply']}",
            flush=True,
        )
        if args.prompt is not None:
            break


if __name__ == "__main__":
    main()

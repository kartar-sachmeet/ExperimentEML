"""Evaluate a local Hugging Face causal LM on the pinned 64-document Q14 study."""
import argparse
import hashlib
from pathlib import Path

import torch
from torch import nn

from . import r1_q14_model as q
from . import r1_q14_report as report


class OpeningTokenizer:
    """Use one explicit start token even for tokenizers that omit it."""

    def __init__(self, tokenizer, bos):
        if not isinstance(bos, int) or bos < 0:
            raise ValueError("missing BOS token")
        self.tokenizer = tokenizer
        self.bos_token_id = bos

    def encode(self, text):
        return [self.bos_token_id] + self.tokenizer.encode(
            text, add_special_tokens=False, truncation=True, max_length=128)


@torch.no_grad()
def prepare(model, expected):
    from transformers.pytorch_utils import Conv1D

    # GPT-2 stores affine weights transposed. Normalize once for every mode.
    for name, module in list(model.named_modules()):
        if isinstance(module, Conv1D):
            with torch.device("meta"):
                linear = nn.Linear(*module.weight.shape)
            linear.weight = nn.Parameter(module.weight.T.contiguous(), requires_grad=False)
            linear.bias = module.bias
            model.set_submodule(name, linear)
    model.eval()
    layers = [m for m in model.modules() if isinstance(m, nn.Linear)]
    head = model.get_output_embeddings()
    if len(layers) != expected or head not in layers:
        raise ValueError(f"expected {expected} projections including head, found {len(layers)}")
    # Round parameters once, preserving ties and FP32 positional buffers.
    for param in model.parameters():
        if param.device.type != "cpu" or param.dtype != torch.float32:
            raise ValueError("expected FP32 CPU parameters")
        param.copy_(param.bfloat16().float())
    return layers


def causal_logits(model, inputs):
    return model(input_ids=inputs, use_cache=False, return_dict=True).logits


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


@torch.inference_mode()
def run(folder, expected, progress, output):
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if progress.resolve() == output.resolve():
        raise ValueError("progress and output must differ")
    q.ready()
    torch.set_num_interop_threads(1)
    tokenizer = AutoTokenizer.from_pretrained(folder, local_files_only=True)
    model, info = AutoModelForCausalLM.from_pretrained(
        folder, local_files_only=True, dtype=torch.float32, attn_implementation="eager",
        output_loading_info=True)
    if info["missing_keys"] or info["mismatched_keys"] or info["error_msgs"]:
        raise ValueError(info)
    layers = prepare(model, expected)
    bos = model.config.bos_token_id
    openings = OpeningTokenizer(tokenizer, tokenizer.bos_token_id if bos is None else bos)
    docs, ids = q.pinned_corpus(openings)
    files = [Path(__file__), Path(q.__file__), Path(report.__file__), Path(q.study.__file__),
             q.CPP, q.RTL]
    plan = dict(checkpoint={p.name: digest(p) for p in sorted(folder.iterdir())
                            if p.suffix in (".json", ".safetensors", ".bin", ".txt", ".model")},
                architecture=type(model).__name__, bos=openings.bos_token_id,
                tied=model.get_output_embeddings().weight is model.get_input_embeddings().weight,
                projections=len(layers), biased=sum(m.bias is not None for m in layers),
                weights=sum(m.weight.numel() for m in layers),
                sources={p.name: digest(p) for p in files}, docs=docs, batch_size=8,
                torch=str(torch.__version__), transformers=transformers.__version__,
                threads=torch.get_num_threads())
    groups = [list(range(i, i+8)) for i in range(0, 64, 8)]
    state = q.run_batches(model, layers, docs, ids, q.kernel(), plan, groups,
                          report.MODES, progress, causal_logits)
    q.study.save(output, report.report(state))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--projections", type=int, required=True, help="include vocabulary head")
    parser.add_argument("--progress", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.folder, args.projections, args.progress, args.output)

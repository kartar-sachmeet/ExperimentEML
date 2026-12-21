"""One local DeepSeek-R1-Distill-Qwen-1.5B decoder step, CPU only."""

import hashlib
import json
import platform
import subprocess
from pathlib import Path
from statistics import median
from time import perf_counter_ns

import torch
import torch.nn.functional as F
from safetensors import safe_open

from hardware.r1_training import bench as kernel

ROOT = Path("/tmp/eml-r1")
REPORT = Path("docs/research/r1_cpu_block.json")
MODES = ("blas", "signed_log")
PROJECTIONS = {f"self_attn.{name}_proj" for name in "qkvo"} | {
    f"mlp.{name}_proj" for name in ("gate", "up", "down")
}
PAIRS = 6
LR = 0.01
RTOL = 2e-4
ATOL = 1e-7


def digest(t):
    return hashlib.sha256(
        t.detach().contiguous().reshape(-1).view(torch.uint8).numpy()
    ).hexdigest()


def load():
    prefix = "model.layers.0."
    with safe_open(ROOT / "model.safetensors", framework="pt", device="cpu") as f:
        rows = f.get_slice("model.embed_tokens.weight")
        x = torch.cat([rows[i : i + 1] for i in kernel.IDS])[None]
        state = {
            k[len(prefix) :]: f.get_tensor(k)
            for k in sorted(f.keys())
            if k.startswith(prefix)
        }
        raw = {
            "model.embed_tokens.weight": x,
            **{prefix + k: v for k, v in state.items()},
        }
        if any(v.dtype != torch.bfloat16 for v in raw.values()):
            raise ValueError("expected BF16 checkpoint")
        return (
            x.float(),
            {k: v.float() for k, v in state.items()},
            {k: digest(v) for k, v in raw.items()},
        )


def encode(lib, a):
    logs = torch.empty_like(a)
    lib.encode(a.numel(), a.detach().numpy(), logs.numpy())
    return logs


def contract(lib, op, a, b, la, lb):
    # Native kernel uses row-major matrices. For dW the left operand is G^T.
    m, n = a.shape if op != 2 else a.T.shape
    k = b.shape[1]
    if op == 0:
        n = b.shape[0]
        assert a.shape[1] == k
    else:
        assert n == b.shape[0]
    out = torch.empty((m, n if op == 0 else k), dtype=torch.float32)
    lib.contract(1, op, m, n, k, *(v.detach().numpy() for v in (a, b, la, lb, out)))
    return out


class SignedLinear(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x, w, bias, lib):
        ctx.shape, ctx.lib, ctx.bias = x.shape, lib, bias is not None
        a = x.reshape(-1, x.shape[-1]).contiguous()
        w = w.contiguous()
        la, lw = encode(lib, a), encode(lib, w)
        ctx.save_for_backward(a, w, la, lw)
        y = contract(lib, 0, a, w, la, lw)
        if ctx.bias:
            y.add_(bias)
        return y.view(*x.shape[:-1], w.shape[0])

    @staticmethod
    def backward(ctx, grad):
        a, w, la, lw = ctx.saved_tensors
        g = grad.reshape(-1, w.shape[0]).contiguous()
        lg = encode(ctx.lib, g)
        dx = contract(ctx.lib, 1, g, w, lg, lw)
        dw = contract(ctx.lib, 2, g, a, lg, la)
        return dx.view(ctx.shape), dw, g.sum(0) if ctx.bias else None, None


class Projection(torch.nn.Linear):
    def forward(self, x):
        return SignedLinear.apply(x, self.weight, self.bias, self.lib)


def layer(config, lib):
    from transformers.models.qwen2.modeling_qwen2 import Qwen2DecoderLayer

    block = Qwen2DecoderLayer(config, 0).train()
    names = {k for k, v in block.named_modules() if isinstance(v, torch.nn.Linear)}
    if names != PROJECTIONS:
        raise ValueError(names)
    if lib is not None:
        for name in sorted(names):
            old = block.get_submodule(name)
            proj = Projection(old.in_features, old.out_features, old.bias is not None)
            proj.lib = lib
            block.set_submodule(name, proj)
    return block


def reference(c, x, state, target):
    """Separate float64 equations, including norms, RoPE and causal GQA."""
    p = {k: v.double().requires_grad_() for k, v in state.items()}
    x = x.double().requires_grad_()
    length = x.size(1)
    heads = c.num_attention_heads
    d = c.hidden_size // heads

    def norm(z, key):
        return (
            z
            * torch.rsqrt(z.square().mean(-1, keepdim=True) + c.rms_norm_eps)
            * p[key + ".weight"]
        )

    def linear(z, key):
        return z @ p[key + "_proj.weight"].T + p.get(key + "_proj.bias", 0)

    z = norm(x, "input_layernorm")
    q, k, v = (
        linear(z, "self_attn." + name).view(1, length, -1, d).transpose(1, 2)
        for name in "qkv"
    )
    freq = c.rope_theta ** (-torch.arange(0, d, 2, dtype=torch.float64) / d)
    angle = torch.outer(torch.arange(length).double(), freq)

    def rotate(t):
        a, b = t.chunk(2, -1)
        return torch.cat(
            (a * angle.cos() - b * angle.sin(), b * angle.cos() + a * angle.sin()), -1
        )

    def expand(t):
        return t.repeat_interleave(heads // c.num_key_value_heads, dim=1)

    scores = rotate(q) @ expand(rotate(k)).transpose(-2, -1) / d**0.5
    mask = torch.ones(length, length, dtype=torch.bool).triu(1)
    context = scores.masked_fill(mask, -torch.inf).softmax(-1) @ expand(v)
    h = x + linear(context.transpose(1, 2).reshape_as(x), "self_attn.o")
    z = norm(h, "post_attention_layernorm")
    gate = linear(z, "mlp.gate")
    y = h + linear(gate * gate.sigmoid() * linear(z, "mlp.up"), "mlp.down")
    loss = (y - target.double()).square().mean()
    loss.backward()
    with torch.no_grad():
        for param in p.values():
            param.sub_(LR * param.grad)
    return results(x, p, y, loss)


def results(x, params, y, loss):
    return {
        "output": y.detach(),
        "loss": loss.detach(),
        "dx": x.grad,
        **{"grad/" + k: v.grad for k, v in params.items()},
        **{"updated/" + k: v.detach() for k, v in params.items()},
    }


def step(block, state, inputs, target, mask, rotary, positions):
    block.zero_grad(set_to_none=True)
    block.load_state_dict(state, strict=True)
    x = inputs.clone().requires_grad_()
    start = perf_counter_ns()
    y = block(x, attention_mask=mask, position_embeddings=rotary(x, positions))
    loss = F.mse_loss(y, target)
    forward = perf_counter_ns()
    loss.backward()
    backward = perf_counter_ns()
    with torch.no_grad():
        for param in block.parameters():
            param.add_(param.grad, alpha=-LR)
    end = perf_counter_ns()
    return results(x, dict(block.named_parameters()), y, loss), {
        "forward_loss": forward - start,
        "backward": backward - forward,
        "sgd": end - backward,
        "step": end - start,
    }


def compare(actual, expected):
    if actual.keys() != expected.keys():
        raise ValueError("missing or extra tensors")
    metrics = {}
    for key, value in actual.items():
        ref = expected[key].double()
        if value.shape != ref.shape:
            raise ValueError(key)
        diff = value.double() - ref
        peak = ref.abs().max().item()
        scale = ref.norm().item()
        err = diff.norm().item()
        maximum = diff.abs().max().item()
        if not (
            torch.isfinite(ref).all()
            and maximum <= ATOL + RTOL * peak
            and err <= ATOL + RTOL * scale
        ):
            raise ArithmeticError((key, maximum, peak, err, scale))
        metrics[key] = {
            "max_abs": maximum,
            "ref_peak": peak,
            "ref_l2": scale,
            "relative_l2": err / scale if scale else None,
        }
    return metrics


def main():
    import transformers
    from transformers.models.qwen2.modeling_qwen2 import (
        Qwen2Config,
        Qwen2RotaryEmbedding,
    )

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.random.default_generator.manual_seed(42)
    config = ROOT / "config.json"
    c = Qwen2Config(**json.loads(config.read_text()))
    c._attn_implementation = "eager"
    x, state, hashes = load()
    if (
        x.shape != (1, 16, 1536)
        or c.intermediate_size != 8960
        or (c.num_attention_heads, c.num_key_value_heads) != (12, 2)
    ):
        raise ValueError("wrong model or sequence")
    target = torch.randn(x.shape, generator=torch.Generator().manual_seed(42))
    positions = torch.arange(x.size(1))[None]
    mask = torch.full((1, 1, 16, 16), -torch.inf).triu(1)
    rotary = Qwen2RotaryEmbedding(c, device="cpu")
    blocks = {"blas": layer(c, None), "signed_log": layer(c, kernel.build())}
    ref = reference(c, x, state, target)
    report = {
        "model": str(ROOT / "model.safetensors"),
        "bf16_sha256": hashes,
        "config_sha256": hashlib.sha256(config.read_bytes()).hexdigest(),
        "token_ids": kernel.IDS,
        "target_sha256": digest(target),
        "target_seed": 42,
        "objective": "mean squared error against FP32 standard normal target",
        "shapes": {k: list(v.shape) for k, v in state.items()},
        "parameters": sum(v.numel() for v in state.values()),
        "lr": LR,
        "cpu": next(
            s.split(":")[1].strip()
            for s in Path("/proc/cpuinfo").read_text().splitlines()
            if s.startswith("model name")
        ),
        "threads": torch.get_num_threads(),
        "python": platform.python_version(),
        "torch": torch.__version__,
        "transformers": transformers.__version__,
        "torch_build": torch.__config__.show(),
        "compiler": subprocess.check_output(
            ["g++", "--version"], text=True
        ).splitlines()[0],
        "flags": kernel.FLAGS,
        "atol": ATOL,
        "rtol": RTOL,
        "kernel_sha256": hashlib.sha256(
            (kernel.HERE / "kernel.cpp").read_bytes()
        ).hexdigest(),
        "reset_each_step": True,
        "warmups_per_mode": 1,
        "trials_ns": [],
        "sha256": {},
        "vs_fp64": {},
        "loss": {"fp64": ref["loss"].item()},
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    warm = {}
    for pair in range(-1, PAIRS):
        for mode in MODES if pair < 0 or pair % 2 == 0 else MODES[::-1]:
            values, times = step(
                blocks[mode], state, x, target, mask, rotary, positions
            )
            print(pair, mode, times, flush=True)
            checksums = {k: digest(v) for k, v in values.items()}
            if pair == -1:
                report["sha256"][mode] = checksums
                report["loss"][mode] = values["loss"].item()
                report["vs_fp64"][mode] = compare(values, ref)
                warm[mode] = values
            else:
                if checksums != report["sha256"][mode]:
                    raise ArithmeticError("nonrepeatable " + mode)
                summary = hashlib.sha256(
                    json.dumps(checksums, sort_keys=True).encode()
                ).hexdigest()
                report["trials_ns"].append(
                    dict(pair=pair, mode=mode, sha256=summary, **times)
                )
            del values
        if pair == -1:
            report["signed_log_vs_blas"] = compare(warm["signed_log"], warm["blas"])
            del warm, ref
    report["median_ms"] = {
        mode: {
            key: median(t[key] for t in report["trials_ns"] if t["mode"] == mode) / 1e6
            for key in times
        }
        for mode in MODES
    }
    report["step_ratio"] = (
        report["median_ms"]["signed_log"]["step"] / report["median_ms"]["blas"]["step"]
    )
    print(report["median_ms"], report["step_ratio"])
    REPORT.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()

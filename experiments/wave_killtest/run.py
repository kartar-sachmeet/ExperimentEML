"""Run from repository root with python -B -m experiments.wave_killtest.run."""

import copy
import hashlib
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from experiments.eml_lm_scaling.eml_chat import prepare
from experiments.eml_lm_scaling.models import (
    LogMuP_PureEML_LM,
    LogMuP_Sinh2,
    Shape,
    StandardTransformerLM_MuP,
    eml_squash,
)
from experiments.r3_complex_log8.complex_lm_killtest import (
    quant_bf16,
    quant_int_sym_grouped,
)

HERE = Path(__file__).resolve().parent
PIN = "5f868ba2a24c5cbddcd4cf717e0637172d330ed0386659f2cbe7173d0319285f"
ARMS = [
    "B0",
    "W2",
    "Byte",
    "Flop",
    "W3",
    "Real",
    "Hybrid",
    "RealHybrid",
    "W4",
    "Real4",
    "Small",
    "W1",
    "B2",
    "B3",
    "Small32",
    "Group",
    "DCT",
    "Native",
]
SEEDS = (101, 202, 303)


def corpus():
    path = HERE.parent / "eml_lm_scaling/b3_corpus_ctx128.npz"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == PIN
    with np.load(path) as data:
        manifest = json.loads(str(data["manifest_json"]))
        for s in ("train", "val", "test"):
            x = data["frames_" + s]
            assert (
                hashlib.sha256(x.tobytes()).hexdigest()
                == manifest["splits"][s]["bytes_sha256"]
            )
            yield torch.from_numpy(x.astype(np.int64))


class Factor(nn.Module):
    def __init__(self, m, k, arm):
        super().__init__()
        self.bias = m.bias
        n, d = m.weight.shape
        rank = k if arm == "Byte" else 2 * k
        self.u = nn.Parameter(
            torch.randn(n, rank) * float(m.weight.detach().std()) * math.sqrt(d / rank)
        )
        self.arm = arm
        if arm in ("Group", "DCT"):
            self.freq = nn.Parameter((torch.arange(2 * k) + 0.5) * math.pi / (2 * k))
            self.d = d
        elif arm in ("W1", "W2"):
            self.freq = nn.Parameter(
                (torch.arange(k) + 0.5) * math.pi / k, requires_grad=arm == "W2"
            )
            self.d = d
        else:
            self.v = nn.Parameter(torch.randn(rank, d) / math.sqrt(d))

    def forward(self, x):
        if hasattr(self, "freq"):
            a = self.freq[:, None] * torch.arange(self.d)
            if self.arm == "Group":
                return torch.cat(
                    [
                        F.linear(
                            F.linear(
                                x, torch.cat((g.cos(), g.sin())) * math.sqrt(2 / self.d)
                            ),
                            u,
                            b,
                        )
                        for g, u, b in zip(
                            a.chunk(2), self.u.chunk(2), self.bias.chunk(2)
                        )
                    ],
                    -1,
                )
            v = (
                (a + self.freq[:, None] * 0.5).cos()
                if self.arm == "DCT"
                else torch.cat((a.cos(), a.sin()))
            ) * math.sqrt(2 / self.d)
        else:
            v = self.v
        return F.linear(F.linear(x, v), self.u, self.bias)


class Memory(nn.Module):
    def __init__(self, block, d, wave, three):
        super().__init__()
        self.up, self.down = block.up, block.down
        self.B = nn.Linear(d, 2 * d, bias=not three)
        self.C = nn.Linear(2 * d, d, bias=False)
        self.wave = wave
        nu = torch.linspace(-4, -0.3, d)
        self.nu = nn.Parameter(nu if wave else nu.repeat_interleave(2))
        if wave:
            self.phase = nn.Parameter(torch.linspace(0.01, 3, d))

    def forward(self, x, bias):
        t = x.size(1)
        z = self.B(F.layer_norm(x, (x.size(-1),)))
        p = -self.nu.exp()
        if self.wave:
            p = torch.complex(p, self.phase)
            z = torch.view_as_complex(z.unflatten(-1, (-1, 2)))
        kernel = (p[:, None] * torch.arange(t)).exp()
        y = torch.fft.ifft(
            torch.fft.fft(z.transpose(1, 2), 2 * t) * torch.fft.fft(kernel, 2 * t)
        )[..., :t].transpose(1, 2)
        y = torch.view_as_real(y).flatten(-2) if self.wave else y.real
        x = x + self.C(y)
        return x + self.down(F.gelu(self.up(F.layer_norm(x, (x.size(-1),)))))


class Full(nn.Linear):
    def forward(self, x):
        return F.linear(2 * eml_squash(x).sinh(), self.weight, self.bias)


def model(arm):
    three = arm in ("Hybrid", "RealHybrid")
    shape = (
        Shape(24, 44, 2, 4)
        if arm == "Small32"
        else Shape(52, 128, 3, 4)
        if three
        else Shape(36, 96, 2, 4)
        if arm == "Small"
        else Shape(60, 164, 2, 4)
    )
    m = (
        LogMuP_PureEML_LM
        if arm in ("B2", "B3", "Native")
        else StandardTransformerLM_MuP
    )(shape)
    if arm in ("Small", "Small32"):
        for b in m.blocks:
            b.q.bias = b.k.bias = b.v.bias = None
        if arm == "Small":
            m.blocks[0].up.bias = None
    if arm == "B3":
        for name, l in list(m.named_modules()):
            if isinstance(l, LogMuP_Sinh2):
                proj = Full(l.din, l.dout)
                nn.init.zeros_(proj.bias)
                nn.init.normal_(proj.weight, std=0.02)
                m.set_submodule(name, proj)
    if arm == "Native":
        from experiments.eml_lm_scaling.readout_recovery import FullSinh

        for name, l in list(m.named_modules()):
            if isinstance(l, LogMuP_Sinh2):
                m.set_submodule(name, FullSinh(l))
    if arm in ("W1", "W2", "Flop", "Byte", "Group", "DCT"):
        ks = iter([11] * 6 + [10] * 2 if arm == "Byte" else [11] * 5 + [10] * 3)
        for name, l in list(m.named_modules()):
            if isinstance(l, nn.Linear):
                key = name.split(".")[-1]
                dims = {
                    "up": 10 if arm == "Byte" else 12,
                    "down": 15,
                    "output": 16 if arm == "Byte" else 9,
                }
                if arm in ("Group", "DCT"):
                    dims.update(up=10, output=11)
                m.set_submodule(
                    name, Factor(l, dims[key] if key in dims else next(ks), arm)
                )
    if arm.startswith("Real") or arm in ("W3", "W4", "Hybrid"):
        for i in range(1 if arm in ("W4", "Real4") else 2):
            m.blocks[i] = Memory(
                m.blocks[i], shape.width, not arm.startswith("Real"), three
            )
        if three:
            b = m.blocks[-1]
            b.q.bias = b.k.bias = b.v.bias = None
    return m


def round_input(layer, args):
    return (quant_bf16(args[0]),)


@torch.no_grad()
def deploy(m, arm):
    m = copy.deepcopy(m).eval()
    if arm in ("FP32", "Small32"):
        return m
    if arm == "B2":
        prepare(m)
    for name, p in m.state_dict().items():
        if not name.endswith("freq"):
            if arm == "B1" and name.endswith("weight") and name != "embedding.weight":
                d = p.size(1)
                p.copy_(quant_int_sym_grouped(F.pad(p, (0, -d % 32)), 4, 32)[:, :d])
            else:
                p.copy_(quant_bf16(p))
    for l in m.modules():
        if isinstance(l, (nn.Linear, Factor)) or type(l).__name__ in (
            "FrozenProjection",
            "FullSinh",
        ):
            l.register_forward_pre_hook(round_input)
    return m


def loss(m, b):
    return (
        F.cross_entropy(
            m(b[:, :-1]).flatten(0, 1), b[:, 1:].flatten(), reduction="none"
        )
        .view(len(b), -1)
        .mean(1)
    )


@torch.no_grad()
def evaluate(m, x):
    return torch.cat([loss(m, b) for b in x.split(24)]).numpy()


def train(arm, seed, x, rate):
    torch.manual_seed(seed)
    m = model(arm)
    opt = torch.optim.AdamW(m.parameters(), lr=rate)
    for b in x.split(16):
        opt.zero_grad(set_to_none=True)
        loss(m, b).mean().backward()
        nn.utils.clip_grad_norm_(m.parameters(), 1.0, error_if_nonfinite=True)
        opt.step()
    return m


def run(task):
    arm, seed = task
    path = HERE / f"{arm}-{seed}"
    if path.with_suffix(".npz").exists() and path.with_suffix(".pt").exists():
        return
    tr, val, test = corpus()
    x = tr[np.random.default_rng(seed).permutation(len(tr))[:8192]]
    val = val[np.random.default_rng(11).permutation(len(val))[:256]]
    rates = (0.003, 0.006) if arm not in ("B2", "B3", "Native") else (0.001, 0.003)
    scores = [
        evaluate(train(arm, seed, x[:1024], lr), val).mean().item() for lr in rates
    ]
    lr = rates[np.argmin(scores)]
    m = train(arm, seed, x, lr)
    torch.save(m.state_dict(), path.with_suffix(".pt"))
    results = {
        a: evaluate(deploy(m, a), test)
        for a in (("B0", "B1", "FP32") if arm == "B0" else (arm,))
    }
    np.savez(path, lr=lr, scores=scores, **results)
    print(task, lr, {k: v.mean().item() for k, v in results.items()}, flush=True)


if __name__ == "__main__":
    import multiprocessing as mp

    torch.set_num_threads(1)
    with mp.get_context("fork").Pool(int(os.environ.get("WORKERS", "7"))) as pool:
        list(
            pool.imap_unordered(
                run, [(a, s) for s in SEEDS for a in (sys.argv[1:] or ARMS)]
            )
        )

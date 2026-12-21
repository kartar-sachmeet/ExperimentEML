"""Resident forward, backward and projection SGD on a pretrained R1 block."""

import ctypes as C
import hashlib
import json
import sys
import time
from pathlib import Path
from statistics import median

import numpy as np
import torch
from safetensors import safe_open
from torch.nn import functional as F

from hardware.r1_training.bench import IDS, MODEL

M, H, D = 16, 1536, 8960
SHAPES = {
    "q": (H, H),
    "k": (256, H),
    "v": (256, H),
    "o": (H, H),
    "gate": (D, H),
    "up": (D, H),
    "down": (H, D),
}

PARAMS = [*SHAPES, "a", "b", "qbias", "kbias", "vbias"]


def inputs(layer):
    root = f"model.layers.{layer}."
    data = {}
    with safe_open(str(MODEL), framework="pt") as f:
        data["x"] = f.get_slice("model.embed_tokens.weight")[IDS].float()
        for key in SHAPES:
            prefix = (
                root
                + ("self_attn." if key in ("q", "k", "v", "o") else "mlp.")
                + key
                + "_proj."
            )
            data[key] = f.get_tensor(prefix + "weight").float()
            if key in ("q", "k", "v"):
                data[key + "bias"] = f.get_tensor(prefix + "bias").float()
        for k, name in [("a", "input_layernorm"), ("b", "post_attention_layernorm")]:
            data[k] = f.get_tensor(root + name + ".weight").float()
    phase = torch.outer(torch.arange(M), 10000.0 ** (-torch.arange(64) / 64)).repeat(
        1, 2
    )
    data.update(
        cos=phase.cos(),
        sin=phase.sin(),
        target=torch.randn(M, H, generator=torch.Generator().manual_seed(42)),
    )
    return data


def oracle(data):
    v = {k: t.double().requires_grad_(k in PARAMS or k == "x") for k, t in data.items()}

    def linear(x, k):
        return F.linear(x, v[k], v.get(k + "bias"))

    def norm(x, k):
        return x * torch.rsqrt(x.square().mean(-1, keepdim=True) + 1e-6) * v[k]

    def head(x, k):
        u = linear(x, k).view(M, -1, 128).transpose(0, 1)
        if k != "v":
            a, b = u.chunk(2, -1)
            u = u * v["cos"] + torch.cat((-b, a), -1) * v["sin"]
        return u if k == "q" else u.repeat_interleave(6, 0)

    x = norm(v["x"], "a")
    ctx = F.scaled_dot_product_attention(
        *(head(x, k) for k in ("q", "k", "v")), is_causal=True
    )
    h = v["x"] + linear(ctx.transpose(0, 1).reshape(M, H), "o")
    z = norm(h, "b")
    y = h + linear(F.silu(linear(z, "gate")) * linear(z, "up"), "down")
    ((y - v["target"]).square().mean()).backward()
    return {
        "out": y.detach(),
        "dx": v["x"].grad,
        **{"d" + k: v[k].grad for k in PARAMS},
    }


class Block:
    def __init__(self, data):
        self.idx = {}
        total = 0

        def add(k, size):
            nonlocal total
            assert k not in self.idx
            self.idx[k] = total
            total += size

        for k, v in data.items():
            add(k, v.numel())
        self.initial = total
        for key, width in {
            "norm": H,
            "Q": H,
            "K": 256,
            "V": 256,
            "prob": 192,
            "ctx": H,
            "h": H,
            "z": H,
            "gu": D,
            "out": H,
            "dy": H,
            "dgu": D,
            "dh": H,
            "dz": H,
            "dr": H,
            "dp": 192,
            "dqrot": H,
            "dkrot": 256,
            "dhidden": H,
            "dn": H,
            "dx": H,
        }.items():
            add(key, M * width)
        for k, (n, d) in SHAPES.items():
            for pre, width in [("y", n), ("g", n), ("back", d)]:
                add(pre + k, M * width)
        for k in PARAMS:
            add("d" + k, data[k].numel())
        for k in PARAMS:
            add("new" + k, data[k].numel())
        self.sizes = {k: data[k].numel() for k in PARAMS}
        self.mem = np.zeros(total, dtype="f")
        for key, t in data.items():
            self.mem[self.idx[key] : self.idx[key] + t.numel()] = t.numpy().ravel()
        self.lib = C.CDLL(str(Path(__file__).with_name("gpu.so").resolve()))
        self.lib.init.restype = C.c_char_p
        self.device = self.lib.init().decode()
        if self.device.startswith("error"):
            raise RuntimeError(self.device)
        self.lib.execute.argtypes = [
            C.c_void_p,
            C.c_size_t,
            C.c_void_p,
            C.c_int,
            C.c_size_t,
            C.c_size_t,
        ]
        self.run(None, 0, self.initial, True)

    def run(self, jobs, start=0, length=0, upload=False):
        code = self.lib.execute(
            self.mem.ctypes.data,
            len(self.mem) // 2,
            None if jobs is None else jobs.ctypes.data,
            (-1 if upload else -2) if jobs is None else len(jobs),
            start // 2,
            length // 2,
        )
        if code:
            raise RuntimeError(("Vulkan", code))

    def plan(self, mode, tiled=False):
        jobs = []

        def op(kind, size, *args):
            fields = [self.idx[a] if isinstance(a, str) else a for a in args]
            groups = size // 64
            gx = groups if groups <= 65535 else 256
            assert groups % gx == 0
            jobs.append(
                [4, gx, groups // gx, kind, *fields, *([0] * (8 - len(fields)))]
            )

        def gemm(k, phase, g=None):
            n, d = SHAPES[k]
            x = {"o": "ctx", "gate": "z", "up": "z", "down": "gu"}.get(k, "norm")
            gx = [
                n * (4 if mode >= 2 else 1),
                d // 64 * (16 if mode >= 2 else 2),
                d // 64,
            ][phase]
            jobs.append(
                [
                    mode,
                    d // 8 if tiled and phase == 1 else gx,
                    (n // 4 if tiled else n) if phase == 2 else 1,
                    phase + 2 if tiled and phase else phase,
                    n,
                    d,
                    *[
                        self.idx[a]
                        for a in (x, k, "y" + k, g or "g" + k, "back" + k, "d" + k)
                    ],
                ]
            )

        def backward(k, g=None):
            for phase in (1, 2):
                gemm(k, phase, g)

        def rotate(key, src, dest, reverse=0):
            n = SHAPES[key][0]
            op(2 + reverse, M * n, src, key + "bias", dest, "cos", "sin", n)

        mh = M * H
        op(0, M * 64, "x", "a", "norm")
        for k in ("q", "k", "v"):
            gemm(k, 0)
        rotate("q", "yq", "Q")
        rotate("k", "yk", "K")
        op(4, M * 256, "yv", "vbias", "V", 0, 0, 256)
        op(5, M * 12, "Q", "K", "prob")
        op(6, mh, "prob", "V", "ctx")
        gemm("o", 0)
        op(13, mh, "x", "yo", "h")
        op(0, M * 64, "h", "b", "z")
        gemm("gate", 0)
        gemm("up", 0)
        op(11, M * D, "ygate", "yup", "gu")
        gemm("down", 0)
        op(13, mh, "h", "ydown", "out")
        end = len(jobs)
        op(14, mh, "out", "target", "dy")
        backward("down", "dy")
        op(12, M * D, "ygate", "yup", "ggate", "backdown", "gup")
        backward("gate")
        backward("up")
        op(13, mh, "backgate", "backup", "dz")
        op(1, M * 64, "h", "b", "dr", "dz")
        op(13, mh, "dy", "dr", "dh")
        backward("o", "dh")
        op(8, M * 12, "prob", "V", "dp", "backo")
        op(7, mh, "dp", "K", "dqrot")
        op(9, M * 256, "dp", "Q", "dkrot")
        op(10, M * 256, "prob", "backo", "gv")
        rotate("q", "dqrot", "gq", 1)
        rotate("k", "dkrot", "gk", 1)
        for k in ("q", "k", "v"):
            backward(k)
        op(13, mh, "backq", "backk", "dhidden")
        op(13, mh, "dhidden", "backv", "dn")
        op(1, M * 64, "x", "a", "dx", "dn")
        op(13, mh, "dx", "dh", "dx")
        for k in ("q", "k", "v"):
            n = SHAPES[k][0]
            op(16, n, "g" + k, 0, "d" + k + "bias", 0, 0, n)
        op(17, H, "x", "dn", "da")
        op(17, H, "h", "dz", "db")
        for k in PARAMS:
            op(15, self.sizes[k], k, "d" + k, "new" + k)
        return np.array(jobs, dtype="u4"), end


def validate(block, expected, inputs):
    errors = {}
    a = block.idx
    block.run(None, a["out"], len(block.mem) - a["out"])
    for key, ref in expected.items():
        data = (
            torch.from_numpy(block.mem[a[key] : a[key] + ref.numel()])
            .reshape(ref.shape)
            .double()
        )
        err = float((data - ref).norm() / ref.norm())
        print(key, err, flush=True)
        if not err < 0.001:
            raise ArithmeticError(key, err)
        errors[key] = err
    for k in PARAMS:
        off = a["new" + k]
        y = inputs[k].double() - 0.01 * expected["d" + k]
        actual = torch.from_numpy(block.mem[off : off + y.numel()]).view_as(y)
        err = float((actual - y).norm() / y.norm())
        if not err < 0.001:
            raise ArithmeticError("update", k, err)
        errors["new" + k] = err
    return errors


def main(dest, tiled=False):
    data = inputs(0)
    b = Block(data)
    print(b.device, b.mem.nbytes, flush=True)
    ref = oracle(data)
    result = {
        "device": b.device,
        "hashes": {
            k: hashlib.sha256(v.numpy().tobytes()).hexdigest() for k, v in data.items()
        },
        "modes": {},
    }
    plans = []
    names = (
        ("dense_tiled", "eml_tiled")
        if tiled
        else ("dense", "eml", "dense_small", "eml_small")
    )
    for i, name in enumerate(names):
        jobs, end = b.plan(i, tiled)
        plans.append((name, jobs, end))
        b.run(jobs)
        print("validating", name, flush=True)
        result["modes"][name] = {
            "errors": validate(b, ref, data),
            "forward": [],
            "step": [],
            "q": [],
            "dx": [],
            "dw": [],
            "qkv": [],
            "mlp": [],
        }
    for i in range(26):
        for name, jobs, end in plans[i % len(plans) :] + plans[: i % len(plans)]:
            matrix = jobs[jobs[:, 0] != 4]
            q = matrix[matrix[:, 6] == b.idx["norm"]]
            assert len(q) == 9
            for tag, cmd in (
                ("forward", jobs[:end]),
                ("step", jobs),
                ("q", q[q[:, 7] == b.idx["q"]]),
                ("qkv", q),
                ("dx", matrix[matrix[:, 3] == (3 if tiled else 1)]),
                ("dw", matrix[matrix[:, 3] == (4 if tiled else 2)]),
                (
                    "mlp",
                    matrix[
                        (matrix[:, 6] == b.idx["z"]) | (matrix[:, 6] == b.idx["gu"])
                    ],
                ),
            ):
                # Phase probes reuse the preceding full step's resident operands.
                assert len(cmd) and cmd.flags.c_contiguous
                t = time.perf_counter_ns()
                b.run(cmd)
                elapsed = (time.perf_counter_ns() - t) / 1e6
                if i >= 2:
                    result["modes"][name][tag].append(elapsed)
            # Validate the actual resident data after all isolated phase probes.
            off = b.idx["out"]
            b.run(None, off, 64)
            np.testing.assert_allclose(
                b.mem[off : off + 64],
                ref["out"].flatten()[:64].numpy(),
                rtol=1e-3,
                atol=1e-3,
            )
        print("round", i, flush=True)
    for name, v in result["modes"].items():
        print(name, median(v["forward"]), median(v["step"]))
    Path(dest).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main(sys.argv[1], "--tiled" in sys.argv)

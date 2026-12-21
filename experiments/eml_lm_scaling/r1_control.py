"""Serve RTL-selected commands. Only the RTL cache persists keys and values."""

import atexit
import ctypes as C
import json
from collections import Counter

import numpy as np
import torch

from .qwen_integer import coefficients, quant
from .r1_hbm import fingerprint, require


class Controller:
    def __init__(self, path, prompt, decisions, delay=7):
        self.lib = C.CDLL(str(path.resolve()))
        self.lib.release_control.restype = None
        atexit.register(self.lib.release_control)
        self.lib.ack.argtypes = [C.c_void_p, C.c_uint, C.c_int]
        self.lib.begin_run.restype = None
        self.lib.begin_run(prompt, decisions, delay)
        self.fields = (C.c_uint64 * 9)()

    def command(self):
        op = self.lib.command(self.fields)
        require(op >= 0, "control fault")
        return op, tuple(self.fields)

    def ack(self, words=None, fail=False):
        if words is not None:
            require(
                words.is_contiguous()
                and words.dtype == torch.long
                and words.device.type == "cpu",
                "DMA",
            )
        code = self.lib.ack(
            words.data_ptr() if words is not None else None,
            words.numel() if words is not None else 1,
            fail,
        )
        require(code == 0, f"transfer {code}")


def controlled(engine, model, ids, build):
    control = Controller(build / "control.so", len(ids), 2)
    counts = Counter()
    steps = []
    keys = values = ctx = None

    def rotate(t):
        a, b = t.chunk(2, -1)
        return engine.op(
            engine.op(t, coeff[0], 1), engine.op(torch.cat([-b, a], -1), coeff[1], 1)
        )

    while True:
        op, (i, step, n, m, head, pos, token, cycles, stalls) = control.command()
        if op == 0:
            (build / "controller.json").write_text(
                json.dumps(
                    {"commands": dict(counts), "cycles": cycles, "stalls": stalls},
                    indent=2,
                )
                + "\n"
            )
            return steps
        layer = model.model.layers[i]
        att = layer.self_attn
        mlp = layer.mlp
        words = None
        counts[op] += 1
        match op:
            case 1:
                engine.projections = []
                engine.metrics = np.zeros(6, dtype=np.int64)
                layers = []
                cache = []
                coeff = coefficients(torch.arange(n - m, n), 128, 10000)
                x = quant(
                    model.model.embed_tokens.weight[
                        torch.tensor(ids if not step else [token])
                    ]
                )
            case 2:
                h = engine.rms(x, quant(layer.input_layernorm.weight))
            case 3:
                q = engine.project(att.q_proj, h, "q").view(m, 12, 128).transpose(0, 1)
            case 4:
                k = engine.project(att.k_proj, h, "k").view(m, 2, 128).transpose(0, 1)
            case 5:
                v = engine.project(att.v_proj, h, "v").view(m, 2, 128).transpose(0, 1)
            case 6:
                q = rotate(q)
            case 7:
                k = rotate(k)
            case 8:
                words = torch.stack((k, v)).permute(2, 0, 1, 3).contiguous()
                del k, v
            case 9:
                words = torch.empty(n, 2, 2, 128, dtype=torch.long)
            case 10:
                row = pos - (n - m)
                ctx[row, head] = engine.attention(
                    q[head, row : row + 1],
                    keys[head // 6, : pos + 1],
                    values[head // 6, : pos + 1],
                    torch.ones(1, pos + 1, dtype=torch.uint8),
                )[0]
            case 11:
                del keys, values
                o = engine.project(att.o_proj, ctx.flatten(1), "o")
            case 12:
                x = engine.op(x, o)
            case 13:
                z = engine.rms(x, quant(layer.post_attention_layernorm.weight))
            case 14:
                gate = engine.project(mlp.gate_proj, z, "gate")
            case 15:
                up = engine.project(mlp.up_proj, z, "up")
            case 16:
                gu = engine.op(gate, up, 2)
            case 17:
                down = engine.project(mlp.down_proj, gu, "down")
            case 18:
                x = engine.op(x, down)
                layers.append(fingerprint(x))
                print("layer", step, i + 1, engine.metrics.tolist(), flush=True)
            case 19:
                last = engine.rms(x[-1:], quant(model.model.norm.weight))
            case 20:
                y = engine.project(model.lm_head, last, "head")
            case 21:
                words = y
            case 22:
                require(token == int(y.argmax()), "argmax")
                steps.append(
                    {
                        "token": token,
                        "logits": fingerprint(y),
                        "layers": layers,
                        "cache": cache,
                        "projections": engine.projections,
                        "metrics": engine.metrics.tolist(),
                    }
                )
                print("decision", step, token, flush=True)
            case _:
                raise ValueError(op)
        control.ack(words)
        if op == 9:
            keys, values = words.permute(1, 2, 0, 3).contiguous().unbind()
            cache.append([fingerprint(keys), fingerprint(values)])
            ctx = torch.empty(m, 12, 128, dtype=torch.long)

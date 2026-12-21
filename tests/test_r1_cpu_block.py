import hashlib
import json
import unittest
from pathlib import Path
from statistics import median

import torch

from hardware.r1_cpu_block import bench


class CPUBlock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lib = bench.kernel.build()

    def test_log_operands_in_each_contraction(self):
        lib = self.lib

        class Shift:
            contract = lib.contract

            @staticmethod
            def encode(n, a, out):
                lib.encode(n, a, out)
                out += 1  # both operands doubled only in log space

        x = torch.linspace(-1, 1, 21).reshape(1, 3, 7).requires_grad_()
        w = torch.linspace(1, -1, 35).reshape(5, 7).requires_grad_()
        b = torch.ones(5, requires_grad=True)
        y = bench.SignedLinear.apply(x, w, b, Shift())
        g = torch.arange(15.0).reshape(1, 5, 3).transpose(1, 2)
        y.backward(g)
        torch.testing.assert_close(y, 4 * (x @ w.T) + b)
        torch.testing.assert_close(x.grad, 4 * (g @ w))
        torch.testing.assert_close(w.grad, 4 * (g[0].T @ x[0]))
        torch.testing.assert_close(b.grad, g.sum((0, 1)))

    def test_decoder_step(self):
        from transformers.models.qwen2.modeling_qwen2 import (
            Qwen2Config,
            Qwen2RotaryEmbedding,
        )

        calls = []
        lib = self.lib

        class Trace:
            encode = lib.encode

            @staticmethod
            def contract(mode, op, *args):
                calls.append((mode, op))
                lib.contract(mode, op, *args)

        c = Qwen2Config(
            hidden_size=32,
            intermediate_size=48,
            num_attention_heads=4,
            num_key_value_heads=2,
            num_hidden_layers=1,
        )
        c._attn_implementation = "eager"
        with torch.random.fork_rng(devices=[]):
            torch.random.default_generator.manual_seed(101)
            dense = bench.layer(c, None)
            signed = bench.layer(c, Trace())
            state = {k: v.clone() for k, v in dense.state_dict().items()}
            x = torch.randn(1, 6, 32)
            target = torch.randn_like(x)
            mask = torch.full((1, 1, 6, 6), -torch.inf).triu(1)
            rotary = Qwen2RotaryEmbedding(c)
            positions = torch.arange(6)[None]
            ref = bench.reference(c, x, state, target)
            for block in (dense, signed):
                result, _ = bench.step(block, state, x, target, mask, rotary, positions)
                bench.compare(result, ref)
                for name, initial in state.items():
                    torch.testing.assert_close(
                        result["updated/" + name],
                        initial - bench.LR * result["grad/" + name],
                    )
                changed = x.clone()
                changed[:, -1] += 2
                new, _ = bench.step(
                    block, state, changed, target, mask, rotary, positions
                )
                torch.testing.assert_close(
                    result["output"][:, :-1], new["output"][:, :-1]
                )
        self.assertCountEqual(calls, [(1, 0), (1, 1), (1, 2)] * 14)

    def test_guard(self):
        for bad in [float("nan"), float("inf"), 2.0]:
            with self.assertRaises(ArithmeticError):
                bench.compare({"dx": torch.tensor(bad)}, {"dx": torch.tensor(1.0)})

    def test_saved_trials(self):
        report = json.loads(
            (Path(__file__).resolve().parents[1] / bench.REPORT).read_text()
        )
        self.assertEqual(report["parameters"], 46797824)
        self.assertEqual(report["token_ids"], bench.kernel.IDS)
        self.assertEqual(len(report["shapes"]), 12)
        expected = {"loss", "output", "dx"} | {
            p + k for k in report["shapes"] for p in ("grad/", "updated/")
        }
        for errors in (*report["vs_fp64"].values(), report["signed_log_vs_blas"]):
            self.assertEqual(set(errors), expected)
            for v in errors.values():
                self.assertLess(v["relative_l2"], 1e-4)
                self.assertLessEqual(
                    v["max_abs"], bench.ATOL + bench.RTOL * v["ref_peak"]
                )
        rows = report["trials_ns"]
        self.assertEqual(
            [(r["pair"], r["mode"]) for r in rows],
            [
                (i, m)
                for i in range(bench.PAIRS)
                for m in (bench.MODES if i % 2 == 0 else bench.MODES[::-1])
            ],
        )
        for mode in bench.MODES:
            hashes = report["sha256"][mode]
            self.assertEqual(set(hashes), expected)
            checksum = hashlib.sha256(
                json.dumps(hashes, sort_keys=True).encode()
            ).hexdigest()
            trials = [r for r in rows if r["mode"] == mode]
            for r in trials:
                self.assertEqual(r["sha256"], checksum)
                self.assertEqual(
                    r["step"], r["forward_loss"] + r["backward"] + r["sgd"]
                )
            for phase, value in report["median_ms"][mode].items():
                self.assertEqual(value, median(r[phase] for r in trials) / 1e6)

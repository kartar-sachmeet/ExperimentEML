"""Track 5 offline checks. No model training or proving is required."""

import json
import unittest
from pathlib import Path

import numpy as np
import torch

from experiments.fast_bilinear_gate.audit import audit
from experiments.wave_killtest import run
from experiments.wave_killtest.account import account
from experiments.wave_killtest.pack import pack
from experiments.wave_killtest.probe import prompts, scan

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/research/WAVE_AND_BILINEAR_KILLTEST.json"


class Mechanics(unittest.TestCase):
    def test_pin(self):
        train, val, test = run.corpus()
        self.assertEqual(
            [tuple(x.shape) for x in (train, val, test)],
            [(58222, 129), (3885, 129), (5274, 129)],
        )

    def test_bytes(self):
        torch.manual_seed(101)
        for a in run.ARMS + ["FP32", "B1"]:
            m = run.model("B0" if a in ("B1", "FP32") else a)
            if a == "B1":
                with torch.no_grad():
                    m.output.weight.normal_()
            self.assertEqual(len(pack(m, a)), account(a)["total_bytes"], a)
        for a in ["B1", "W2", "W1", "Byte", "Small", "Small32", "Group", "DCT"]:
            self.assertEqual(account(a)["total_bytes"], 86240)
        self.assertEqual(account("B1")["bytes"]["scales"], 2848 * 4)
        self.assertEqual(account("W2")["bytes"]["frequency"], 148 * 4)

    def test_factorization(self):
        torch.manual_seed(202)
        f = run.Factor(torch.nn.Linear(60, 60), 11, "W2")
        x = torch.randn(3, 60)
        angles = f.freq[:, None] * torch.arange(60)
        u, v = f.u.chunk(2, 1)
        matrix = (u @ angles.cos() + v @ angles.sin()) * (2 / 60) ** 0.5
        torch.testing.assert_close(f(x), x @ matrix.T + f.bias)
        f(x).sum().backward()
        self.assertGreater(f.freq.grad.abs().sum().item(), 0)
        self.assertEqual(account("W2")["contexts"], account("Flop")["contexts"])
        self.assertGreater(account("W2")["carrier_sin_cos"], 0)

    def test_causal_state(self):
        torch.manual_seed(303)
        m = run.model("W3").blocks[0]
        m.quant = False
        x = torch.randn(3, 32, 60)
        y = m(x, None)
        torch.testing.assert_close(y, scan(m, x, None), atol=1e-5, rtol=1e-5)
        torch.testing.assert_close(y[:, :13], m(x[:, :13], None), atol=1e-5, rtol=1e-5)
        for a, b in [("W3", "Real"), ("W4", "Real4"), ("Hybrid", "RealHybrid")]:
            for k in a, b:
                c = account(k)
                self.assertEqual((c["parameters"], c["total_bytes"]), (100064, 200128))
            for t in [128, 512, 2048, 8192]:
                u, v = [account(k)["contexts"][t] for k in (a, b)]
                for key in ("state", "kv", "macs", "read_previous", "write"):
                    self.assertEqual(u[key], v[key])
                self.assertEqual(
                    u["read_previous"] + u["write"], u["total"] + u["state"]
                )
                self.assertGreater(u["update_flops"], v["update_flops"])
        self.assertEqual(
            account("Hybrid")["contexts"][512]["total"], 2 * 104 * 4 + 2 * 52 * 4 * 512
        )

    def test_scope_oracle(self):
        for t in [128, 512]:
            for h in [1, 2, 3]:
                x, y = prompts(9000 + h, 128, t, True, h)
                self.assertEqual(x.shape, (256, t))
                self.assertTrue((y[::2] != y[1::2]).all())
                for row, answer in zip(x, y):
                    s = bytes(row.tolist()).decode()
                    head, tail = s.split(".", 1)
                    edges, query = tail.lstrip(".").split(" find ")
                    bindings = dict(e.split("=") for e in edges.split(" | ") if e)
                    k, v = head.split("accept ")[1].split()[0].split("=")
                    self.assertEqual(k + "=", query)
                    for _ in range(h - 1):
                        v = bindings[v]
                    self.assertEqual(ord(v), int(answer))

    def test_symmetric_upper_bound(self):
        for n in [2, 3, 4]:
            basis = []
            for i in range(n):
                for j in range(i, n):
                    a = np.zeros((n, n), dtype=int)
                    a[i, j] = a[j, i] = 1
                    basis.append(a)
            for a in basis:
                for b in basis:
                    out = a.sum(1)[:, None] * b
                    for i in range(n):
                        for j in range(i + 1, n):
                            term = a[i, j] * (b[j] - b[i])
                            out[i] += term
                            out[j] -= term
                    np.testing.assert_array_equal(out, a @ b)
            self.assertEqual(n * len(basis), {2: 6, 3: 18, 4: 40}[n])


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads(REPORT.read_text())

    def test_complete(self):
        self.assertEqual(self.r["seeds"], [101, 202, 303])
        self.assertEqual(self.r["spend_usd"], 0)
        self.assertEqual(self.r["train_tokens"], 1048576)
        for a, row in self.r["arms"].items():
            base = "B0" if a in ("B1", "FP32") else a
            for payload in self.r["payloads"][a]:
                self.assertEqual(payload["bytes"], row["cost"]["total_bytes"])
                self.assertEqual(len(payload["sha256"]), 64)
            for i, s in enumerate(run.SEEDS):
                with np.load(run.HERE / f"{base}-{s}.npz") as z:
                    self.assertEqual(z[a].shape, (5274,))
                    self.assertAlmostEqual(
                        z[a].mean(dtype=np.float64),
                        row["loss"]["per_seed"][i],
                        places=10,
                    )
                    self.assertEqual(
                        float(z["lr"]),
                        (
                            [0.001, 0.003]
                            if base in ("B2", "B3", "Native")
                            else [0.003, 0.006]
                        )[z["scores"].argmin()],
                    )
            if "probes" in row:
                for p in row["probes"]:
                    self.assertEqual(len(p["retrieval"]), 6)
                    for hits, pairs in p["retrieval"].values():
                        self.assertTrue(0 <= 2 * pairs <= hits <= 256)
        for k, v in self.r["paired_delta"].items():
            a, b = k.split("-")
            np.testing.assert_allclose(
                v["per_seed"],
                np.subtract(*(self.r["arms"][i]["loss"]["per_seed"] for i in (a, b))),
                atol=1e-7,
            )
            self.assertLessEqual(v["ci95"][0], v["mean"])
            self.assertGreaterEqual(v["ci95"][1], v["mean"])

    def test_wave_decisions(self):
        gates = self.r["gates"]
        self.assertGreater(self.r["paired_delta"]["W2-B1"]["mean"], 0.03)
        self.assertEqual(gates["D2"]["verdict"], "STOP_WAVE_DIRECTION2")
        for a, b in [("W3", "Real"), ("W4", "Real4"), ("Hybrid", "RealHybrid")]:
            row = self.r["arms"][a]
            check = gates["D3_checks"][a]
            self.assertEqual(
                check["stable"],
                max(row["int8_delta"]) <= 0.01
                and all(p["unstable"] == 0 for p in row["probes"]),
            )
            self.assertAlmostEqual(
                check["memory_reduction"],
                1 - account(a)["contexts"][512]["total"] / 491520,
            )
            if a != "W3" and gates["D3_" + a] in (
                "PASS_D3",
                "CONDITIONAL_SOFTWARE_ONLY",
            ):
                self.assertTrue(check["competitive"] and check["stable"])
                self.assertTrue(check["phase"] or gates["D3_checks"]["W3"]["phase"])
                if check["sheet_conversions"] == 0:
                    self.assertEqual(gates["D3_" + a], "CONDITIONAL_SOFTWARE_ONLY")
        # Round 2 adversarial regressions: Real controls already clear B0-relative gates,
        # and Hybrid regresses on direct scope reversal vs RealHybrid.
        self.assertTrue(gates["D3_checks"]["W4"]["real_control_competitive"])
        self.assertTrue(gates["D3_checks"]["Hybrid"]["real_control_competitive"])
        self.assertTrue(gates["D3_checks"]["W4"]["beats_real_scope"])
        self.assertFalse(gates["D3_checks"]["Hybrid"]["beats_real_scope"])
        self.assertLess(gates["D3_checks"]["Hybrid"]["scope_vs_real"], -0.08)

    def test_deploy_bf16_hooks_cover_native_arms(self):
        for arm in ("B2", "Native"):
            d = run.deploy(run.model(arm), arm)
            target_types = ("FrozenProjection", "FullSinh")
            matched = [
                l for l in d.modules() if type(l).__name__ in target_types
            ]
            self.assertGreater(len(matched), 0, arm)
            for l in matched:
                self.assertGreater(len(l._forward_pre_hooks), 0, arm)

    def test_bilinear_commutative_and_bn254_isomorphism(self):
        k = audit()
        self.assertEqual(k["mat333_23mult"]["commutative_upper"], 21)
        self.assertEqual(
            k["mat333_23mult"]["commutative_classification"], "SUBOPTIMAL_COMMUTATIVE"
        )
        self.assertEqual(
            k["sym4_matmul_44mult"]["commutative_classification"],
            "SUBOPTIMAL_COMMUTATIVE",
        )
        # Verify BN254 p == 1 (mod 4) enables 7-mult quaternion & 14-mult cmat2.
        p = 21888242871839275222246405745257275088548364400416034343698204186575808495617
        self.assertEqual(p % 4, 1)
        g = 5
        while pow(g, (p - 1) // 2, p) == 1:
            g += 1
        s = pow(g, (p - 1) // 4, p)
        self.assertEqual((s * s) % p, p - 1)
        inv2 = pow(2, p - 2, p)
        inv2s = pow(2 * s, p - 2, p)

        def strassen2(A, B):
            a, b, c, d = A
            e, f, g_, h = B
            m1 = (a + d) * (e + h) % p
            m2 = (c + d) * e % p
            m3 = a * (f - h) % p
            m4 = d * (g_ - e) % p
            m5 = (a + b) * h % p
            m6 = (c - a) * (e + f) % p
            m7 = (b - d) * (g_ + h) % p
            return [
                (m1 + m4 - m5 + m7) % p,
                (m3 + m5) % p,
                (m2 + m4) % p,
                (m1 - m2 + m3 + m6) % p,
            ]

        rng = np.random.default_rng(77)
        for _ in range(16):
            qa = [int(rng.integers(0, 10**9)) for _ in range(4)]
            qb = [int(rng.integers(0, 10**9)) for _ in range(4)]
            ref = [
                (qa[0] * qb[0] - qa[1] * qb[1] - qa[2] * qb[2] - qa[3] * qb[3]) % p,
                (qa[0] * qb[1] + qa[1] * qb[0] + qa[2] * qb[3] - qa[3] * qb[2]) % p,
                (qa[0] * qb[2] - qa[1] * qb[3] + qa[2] * qb[0] + qa[3] * qb[1]) % p,
                (qa[0] * qb[3] + qa[1] * qb[2] - qa[2] * qb[1] + qa[3] * qb[0]) % p,
            ]
            to_m2 = lambda q: [
                (q[0] + s * q[1]) % p,
                (q[2] + s * q[3]) % p,
                (-q[2] + s * q[3]) % p,
                (q[0] - s * q[1]) % p,
            ]
            C = strassen2(to_m2(qa), to_m2(qb))
            got = [
                (C[0] + C[3]) * inv2 % p,
                (C[0] - C[3]) * inv2s % p,
                (C[1] - C[2]) * inv2 % p,
                (C[1] + C[2]) * inv2s % p,
            ]
            self.assertEqual(got, ref)

    def test_prover_qap_domain_and_paired_ratios(self):
        p = self.r["prover"]
        a, b = p["medians"]["reference"], p["medians"]["fast"]
        # Both circuits (+129 instance vars) land in the same 2^13 = 8192 QAP FFT domain.
        for c in (int(a["constraints"]), int(b["constraints"])):
            dom = 1 << (c + 129 - 1).bit_length()
            self.assertEqual(dom, 8192)
        # Denser linear combinations in quat_8mult slow witness/synthesis/inlining.
        self.assertGreater(b["witness_ms"], a["witness_ms"])
        self.assertGreater(b["synthesis_ms"], a["synthesis_ms"])
        self.assertGreater(b["inline_ms"], a["inline_ms"])
        paired = [
            r["prove_ms"] / f["prove_ms"]
            for r, f in zip(p["trials"]["reference"], p["trials"]["fast"])
        ]
        self.assertEqual(len(paired), 8)
        self.assertLess(float(np.median(paired)), 1.10)

    def test_bilinear(self):
        self.assertEqual(self.r["kernels"], audit())
        self.assertEqual(sum(x["products"] for x in audit().values()), 197)
        self.assertEqual(sum(x["naive"] for x in audit().values()), 335)
        self.assertEqual(set(audit()), set(self.r["c99"]))
        self.assertIn(
            "signed integer overflow", self.r["overflow"]["3954548^"]["stderr"]
        )
        self.assertEqual(int(self.r["overflow"]["working"]["stdout"]), 2**62)
        for trials in self.r["c99"].values():
            for n in ("256", "4096", "65536"):
                row = trials[n]
                self.assertEqual(len(row["pairs_ns"]), 12)
                r, f = np.median(row["pairs_ns"], axis=0)
                self.assertAlmostEqual(row["speedup"], r / f)
        p = self.r["prover"]
        a, b = [p["medians"][k] for k in ("reference", "fast")]
        self.assertEqual((a["constraints"], b["constraints"]), (4736, 4480))
        self.assertAlmostEqual(p["amdahl"], 4736 / 4480)
        self.assertAlmostEqual(p["prove_speedup"], a["prove_ms"] / b["prove_ms"])
        self.assertLess(p["amdahl"], 1.10)
        self.assertEqual(self.r["gates"]["bilinear"], "PARK_REFERENCE_LIBRARY")

"""$0 local CPU unit + end-to-end smoke tests for the pre-registered Centered FP8-E4M3 control harness."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import torch

from experiments.log8_7b_heldout import launch_centered_fp8_runpod as launcher
from experiments.log8_7b_heldout import run_centered_fp8_control as rcf
from experiments.log8_7b_heldout import tiny


class TestCenteredFP8Control(unittest.TestCase):
    def test_arms_match_preregistration(self):
        names = [a["name"] for a in rcf.ARMS]
        self.assertEqual(
            names,
            [
                "BF16",
                "Log8-center8",
                "FP8-E4M3-uncentered",
                "FP8-E4M3-centered",
                "INT8-centered",
                "SmoothLog8-center8",
                "SmoothFP8-centered",
                "SmoothINT8-centered",
            ],
        )
        for arm in rcf.ARMS:
            if arm["smooth_alpha"] > 0:
                self.assertEqual(arm["smooth_alpha"], 0.5)
                self.assertTrue(arm["center_keys"])

    def test_fp8_e4m3_unit_sanity_and_bounds(self):
        sanity = rcf.verify_fp8_quantizer_unit_sanity()
        self.assertTrue(sanity["passed"], msg=f"FP8 sanity failed: {sanity}")
        x = torch.tensor([[0.0, 1e-6, 0.01, 1.0, 100.0, -448.0, 1000.0]])
        q = rcf.fp8_e4m3_dequant(x)
        self.assertTrue(torch.isfinite(q).all().item())
        self.assertEqual(q[0, 0].item(), 0.0)
        self.assertAlmostEqual(q[0, -1].item(), 1000.0, places=3)

    def test_step0_diagnostic_exposes_dc_offset_erasure_and_centering_rescue(self):
        torch.manual_seed(0)
        b, h, t, d = 2, 4, 16, 64
        k0 = torch.full((b, h, 1, d), 100.0)
        dk = torch.randn(b, h, t, d) * 1.0
        dk[:, :, 0, :] = 0.0
        key = k0 + dk

        diag = rcf.diagnose_key_quant_error(key)
        fp8 = diag["formats"]["fp8_e4m3"]
        int8 = diag["formats"]["int8"]
        self.assertEqual(fp8["raw_nonfinite"], 0)
        self.assertEqual(fp8["centered_nonfinite"], 0)
        self.assertGreater(fp8["uncentered_rel_err_on_delta_k"], 0.80)
        self.assertLess(fp8["centered_rel_err_on_delta_k"], 0.05)
        self.assertLess(int8["uncentered_rel_err_on_delta_k"], fp8["uncentered_rel_err_on_delta_k"])
        self.assertLess(int8["centered_rel_err_on_delta_k"], 0.05)

    def test_preregistered_verdict_classifier(self):
        self.assertEqual(rcf.classify_preregistered_verdict([0.001, 0.020]), "LOG8_MORE_ACCURATE")
        self.assertEqual(rcf.classify_preregistered_verdict([-0.020, -0.001]), "FP8_MORE_ACCURATE")
        self.assertEqual(rcf.classify_preregistered_verdict([-0.003, 0.004]), "PRACTICAL_TIE_WITHIN_0.005")
        self.assertEqual(rcf.classify_preregistered_verdict([-0.012, 0.004]), "UNRESOLVED")

    def test_left_padded_centering_every_centered_arm_prefill_and_cached_decode(self):
        """Every centered arm (Log8, FP8, INT8) subtracts the first REAL token key on left-padded rows
        during BOTH prefill AND every cached decode step of model.generate."""
        model = tiny.model("qwen2", seed=0)
        self.assertIsNotNone(model.model.layers[0].self_attn.k_proj.bias)
        tok = rcf.TinyBatchTokenizer(vocab=tiny.TINY["vocab_size"])

        # Two prompts of strictly different lengths -> row 0 gets left-padded with pad_token_id=0!
        probs = [
            {"id": "short", "question": "1+1?", "gold": "2"},
            {"id": "long", "question": "What is twelve plus thirty-four minus five?", "gold": "41"},
        ]

        # Confirm genuine non-zero left-padding offset on row 0
        tok.padding_side = "left"
        enc = tok([f"Question: {p['question']}\nAnswer:" for p in probs], return_tensors="pt", padding=True)
        ft_expected = enc["attention_mask"].argmax(dim=1)
        self.assertGreater(int(ft_expected[0].item()), 0, "Row 0 must be genuinely left-padded")
        self.assertEqual(int(ft_expected[1].item()), 0, "Row 1 must start at index 0")
        pad_len = int(ft_expected[0].item())

        for arm_name in ("Log8-center8", "FP8-E4M3-centered", "INT8-centered"):
            arm = rcf.ARMS_BY_NAME[arm_name]
            observed_batched: list[tuple[int, torch.Tensor, torch.Tensor, torch.Tensor]] = []

            def obs_b(li, k_raw, k_in, idx):
                observed_batched.append((li, k_raw.clone(), k_in.clone(), idx.clone()))

            res_b = rcf.eval_gsm8k_batched(
                model,
                tok,
                probs,
                fmt=arm["fmt"],
                center_keys=arm["center_keys"],
                device="cpu",
                batch_size=2,
                max_new_tokens=4,
                fp32_attn=True,
                fewshot_prefix="",
                key_observer=obs_b,
            )

            # Must have observed BOTH prefill (seq_len == prompt_len) AND cached decode steps (seq_len > prompt_len)!
            seq_lens = sorted({int(t[1].size(2)) for t in observed_batched})
            self.assertGreaterEqual(len(seq_lens), 2, f"{arm_name}: expected prefill + cached decode steps, got {seq_lens}")

            for li, k_raw, k_in, idx in observed_batched:
                self.assertEqual(idx.tolist(), [pad_len, 0], f"{arm_name} layer {li}: wrong first_tok_idx")
                # On EVERY step (prefill AND cached decode), first REAL token key must be exactly 0!
                self.assertTrue(
                    torch.allclose(k_in[0, :, pad_len, :], torch.zeros_like(k_in[0, :, pad_len, :]), atol=1e-6),
                    f"{arm_name} layer {li} T={k_in.size(2)}: row 0 first REAL token key was NOT zeroed!",
                )
                self.assertTrue(
                    torch.allclose(k_in[1, :, 0, :], torch.zeros_like(k_in[1, :, 0, :]), atol=1e-6),
                    f"{arm_name} layer {li} T={k_in.size(2)}: row 1 first REAL token key was NOT zeroed!",
                )
                # And PAD token 0 on row 0 must NOT be what was subtracted (since pad != real key)!
                self.assertGreater(
                    float(k_in[0, :, 0, :].abs().max().item()),
                    1e-4,
                    f"{arm_name}: row 0 PAD token key is zero -> hook subtracted PAD token instead of first real token!",
                )

            # Cross-check unpadded batch=1 generation parity on row 0 (left-padded row)
            res_1 = rcf.eval_gsm8k_batched(
                model,
                tok,
                [probs[0]],
                fmt=arm["fmt"],
                center_keys=arm["center_keys"],
                device="cpu",
                batch_size=1,
                max_new_tokens=4,
                fp32_attn=True,
                fewshot_prefix="",
            )
            self.assertEqual(
                res_b["items"][0]["gen_ids"],
                res_1["items"][0]["gen_ids"],
                f"{arm_name}: left-padded B=2 diverged from unpadded B=1 on row 0!",
            )

        # Contrast: uncentered FP8 must NOT zero the first real token key
        obs_unc: list[torch.Tensor] = []
        rcf.eval_gsm8k_batched(
            model,
            tok,
            probs,
            fmt="fp8_e4m3",
            center_keys=False,
            device="cpu",
            batch_size=2,
            max_new_tokens=2,
            fp32_attn=True,
            fewshot_prefix="",
            key_observer=lambda li, kr, ki, idx: obs_unc.append(ki.clone()),
        )
        self.assertGreater(float(obs_unc[0][0, :, pad_len, :].abs().max().item()), 1e-3)

    def test_step0_halts_before_test_scoring_on_bug(self):
        """If Step 0 detects a NaN/bug in fp8_e4m3_dequant, main() halts and NEVER scores fresh_v2."""
        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            out_path = Path(td) / "bug_halt.json"
            orig_fp8 = rcf.fp8_e4m3_dequant

            def buggy_fp8(x: torch.Tensor) -> torch.Tensor:
                out = orig_fp8(x)
                out = out.clone()
                out.reshape(-1)[0] = float("nan")
                return out

            with mock.patch.object(rcf, "fp8_e4m3_dequant", side_effect=buggy_fp8):
                with self.assertRaises(rcf.Step0DiagnosticFailure):
                    rcf.main([
                        "--models", "qwen2.5-7b",
                        "--device", "cpu",
                        "--smoke",
                        "--skip-gsm8k",
                        "--out", str(out_path),
                    ])

            saved = json.loads(out_path.read_text())
            qrec = saved["models"]["qwen2.5-7b"]
            self.assertFalse(qrec["step0_calibration_diag"]["passed"])
            self.assertEqual(qrec["fresh_v2_means"], {}, "fresh_v2 must NOT be scored after Step 0 fails!")

    def test_gpu_harness_anchor_check_fails_closed(self):
        # Verified Qwen2.5-7B float-hook values (BF16 exact match, active Log8 hooks, bounded below full integer Block)
        ok = rcf.verify_gpu_harness_anchors("qwen2.5-7b", 2.099109, 2.103843, smoke=False)
        self.assertTrue(ok["passed"])
        self.assertGreater(ok["exact_block_minus_float_hook_gap"], 0.0)
        # Fails if BF16 drifts from exact anchor
        with self.assertRaises(rcf.HarnessAnchorFailure):
            rcf.verify_gpu_harness_anchors("qwen2.5-7b", 2.5000, 2.5050, smoke=False)
        # Fails if Log8 hook was a silent no-op (log8 == bf16)
        with self.assertRaises(rcf.HarnessAnchorFailure):
            rcf.verify_gpu_harness_anchors("qwen2.5-7b", 2.0991, 2.0991, smoke=False)
        # Fails if Log8 collapses above exact-integer Block + tolerance
        with self.assertRaises(rcf.HarnessAnchorFailure):
            rcf.verify_gpu_harness_anchors("llama3.1-8b", 2.1172, 2.4000, smoke=False)

    def test_incremental_save_persists_prior_arms_on_late_crash(self):
        """A crash on arm #4 leaves arms #1-#3 already saved on disk."""
        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            out_path = Path(td) / "partial.json"
            orig_eval = rcf.eval_doc_nlls
            calls = {"n": 0}

            def flaky_eval(*args, **kwargs):
                calls["n"] += 1
                # Step 0 makes 2 calls (fp8 + bf16), then fresh_v2 arms start at call 3
                if calls["n"] == 6:  # crash on 4th fresh_v2 arm (FP8-E4M3-centered)
                    raise RuntimeError("simulated mid-run OOM")
                return orig_eval(*args, **kwargs)

            with mock.patch.object(rcf, "eval_doc_nlls", side_effect=flaky_eval):
                with self.assertRaises(RuntimeError):
                    rcf.main([
                        "--models", "qwen2.5-7b",
                        "--device", "cpu",
                        "--smoke",
                        "--skip-gsm8k",
                        "--out", str(out_path),
                    ])

            saved = json.loads(out_path.read_text())
            means = saved["models"]["qwen2.5-7b"]["fresh_v2_means"]
            self.assertIn("BF16", means)
            self.assertIn("Log8-center8", means)
            self.assertIn("FP8-E4M3-uncentered", means)
            self.assertNotIn("FP8-E4M3-centered", means)

    def test_main_end_to_end_cpu_smoke_qwen2_and_llama(self):
        """Run main() end-to-end on CPU with tiny random Qwen2 (w/ k_proj.bias) + Llama,
        short docs, and 4 left-padded GSM8K prompts of different lengths, verifying that
        BOTH models finish fresh_v2 BEFORE either model starts GSM8K."""
        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            out_path = Path(td) / "e2e_smoke.json"
            rc = rcf.main([
                "--models", "qwen2.5-7b", "llama3.1-8b",
                "--device", "cpu",
                "--smoke",
                "--gsm8k-batch", "2",
                "--out", str(out_path),
            ])
            self.assertEqual(rc, 0)
            data = json.loads(out_path.read_text())
            self.assertIn("qwen2.5-7b", data["models"])
            self.assertIn("llama3.1-8b", data["models"])
            self.assertIn("simulated_format_hooks_not_exact_integer_hardware", data["evaluation_scope"])

            # Verify Phase 1 (fresh_v2 for BOTH models) completes BEFORE Phase 2 (any GSM8K)!
            log = data["stage_log"]
            q_fresh_done = log.index("qwen2.5-7b:fresh_v2_done")
            l_fresh_done = log.index("llama3.1-8b:fresh_v2_done")
            first_gsm = min(i for i, s in enumerate(log) if ":gsm8k" in s)
            self.assertLess(q_fresh_done, first_gsm, "Qwen fresh_v2 must finish before any GSM8K")
            self.assertLess(l_fresh_done, first_gsm, "Llama fresh_v2 must finish before any GSM8K")

            for mk in ("qwen2.5-7b", "llama3.1-8b"):
                rec = data["models"][mk]
                self.assertEqual(rec["last_completed_stage"], "done")
                step0 = rec["step0_calibration_diag"]
                self.assertTrue(step0["passed"])
                self.assertEqual(step0["n_layers_covered"], step0["n_layers_expected"])
                self.assertEqual(step0["n_layers_covered"], 2)
                self.assertIn("aggregate_lin_scaled_at_448_rate", step0)
                self.assertIn("aggregate_k_scaled_at_448_rate", step0)
                self.assertEqual(len(step0["calibration_generation_traces"]["BF16"]), 4)
                self.assertEqual(len(step0["calibration_generation_traces"]["FP8-E4M3-uncentered"]), 4)
                self.assertTrue(rec["harness_anchor_check"]["passed"])
                self.assertEqual(len(rec["fresh_v2_means"]), 8)
                self.assertEqual(len(rec["gsm8k_300_v2"]), 8)
                self.assertTrue(rec["gsm8k_batch_parity_gate"]["passed"])
                self.assertIn("verdict", rec["primary_unsmoothed_fp8_minus_log8"])
                self.assertIn("verdict", rec["primary_smoothed_fp8_minus_log8"])

    def test_upload_bundle_isolated_unpack_smoke_and_corpus_verify(self):
        """Unpack explicit upload bundle into an empty /dev/shm dir (zero main-repo fallback),
        verify tiny size (<5 MB), corpus.verify(), load_v2_splits(), and --smoke end-to-end."""
        import os
        import subprocess
        import sys
        import tarfile

        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            bundle_path = Path(td) / "bundle.tar.gz"
            unpack_dir = Path(td) / "unpacked"
            unpack_dir.mkdir()
            stats = launcher.create_upload_bundle(repo_root, bundle_path)
            self.assertLess(stats["gz_bytes"], 5 * 1024 * 1024, f"Bundle too large: {stats}")
            self.assertLess(stats["raw_bytes"], 15 * 1024 * 1024, f"Unpacked bundle too large: {stats}")

            with tarfile.open(bundle_path, "r:gz") as tf:
                tf.extractall(unpack_dir, filter="data")

            env = {
                k: v for k, v in os.environ.items() if k != "PYTHONPATH"
            }
            env["PYTHONPATH"] = str(unpack_dir)
            out_json = Path(td) / "isolated_smoke.json"

            # 1) Verify corpus.verify() and load_v2_splits() work purely inside unpacked folder
            chk = subprocess.run(
                [
                    sys.executable, "-c",
                    "from experiments.log8_7b_heldout import corpus, run_gaps_gpu as rgg; "
                    "m1, h1, c1 = corpus.verify(); "
                    "m2, f2, g300, d25 = rgg.load_v2_splits(); "
                    "assert len(c1) == 128 and len(f2) == 96 and len(g300) == 300 and len(d25) == 25; "
                    "print('ISOLATED_CORPUS_OK', len(c1), len(f2), len(g300), len(d25))",
                ],
                cwd=unpack_dir,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(chk.returncode, 0, msg=f"Isolated corpus check failed:\n{chk.stdout}\n{chk.stderr}")
            self.assertIn("ISOLATED_CORPUS_OK", chk.stdout)

            # 2) Run --smoke end-to-end purely inside unpacked folder (no main repo on PYTHONPATH!)
            sm = subprocess.run(
                [
                    sys.executable, "-m", "experiments.log8_7b_heldout.run_centered_fp8_control",
                    "--models", "qwen2.5-7b", "llama3.1-8b",
                    "--device", "cpu",
                    "--smoke",
                    "--skip-gsm8k",
                    "--out", str(out_json),
                ],
                cwd=unpack_dir,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(sm.returncode, 0, msg=f"Isolated --smoke failed:\n{sm.stdout}\n{sm.stderr}")
            saved = json.loads(out_json.read_text())
            self.assertEqual(saved["models"]["qwen2.5-7b"]["last_completed_stage"], "done")
            self.assertEqual(saved["models"]["llama3.1-8b"]["last_completed_stage"], "done")

    def test_launcher_price_cap_tier_selection_and_post_create_abort(self):
        """Enforce SECURE-only cloud, pre-launch cap, and immediate post-create termination if costPerHr > cap."""
        # SECURE cloud under cap passes; over cap or missing stock stops!
        self.assertEqual(
            launcher.select_secure_price_under_cap(
                {"id": "NVIDIA A100-SXM4-80GB", "secureCloud": True, "securePrice": 2.19,
                 "lowestPrice": {"uninterruptablePrice": 2.19, "stockStatus": "High"}},
                3.20,
            ),
            2.19,
        )
        with self.assertRaises(RuntimeError):
            launcher.select_secure_price_under_cap(
                {"id": "NVIDIA H100 80GB HBM3", "secureCloud": True, "securePrice": 4.39,
                 "lowestPrice": {"uninterruptablePrice": 4.39, "stockStatus": "High"}},
                3.20,
            )
        with self.assertRaises(RuntimeError):
            launcher.select_secure_price_under_cap(
                {"id": "NVIDIA H100 PCIe", "secureCloud": True, "securePrice": 2.89,
                 "lowestPrice": {"uninterruptablePrice": None, "stockStatus": None}},
                3.20,
            )
        with self.assertRaises(RuntimeError):
            launcher.verify_created_cost_under_cap({"id": "pod-bad", "costPerHr": 4.25}, 3.20)

        # Full launcher path: mock over-cap costPerHr -> MUST call terminate_pod_verified immediately!
        created_calls: list[dict] = []

        def fake_public_gql(query, variables=None, timeout=30):
            return {"gpuTypes": [{
                "id": "NVIDIA H100 80GB HBM3", "secureCloud": True, "securePrice": 2.99,
                "lowestPrice": {"uninterruptablePrice": 2.99, "stockStatus": "High"},
            }]}

        def fake_create_pod(api_key, **kwargs):
            created_calls.append(kwargs)
            return {"id": "pod-overpriced", "name": "test", "costPerHr": 4.39}

        with mock.patch.dict("os.environ", {"RUNPOD_API_KEY": "k", "HF_TOKEN": "t"}), \
             mock.patch.object(launcher, "_public_gql", side_effect=fake_public_gql), \
             mock.patch.object(launcher, "create_pod_v2", side_effect=fake_create_pod), \
             mock.patch.object(launcher, "terminate_pod_verified") as mock_term:
            with self.assertRaises(RuntimeError):
                launcher.main(["--confirm-spend"])
            self.assertEqual(created_calls[0]["cloud_type"], "SECURE")
            mock_term.assert_called_once_with("k", "pod-overpriced")

    def test_launcher_account_key_never_sent_over_ssh_and_hf_deleted_before_eval(self):
        """Assert the local account RUNPOD_API_KEY NEVER appears in ANY ssh/scp arg or stdin payload,
        cloudType is strictly SECURE by default, and HF_TOKEN is deleted before offline evaluation begins."""
        canary_account_key = "rpa_CANARY_ACCOUNT_KEY_DO_NOT_LEAK_98765"
        canary_hf_ro = "hf_READONLY_CANARY_12345"
        ssh_calls: list[tuple[list[str], Any]] = []
        created_calls: list[dict] = []

        def fake_public_gql(query, variables=None, timeout=30):
            return {"gpuTypes": [{
                "id": "NVIDIA A100-SXM4-80GB", "secureCloud": True, "securePrice": 2.19,
                "lowestPrice": {"uninterruptablePrice": 2.19, "stockStatus": "High"},
            }]}

        def fake_create_pod(api_key, **kwargs):
            created_calls.append(kwargs)
            return {"id": "pod-sec-1", "name": "test", "costPerHr": None}

        def fake_get_pod(api_key, pod_id):
            return {
                "id": pod_id,
                "status": "RUNNING",
                "costPerHr": 2.19,
                "ssh": {"direct": {"host": "1.2.3.4", "port": 2222, "username": "root"}},
            }

        class FakeProc:
            returncode = 0
            stdout = '{"selftest": "OK"}\n'
            stderr = ""

        def fake_run(cmd, **kwargs):
            inp = kwargs.get("input")
            ssh_calls.append((list(cmd), inp))
            return FakeProc()

        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            local_out = Path(td) / "out.json"
            with mock.patch.dict("os.environ", {"RUNPOD_API_KEY": canary_account_key, "HF_TOKEN": canary_hf_ro}), \
                 mock.patch.object(launcher, "_public_gql", side_effect=fake_public_gql), \
                 mock.patch.object(launcher, "create_pod_v2", side_effect=fake_create_pod), \
                 mock.patch.object(launcher, "get_pod", side_effect=fake_get_pod), \
                 mock.patch.object(launcher.subprocess, "run", side_effect=fake_run), \
                 mock.patch.object(launcher, "terminate_pod_verified") as mock_term:
                rc = launcher.main([
                    "--confirm-spend",
                    "--gpu-id", "NVIDIA A100-SXM4-80GB",
                    "--local-out", str(local_out),
                ])
                self.assertEqual(rc, 0)
                mock_term.assert_called_once_with(canary_account_key, "pod-sec-1")

        self.assertEqual(created_calls[0]["cloud_type"], "SECURE")
        self.assertGreaterEqual(len(ssh_calls), 6)
        for cmd, inp in ssh_calls:
            for part in cmd:
                self.assertNotIn(canary_account_key, str(part), "ACCOUNT KEY LEAKED IN SSH ARGV!")
            if isinstance(inp, str):
                self.assertNotIn(canary_account_key, inp, "ACCOUNT KEY LEAKED IN SSH STDIN!")
            elif isinstance(inp, bytes):
                self.assertNotIn(canary_account_key.encode(), inp, "ACCOUNT KEY LEAKED IN SSH BYTES!")

        # Verify remote execution script deletes .hf_env and unsets HF_TOKEN BEFORE offline eval!
        eval_cmds = [cmd[-1] for cmd, _ in ssh_calls if "run_centered_fp8_control" in cmd[-1]]
        self.assertEqual(len(eval_cmds), 1)
        script = eval_cmds[0]
        idx_prefetch = script.index("--download-only")
        idx_rm = script.index("rm -f /workspace/.hf_env && unset HF_TOKEN")
        idx_offline = script.index("HF_HUB_OFFLINE=1")
        self.assertLess(idx_prefetch, idx_rm)
        self.assertLess(idx_rm, idx_offline)
        self.assertIn("--local-files-only", script)
        self.assertIn("--skip-gsm8k", script)

    def test_launcher_on_pod_watchdog_pod_scoped_env_selftest_and_self_terminate(self):
        """Verify on-pod watchdog reads strictly from /proc/1/environ (never account key file),
        fails closed if missing, passes --selftest, and fires termination at deadline."""
        import importlib.util

        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            wd_path = Path(td) / "watchdog.py"
            proc1_env = Path(td) / "proc1_environ"
            empty_env = Path(td) / "empty_environ"
            pid_path = Path(td) / "watchdog.pid"
            wd_path.write_text(launcher.watchdog_script_source())
            proc1_env.write_bytes(b"RUNPOD_API_KEY=pod_scoped_token_xyz\x00RUNPOD_POD_ID=pod-123\x00")
            empty_env.write_bytes(b"PATH=/usr/bin\x00")

            spec = importlib.util.spec_from_file_location("test_pod_watchdog", wd_path)
            mod = importlib.util.module_from_spec(spec)
            assert spec.loader is not None
            spec.loader.exec_module(mod)

            # Missing pod-scoped key MUST fail closed!
            clean_env = {"PATH": "/usr/bin", "WATCHDOG_PROC1_ENV": str(empty_env)}
            with mock.patch.dict("os.environ", clean_env, clear=True):
                with self.assertRaises(RuntimeError):
                    mod.main(["--selftest", "pod-123"])

            # Present in /proc/1/environ (simulating SSH session where PID 1 holds RunPod's injected key)
            calls: list[tuple[str, dict]] = []

            class FakeResp:
                def __init__(self, payload: dict):
                    self._b = json.dumps(payload).encode("utf-8")
                def read(self):
                    return self._b
                def __enter__(self):
                    return self
                def __exit__(self, *a):
                    return False

            def fake_urlopen(req, timeout=20):
                self.assertEqual(req.headers["Authorization"], "Bearer pod_scoped_token_xyz")
                body = json.loads(req.data.decode("utf-8"))
                calls.append((body["query"], body["variables"]))
                if "podTerminate" in body["query"]:
                    return FakeResp({"data": {"podTerminate": None}})
                return FakeResp({"data": {"pod": {"id": "pod-123", "desiredStatus": "RUNNING", "costPerHr": 2.19}}})

            pid1_only_env = {"PATH": "/usr/bin", "WATCHDOG_PROC1_ENV": str(proc1_env)}
            with mock.patch.dict("os.environ", pid1_only_env, clear=True), \
                 mock.patch.object(mod.shutil, "which", return_value=None), \
                 mock.patch.object(mod.urllib.request, "urlopen", side_effect=fake_urlopen):
                self.assertEqual(mod.main(["--selftest", "pod-123"]), 0)
                self.assertEqual(mod.main(["--arm", "pod-123", "0.05", str(pid_path)]), 0)

            self.assertTrue(pid_path.exists())
            self.assertTrue(any("pod(input" in q and v["id"] == "pod-123" for q, v in calls))
            self.assertTrue(any("podTerminate" in q and v["id"] == "pod-123" for q, v in calls))

    def test_launcher_dry_run_enforces_caps_and_never_spends(self):
        rc = launcher.main(["--models", "qwen2.5-7b", "llama3.1-8b"])
        self.assertEqual(rc, 0)
        with self.assertRaises(ValueError):
            launcher.main(["--max-runtime-seconds", "9000"])
        with self.assertRaises(ValueError):
            launcher.main(["--max-hourly-usd", "5.50"])


if __name__ == "__main__":
    unittest.main()

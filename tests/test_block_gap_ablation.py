"""$0 local CPU unit, cache-isolation, random-gamma, timing-guard & isolated-bundle tests for Direction A."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import torch

from experiments.eml_lm_scaling import r1_full_block_log8 as s
from experiments.log8_7b_heldout import (
    backend,
    corpus,
    launch_block_gap_runpod as launcher,
    launch_centered_fp8_runpod as base_launcher,
    run_block_gap_ablation as rba,
    run_centered_fp8_control as rcf,
    tiny,
)


class TestBlockGapAblation(unittest.TestCase):
    def test_center8_exact_general_path_matches_reference_block_bit_for_bit(self):
        """General AblatedBlock.forward (NO shortcut!) reproduces s.Block('center8') bit-for-bit on Qwen2 & Llama."""
        dots = s.q.kernel()
        ids = torch.tensor([
            [1, 5, 9, 3, 7, 11, 2, 4, 30, 31, 32, 8],
            [1, 8, 32, 31, 30, 4, 2, 11, 7, 3, 9, 5],
        ])
        for fam in ("qwen2", "llama"):
            model = tiny.model(fam, seed=1)
            ref_blk = s.Block(dots, "center8", {})
            ref_logits = ref_blk.forward(model, ids[:, :-1])

            ab_blk = rba.AblatedBlock(dots, rba.AblationConfig("center8_exact"), {})
            ab_logits = ab_blk.forward(model, ids[:, :-1])
            self.assertTrue(
                torch.equal(ab_logits, ref_logits),
                f"{fam}: general AblatedBlock(center8_exact) differed from s.Block('center8')!",
            )

    def test_wide_norm_with_random_gamma_differs_from_center8_and_matches_block_wide(self):
        """With non-unit random gamma, c8_norm_wide MUST differ from center8_exact and match Block('wide').norm bit-for-bit."""
        dots = s.q.kernel()
        ids = torch.tensor([[1, 5, 9, 3, 7, 11, 2, 4, 30, 31, 32, 8]])
        for fam in ("qwen2", "llama"):
            torch.manual_seed(42)
            model = tiny.model(fam, seed=1)
            with torch.no_grad():
                for layer in model.model.layers:
                    layer.input_layernorm.weight.copy_(torch.rand_like(layer.input_layernorm.weight) * 4.0 + 0.1)
                    layer.post_attention_layernorm.weight.copy_(
                        torch.rand_like(layer.post_attention_layernorm.weight) * 4.0 + 0.1
                    )
                model.model.norm.weight.copy_(torch.rand_like(model.model.norm.weight) * 4.0 + 0.1)

            c8_logits = rba.AblatedBlock(dots, rba.ARMS_BY_NAME["center8_exact"], {}).forward(model, ids[:, :-1])
            wide_logits = rba.AblatedBlock(dots, rba.ARMS_BY_NAME["c8_norm_wide"], {}).forward(model, ids[:, :-1])
            self.assertFalse(
                torch.equal(c8_logits, wide_logits),
                f"{fam}: c8_norm_wide unexpectedly equaled center8_exact even with random gamma!",
            )

            # Verify _run_norm(int_wide_1round) equals s.Block('wide').norm bit-for-bit on random gamma
            ln = model.model.layers[0].input_layernorm
            x_in = s.fixed(torch.randn(1, 6, model.config.hidden_size))
            ref_u, ref_p = s.Block(dots, "wide", {}).norm(ln, x_in)
            ab_u, ab_p = rba.AblatedBlock(dots, rba.ARMS_BY_NAME["c8_norm_wide"], {})._run_norm(ln, x_in)
            self.assertTrue(torch.equal(ab_u, ref_u) and torch.equal(ab_p, ref_p), f"{fam}: wide norm mismatch!")

    def test_hooks_equiv_tracks_uniform_quant_hooks(self):
        """All-float AblatedBlock(hooks_equiv) tracks uniform_quant_hooks('log8', center=True)."""
        ids = torch.tensor([[1, 5, 9, 3, 7, 11, 2, 4, 30, 31, 32, 8]])
        for fam in ("qwen2", "llama"):
            model = tiny.model(fam, seed=2)
            with rcf.uniform_quant_hooks(model, fmt="log8", center_keys=True, fp32_attn=True):
                ref_nll = rcf.eval_doc_nlls(model, ids, "cpu")[0]
            ab_nll = rba.eval_arm_doc_nlls(model, ids, rba.ARMS_BY_NAME["hooks_equiv"], device="cpu")[0]
            self.assertAlmostEqual(ab_nll, ref_nll, delta=0.02)

    def test_50pct_gate_separates_unsmoothed_smoothed_and_buildable_vs_locator(self):
        """Regression test for t140 Must-Fix #1: smooth_center8_exact must NEVER pass the unsmoothed 50% gate,
        and *_float diagnostic locators must NEVER trigger PHASE2_CONFIRM_BUILDABLE_FIX."""
        n32 = 32
        n64 = 64
        # Exact scenario from t140 review: BF16=2.000, center8=2.064, hooks=2.005, smooth=2.020, smooth_hooks=2.001
        docs = {
            "BF16": [2.000] * n64,
            "center8_exact": [2.064] * n32,
            "hooks_equiv": [2.005] * n32,
            "c8_norm_wide": [2.060] * n32,      # only 6.8% recovery -> fails 50% buildable gate
            "c8_norm_float": [2.020] * n32,     # 74.6% locator -> DESIGN_INTEGER_FIX_BEFORE_PHASE2 (NOT Phase 2!)
            "smooth_center8_exact": [2.020] * n64,
            "smooth_hooks_equiv": [2.001] * n64,
            "smooth_c8_norm_wide": [2.018] * n64,   # 10.5% of smoothed gap
            "smooth_c8_norm_float": [2.015] * n64,  # 26.3% of smoothed gap
        }
        summ = rba.summarize_phase1_diagnosis("qwen2.5-7b", docs)
        uns = summ["unsmoothed_diagnosis"]
        sm = summ["smoothed_diagnosis"]
        # smooth_center8_exact must NOT appear inside unsmoothed candidates!
        self.assertNotIn("smooth_center8_exact", uns["buildable_candidates"])
        self.assertNotIn("smooth_center8_exact", uns["diagnostic_locators"])
        self.assertFalse(uns["buildable_passes_50pct_gate"])
        self.assertTrue(uns["locator_passes_50pct_gate"])
        self.assertEqual(uns["next_phase_decision"], "DESIGN_INTEGER_FIX_BEFORE_PHASE2")
        # Smoothed gap is 2.020 - 2.001 = 0.019; neither wide nor norm_float hits 50% -> STOP
        self.assertAlmostEqual(sm["block_minus_hooks_gap"], 0.019, places=5)
        self.assertFalse(sm["buildable_passes_50pct_gate"])
        self.assertFalse(sm["locator_passes_50pct_gate"])
        self.assertEqual(sm["next_phase_decision"], "STOP_NO_50PCT_LOCATOR")

        # Now if a BUILDABLE candidate (smooth_c8_norm_wide) recovers >= 50% with CI < 0 -> PHASE2_CONFIRM_BUILDABLE_FIX
        docs["smooth_c8_norm_wide"] = [2.005] * n64
        summ2 = rba.summarize_phase1_diagnosis("qwen2.5-7b", docs)
        self.assertTrue(summ2["smoothed_diagnosis"]["buildable_passes_50pct_gate"])
        self.assertEqual(summ2["smoothed_diagnosis"]["next_phase_decision"], "PHASE2_CONFIRM_BUILDABLE_FIX")

    def test_shared_cache_never_leaks_base_codes_into_smoothed_arm(self):
        """Regression test for t140 Must-Fix #3: clearing shared HostWeightCache on smooth transition ensures
        smoothed arm matches a fresh cache bit-for-bit and differs from a stale base cache."""
        model = tiny.model("qwen2", seed=1)
        ids = torch.tensor([[1, 5, 9, 3, 7, 11, 2, 4, 30, 31, 32, 8]])
        shared_cache = backend.HostWeightCache(torch.device("cpu"))
        # Populate cache with base weights
        base_nll = rba.eval_arm_doc_nlls(
            model, ids, rba.ARMS_BY_NAME["center8_exact"], device="cpu", int_cache=shared_cache
        )[0]
        self.assertGreater(len(shared_cache), 0)
        # Mutate weights (simulating smooth_channels)
        with torch.no_grad():
            for p in model.parameters():
                p.mul_(1.37)
        # Without clearing cache, a stale cache gives the OLD weights; WITH clearing, it matches a fresh cache!
        stale_nll = rba.eval_arm_doc_nlls(
            model, ids, rba.ARMS_BY_NAME["center8_exact"], device="cpu", int_cache=shared_cache
        )[0]
        shared_cache.clear()
        cleared_nll = rba.eval_arm_doc_nlls(
            model, ids, rba.ARMS_BY_NAME["center8_exact"], device="cpu", int_cache=shared_cache
        )[0]
        fresh_nll = rba.eval_arm_doc_nlls(
            model, ids, rba.ARMS_BY_NAME["center8_exact"], device="cpu", int_cache=backend.HostWeightCache("cpu")
        )[0]
        self.assertEqual(cleared_nll, fresh_nll)
        self.assertNotAlmostEqual(cleared_nll, stale_nll, places=4)
        self.assertNotAlmostEqual(cleared_nll, base_nll, places=4)

    def test_two_model_timing_guard_counts_remaining_arms_only(self):
        """Regression test for t140 Must-Fix #2: Llama's guard must project ONLY remaining Llama arms,
        never re-counting already-completed Qwen arms."""
        models = ["qwen2.5-7b", "llama3.1-8b"]
        rem_at_qwen_start = rba.compute_remaining_weighted_int_arms(models, 0, 1)  # after qwen center8_exact
        rem_at_llama_start = rba.compute_remaining_weighted_int_arms(models, 1, 1)  # after llama center8_exact
        # Llama has only 3 remaining int arms (c8_norm_wide, c8_norm_float, c8_lm_head_float -> weight 3.0)
        self.assertEqual(rem_at_llama_start, 3.0)
        self.assertGreater(rem_at_qwen_start, rem_at_llama_start + 10.0)

        # End-to-end 2-model check: budget tight enough that the OLD bug would falsely halt on Llama,
        # but the fixed remaining-arms guard passes cleanly!
        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            out_path = Path(td) / "guard_2model.json"
            rc = rba.main([
                "--models", "qwen2.5-7b", "llama3.1-8b",
                "--device", "cpu",
                "--smoke",
                "--max-projected-seconds", "600.0",
                "--out", str(out_path),
            ])
            self.assertEqual(rc, 0)
            saved = json.loads(out_path.read_text())
            q_guard = saved["models"]["qwen2.5-7b"]["timing_guard"]
            l_guard = saved["models"]["llama3.1-8b"]["timing_guard"]
            self.assertTrue(q_guard["passed"] and l_guard["passed"])
            self.assertEqual(l_guard["remaining_weighted_int_arms"], 3.0)
            self.assertGreater(q_guard["remaining_weighted_int_arms"], 15.0)

    def test_calibration_v1_disjoint_splits_and_frozen_fresh_v3(self):
        """cal_fit (64), cal_eval_64 (64), cal_eval_32 (32) are strictly disjoint & balanced,
        and fresh_v3.jsonl is frozen with verified SHA-256 before Phase 1."""
        _, _, cal_raw = corpus.verify()
        cal_fit, cal_eval_32, cal_eval_64 = rba.split_calibration_v1(cal_raw)
        self.assertEqual(len(cal_fit), 64)
        self.assertEqual(len(cal_eval_64), 64)
        self.assertEqual(len(cal_eval_32), 32)
        self.assertTrue({d["id"] for d in cal_fit}.isdisjoint({d["id"] for d in cal_eval_64}))
        self.assertEqual([d["id"] for d in cal_eval_32], [d["id"] for d in cal_eval_64[0::2]])

        m3, docs3 = rba.load_v3_split()
        self.assertTrue(m3["frozen_before_phase1"])
        self.assertEqual(len(docs3), 96)
        self.assertTrue(all(v == 0 for v in m3["zero_13gram_overlap_checks"].values()))

    def test_timing_guard_halts_with_exit_code_3(self):
        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            out_path = Path(td) / "guard_halt.json"
            rc = rba.main([
                "--models", "qwen2.5-7b",
                "--device", "cpu",
                "--smoke",
                "--max-projected-seconds", "0.0001",
                "--out", str(out_path),
            ])
            self.assertEqual(rc, 3)
            saved = json.loads(out_path.read_text())
            self.assertFalse(saved["models"]["qwen2.5-7b"]["timing_guard"]["passed"])
            self.assertNotIn("c8_norm_wide", saved["models"]["qwen2.5-7b"]["arm_means"])

    def test_launcher_isolated_bundle_and_zero_account_key_leak(self):
        """Regression test for t140 Must-Fix #4: unpack Direction A bundle into empty /dev/shm dir,
        verify corpus.verify(), load_v3_split(), --smoke, and dry-run + canary zero-leak."""
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            bundle_path = Path(td) / "dir_a_bundle.tar.gz"
            unpack_dir = Path(td) / "unpacked"
            unpack_dir.mkdir()
            stats = launcher.create_upload_bundle(repo_root, bundle_path)
            self.assertLess(stats["gz_bytes"], 5 * 1024 * 1024)

            with tarfile.open(bundle_path, "r:gz") as tf:
                tf.extractall(unpack_dir, filter="data")

            env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
            env["PYTHONPATH"] = str(unpack_dir)
            out_json = Path(td) / "isolated_dir_a.json"

            chk = subprocess.run(
                [
                    sys.executable, "-c",
                    "from experiments.log8_7b_heldout import corpus, run_block_gap_ablation as rba; "
                    "corpus.verify(); m3, d3 = rba.load_v3_split(); assert len(d3) == 96; print('V3_OK')",
                ],
                cwd=unpack_dir,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(chk.returncode, 0, msg=f"Isolated check failed:\n{chk.stdout}\n{chk.stderr}")
            self.assertIn("V3_OK", chk.stdout)

            sm = subprocess.run(
                [
                    sys.executable, "-m", "experiments.log8_7b_heldout.run_block_gap_ablation",
                    "--models", "llama3.1-8b",
                    "--device", "cpu",
                    "--smoke",
                    "--out", str(out_json),
                ],
                cwd=unpack_dir,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(sm.returncode, 0, msg=f"Isolated smoke failed:\n{sm.stdout}\n{sm.stderr}")
            self.assertEqual(json.loads(out_json.read_text())["models"]["llama3.1-8b"]["last_completed_stage"], "done")

            # Verify dry-run never touches network or spends
            self.assertEqual(launcher.main([]), 0)

            # Verify canary account key NEVER appears in any SSH/SCP payload (delegating through base.main)
            canary = "rpa_CANARY_DIR_A_NEVER_SEND_999"
            seen_payloads: list[str] = []

            def fake_subproc_run(cmd, *a, **kw):
                joined = " ".join(str(x) for x in cmd)
                seen_payloads.append(joined)
                inp = kw.get("input")
                if isinstance(inp, str):
                    seen_payloads.append(inp)
                if "CUDA_OK" in joined:
                    return subprocess.CompletedProcess(cmd, 0, stdout="CUDA_OK NVIDIA L40S 4.0\n", stderr="")
                if "--selftest" in joined:
                    return subprocess.CompletedProcess(cmd, 0, stdout='{"selftest": "OK"}\n', stderr="")
                if "--arm" in joined:
                    return subprocess.CompletedProcess(cmd, 0, stdout='{"pid": 99}\n', stderr="")
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            with mock.patch.dict("os.environ", {"RUNPOD_API_KEY": canary, "HF_TOKEN": "hf_ro_123"}), \
                 mock.patch.object(base_launcher, "_public_gql", return_value={"gpuTypes": [{
                     "id": "NVIDIA A40", "secureCloud": True, "securePrice": 0.59,
                     "lowestPrice": {"uninterruptablePrice": 0.59, "stockStatus": "High"},
                 }]}), \
                 mock.patch.object(base_launcher, "create_pod_v2", return_value={"id": "pod-1", "costPerHr": 0.59}), \
                 mock.patch.object(base_launcher, "get_pod", return_value={
                     "id": "pod-1", "costPerHr": 0.59,
                     "ssh": {"direct": {"host": "1.2.3.4", "port": 2222, "username": "root"}},
                 }), \
                 mock.patch.object(base_launcher, "terminate_pod_verified") as mock_term, \
                 mock.patch.object(base_launcher.subprocess, "run", side_effect=fake_subproc_run):
                rc = launcher.main(["--confirm-spend", "--local-out", str(Path(td) / "out.json")])
                self.assertEqual(rc, 0)
                mock_term.assert_called_once_with(canary, "pod-1")
                self.assertGreater(len(seen_payloads), 4)
                for pay in seen_payloads:
                    self.assertNotIn(canary, pay, "Account RUNPOD_API_KEY leaked into SSH/SCP payload!")
                # Confirm HF_TOKEN is deleted before offline eval in the remote command
                eval_cmds = [p for p in seen_payloads if "run_block_gap_ablation" in p and "HF_HUB_OFFLINE=1" in p]
                self.assertEqual(len(eval_cmds), 1)
                self.assertIn("rm -f /workspace/.hf_env && unset HF_TOKEN", eval_cmds[0])

    def test_cuda_compile_fallback_is_fatal_and_sigalrm_and_steady_guard_work(self):
        """Regression tests for t140 A40 audit fixes:
        (1) BatchHardTimeout derives from BaseException so stock backend.TorchDots `except Exception`
            CANNOT swallow a 1 s SIGALRM inside a slow fake compiled chunk;
        (2) StrictCompiledTorchDots raises CudaCompileFallbackError immediately on compiled chunk failure
            without EVER falling back to eager _log8_chunk (and matches C++ bit-for-bit);
        (3) Exact weighted arm count is 23 (19 Qwen + 4 Llama) and remaining weight states are 2 then 0;
        (4) Steady-state guard + batch-2 guard project from batch 2+ + one encode per remaining weight state,
            NOT falsely tripping on a slow batch 1 warmup/encode;
        (5) --probe-dots passes bit-exact parity on CPU and dry-runs in launcher (default 2.0h full / 10m probe)."""
        import time as _time

        # (1) BaseException defeats stock backend.TorchDots's `except Exception` eager fallback!
        self.assertFalse(issubclass(rba.BatchHardTimeout, Exception))
        self.assertTrue(issubclass(rba.BatchHardTimeout, BaseException))
        x_u8 = torch.randint(0, 256, (8, 16), dtype=torch.uint8)
        w_u8 = torch.randint(0, 256, (8, 16), dtype=torch.uint8)

        def _slow_fake_compiled_chunk(ax, aw, table):
            _time.sleep(3)
            return backend._log8_chunk(ax, aw, table)

        stock_dots = backend.TorchDots("cpu", compile=False)
        stock_dots.chunk = _slow_fake_compiled_chunk
        with self.assertRaises(rba.BatchHardTimeout):
            with rba._alarm_timeout(1):
                stock_dots(x_u8, w_u8, "Log8")
        # Crucial: stock_dots.chunk must NOT have been swapped to eager _log8_chunk!
        self.assertIs(stock_dots.chunk, _slow_fake_compiled_chunk)

        # (2) StrictCompiledTorchDots raises immediately on failure (NO silent eager fallback!) and matches C++ bit-exact
        strict_dots = rba.StrictCompiledTorchDots("cpu", compile=False)
        ref_cpp = s.q.kernel()(x_u8, s.q.pack_weights(w_u8, "Log8"), "Log8")
        strict_dots.chunk = lambda ax, aw, table: backend._log8_chunk(ax, aw, table)
        self.assertTrue(torch.equal(strict_dots(x_u8, w_u8, "Log8"), ref_cpp))

        def _failing_compiled_chunk(_ax, _aw, _table):
            raise RuntimeError("triton boom")

        strict_dots.chunk = _failing_compiled_chunk
        with self.assertRaises(rba.CudaCompileFallbackError):
            strict_dots(x_u8, w_u8, "Log8")
        self.assertIs(strict_dots.chunk, _failing_compiled_chunk)

        strict_dots.chunk = _slow_fake_compiled_chunk
        with self.assertRaises(rba.BatchHardTimeout):
            with rba._alarm_timeout(1):
                strict_dots(x_u8, w_u8, "Log8")

        class _FakeCudaDots:
            device = torch.device("cuda:0")
            chunk = staticmethod(backend._log8_chunk)

        with self.assertRaises(rba.CudaCompileFallbackError):
            rba._assert_cuda_compiled_no_fallback(_FakeCudaDots())

        # (3) Exact 23 weighted int arms (19 Qwen + 4 Llama) and remaining weight states (2 after Qwen base, 0 after Llama base)
        models = ["qwen2.5-7b", "llama3.1-8b"]
        total_w = rba.compute_remaining_weighted_int_arms(models, 0, -1)
        self.assertEqual(total_w, 23.0)
        self.assertEqual(rba.compute_remaining_weighted_int_arms(models, 0, 1), 22.0)  # after Qwen center8_exact
        self.assertEqual(rba.count_remaining_weight_states(models, 0, 1), 2)          # Qwen smooth + Llama base
        self.assertEqual(rba.count_remaining_weight_states(models, 1, 1), 0)          # after Llama center8_exact

        # (4) Slow batch-1 encode/warmup does NOT falsely trip steady-state guard or batch-2 guard!
        model = tiny.model("qwen2", seed=0)
        ids = torch.randint(3, 40, (12, 6), dtype=torch.long)  # 3 short batches of 4 (CPU-load resilient)
        call_n = {"n": 0}
        orig_forward = rba.AblatedBlock.forward

        def _slow_first_batch_forward(self_blk, m, x_ids):
            call_n["n"] += 1
            if call_n["n"] == 1:
                _time.sleep(1.5)  # simulate slow one-off weight encode + compile warmup on batch 1
            return orig_forward(self_blk, m, x_ids)

        timing_rec: dict = {}
        t_start = _time.perf_counter()
        with mock.patch.object(rba.AblatedBlock, "forward", _slow_first_batch_forward):
            rba.eval_arm_doc_nlls(
                model,
                ids,
                rba.ARMS_BY_NAME["center8_exact"],
                device="cpu",
                batch_size=4,
                batch2_budget={
                    "t0_run": t_start,
                    "max_projected_seconds": 35.0,  # naive (arm_total * 22 >= 36s) WOULD FALSELY TRIP; steady PASSES!
                    "rem_weighted": 22.0,
                    "rem_weight_states": 2.0,
                    "headroom": 1.25,
                },
                timing_out=timing_rec,
            )
        arm_total = _time.perf_counter() - t_start
        self.assertGreater(timing_rec["estimated_encode_overhead_s"], 1.0)
        self.assertLess(timing_rec["projected_steady_arm_s"], timing_rec["warmup_batch_s"])
        proj = rba.project_remaining_runtime(
            elapsed_now=arm_total,
            steady_arm_s=timing_rec["projected_steady_arm_s"],
            est_encode_overhead_s=timing_rec["estimated_encode_overhead_s"],
            rem_weighted_int_arms=22.0,
            rem_weight_states=2,
        )
        naive_proj = arm_total + arm_total * 22.0
        self.assertGreater(naive_proj, 35.0)
        self.assertLess(proj, 35.0, f"Steady projection unexpectedly inflated by slow batch 1: {proj:.3f}s")
        self.assertLess(proj, naive_proj - 20.0)

        # Steady batch-2 guard DOES halt when batch 2 itself is too slow
        with self.assertRaises(rba.TimingGuardExceeded):
            rba.eval_arm_doc_nlls(
                model,
                ids[:6],
                rba.ARMS_BY_NAME["center8_exact"],
                device="cpu",
                batch_size=4,
                max_steady_batch_s=0.00001,
            )

        # (5) Zero-download micro-probe passes bit-exact parity on CPU and launcher dry-runs cleanly
        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            p_out = Path(td) / "probe.json"
            rep = rba.run_dots_micro_probe("cpu", out_path=p_out)
            self.assertTrue(rep["parity"]["eager_equals_cpp"])
            self.assertTrue(rep["parity"]["compiled_equals_cpp"])
            self.assertTrue(p_out.exists())
            self.assertEqual(launcher.main(["--probe-dots"]), 0)

    def test_option_a_smooth_final_head_preserves_bf16_guards_ties_and_runs_smoke(self):
        """Option A tests:
        (1) smooth_final_head preserves BF16/FP32 logits on untied Qwen2 & Llama without touching embed_tokens;
        (2) refuses both tie_word_embeddings=True and shared data_ptr();
        (3) summarize_option_a requires resolved improvement (CI upper < 0) on BOTH models;
        (4) --phase option_a --smoke runs end-to-end on both models and launcher dry-runs cleanly (3600s, $0.60)."""
        from experiments.log8_7b_heldout import qat_log8

        ids = torch.randint(3, 40, (4, 16), dtype=torch.long)
        for fam in ("qwen2", "llama"):
            model = tiny.model(fam, seed=3).to(torch.bfloat16)
            model.config.tie_word_embeddings = False
            with torch.no_grad():
                model.lm_head.weight = torch.nn.Parameter(model.lm_head.weight.detach().clone())
                model.model.norm.weight.copy_(torch.rand_like(model.model.norm.weight) * 3.0 + 0.2)
            emb_before = model.get_input_embeddings().weight.detach().clone()
            with torch.no_grad():
                logits_before = model(input_ids=ids, use_cache=False).logits.float()

            touched = qat_log8.smooth_final_head(model, [ids], alpha=0.5)
            self.assertEqual(touched, ["model.norm.weight", "lm_head.weight"])
            self.assertTrue(torch.equal(model.get_input_embeddings().weight.detach(), emb_before))
            with torch.no_grad():
                logits_after = model(input_ids=ids, use_cache=False).logits.float()
            # Exact in real arithmetic; approximate after BF16 rounding (<= 5e-2 max abs logit diff)
            self.assertLess(float((logits_after - logits_before).abs().max()), 5e-2)
            nll_before = float(
                torch.nn.functional.cross_entropy(logits_before[:, :-1].reshape(-1, logits_before.size(-1)), ids[:, 1:].reshape(-1))
            )
            nll_after = float(
                torch.nn.functional.cross_entropy(logits_after[:, :-1].reshape(-1, logits_after.size(-1)), ids[:, 1:].reshape(-1))
            )
            self.assertLess(abs(nll_after - nll_before), 1e-3)

            # Tied flag guard
            model.config.tie_word_embeddings = True
            with self.assertRaises(ValueError):
                qat_log8.smooth_final_head(model, [ids], alpha=0.5)
            # Shared pointer guard (even if config flag is False!)
            model.config.tie_word_embeddings = False
            model.lm_head.weight = model.get_input_embeddings().weight
            with self.assertRaises(ValueError):
                qat_log8.smooth_final_head(model, [ids], alpha=0.5)

        # Regression tests for t140 Option A audit fixes 1-3:
        mock_both_pass = {
            "qwen2.5-7b": {
                "decoder_smooth_alpha": 0.5, "head_smooth_alpha": 0.5, "untied_embeddings_verified": True,
                "arm_doc_nlls": {
                    "BF16": [1.500] * 64,
                    # Fix #1: uniform 0.0012 decoder BF16 re-rounding shift MUST NOT cause false STOP!
                    "baseline_bf16_check": [1.5012] * 64,
                    "option_a_bf16_check": [1.5015] * 64,  # head-only shift = 0.0003 < 0.003 tol
                    "baseline_exact": [1.518] * 64,
                    "option_a_head_smooth": [1.510] * 64,  # +0.010 vs BF16 < +0.020 ready
                },
            },
            "llama3.1-8b": {
                "decoder_smooth_alpha": 0.0, "head_smooth_alpha": 0.5, "untied_embeddings_verified": True,
                "arm_doc_nlls": {
                    "BF16": [2.000] * 64,
                    "baseline_bf16_check": [2.000] * 64,
                    "option_a_bf16_check": [2.0002] * 64,
                    "baseline_exact": [2.018] * 64,
                    "option_a_head_smooth": [2.013] * 64,  # +0.013 vs BF16 < +0.020 ready
                },
            },
        }
        s_pass = rba.summarize_option_a(mock_both_pass)
        self.assertEqual(s_pass["decision"], "ADVANCE_OPTION_A_TO_FRESH_V3")
        self.assertAlmostEqual(s_pass["per_model"]["qwen2.5-7b"]["decoder_bf16_reround_delta"], 0.0012, places=5)
        self.assertAlmostEqual(s_pass["per_model"]["qwen2.5-7b"]["head_only_bf16_delta"], 0.0003, places=5)

        # Fix #1b: head-only BF16 shift >= 0.003 returns distinct BF16_CHECK_FAILED (not STOP!)
        mock_bf16_fail = json.loads(json.dumps(mock_both_pass))
        mock_bf16_fail["qwen2.5-7b"]["arm_doc_nlls"]["option_a_bf16_check"] = [1.5050] * 64  # +0.0038 >= 0.003
        self.assertEqual(rba.summarize_option_a(mock_bf16_fail)["decision"], "BF16_CHECK_FAILED")

        # Fix #2: Qwen at +0.059 vs BF16 improved by -0.001 MUST return IMPROVED_NOT_READY (never ADVANCE!)
        mock_not_ready = json.loads(json.dumps(mock_both_pass))
        mock_not_ready["qwen2.5-7b"]["arm_doc_nlls"]["baseline_exact"] = [1.560] * 64
        mock_not_ready["qwen2.5-7b"]["arm_doc_nlls"]["option_a_head_smooth"] = [1.559] * 64
        self.assertEqual(rba.summarize_option_a(mock_not_ready)["decision"], "IMPROVED_NOT_READY")

        # Fix #3a: Missing Llama (Qwen-only input) MUST return INCOMPLETE_NON_DECISIONAL (never ADVANCE!)
        self.assertEqual(
            rba.summarize_option_a({"qwen2.5-7b": mock_both_pass["qwen2.5-7b"]})["decision"],
            "INCOMPLETE_NON_DECISIONAL",
        )
        # Fix #3b: Wrong doc count (!= 64) MUST return INCOMPLETE_NON_DECISIONAL
        mock_short = json.loads(json.dumps(mock_both_pass))
        for k in mock_short["qwen2.5-7b"]["arm_doc_nlls"]:
            mock_short["qwen2.5-7b"]["arm_doc_nlls"][k] = mock_short["qwen2.5-7b"]["arm_doc_nlls"][k][:32]
        self.assertEqual(rba.summarize_option_a(mock_short)["decision"], "INCOMPLETE_NON_DECISIONAL")

        # Scientific STOP when Llama shows no improvement
        mock_one_fail = json.loads(json.dumps(mock_both_pass))
        mock_one_fail["llama3.1-8b"]["arm_doc_nlls"]["option_a_head_smooth"] = [2.018] * 64
        self.assertEqual(rba.summarize_option_a(mock_one_fail)["decision"], "STOP_OPTION_A_REPORT_CURRENT")

        # Fix #3c: End-to-end --phase option_a --smoke MUST return SMOKE_NON_DECISIONAL + record baseline_bf16_check
        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            out_opt = Path(td) / "option_a.json"
            rc = rba.main([
                "--phase", "option_a",
                "--models", "qwen2.5-7b", "llama3.1-8b",
                "--device", "cpu",
                "--smoke",
                "--max-projected-seconds", "600.0",
                "--out", str(out_opt),
            ])
            self.assertEqual(rc, 0)
            saved = json.loads(out_opt.read_text())
            self.assertEqual(saved["phase"], "option_a")
            self.assertTrue(saved["models"]["qwen2.5-7b"]["untied_embeddings_verified"])
            self.assertTrue(saved["models"]["llama3.1-8b"]["untied_embeddings_verified"])
            self.assertIn("baseline_bf16_check", saved["models"]["qwen2.5-7b"]["arm_doc_nlls"])
            self.assertEqual(saved["summary"]["decision"], "SMOKE_NON_DECISIONAL")
            self.assertEqual(launcher.main(["--phase", "option_a"]), 0)


if __name__ == "__main__":
    unittest.main()

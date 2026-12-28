"""$0 CPU unit, parity, site-isolation, anchor-halt, decision-rule & bundle tests for Llama W-vs-A diagnosis."""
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

from experiments.log8_7b_heldout import (
    launch_block_gap_runpod as launcher,
    run_block_gap_ablation as rba,
    run_llama_wa_diagnosis as rwa,
    tiny,
)


class TestLlamaWADiagnosis(unittest.TestCase):
    def test_both_switches_off_is_bf16_exact_and_both_on_matches_hooks_equiv_bit_for_bit(self):
        """Required by t140:
        (1) Both switches OFF == unquantized BF16 (exact vs no-quant harness & matches HF model(ids));
        (2) Both switches ON (decoder sites, log8) == Phase 1 AblatedBlock('hooks_equiv') bit-for-bit (torch.equal)."""
        ids = torch.tensor([
            [1, 5, 9, 3, 7, 11, 2, 4, 30, 31, 32, 8],
            [1, 8, 32, 31, 30, 4, 2, 11, 7, 3, 9, 5],
        ])
        for fam in ("llama", "qwen2"):
            # (1a) FP32 model: both switches OFF matches HF model(ids) tightly (< 1e-5)
            model_f32 = tiny.model(fam, seed=2).float()
            blk_off_f32 = rwa.WAHookBlock(rwa.WAArmConfig("BF16", quant_w_sites=frozenset(), quant_a_sites=frozenset()))
            with torch.no_grad():
                logits_off_f32 = blk_off_f32.forward(model_f32, ids[:, :-1])
                logits_hf_f32 = model_f32(input_ids=ids[:, :-1], use_cache=False).logits.float()
            self.assertEqual(len(blk_off_f32.quantized_w_sites_hit), 0)
            self.assertEqual(len(blk_off_f32.quantized_a_sites_hit), 0)
            self.assertFalse(blk_off_f32.quantized_qkv_hit)
            self.assertLess(float((logits_off_f32 - logits_hf_f32).abs().max()), 1e-5, f"{fam}: FP32 off != HF logits")

            # (1b) BF16 tiny model: both switches OFF matches BF16 HF forward within BF16 residual rounding (<= 0.05 logit, < 1e-3 NLL)
            model = tiny.model(fam, seed=2)
            blk_off = rwa.WAHookBlock(rwa.WAArmConfig("BF16", quant_w_sites=frozenset(), quant_a_sites=frozenset()))
            with torch.no_grad():
                logits_off = blk_off.forward(model, ids[:, :-1])
                logits_hf = model(input_ids=ids[:, :-1], use_cache=False).logits.float()
            self.assertLess(float((logits_off - logits_hf).abs().max()), 0.05, f"{fam}: BF16 off diverged from HF")
            nll_off = float(torch.nn.functional.cross_entropy(logits_off.reshape(-1, logits_off.size(-1)), ids[:, 1:].reshape(-1)))
            nll_hf = float(torch.nn.functional.cross_entropy(logits_hf.reshape(-1, logits_hf.size(-1)), ids[:, 1:].reshape(-1)))
            self.assertLess(abs(nll_off - nll_hf), 5e-3, f"{fam}: BF16 off NLL diverged from HF")

            # (2) Both switches ON (decoder sites, log8) == Phase 1 AblatedBlock('hooks_equiv') BIT-FOR-BIT!
            blk_on = rwa.WAHookBlock(
                rwa.WAArmConfig("log8_wa", fmt="log8", quant_w_sites=rwa.DECODER_SITES, quant_a_sites=rwa.DECODER_SITES)
            )
            ref_hooks = rba.AblatedBlock(None, rba.ARMS_BY_NAME["hooks_equiv"], {})
            with torch.no_grad():
                logits_on = blk_on.forward(model, ids[:, :-1])
                logits_ref = ref_hooks.forward(model, ids[:, :-1])
            self.assertTrue(
                torch.equal(logits_on, logits_ref),
                f"{fam}: WAHookBlock(W+A, log8) differed from Phase 1 hooks_equiv!",
            )
            self.assertEqual(blk_on.quantized_w_sites_hit, {"attn", "mlp"})
            self.assertEqual(blk_on.quantized_a_sites_hit, {"attn", "mlp"})
            self.assertTrue(blk_on.quantized_qkv_hit)

    def test_site_switches_isolate_weights_activations_and_qkv_classification(self):
        """Verify W-only never quantizes A or QKV, A-only never quantizes W and DOES quantize QKV,
        and each of the 6 exploratory site arms quantizes ONLY its declared site."""
        model = tiny.model("llama", seed=1)
        ids = torch.tensor([[1, 5, 9, 3, 7, 11, 2, 4]])
        expected_hits = {
            "log8_w_only": ({"attn", "mlp"}, set(), False),
            "log8_a_only": (set(), {"attn", "mlp"}, True),
            "log8_a_attn": (set(), {"attn"}, True),
            "log8_a_mlp": (set(), {"mlp"}, False),
            "log8_a_lm_head": (set(), {"lm_head"}, False),
            "log8_w_attn": ({"attn"}, set(), False),
            "log8_w_mlp": ({"mlp"}, set(), False),
            "log8_w_lm_head": ({"lm_head"}, set(), False),
            "fp8_wa": ({"attn", "mlp"}, {"attn", "mlp"}, True),
            "fp8_w_only": ({"attn", "mlp"}, set(), False),
            "fp8_a_only": (set(), {"attn", "mlp"}, True),
        }
        arms_by_name = {a.name: a for a in rwa.LLAMA_WA_ARMS}
        for name, (exp_w, exp_a, exp_qkv) in expected_hits.items():
            blk = rwa.WAHookBlock(arms_by_name[name])
            with torch.no_grad():
                _ = blk.forward(model, ids)
            self.assertEqual(blk.quantized_w_sites_hit, exp_w, f"{name}: wrong W sites")
            self.assertEqual(blk.quantized_a_sites_hit, exp_a, f"{name}: wrong A sites")
            self.assertEqual(blk.quantized_qkv_hit, exp_qkv, f"{name}: wrong QKV classification")

    def test_decision_rule_all_branches_and_smoke_non_decisional(self):
        bf16 = [2.000] * 64
        wa = [2.020] * 64

        # WEIGHTS_DOMINATE: W-only > 0 AND W-only > A-only
        s_w = rwa.summarize_wa_triple(bf16_docs=bf16, wa_docs=wa, w_docs=[2.018] * 64, a_docs=[2.002] * 64)
        self.assertEqual(s_w["verdict"], "WEIGHTS_DOMINATE")

        # ACTIVATIONS_DOMINATE: A-only > 0 AND A-only > W-only
        s_a = rwa.summarize_wa_triple(bf16_docs=bf16, wa_docs=wa, w_docs=[2.002] * 64, a_docs=[2.018] * 64)
        self.assertEqual(s_a["verdict"], "ACTIVATIONS_DOMINATE")

        # MIXED_OR_UNRESOLVED: equal W and A losses
        s_m = rwa.summarize_wa_triple(bf16_docs=bf16, wa_docs=wa, w_docs=[2.010] * 64, a_docs=[2.010] * 64)
        self.assertEqual(s_m["verdict"], "MIXED_OR_UNRESOLVED")

        # MIXED_OR_UNRESOLVED: W > A but W <= 0 (not resolved above 0)
        s_neg = rwa.summarize_wa_triple(bf16_docs=bf16, wa_docs=wa, w_docs=[1.999] * 64, a_docs=[1.990] * 64)
        self.assertEqual(s_neg["verdict"], "MIXED_OR_UNRESOLVED")

        # Smoke & wrong doc count
        self.assertEqual(
            rwa.summarize_wa_triple(bf16_docs=bf16, wa_docs=wa, w_docs=[2.018] * 64, a_docs=[2.002] * 64, smoke=True)["verdict"],
            "SMOKE_NON_DECISIONAL",
        )
        self.assertEqual(
            rwa.summarize_wa_triple(bf16_docs=bf16[:32], wa_docs=wa[:32], w_docs=[2.018] * 32, a_docs=[2.002] * 32)["verdict"],
            "INCOMPLETE_NON_DECISIONAL",
        )

    def test_timing_guard_and_phase1_anchor_failure_exit_codes(self):
        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            out_g = Path(td) / "guard.json"
            rc_g = rwa.main([
                "--models", "llama3.1-8b",
                "--device", "cpu",
                "--smoke",
                "--max-projected-seconds", "0.0001",
                "--out", str(out_g),
            ])
            self.assertEqual(rc_g, 3)
            self.assertFalse(json.loads(out_g.read_text())["models"]["llama3.1-8b"]["timing_guard"]["passed"])

            # Verify Phase 1 hooks_equiv dedicated 32-doc anchor mismatch halts with exit code 4 on non-smoke run
            out_a = Path(td) / "anchor.json"
            fake_cal = [{"id": f"d{i}", "domain": "wiki", "text": "hello world " * 40} for i in range(128)]
            fake_ids = torch.randint(3, 40, (64, 16), dtype=torch.long)
            fake_docs = fake_cal[1::2]
            fake_model = tiny.model("llama", seed=0)
            seen_anchor_batch_shapes: list[tuple[int, ...]] = []

            def _fake_eval(model, ids, cfg, **kw):
                seen_anchor_batch_shapes.append(tuple(ids.shape))
                return [2.50] * ids.size(0)

            with mock.patch.object(rwa.corpus, "verify", return_value=({}, [], fake_cal)), \
                 mock.patch.object(rwa.eval_7b, "load_model", return_value=(fake_model, tiny.Tokenizer(), {"model": "m", "revision": "r"})), \
                 mock.patch.object(rwa.corpus, "openings", return_value=(fake_docs, fake_ids)), \
                 mock.patch.object(rwa.qat_log8, "windows", return_value=fake_ids), \
                 mock.patch.object(rwa, "eval_wa_arm_doc_nlls", side_effect=_fake_eval):
                rc_a = rwa.main([
                    "--models", "llama3.1-8b",
                    "--device", "cpu",
                    "--local-files-only",
                    "--out", str(out_a),
                ])
            self.assertEqual(rc_a, 4)
            self.assertEqual(seen_anchor_batch_shapes, [(32, 16)])
            saved_a = json.loads(out_a.read_text())
            anc = saved_a["models"]["llama3.1-8b"]["phase1_hooks_equiv_anchor"]
            self.assertFalse(anc["passed"])
            self.assertEqual(len(anc["per_doc_diffs"]), 32)
            self.assertGreater(anc["per_doc_max_abs_diff"], rwa.PHASE1_ANCHOR_TOL)
            self.assertNotIn("log8_w_only", saved_a["models"]["llama3.1-8b"]["arm_means"])

            # Also verify per-doc violation halts even when the 32-doc mean cancels to 0.0!
            cancelling = list(rwa.PHASE1_LLAMA_HOOKS_EQUIV_32_DOCS)
            cancelling[0] += 0.002
            cancelling[1] -= 0.002
            chk_cancel = rwa.check_phase1_hooks_anchor(cancelling)
            self.assertTrue(chk_cancel["mean_passed"])
            self.assertFalse(chk_cancel["per_doc_passed"])
            self.assertFalse(chk_cancel["passed"])
            self.assertTrue(rwa.check_phase1_hooks_anchor(list(rwa.PHASE1_LLAMA_HOOKS_EQUIV_32_DOCS))["passed"])

    def test_end_to_end_smoke_and_isolated_bundle_and_launcher_dry_run(self):
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            bundle_path = Path(td) / "wa_bundle.tar.gz"
            unpack_dir = Path(td) / "unpacked"
            unpack_dir.mkdir()
            stats = launcher.create_upload_bundle(repo_root, bundle_path)
            self.assertLess(stats["gz_bytes"], 5 * 1024 * 1024)
            with tarfile.open(bundle_path, "r:gz") as tf:
                tf.extractall(unpack_dir, filter="data")

            env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
            env["PYTHONPATH"] = str(unpack_dir)
            out_json = Path(td) / "wa_smoke.json"
            proc = subprocess.run(
                [
                    sys.executable, "-m", "experiments.log8_7b_heldout.run_llama_wa_diagnosis",
                    "--models", "llama3.1-8b", "qwen2.5-7b",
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
            self.assertEqual(proc.returncode, 0, msg=f"Isolated wa_diag smoke failed:\n{proc.stdout}\n{proc.stderr}")
            saved = json.loads(out_json.read_text())
            self.assertEqual(saved["primary_verdict_llama_log8"], "SMOKE_NON_DECISIONAL")
            self.assertIn("decoder_only", saved["primary_verdict_scope"])
            self.assertEqual(len(saved["models"]["llama3.1-8b"]["arm_means"]), 13)
            self.assertEqual(len(saved["models"]["llama3.1-8b"]["arm_peak_vram_gib"]), 13)
            self.assertEqual(len(saved["models"]["qwen2.5-7b"]["arm_means"]), 4)
            self.assertEqual(launcher.main(["--phase", "wa_diag"]), 0)

    def test_float_w_cache_holds_only_one_format_at_a_time(self):
        """Regression test for t140 GPU-memory audit fix: float_w_cache MUST clear whenever
        arm.fmt changes (log8 -> fp8_e4m3), so at most ONE format is ever cached at once."""
        observed_formats_per_call: list[set[str]] = []
        orig_eval = rwa.eval_wa_arm_doc_nlls

        def _spy_eval(model, ids, cfg, **kw):
            out = orig_eval(model, ids, cfg, **kw)
            cache = kw.get("float_w_cache") or {}
            fmts = {k[0] for k in cache.keys()}
            self.assertLessEqual(len(fmts), 1, f"Multiple formats cached simultaneously at {cfg.name}: {fmts}")
            observed_formats_per_call.append(fmts)
            return out

        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            out_path = Path(td) / "cache_check.json"
            with mock.patch.object(rwa, "eval_wa_arm_doc_nlls", side_effect=_spy_eval):
                rc = rwa.main([
                    "--models", "llama3.1-8b",
                    "--device", "cpu",
                    "--smoke",
                    "--out", str(out_path),
                ])
            self.assertEqual(rc, 0)
        # Confirm both log8 and fp8_e4m3 were actually populated (separately!) during the run
        self.assertIn({"log8"}, observed_formats_per_call)
        self.assertIn({"fp8_e4m3"}, observed_formats_per_call)

    def test_host_rotary_entered_and_batch_noise_floor_unpermutes_exactly(self):
        """Regression test for t140 Attempt 1 anchor-halt fixes:
        (1) backend.host_rotary(model) is entered for every model/arm;
        (2) alternate-batch noise-floor pass un-permutes back to exact original doc order (0.0 diff on CPU)."""
        entered_models: list[int] = []
        orig_host_rotary = rwa.backend.host_rotary

        def _spy_host_rotary(model):
            entered_models.append(id(model))
            return orig_host_rotary(model)

        with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
            out_path = Path(td) / "host_rot_nf.json"
            with mock.patch.object(rwa.backend, "host_rotary", side_effect=_spy_host_rotary):
                rc = rwa.main([
                    "--models", "llama3.1-8b",
                    "--device", "cpu",
                    "--smoke",
                    "--out", str(out_path),
                ])
            self.assertEqual(rc, 0)
            saved = json.loads(out_path.read_text())
        self.assertEqual(len(entered_models), 1)
        self.assertTrue(saved["host_rotary_enabled"])
        nf = saved["models"]["llama3.1-8b"]["batch_noise_floor"]
        self.assertTrue(nf["reporting_only"])
        self.assertEqual(nf["permutation"], "even_then_odd")
        self.assertEqual(nf["bf16_alt_minus_nat"]["max_abs_diff"], 0.0)
        self.assertEqual(nf["log8_wa_alt_minus_nat"]["max_abs_diff"], 0.0)


if __name__ == "__main__":
    unittest.main()

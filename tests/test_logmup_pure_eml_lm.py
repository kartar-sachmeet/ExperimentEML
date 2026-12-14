"""Regression tests for Track B3 LogMuP_PureEML_LM and StandardTransformerLM_MuP."""
import json
import torch

from experiments.eml_lm_scaling.models import (
    LogMuP_PureEML_LM,
    LogMuP_PureEML_LM_ShiftAdamW,
    StandardTransformerLM_MuP,
    compile_logmup_slice_to_pure_eml_dag,
    counts,
    ladder,
)
from experiments.eml_lm_scaling.run_scaling_sweep import main as sweep_main


def test_logmup_and_mup_transformer_exact_parameter_parity():
    for shape in ladder():
        m_eml = LogMuP_PureEML_LM(shape)
        m_eml_shift = LogMuP_PureEML_LM_ShiftAdamW(shape)
        m_std = StandardTransformerLM_MuP(shape)
        assert counts(m_eml)["N_total"] == shape.total
        assert counts(m_eml_shift)["N_total"] == shape.total
        assert counts(m_std)["N_total"] == shape.total


def test_logmup_lowers_to_zero_multiplier_atomic_eml_dag():
    stats = compile_logmup_slice_to_pure_eml_dag(seed=7)
    assert stats["max_abs_error"] < 1e-12
    assert stats["gate0_pole_violations"] == 0
    assert stats["gates"] > 10000


def test_logmup_micro_sweep_runs_and_matches_shift_adamw(tmp_path):
    out = tmp_path / "logmup_micro.json"
    sweep_main(
        [
            "--micro",
            "--rungs", "0", "1",
            "--architectures", "StandardTransformerLM_MuP", "LogMuP_PureEML_LM", "LogMuP_PureEML_LM_ShiftAdamW",
            "--seeds", "7",
            "--budgets", "128", "256",
            "--batch", "2",
            "--context", "16",
            "--val-tokens", "64",
            "--math-docs", "8",
            "--bootstrap", "0",
            "--output", str(out),
        ]
    )
    payload = json.loads(out.read_text())
    assert len(payload["observations"]) == 12
    by_arch = {(r["architecture"], r["N_total"], r["D"]): r["val_nll_nats"] for r in payload["observations"]}
    for n_tot in sorted({r["N_total"] for r in payload["observations"]}):
        diff = abs(by_arch[("LogMuP_PureEML_LM", n_tot, 256)] - by_arch[("LogMuP_PureEML_LM_ShiftAdamW", n_tot, 256)])
        assert diff < 1e-4

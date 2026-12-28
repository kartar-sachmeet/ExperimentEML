"""Top-level orchestrator for the eml-certify Round 1 audit of upstream torchao."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .arb_bounds import run_arb_analysis
from .common import environment_info, verify_upstream_checkout
from .family_a import audit_family_a
from .family_b import audit_family_b
from .family_c import audit_family_c
from .family_d import audit_family_d
from .r2_claude import CLASSIFICATION, ORACLE_EVALUATED, run_r2

REPO_ROOT = Path(__file__).resolve().parents[2]
AUDIT_JSON_PATH = REPO_ROOT / "docs" / "research" / "EML_CERTIFY_TORCHAO_AUDIT.json"

# Upstream issue/PR status verified against pytorch/ao via `gh api search/issues` on 2026-12-28
UPSTREAM_STATUS: dict[str, dict[str, Any]] = {
    "F1": {
        "status": "tracked",
        "references": [
            "pytorch/ao#4713 (open issue: Float8Tensor zero inputs quantize to NaN)",
            "pytorch/ao#5229 (open issue: _choose_scale_float8 NaN on all-zero rows)",
            "pytorch/ao#4714 (open PR)",
            "pytorch/ao#5234 (open PR)",
        ],
        "note": "All vectors are covered by PR #5234, which upcasts to fp32 before the clamp and divide (its thread names the fp16 e5m2 and hp_value_lb=1e-12 cases). PR #4714 does not fix fp16.",
    },
    "F2": {
        "status": "tracked",
        "references": [
            "pytorch/ao#5193 (open issue: Asymmetric per-channel and per-group IntxFakeQuantizer returns wrong values)",
            "pytorch/ao#5194 (open PR: Fix integer zero points for asymmetric grouped QAT)",
        ],
        "note": "Tracked in open issue #5193.",
    },
    "F3": {
        "status": "tracked",
        "references": [
            "pytorch/ao#5078 (closed unmerged PR: Fix SYMMETRIC_NO_CLIPPING_ERR scale for unsigned dtypes)",
            "pytorch/ao#5231 (open PR: raises ValueError for SYMMETRIC_NO_CLIPPING_ERR unless quant_min < 0 < quant_max)",
        ],
        "note": "Open PR #5231 rejects this exact input class; PR #5078 (the computational fix) was closed by its author without merge. Live at pinned SHA.",
    },
    "F4": {
        "status": "tracked",
        "references": [
            "pytorch/ao#5002 (open PR: Fix NaN from all-zero input in two-level scaling)",
            "pytorch/ao#5002 comment, 2026-12-28T03:29:09Z (same amax=1e-36 zero-slot corruption, same -2.5e-37 values)",
        ],
        "note": "Round 1 wrongly called this unreported. The PR diff fixes the all-zero NaN only; the clamp requested in review fixes both halves.",
    },
    "F5": {
        "status": "unreported",
        "references": [],
        "note": "0 matching issues or PRs found in pytorch/ao for ScaleCalculationMode.EVEN int32 overflow to E8M0 255 (NaN).",
    },
    "F6": {
        "status": "unreported",
        "references": [],
        "note": "0 matching issues or PRs found in pytorch/ao for ASYMMETRIC (max - min) overflow to inf -> NaN.",
    },
    "F7": {
        "status": "partially_tracked",
        "references": [
            "pytorch/ao#5241 (open PR: fixes every failing row of dynamically_quantize_per_channel, 6,139 -> 0)",
        ],
        "note": "The dynamically_quantize_per_channel caller is tracked. Unreported: the public IntxWeightOnlyConfig(scale_dtype=fp16) and Int8DynamicActivationIntxWeightConfig(weight_scale_dtype=fp16) path via quant_api.py:1390-1411. Related open PR #5242 floors mixed scale_dtype eps in pt2e only.",
    },
    "F8": {
        "status": "unreported",
        "references": [],
        "note": "0 matching issues or PRs for constant nonzero row erasure (open PR #4871 only covers all-ones block_size scalar collapse).",
    },
    "F9": {
        "status": "unreported",
        "references": [],
        "note": "0 matching issues or PRs found in pytorch/ao for to_nf4 zero-block -1.0 bias or double_quantize_scalers 2*scaler_absmax overflow.",
    },
    "F10": {
        "status": "unreported",
        "references": [],
        "note": "0 matching issues or PRs found in pytorch/ao for SINQ fp16 clamp(min=1e-8) underflow to NaN.",
    },
    "F11": {
        "status": "unreported",
        "references": [],
        "note": "0 matching issues or PRs found in pytorch/ao for AffineQuantizedMSEObserver symmetric search under ASYMMETRIC mapping.",
    },
}


def run_full_audit(write_json: bool = True) -> dict[str, Any]:
    upstream = verify_upstream_checkout()
    env = environment_info()

    res_a = audit_family_a()
    res_b = audit_family_b()
    res_c = audit_family_c()
    res_d = audit_family_d()
    arb_res = run_arb_analysis()

    all_findings = res_a["findings"] + res_b["findings"] + res_c["findings"] + res_d["findings"]
    # Sort numerically by F1..F11
    all_findings.sort(key=lambda item: int(item["id"][1:]))
    for f in all_findings:
        f["upstream_tracking"] = UPSTREAM_STATUS[f["id"]]
        f["r2_classification"] = CLASSIFICATION[f["id"]]
        if f["id"] not in ORACLE_EVALUATED:
            # No float64/Arb reference is computed for these; a plain torch assertion catches them.
            f["float64_catches"] = f["arb_catches"] = None

    all_passed = res_a["passed"] + res_b["passed"] + res_c["passed"] + res_d["passed"]

    random_caught = sum(1 for f in all_findings if f["random_20seed"]["detected"])
    float64_catches = sum(1 for f in all_findings if f["float64_catches"])
    arb_catches = sum(1 for f in all_findings if f["arb_catches"])
    arb_unique = sum(1 for f in all_findings if f["arb_unique"])
    unreported_count = sum(
        1 for f in all_findings if f["upstream_tracking"]["status"] == "unreported"
    )
    partially_tracked_count = sum(
        1 for f in all_findings if f["upstream_tracking"]["status"] == "partially_tracked"
    )
    tracked_count = sum(
        1
        for f in all_findings
        if f["upstream_tracking"]["status"] == "tracked"
    )

    report: dict[str, Any] = {
        "upstream": upstream,
        "environment": env,
        "limits": [
            "CPU PyTorch only (no GPU): CUDA/Triton/MSLK kernels (mxfp8_quantize_cuda, triton_to_mxfp8_dim0/dim1, mslk_quantize_nvfp4, torch._scaled_mm) were not executed.",
            "All audited primitives executed directly against literal upstream /tmp/torchao_audit Python/PyTorch code with zero shims.",
            "At pinned SHA 3e2683f6, NF4Tensor lives at torchao/quantization/quantize_/workflows/nf4/nf4_tensor.py (exported as torchao.quantization.to_nf4); torchao/dtypes/ and choose_qparams_affine_floatx do not exist at this SHA.",
            "Findings have not been filed as GitHub issues or confirmed by torchao maintainers.",
        ],
        "totals": {
            "findings": len(all_findings),
            "reproduced": sum(1 for f in all_findings if f["reproduced"]),
            "random_20seed_caught": random_caught,
            "float64_catches": float64_catches,
            "arb_catches": arb_catches,
            "arb_unique_findings": arb_unique,
            "oracle_evaluated_findings": len(ORACLE_EVALUATED),
            "unreported": unreported_count,
            "partially_tracked": partially_tracked_count,
            "tracked": tracked_count,
            "passed_checks": sum(1 for p in all_passed if p["passed"]),
            "total_checks": len(all_passed),
        },
        "findings": all_findings,
        "passed": all_passed,
        "arb_analysis": arb_res,
        "auxiliary_notes": res_d["auxiliary_notes"],
        "r2_evidence": run_r2(),
    }

    if write_json:
        AUDIT_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
        AUDIT_JSON_PATH.write_text(json.dumps(report, indent=2) + "\n")

    return report


if __name__ == "__main__":
    rep = run_full_audit(write_json=True)
    print(json.dumps(rep["totals"], indent=2))

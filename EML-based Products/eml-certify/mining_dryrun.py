"""Count-Only Historical Mining Dry Run (BLINDING-PRESERVING: Reads ZERO Diffs, Prints ZERO SHAs/Messages!).

Purpose:
  Per the dual-partner audit recommendation, count candidate historical bug/fix pairs and
  accepted-change control pairs across TWO pools BEFORE Commit A0, without reading a single
  commit diff or printing a single commit message/SHA:
    - Pool A (Mode 2 / CPU-Only): PyTorch CPU elementwise kernels (`ATen/native/cpu` & `_inductor`)
    - Pool B (Mode 1 / GPU Triton + Prebuilt Wheels): `Liger-Kernel`, `Unsloth`, `vLLM`, `SGLang`

Eligibility Gate (Claude's pre-lock dry-run bar):
  Need `>= 15` bug-fix candidates AND `>= 8` accepted-change control candidates (merged >= 180d ago,
  not reverted) in a pool to justify locking that Mode for the `10 + 5` Phase 0 blind test!
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Any

# Fixed cutoff date: 2026-12-08 (controls must be >= 180 days older -> before 2026-06-11)
NOW_UTC = datetime(2026, 12, 8, tzinfo=timezone.utc)
CTRL_MAX_DATE = NOW_UTC - timedelta(days=180)
SINCE_ISO = "2023-01-01T00:00:00Z"
UNTIL_ISO = "2026-12-07T23:59:59Z"

# Strict transparent regexes (to be frozen in Commit A0)
EXCLUDE_RE = re.compile(
    r"\b(revert|doc|docs|typo|lint|format|ruff|mypy|flake8|readme|ci|workflow|bump|release|typing|type hint|comment)\b",
    re.IGNORECASE,
)
BUG_DEFECT_RE = re.compile(
    r"\b(fix|fixes|fixed|bug|nan|inf|overflow|underflow|precision|accuracy|numerical|rounding|ulp|wrong|incorrect|clamp|subnormal|stability|cast|dtype|bf16|fp16|fp8|bfloat16|float16|backward|grad)\b",
    re.IGNORECASE,
)
BUG_MUST_FIX_RE = re.compile(
    r"\b(fix|fixes|fixed|bug|nan|inf|overflow|underflow|precision|accuracy|numerical|rounding|ulp|wrong|incorrect|stability)\b",
    re.IGNORECASE,
)
CTRL_CHANGE_RE = re.compile(
    r"\b(optimi[sz]|fast|speed|perf|fuse|fusion|vectoriz|triton|refactor|simplif|improv|rewrite|kernel|support|add|use|update|enable|implement|migrate|upgrade)\b",
    re.IGNORECASE,
)
ELEM_KW_RE = re.compile(
    r"\b(gelu|silu|swish|mish|softplus|sigmoid|log_sigmoid|logsigmoid|geglu|swiglu|glu|relu|elu|selu|tanh|exp|expm1|log1p|rsqrt|erf|fp8|float8|bf16|fp16|activation|pointwise|elementwise|unary)\b",
    re.IGNORECASE,
)


def fetch_commit_headers(repo: str, path: str, max_pages: int = 3) -> list[tuple[str, datetime, str]]:
    """Fetch ONLY (sha, date, subject_line) via `gh api`. ZERO diffs, ZERO patches, ZERO clones!"""
    out: list[tuple[str, datetime, str]] = []
    for page in range(1, max_pages + 1):
        ep = f"repos/{repo}/commits?path={path}&since={SINCE_ISO}&until={UNTIL_ISO}&per_page=100&page={page}"
        res = subprocess.run(["gh", "api", ep], capture_output=True, text=True)
        if res.returncode != 0:
            break
        rows = json.loads(res.stdout)
        if not isinstance(rows, list) or not rows:
            break
        for r in rows:
            sha = r["sha"]
            dt_str = r["commit"]["committer"]["date"]
            dt = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
            subj = r["commit"]["message"].splitlines()[0]
            out.append((sha, dt, subj))
        if len(rows) < 100:
            break
    return out


def classify_commits(
    commits: list[tuple[str, datetime, str]], require_elem_kw: bool = False
) -> dict[str, int]:
    """Deduplicate by SHA and return ONLY integer counts (blinding preserved!)."""
    seen: dict[str, tuple[datetime, str]] = {}
    for sha, dt, subj in commits:
        seen[sha] = (dt, subj)

    # Track reverted subject fragments so reverted controls are excluded
    reverted_subjs = [
        subj.lower() for _, subj in seen.values() if subj.lower().startswith("revert")
    ]

    total = len(seen)
    bug_cnt = 0
    ctrl_cnt = 0
    for sha, (dt, subj) in seen.items():
        if require_elem_kw and not ELEM_KW_RE.search(subj):
            continue
        if EXCLUDE_RE.search(subj):
            continue
        is_bug = bool(BUG_MUST_FIX_RE.search(subj) and BUG_DEFECT_RE.search(subj))
        if is_bug:
            bug_cnt += 1
        elif CTRL_CHANGE_RE.search(subj) and dt <= CTRL_MAX_DATE:
            # Exclude if any later commit title appears to revert this subject
            s_low = subj.lower()[:40]
            if not any(s_low in rv for rv in reverted_subjs):
                ctrl_cnt += 1

    return {"total_unique_commits": total, "bug_candidates": bug_cnt, "ctrl_candidates_180d": ctrl_cnt}


def main() -> None:
    print("=== COUNT-ONLY MINING DRY RUN (ZERO DIFFS READ, ZERO SHAs/MESSAGES PRINTED) ===\n", flush=True)

    # Define pools cleanly
    specs: dict[str, list[tuple[str, str, bool]]] = {
        # Pool A1: PyTorch CPU ATen C++ elementwise (note: C++ -> requires prebuilt wheels or source build!)
        "pool_A1_pytorch_cpu_cpp": [
            ("pytorch/pytorch", "aten/src/ATen/native/cpu/Activation.cpp", False),
            ("pytorch/pytorch", "aten/src/ATen/native/cpu/Gelu.h", False),
            ("pytorch/pytorch", "aten/src/ATen/native/cpu/UnaryOpsKernel.cpp", False),
            ("pytorch/pytorch", "aten/src/ATen/native/cpu/PowKernel.cpp", False),
        ],
        # Pool A2: PyTorch pure-Python Inductor (elementwise keyword filtered)
        "pool_A2_pytorch_inductor_py": [
            ("pytorch/pytorch", "torch/_inductor/decomposition.py", True),
            ("pytorch/pytorch", "torch/_inductor/lowering.py", True),
        ],
        # Pool B1: Strictly-Elementwise Pure-Python / Triton GPU (NO source build needed!)
        "pool_B1_gpu_triton_strict_elem": [
            ("linkedin/Liger-Kernel", "src/liger_kernel/ops/geglu.py", False),
            ("linkedin/Liger-Kernel", "src/liger_kernel/ops/swiglu.py", False),
            ("linkedin/Liger-Kernel", "src/liger_kernel/ops/relu_squared.py", False),
            ("linkedin/Liger-Kernel", "src/liger_kernel/ops/dyt.py", False),
            ("unslothai/unsloth", "unsloth/kernels/geglu.py", False),
            ("unslothai/unsloth", "unsloth/kernels/swiglu.py", False),
            ("unslothai/unsloth", "unsloth/kernels/fp8.py", False),
            ("vllm-project/vllm", "vllm/model_executor/layers/activation.py", False),
            ("sgl-project/sglang", "python/sglang/srt/layers/activation.py", False),
        ],
        # Pool B2: vLLM CUDA C++ activations + FP8 quant (prebuilt wheels only!)
        "pool_B2_vllm_cuda_prebuilt": [
            ("vllm-project/vllm", "csrc/activation_kernels.cu", False),
            ("vllm-project/vllm", "csrc/quantization/fp8/common.cu", False),
        ],
    }

    report: dict[str, Any] = {
        "window": {"since": SINCE_ISO, "until": UNTIL_ISO, "ctrl_cutoff_180d": CTRL_MAX_DATE.isoformat()},
        "bar": {"min_bug_candidates": 15, "min_ctrl_candidates": 8},
        "pools": {},
    }

    for pool_name, items in specs.items():
        pool_commits_all: list[tuple[str, datetime, str]] = []
        per_file: list[dict[str, Any]] = []
        req_kw = items[0][2]
        for repo, path, rk in items:
            cs = fetch_commit_headers(repo, path, max_pages=3)
            st = classify_commits(cs, require_elem_kw=rk)
            per_file.append({"repo": repo, "path": path, **st})
            pool_commits_all.extend(cs)
        agg = classify_commits(pool_commits_all, require_elem_kw=req_kw)
        clears = (agg["bug_candidates"] >= 15) and (agg["ctrl_candidates_180d"] >= 8)
        report["pools"][pool_name] = {"aggregate": agg, "clears_15_8_bar": clears, "by_path": per_file}

        print(
            f"[{pool_name:31s}] unique={agg['total_unique_commits']:4d} | "
            f"bug_cands={agg['bug_candidates']:3d} (>=15?) | "
            f"ctrl_180d={agg['ctrl_candidates_180d']:3d} (>=8?) | CLEARS={clears}",
            flush=True,
        )
        for pf in per_file:
            print(
                f"    {pf['repo']:22s} {pf['path']:45s} -> tot={pf['total_unique_commits']:3d}, "
                f"bug={pf['bug_candidates']:2d}, ctrl={pf['ctrl_candidates_180d']:2d}",
                flush=True,
            )

    # Combined Mode 2 (CPU: A1 + A2) vs Mode 1 (GPU Triton/Py + vLLM: B1 + B2)
    a_bugs = report["pools"]["pool_A1_pytorch_cpu_cpp"]["aggregate"]["bug_candidates"] + report["pools"]["pool_A2_pytorch_inductor_py"]["aggregate"]["bug_candidates"]
    a_ctrls = report["pools"]["pool_A1_pytorch_cpu_cpp"]["aggregate"]["ctrl_candidates_180d"] + report["pools"]["pool_A2_pytorch_inductor_py"]["aggregate"]["ctrl_candidates_180d"]
    b1_bugs = report["pools"]["pool_B1_gpu_triton_strict_elem"]["aggregate"]["bug_candidates"]
    b1_ctrls = report["pools"]["pool_B1_gpu_triton_strict_elem"]["aggregate"]["ctrl_candidates_180d"]
    b_all_bugs = b1_bugs + report["pools"]["pool_B2_vllm_cuda_prebuilt"]["aggregate"]["bug_candidates"]
    b_all_ctrls = b1_ctrls + report["pools"]["pool_B2_vllm_cuda_prebuilt"]["aggregate"]["ctrl_candidates_180d"]

    report["mode_summary"] = {
        "mode2_cpu_A1_cpp_only": report["pools"]["pool_A1_pytorch_cpu_cpp"]["aggregate"],
        "mode2_cpu_A2_inductor_py_only": report["pools"]["pool_A2_pytorch_inductor_py"]["aggregate"],
        "mode2_cpu_combined_A1_A2": {"bug_candidates": a_bugs, "ctrl_candidates_180d": a_ctrls, "clears_15_8_bar": a_bugs >= 15 and a_ctrls >= 8},
        "mode1_gpu_B1_pure_py_triton_only": {"bug_candidates": b1_bugs, "ctrl_candidates_180d": b1_ctrls, "clears_15_8_bar": b1_bugs >= 15 and b1_ctrls >= 8},
        "mode1_gpu_combined_B1_B2": {"bug_candidates": b_all_bugs, "ctrl_candidates_180d": b_all_ctrls, "clears_15_8_bar": b_all_bugs >= 15 and b_all_ctrls >= 8},
    }

    out = Path(__file__).resolve().parent / "mining_dryrun_counts.json"
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(f"\n=== SUMMARY ===\n  Mode 2 (CPU A1 C++ / A2 Py): A1={report['pools']['pool_A1_pytorch_cpu_cpp']['aggregate']['bug_candidates']}b/{report['pools']['pool_A1_pytorch_cpu_cpp']['aggregate']['ctrl_candidates_180d']}c | A2={report['pools']['pool_A2_pytorch_inductor_py']['aggregate']['bug_candidates']}b/{report['pools']['pool_A2_pytorch_inductor_py']['aggregate']['ctrl_candidates_180d']}c", flush=True)
    print(f"  Mode 1 (GPU B1 Pure-Py/Triton): {b1_bugs} bugs / {b1_ctrls} controls (clears 15/8: {b1_bugs>=15 and b1_ctrls>=8})", flush=True)
    print(f"  Mode 1 (GPU B1+B2 incl vLLM CUDA): {b_all_bugs} bugs / {b_all_ctrls} controls (clears 15/8: {b_all_bugs>=15 and b_all_ctrls>=8})", flush=True)
    print(f"Saved aggregate counts ONLY -> {out}", flush=True)


if __name__ == "__main__":
    main()

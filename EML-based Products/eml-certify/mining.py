"""Frozen Mining Specification & Curator-Only Extraction Tool (`mining.py` — Commit A2 Amended).

Commit A2 Fixes (GPT Blocker #9 + Claude D7 & D8):
  1. Narrowed Pool B1-STRICT stays LOCKED as primary (`20` bug / `13` control regex hits);
     conditional secondary pool (`vLLM`/`SGLang` `forward_native_only`, `Unsloth` `fp8.py`
     `fixed_scale_elementwise_only`) requires explicit verification flag `fixed_scale_verified=True`
     or `forward_native_verified=True`!
  2. Bounded 180-day control check: `commit_date + 180d <= UNTIL_ISO` AND no revert within
     `(commit_date, commit_date + 180d]` AND **D7: no bug-fix commit lands in the SAME file
     within the following 180 days!**
  3. Strictly opaque wrapper filenames: `seal_blinded_manifest` copies wrappers to
     `sealed_wrappers/pair_XX_A.py` and `sealed_wrappers/pair_XX_B.py` so ZERO parent/fixed/SHA
     path leaks ever appear in `sealed_phase0_manifest.json`!
  4. Headless GPG encryption: uses `gpg --batch --yes --pinentry-mode loopback --passphrase-fd 0`
     so the Curator never hangs waiting for an interactive pinentry prompt on a remote pod!
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import random
import re
import shutil
import subprocess
from typing import Any

SINCE_ISO = "2023-01-01T00:00:00Z"
UNTIL_ISO = "2026-12-07T23:59:59Z"
UNTIL_DT = datetime.fromisoformat(UNTIL_ISO.replace("Z", "+00:00"))
CTRL_MAX_DATE = UNTIL_DT - timedelta(days=180)  # Bounded 180-day upper cutoff!

# Frozen Narrow Primary Pool (Liger + Unsloth Triton strictly elementwise ONLY)
PRIMARY_POOL: list[dict[str, str]] = [
    {"tier": "1_primary", "repo": "linkedin/Liger-Kernel", "path": "src/liger_kernel/ops/geglu.py", "constraint": "triton_elementwise"},
    {"tier": "1_primary", "repo": "linkedin/Liger-Kernel", "path": "src/liger_kernel/ops/swiglu.py", "constraint": "triton_elementwise"},
    {"tier": "1_primary", "repo": "linkedin/Liger-Kernel", "path": "src/liger_kernel/ops/relu_squared.py", "constraint": "triton_elementwise"},
    {"tier": "1_primary", "repo": "linkedin/Liger-Kernel", "path": "src/liger_kernel/ops/dyt.py", "constraint": "triton_elementwise"},
    {"tier": "1_primary", "repo": "unslothai/unsloth", "path": "unsloth/kernels/geglu.py", "constraint": "triton_elementwise"},
    {"tier": "1_primary", "repo": "unslothai/unsloth", "path": "unsloth/kernels/swiglu.py", "constraint": "triton_elementwise"},
]

CONDITIONAL_SECONDARY_POOL: list[dict[str, str]] = [
    {"tier": "2_conditional", "repo": "vllm-project/vllm", "path": "vllm/model_executor/layers/activation.py", "constraint": "forward_native_only"},
    {"tier": "2_conditional", "repo": "sgl-project/sglang", "path": "python/sglang/srt/layers/activation.py", "constraint": "forward_native_only"},
    {"tier": "2_conditional", "repo": "unslothai/unsloth", "path": "unsloth/kernels/fp8.py", "constraint": "fixed_scale_elementwise_only"},
]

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


def fetch_commits_for_entry(repo: str, path: str, max_pages: int = 5) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for page in range(1, max_pages + 1):
        ep = f"repos/{repo}/commits?path={path}&since={SINCE_ISO}&until={UNTIL_ISO}&per_page=100&page={page}"
        res = subprocess.run(["gh", "api", ep], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"gh api failed for {repo}:{path} page {page}: {res.stderr.strip()}")
        rows = json.loads(res.stdout)
        if not isinstance(rows, list) or not rows:
            break
        for r in rows:
            parents = r.get("parents", [])
            parent_sha = parents[0]["sha"] if parents else None
            out.append({
                "sha": r["sha"],
                "parent_sha": parent_sha,
                "date": r["commit"]["committer"]["date"],
                "subject": r["commit"]["message"].splitlines()[0],
            })
        if len(rows) < 100:
            break
    return out


def classify_file_commits(rows: list[dict[str, Any]], ent: dict[str, str]) -> list[dict[str, Any]]:
    """Enforce bounded 180-day revert check + D7 (no bug fix in same file within following 180d!)."""
    parsed: list[tuple[dict[str, Any], datetime, bool, bool]] = []
    for r in rows:
        if not r.get("parent_sha"):
            continue
        dt = datetime.fromisoformat(r["date"].replace("Z", "+00:00"))
        subj = r["subject"]
        is_rev = subj.lower().startswith("revert")
        is_bug = (not EXCLUDE_RE.search(subj)) and bool(BUG_MUST_FIX_RE.search(subj) and BUG_DEFECT_RE.search(subj))
        parsed.append((r, dt, is_rev, is_bug))

    out: list[dict[str, Any]] = []
    for r, dt, is_rev, is_bug in parsed:
        subj = r["subject"]
        if EXCLUDE_RE.search(subj):
            continue
        if is_bug:
            out.append({**ent, "kind": "bug", "sha": r["sha"], "parent_sha": r["parent_sha"], "date": r["date"], "subject": subj})
        elif CTRL_CHANGE_RE.search(subj) and dt <= CTRL_MAX_DATE:
            # Bounded window: (dt, dt + 180d]
            win_end = dt + timedelta(days=180)
            s_low = subj.lower()[:40]
            reverted_in_180d = any(
                (dt < dt2 <= win_end) and is_rev2 and (s_low in r2["subject"].lower())
                for r2, dt2, is_rev2, _ in parsed
            )
            # D7: ineligible if ANY bug fix lands in the same file within following 180 days!
            bugfix_in_180d = any(
                (dt < dt2 <= win_end) and is_bug2
                for _, dt2, _, is_bug2 in parsed
            )
            if (not reverted_in_180d) and (not bugfix_in_180d):
                out.append({**ent, "kind": "control", "sha": r["sha"], "parent_sha": r["parent_sha"], "date": r["date"], "subject": subj})
    return out


def mine_ordered_candidates(include_secondary: bool = True) -> dict[str, list[dict[str, Any]]]:
    entries = list(PRIMARY_POOL) + (list(CONDITIONAL_SECONDARY_POOL) if include_secondary else [])
    seen_shas: set[str] = set()
    all_rows: list[dict[str, Any]] = []
    for ent in entries:
        rows = fetch_commits_for_entry(ent["repo"], ent["path"])
        classified = classify_file_commits(rows, ent)
        for item in classified:
            if item["sha"] not in seen_shas:
                seen_shas.add(item["sha"])
                all_rows.append(item)

    def sort_key(x: dict[str, Any]) -> tuple[str, str, str, float, str]:
        ts = datetime.fromisoformat(x["date"].replace("Z", "+00:00")).timestamp()
        return (x["tier"], x["repo"], x["path"], -ts, x["sha"])

    return {
        "bug_candidates": sorted([r for r in all_rows if r["kind"] == "bug"], key=sort_key),
        "control_candidates": sorted([r for r in all_rows if r["kind"] == "control"], key=sort_key),
    }


def seal_blinded_manifest(
    vetted_pairs: list[dict[str, Any]],
    out_dir: Path,
    *,
    gpg_passphrase: str | None = None,
) -> tuple[Path, Path]:
    """Copy vetted wrappers to STRICTLY OPAQUE `sealed_wrappers/pair_XX_{A,B}.py` names (zero SHA/
    parent/fixed path leaks!), enforce conditional pool verification flags, randomize A/B order,
    and encrypt `ground_truth_labels.json` headlessly with `gpg --batch --pinentry-mode loopback`!
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    wrap_dir = out_dir / "sealed_wrappers"
    wrap_dir.mkdir(parents=True, exist_ok=True)

    # Validate conditional pool rules strictly before sealing!
    for p in vetted_pairs:
        cstr = p.get("constraint", "triton_elementwise")
        if cstr == "fixed_scale_elementwise_only" and not bool(p.get("fixed_scale_verified", False)):
            raise ValueError(f"fp8 pair {p.get('sha')} missing required fixed_scale_verified=True")
        if cstr == "forward_native_only" and not bool(p.get("forward_native_verified", False)):
            raise ValueError(f"wrapper pair {p.get('sha')} missing required forward_native_verified=True")

    rng = random.SystemRandom()
    shuffled = list(vetted_pairs)
    rng.shuffle(shuffled)

    public_manifest: list[dict[str, Any]] = []
    secret_key: list[dict[str, Any]] = []

    for idx, p in enumerate(shuffled, start=1):
        pid = f"pair_{idx:02d}"
        flip = rng.choice([True, False])
        src_a = Path(p["commit_wrapper"] if flip else p["parent_wrapper"])
        src_b = Path(p["parent_wrapper"] if flip else p["commit_wrapper"])

        # Copy to strictly opaque filenames!
        dst_a = wrap_dir / f"{pid}_A.py"
        dst_b = wrap_dir / f"{pid}_B.py"
        shutil.copyfile(src_a, dst_a)
        shutil.copyfile(src_b, dst_b)

        sha_a = hashlib.sha256(dst_a.read_bytes()).hexdigest()
        sha_b = hashlib.sha256(dst_b.read_bytes()).hexdigest()

        public_manifest.append({
            "pair_id": pid,
            "side_a_wrapper": f"sealed_wrappers/{pid}_A.py",
            "side_b_wrapper": f"sealed_wrappers/{pid}_B.py",
            "side_a_sha256": sha_a,
            "side_b_sha256": sha_b,
            "contract": p["contract"],
        })
        secret_key.append({
            "pair_id": pid,
            "kind": p["kind"],
            "bad_side": ("side_b" if flip else "side_a") if p["kind"] == "bug" else None,
            "good_side": ("side_a" if flip else "side_b") if p["kind"] == "bug" else None,
            "repo": p["repo"],
            "path": p["path"],
            "parent_sha": p["parent_sha"],
            "commit_sha": p["sha"],
        })

    manifest_path = out_dir / "sealed_phase0_manifest.json"
    manifest_path.write_text(json.dumps({"pairs": public_manifest}, indent=2) + "\n")

    key_plain = out_dir / "ground_truth_labels.json"
    key_plain.write_text(json.dumps({"labels": secret_key}, indent=2) + "\n")

    if gpg_passphrase is not None:
        key_gpg = out_dir / "ground_truth_labels.json.gpg"
        subprocess.run(
            [
                "gpg", "--batch", "--yes", "--pinentry-mode", "loopback",
                "--passphrase-fd", "0", "--symmetric", "--cipher-algo", "AES256",
                "-o", str(key_gpg), str(key_plain),
            ],
            input=(gpg_passphrase + "\n").encode("utf-8"),
            check=True,
        )
        key_plain.unlink()
        return manifest_path, key_gpg

    return manifest_path, key_plain


def main() -> None:
    ap = argparse.ArgumentParser(description="Curator-only frozen mining script (Commit A2).")
    ap.add_argument("--i-am-independent-curator", action="store_true", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--primary-only", action="store_true")
    args = ap.parse_args()

    res = mine_ordered_candidates(include_secondary=not args.primary_only)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n")
    print(f"[CURATOR] Wrote {len(res['bug_candidates'])} bug & {len(res['control_candidates'])} control candidates -> {args.out}")


if __name__ == "__main__":
    main()

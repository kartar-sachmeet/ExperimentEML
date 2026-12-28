#!/usr/bin/env python3
"""Deterministically freeze unseen evaluation splits for GPU gap resolution:

  1. corpus/fresh_v2.jsonl       (96 docs: 48 wiki, 24 math, 24 code; min 1500 chars)
  2. corpus/gsm8k_300_v2.jsonl   (300 disjoint GSM8K test problems for paired eval)
  3. corpus/gsm8k_diag_25.jsonl  (first 25 problems of the earlier 50-problem split
                                  where Qwen2.5-7B BF16 eager scored 7/50, for 1-factor
                                  root-cause reproduction)
  4. corpus/manifest_v2.json     (SHA-256 digests + verified 0% 13-gram overlap audit)

Disjointness guarantee:
  - fresh_v2.jsonl has 0% 13-word-gram overlap with:
      * calibration_v1.jsonl (128 docs)
      * heldout_v1.jsonl (96 docs)
      * fresh_untouched_48 (48 docs from 506b7e1e...)
      * old 50 GSM8K generation problems (from 506b7e1e...)
      * selection code files listed in manifest.json
      * gsm8k_300_v2.jsonl (300 problems)
      * and within itself.
  - gsm8k_300_v2.jsonl has 0% 13-word-gram overlap with all of the above and within itself.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

from datasets import load_dataset

ROOT = Path(__file__).resolve().parents[2]
CORPUS_DIR = Path(__file__).resolve().parent / "corpus"
EXPECTED_OLD_FRESH_SHA = "506b7e1e7f035c20b88f54cc9ceefa6d270a3631bee751dc09c79f5f86d45f78"


def _ngrams(text: str, n: int = 13) -> set[tuple[str, ...]]:
    toks = text.split()
    return {tuple(toks[i : i + n]) for i in range(max(0, len(toks) - n + 1))}


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _parse_wikitext_articles(ds) -> list[str]:
    articles: list[str] = []
    cur: list[str] = []
    for row in ds:
        line = row["text"]
        if line.startswith(" = ") and not line.startswith(" = = ") and cur:
            articles.append("".join(cur).strip())
            cur = [line]
        else:
            cur.append(line)
    if cur:
        articles.append("".join(cur).strip())
    return articles


def main() -> None:
    cal = [json.loads(l) for l in (CORPUS_DIR / "calibration_v1.jsonl").read_text().splitlines() if l.strip()]
    held = [json.loads(l) for l in (CORPUS_DIR / "heldout_v1.jsonl").read_text().splitlines() if l.strip()]
    v1_manifest = json.loads((CORPUS_DIR / "manifest.json").read_text())

    banned: set[tuple[str, ...]] = set()
    for d in cal + held:
        banned |= _ngrams(d["text"], 13)
    for rel in v1_manifest["selection"]["code"]:
        p = ROOT / rel
        if p.exists():
            banned |= _ngrams(p.read_text(errors="ignore"), 13)

    # 1. Reproduce exact old fresh_untouched_48 + old 50 GSM8K split to ban them & save diag-25
    wt_val = load_dataset("Salesforce/wikitext", "wikitext-2-raw-v1", split="validation")
    val_articles = _parse_wikitext_articles(wt_val)
    gsm_test = load_dataset("openai/gsm8k", "main", split="test")

    old_nll, old_gen = [], []
    old_used: set[tuple[str, ...]] = set()
    for idx, art in enumerate(val_articles):
        if len(old_nll) >= 24:
            break
        if len(art) < 800:
            continue
        ng = _ngrams(art, 13)
        if not ng or (ng & banned) or (ng & old_used):
            continue
        old_used |= ng
        old_nll.append(dict(id=f"fresh-wiki-{idx}", domain="wiki", text=art))

    for idx, row in enumerate(gsm_test):
        txt = f"Question: {row['question'].strip()}\nAnswer: {row['answer'].strip()}"
        ng = _ngrams(txt, 13)
        if (ng & banned) or (ng & old_used):
            continue
        m = re.search(r"####\s*([-+]?[\d,]+(?:\.\d+)?)", row["answer"])
        if not m:
            continue
        gold = m.group(1).replace(",", "").strip()
        if len(old_nll) < 48 and len(txt) >= 500:
            old_used |= ng
            old_nll.append(dict(id=f"fresh-math-{idx}", domain="math", text=txt))
        elif len(old_gen) < 50:
            old_used |= ng
            old_gen.append(dict(id=f"gsm8k-test-{idx}", question=row["question"].strip(), gold=gold))
        if len(old_nll) >= 48 and len(old_gen) >= 50:
            break

    old_sha = hashlib.sha256(
        json.dumps({"nll": [d["id"] for d in old_nll], "gen": [g["id"] for g in old_gen]}, sort_keys=True).encode()
    ).hexdigest()
    assert old_sha == EXPECTED_OLD_FRESH_SHA, f"Old split mismatch: {old_sha} != {EXPECTED_OLD_FRESH_SHA}"

    # Ban everything in old fresh_untouched_48 + old 50 GSM8K generation problems
    banned_all = banned | old_used
    for g in old_gen:
        banned_all |= _ngrams(g["question"], 13)

    # Diagnostic 25: first 25 problems of the exact earlier 50-problem split (for Item 3a)
    diag_25 = old_gen[:25]

    # 2. Build fresh_v2.jsonl (48 wiki + 24 math + 24 code = 96 docs, >= 1500 chars each)
    fresh_v2: list[dict[str, str]] = []
    v2_used: set[tuple[str, ...]] = set()

    # 2a. 48 untouched WikiText-2 train articles (shuffled deterministically by skipping short ones)
    wt_train = load_dataset("Salesforce/wikitext", "wikitext-2-raw-v1", split="train")
    train_articles = _parse_wikitext_articles(wt_train)
    wiki_added = 0
    for idx, art in enumerate(train_articles):
        if wiki_added >= 48:
            break
        text = art[:6000].strip()
        if len(text) < 1500:
            continue
        ng = _ngrams(text, 13)
        if not ng or (ng & banned_all) or (ng & v2_used):
            continue
        v2_used |= ng
        fresh_v2.append(dict(id=f"freshv2-wiki-{idx}", domain="wiki", text=text))
        wiki_added += 1
    assert wiki_added == 48, f"Expected 48 wiki docs, got {wiki_added}"

    # 2b. 24 untouched packed GSM8K test worked solutions (>= 1500 chars each) + 300 disjoint GSM8K gen problems
    gsm_clean: list[tuple[int, str, str, str]] = []
    for idx, row in enumerate(gsm_test):
        q_txt = row["question"].strip()
        a_txt = row["answer"].strip()
        full = f"Question: {q_txt}\nAnswer: {a_txt}"
        ng_full = _ngrams(full, 13)
        ng_q = _ngrams(q_txt, 13)
        if (ng_full & banned_all) or (ng_q & banned_all):
            continue
        m = re.search(r"####\s*([-+]?[\d,]+(?:\.\d+)?)", a_txt)
        if not m:
            continue
        gold = m.group(1).replace(",", "").strip()
        gsm_clean.append((idx, q_txt, full, gold))

    # Pack first clean GSM8K items into 24 math NLL docs (>= 1500 chars)
    math_added = 0
    cursor = 0
    cur_parts: list[str] = []
    cur_ids: list[int] = []
    cur_ng: set[tuple[str, ...]] = set()
    while math_added < 24 and cursor < len(gsm_clean):
        idx, q_txt, full, _ = gsm_clean[cursor]
        cursor += 1
        ng = _ngrams(full, 13) | _ngrams(q_txt, 13)
        if (ng & v2_used) or (ng & cur_ng):
            continue
        cur_parts.append(full)
        cur_ids.append(idx)
        cur_ng |= ng
        joined = "\n\n".join(cur_parts)
        if len(joined) >= 1500:
            v2_used |= _ngrams(joined, 13) | cur_ng
            fresh_v2.append(
                dict(id=f"freshv2-math-{cur_ids[0]}-{cur_ids[-1]}", domain="math", text=joined[:6000])
            )
            math_added += 1
            cur_parts, cur_ids, cur_ng = [], [], set()
    assert math_added == 24, f"Expected 24 math docs, got {math_added}"

    # Next 300 strictly disjoint GSM8K test problems for paired generation eval (Item 3b)
    gsm_300: list[dict[str, str]] = []
    gen_used: set[tuple[str, ...]] = set()
    while len(gsm_300) < 300 and cursor < len(gsm_clean):
        idx, q_txt, full, gold = gsm_clean[cursor]
        cursor += 1
        ng = _ngrams(full, 13) | _ngrams(q_txt, 13)
        if (ng & v2_used) or (ng & gen_used):
            continue
        gen_used |= ng
        gsm_300.append(dict(id=f"gsm8k-v2-test-{idx}", question=q_txt, gold=gold))
    assert len(gsm_300) == 300, f"Expected 300 gsm8k problems, got {len(gsm_300)}"

    # 2c. 24 untouched Python files from committed tests/ (strictly disjoint from v1 code & selection)
    ls_out = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", "4927efd", "tests/"],
        cwd=ROOT,
        text=True,
    )
    code_candidates = sorted(
        rel for rel in ls_out.splitlines() if rel.endswith(".py") and not rel.endswith("__init__.py")
    )
    code_added = 0
    for rel in code_candidates:
        if code_added >= 24:
            break
        raw = (ROOT / rel).read_text(errors="ignore").strip()
        text = raw[:6000]
        if len(text) < 1500:
            continue
        ng = _ngrams(text, 13)
        if not ng or (ng & banned_all) or (ng & v2_used) or (ng & gen_used):
            continue
        v2_used |= ng
        fresh_v2.append(dict(id=f"freshv2-code-{rel}", domain="code", text=text))
        code_added += 1
    assert code_added == 24, f"Expected 24 code docs, got {code_added}"

    # 3. Final independent cross-overlap verification (must be exact 0)
    def verify_zero_overlap(name_a: str, texts_a: list[str], name_b: str, texts_b: list[str]) -> int:
        sa: set[tuple[str, ...]] = set()
        for t in texts_a:
            sa |= _ngrams(t, 13)
        sb: set[tuple[str, ...]] = set()
        for t in texts_b:
            sb |= _ngrams(t, 13)
        ov = len(sa & sb)
        assert ov == 0, f"Non-zero 13-gram overlap between {name_a} and {name_b}: {ov}"
        return ov

    fresh_v2_texts = [d["text"] for d in fresh_v2]
    gsm_300_texts = [g["question"] for g in gsm_300]
    cal_texts = [d["text"] for d in cal]
    held_texts = [d["text"] for d in held]
    old_nll_texts = [d["text"] for d in old_nll]
    old_gen_texts = [g["question"] for g in old_gen]

    checks = {
        "fresh_v2_vs_calibration_v1": verify_zero_overlap("fresh_v2", fresh_v2_texts, "calibration_v1", cal_texts),
        "fresh_v2_vs_heldout_v1": verify_zero_overlap("fresh_v2", fresh_v2_texts, "heldout_v1", held_texts),
        "fresh_v2_vs_fresh_untouched_48": verify_zero_overlap("fresh_v2", fresh_v2_texts, "fresh_untouched_48", old_nll_texts),
        "fresh_v2_vs_old_gsm8k_50": verify_zero_overlap("fresh_v2", fresh_v2_texts, "old_gsm8k_50", old_gen_texts),
        "fresh_v2_vs_gsm8k_300_v2": verify_zero_overlap("fresh_v2", fresh_v2_texts, "gsm8k_300_v2", gsm_300_texts),
        "gsm8k_300_v2_vs_calibration_v1": verify_zero_overlap("gsm8k_300_v2", gsm_300_texts, "calibration_v1", cal_texts),
        "gsm8k_300_v2_vs_heldout_v1": verify_zero_overlap("gsm8k_300_v2", gsm_300_texts, "heldout_v1", held_texts),
        "gsm8k_300_v2_vs_fresh_untouched_48": verify_zero_overlap("gsm8k_300_v2", gsm_300_texts, "fresh_untouched_48", old_nll_texts),
        "gsm8k_300_v2_vs_old_gsm8k_50": verify_zero_overlap("gsm8k_300_v2", gsm_300_texts, "old_gsm8k_50", old_gen_texts),
    }

    # 4. Write frozen files
    p_fresh = CORPUS_DIR / "fresh_v2.jsonl"
    p_gsm300 = CORPUS_DIR / "gsm8k_300_v2.jsonl"
    p_diag25 = CORPUS_DIR / "gsm8k_diag_25.jsonl"
    p_manifest = CORPUS_DIR / "manifest_v2.json"

    p_fresh.write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in fresh_v2))
    p_gsm300.write_text("".join(json.dumps(g, ensure_ascii=False) + "\n" for g in gsm_300))
    p_diag25.write_text("".join(json.dumps(g, ensure_ascii=False) + "\n" for g in diag_25))

    manifest = {
        "version": "log8-7b-gaps-v2",
        "frozen": "2026-12-25",
        "reproduced_old_fresh_sha256": old_sha,
        "counts": {
            "fresh_v2": {"total": len(fresh_v2), "wiki": 48, "math": 24, "code": 24},
            "gsm8k_300_v2": len(gsm_300),
            "gsm8k_diag_25": len(diag_25),
        },
        "files": {
            "fresh_v2.jsonl": _sha256_file(p_fresh),
            "gsm8k_300_v2.jsonl": _sha256_file(p_gsm300),
            "gsm8k_diag_25.jsonl": _sha256_file(p_diag25),
        },
        "zero_13gram_overlap_checks": checks,
    }
    p_manifest.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

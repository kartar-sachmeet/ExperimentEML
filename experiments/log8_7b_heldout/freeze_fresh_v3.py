#!/usr/bin/env python3
"""Deterministically freeze unseen confirmation split fresh_v3 BEFORE Direction A Phase 1:

  1. corpus/fresh_v3.jsonl    (96 docs: 48 wiki, 24 math, 24 code; >= 1500 chars each)
  2. corpus/manifest_v3.json  (SHA-256 digest + verified 0% 13-gram overlap audit)

Disjointness guarantee (exact 0 13-word-gram overlap):
  - calibration_v1.jsonl (128 docs)
  - heldout_v1.jsonl (96 docs)
  - fresh_untouched_48 + old 50 GSM8K (reproduced from 506b7e1e...)
  - fresh_v2.jsonl (96 docs)
  - gsm8k_300_v2.jsonl (300 problems)
  - v1 manifest selection code files
  - and strictly within fresh_v3 itself.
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
    v2 = [json.loads(l) for l in (CORPUS_DIR / "fresh_v2.jsonl").read_text().splitlines() if l.strip()]
    gsm300 = [json.loads(l) for l in (CORPUS_DIR / "gsm8k_300_v2.jsonl").read_text().splitlines() if l.strip()]
    diag25 = [json.loads(l) for l in (CORPUS_DIR / "gsm8k_diag_25.jsonl").read_text().splitlines() if l.strip()]
    v1_manifest = json.loads((CORPUS_DIR / "manifest.json").read_text())

    banned: set[tuple[str, ...]] = set()
    for d in cal + held + v2:
        banned |= _ngrams(d["text"], 13)
    for g in gsm300 + diag25:
        banned |= _ngrams(g["question"], 13)
    for rel in v1_manifest["selection"]["code"]:
        p = ROOT / rel
        if p.exists():
            banned |= _ngrams(p.read_text(errors="ignore"), 13)

    # Reproduce exact old fresh_untouched_48 + old 50 GSM8K to ban them too
    wt_val = load_dataset("Salesforce/wikitext", "wikitext-2-raw-v1", split="validation")
    val_articles = _parse_wikitext_articles(wt_val)
    gsm_test = load_dataset("openai/gsm8k", "main", split="test")

    old_nll, old_gen = [], []
    old_used: set[tuple[str, ...]] = set()
    v1_banned: set[tuple[str, ...]] = set()
    for d in cal + held:
        v1_banned |= _ngrams(d["text"], 13)
    for rel in v1_manifest["selection"]["code"]:
        p = ROOT / rel
        if p.exists():
            v1_banned |= _ngrams(p.read_text(errors="ignore"), 13)

    for idx, art in enumerate(val_articles):
        if len(old_nll) >= 24:
            break
        if len(art) < 800:
            continue
        ng = _ngrams(art, 13)
        if not ng or (ng & v1_banned) or (ng & old_used):
            continue
        old_used |= ng
        old_nll.append(dict(id=f"fresh-wiki-{idx}", domain="wiki", text=art))

    for idx, row in enumerate(gsm_test):
        txt = f"Question: {row['question'].strip()}\nAnswer: {row['answer'].strip()}"
        ng = _ngrams(txt, 13)
        if (ng & v1_banned) or (ng & old_used):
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

    banned_all = banned | old_used
    for g in old_gen:
        banned_all |= _ngrams(g["question"], 13)

    # Build fresh_v3.jsonl (48 wiki + 24 math + 24 code = 96 docs, >= 1500 chars each)
    fresh_v3: list[dict[str, str]] = []
    v3_used: set[tuple[str, ...]] = set()

    # 1. 48 untouched WikiText-2 train articles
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
        if not ng or (ng & banned_all) or (ng & v3_used):
            continue
        v3_used |= ng
        fresh_v3.append(dict(id=f"freshv3-wiki-{idx}", domain="wiki", text=text))
        wiki_added += 1
    assert wiki_added == 48, f"Expected 48 wiki docs, got {wiki_added}"

    # 2. 24 untouched packed GSM8K test worked solutions (>= 1500 chars each)
    math_added = 0
    cur_parts: list[str] = []
    cur_ids: list[int] = []
    cur_ng: set[tuple[str, ...]] = set()
    for idx, row in enumerate(gsm_test):
        if math_added >= 24:
            break
        q_txt = row["question"].strip()
        a_txt = row["answer"].strip()
        full = f"Question: {q_txt}\nAnswer: {a_txt}"
        ng = _ngrams(full, 13) | _ngrams(q_txt, 13)
        if (ng & banned_all) or (ng & v3_used) or (ng & cur_ng):
            continue
        if not re.search(r"####\s*([-+]?[\d,]+(?:\.\d+)?)", a_txt):
            continue
        cur_parts.append(full)
        cur_ids.append(idx)
        cur_ng |= ng
        joined = "\n\n".join(cur_parts)
        if len(joined) >= 1500:
            v3_used |= _ngrams(joined, 13) | cur_ng
            fresh_v3.append(
                dict(id=f"freshv3-math-{cur_ids[0]}-{cur_ids[-1]}", domain="math", text=joined[:6000])
            )
            math_added += 1
            cur_parts, cur_ids, cur_ng = [], [], set()
    assert math_added == 24, f"Expected 24 math docs, got {math_added}"

    # 3. 24 untouched committed Python files from tests/ (disjoint from v1, v2, and selection)
    ls_out = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", "a94f027", "tests/"],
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
        if not ng or (ng & banned_all) or (ng & v3_used):
            continue
        v3_used |= ng
        fresh_v3.append(dict(id=f"freshv3-code-{rel}", domain="code", text=text))
        code_added += 1
    assert code_added == 24, f"Expected 24 code docs, got {code_added}"

    # Independent cross-overlap verification (exact 0 against every prior split)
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

    v3_texts = [d["text"] for d in fresh_v3]
    checks = {
        "fresh_v3_vs_calibration_v1": verify_zero_overlap("fresh_v3", v3_texts, "calibration_v1", [d["text"] for d in cal]),
        "fresh_v3_vs_heldout_v1": verify_zero_overlap("fresh_v3", v3_texts, "heldout_v1", [d["text"] for d in held]),
        "fresh_v3_vs_fresh_untouched_48": verify_zero_overlap("fresh_v3", v3_texts, "fresh_untouched_48", [d["text"] for d in old_nll]),
        "fresh_v3_vs_old_gsm8k_50": verify_zero_overlap("fresh_v3", v3_texts, "old_gsm8k_50", [g["question"] for g in old_gen]),
        "fresh_v3_vs_fresh_v2": verify_zero_overlap("fresh_v3", v3_texts, "fresh_v2", [d["text"] for d in v2]),
        "fresh_v3_vs_gsm8k_300_v2": verify_zero_overlap("fresh_v3", v3_texts, "gsm8k_300_v2", [g["question"] for g in gsm300]),
    }

    p_fresh = CORPUS_DIR / "fresh_v3.jsonl"
    p_manifest = CORPUS_DIR / "manifest_v3.json"
    p_fresh.write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in fresh_v3))

    manifest = {
        "version": "log8-7b-block-gap-v3",
        "frozen": "2026-12-26",
        "frozen_before_phase1": True,
        "reproduced_old_fresh_sha256": old_sha,
        "counts": {
            "fresh_v3": {"total": len(fresh_v3), "wiki": 48, "math": 24, "code": 24},
        },
        "files": {
            "fresh_v3.jsonl": _sha256_file(p_fresh),
        },
        "zero_13gram_overlap_checks": checks,
    }
    p_manifest.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

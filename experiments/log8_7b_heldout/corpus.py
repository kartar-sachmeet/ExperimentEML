"""Frozen held-out and calibration corpora, strictly disjoint from the 64-document
selection corpus of docs/research/R1_FULL_BLOCK_LOG8_64DOC.md.

The selection corpus was WikiText-2-raw-v1 *test* articles 1-48 plus the first
16 ``eml/*.py`` files at commit 47cd46ab. WikiText-2 and WikiText-103 share the
same 60-article test split (identical parquet, LFS oid 5f1bea06...), so only the
unused test articles remain fresh. The held-out wiki domain therefore takes those
plus the WikiText-103 validation split.

``build`` is a one-time freeze (needs the pinned parquet files or their row JSON
and the git history). ``verify`` and ``openings`` are what every run uses; they
need only the committed JSONL files.
"""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = HERE / "corpus"
MANIFEST = CORPUS / "manifest.json"
# Frozen SHA-256 of corpus/manifest.json (v1.1: within-split + cross-split 13-gram dedup).
MANIFEST_SHA256 = "9ace2507cc915574a13e09c942e0a23206ad69ceaa62b2a398406dbfb83b0c0d"

WIKITEXT_REV = "b08601e04326c79dfdd32d625aee71d232d685c3"
GSM8K_REV = "740312add88f781978c0658806c59bc2815b9866"
SELECTION_COMMIT = "47cd46ab7e8db6d5f5615571f039c9dd3d282cc6"
CODE_COMMIT = "715efcd9074c9701ee222fe88ae68c678dcdf1cb"
PARQUET = {
    "wikitext-103-raw-v1/test-00000-of-00001.parquet":
        "5f1bea067869d04849c0f975a2b29c4ff47d867f484f5010ea5e861eab246d91",
    "wikitext-103-raw-v1/validation-00000-of-00001.parquet":
        "204929b7ff9d6184953f867dedb860e40aa69c078fc1e54b3baaa8fb28511c4c",
    "wikitext-103-raw-v1/train-00000-of-00002.parquet":
        "74da360f23826045b3e6ac6375411fdb15f003030aa74f2596ed08b857cb9212",
    "gsm8k/main/test-00000-of-00001.parquet":
        "ee7b8da9e381df27b9e3f7758a159ab2bdaa4dbaa910546cbbc47e0cb44e4f59",
    "gsm8k/main/train-00000-of-00001.parquet":
        "ea82612ea9582142387730c793eb67d3b12849002bc0b7fa6f8efafa7351419d",
}
HELDOUT = {"wiki": 48, "code": 24, "math": 24}
CALIBRATION = {"wiki": 64, "code": 16, "math": 48}
# Selective-k2 scoring uses this stratified prefix of the calibration split.
SCORING = {"wiki": 16, "code": 8, "math": 8}
MIN_CHARS, KEEP_CHARS, NGRAM, PROBE_CHARS = 1500, 6000, 13, 3000
TITLE = re.compile(r" = [^=]+ = \n")


def sha256(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def articles(rows, skip=()):
    """Article bodies between top-level ' = Title = ' rows (as r1_log_expanded.sources)."""
    starts = [i for i, x in enumerate(rows) if i not in skip and TITLE.fullmatch(x)]
    for i, j in zip(starts, starts[1:] + [len(rows)]):
        yield str(i), rows[i].strip(" =\n"), "".join(rows[i+1:j]).strip()


def git_files(commit, prefixes):
    names = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", commit, *prefixes],
                                    cwd=ROOT, text=True).split()
    for name in sorted(names):
        if name.endswith(".py") and not name.endswith("__init__.py"):
            yield name, subprocess.check_output(["git", "show", f"{commit}:{name}"], cwd=ROOT)


def math_docs(rows):
    """Pack consecutive GSM8K problems with worked answers until MIN_CHARS."""
    text, first = "", 0
    for i, row in enumerate(rows):
        text += f"Question: {row['question'].strip()}\nAnswer: {row['answer'].strip()}\n\n"
        if len(text) >= MIN_CHARS:
            yield f"{first}-{i}", text.strip()
            text, first = "", i + 1


def grams(text, limit=None):
    words = (text[:limit] if limit else text).lower().split()
    return {" ".join(words[i:i+NGRAM]) for i in range(len(words) - NGRAM + 1)}


def load_rows(folder, name):
    """Rows from the pinned parquet (pyarrow) or from a '<stem>.rows.json' extraction."""
    path = Path(folder) / name.replace("/", "__")
    if path.exists():
        if sha256(path.read_bytes()) != PARQUET[name]:
            raise ValueError(f"parquet hash {name}")
        import pyarrow.parquet as pq
        table = pq.read_table(path)
        return table.column("text").to_pylist() if "text" in table.schema.names else table.to_pylist()
    rows = path.with_suffix(".rows.json")
    return json.loads(rows.read_text())


def selection_corpus(test_rows):
    """Rebuild the 64 selection documents so the audit can prove disjointness."""
    wiki = list(articles(test_rows, skip=(2148, 2150)))[:48]
    code = list(git_files(SELECTION_COMMIT, ["eml/"]))
    code = [(n, d) for n, d in code if n.count("/") == 1][:16]
    manifest = "".join(f"{sha256(d)}  {n}\n" for n, d in code)
    if sha256(manifest) != "35d30d5cca06d9868cdfc30cfbe0ca9afc86aefedaa11fde57282ad41e6947ee":
        raise ValueError("selection code manifest differs from r1_log_expanded.CODE")
    return wiki, code


def build(rows_dir, out=CORPUS):
    rows = {k: load_rows(rows_dir, k) for k in PARQUET}
    test, valid, train, gsm_test, gsm_train = (rows[k] for k in PARQUET)
    sel_wiki, sel_code = selection_corpus(test)
    blocked = set()
    for _, _, text in sel_wiki:
        blocked |= grams(text)
    for _, data in sel_code:
        blocked |= grams(data.decode())

    def candidates(split):
        if split == "heldout":
            yield "wiki", (("wikitext-test", i, t, x) for i, t, x in
                           list(articles(test, skip=(2148, 2150)))[48:])
            yield "wiki", (("wikitext-validation", i, t, x) for i, t, x in articles(valid))
            yield "code", ((f"git:{CODE_COMMIT[:12]}", n, n, d.decode())
                           for n, d in git_files(CODE_COMMIT, ["hardware/", "scripts/"]))
            yield "math", (("gsm8k-test", i, i, x) for i, x in math_docs(gsm_test))
        else:
            yield "wiki", (("wikitext-train", i, t, x) for i, t, x in articles(train))
            yield "code", ((f"git:{CODE_COMMIT[:12]}", n, n, d.decode())
                           for n, d in git_files(CODE_COMMIT, ["experiments/eml_lm_scaling/"]))
            yield "math", (("gsm8k-train", i, i, x) for i, x in math_docs(gsm_train))

    def take(split, quota, block):
        docs, rejected, seen = [], {}, set(block)
        for domain, stream in candidates(split):
            for source, key, title, text in stream:
                if sum(d["domain"] == domain for d in docs) >= quota[domain]:
                    break
                if len(text) < MIN_CHARS:
                    continue
                probe = grams(text, PROBE_CHARS)
                if probe & seen:
                    rejected[domain] = rejected.get(domain, 0) + 1
                    continue
                text = text[:KEEP_CHARS]
                seen |= grams(text, PROBE_CHARS)
                docs.append(dict(id=f"{split}-{domain}-{len(docs):03d}", domain=domain,
                                 source=source, key=key, title=title, chars=len(text),
                                 text_sha256=sha256(text), text=text))
        counts = {d: sum(x["domain"] == d for x in docs) for d in quota}
        if counts != quota:
            raise ValueError(f"{split} quota {counts}")
        return docs, rejected

    calibration, cal_rejected = take("calibration", CALIBRATION, blocked)
    cal_grams = set().union(*(grams(d["text"]) for d in calibration))
    heldout, held_rejected = take("heldout", HELDOUT, blocked | cal_grams)
    keys = {(d["source"], d["key"]) for d in heldout}
    if keys & {(d["source"], d["key"]) for d in calibration} or len(keys) != len(heldout):
        raise ValueError("split collision")
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, docs in (("heldout_v1.jsonl", heldout), ("calibration_v1.jsonl", calibration)):
        data = "".join(json.dumps(d, ensure_ascii=False, sort_keys=True) + "\n" for d in docs)
        (out / name).write_text(data)
        files[name] = sha256(data)
    manifest = dict(
        version="log8-7b-heldout-v1.1", frozen="2026-12-23", files=files,
        counts=dict(heldout=HELDOUT, calibration=CALIBRATION, scoring=SCORING),
        sources=dict(wikitext=f"Salesforce/wikitext@{WIKITEXT_REV}",
                     gsm8k=f"openai/gsm8k@{GSM8K_REV}", code_commit=CODE_COMMIT,
                     selection_commit=SELECTION_COMMIT, parquet_sha256=PARQUET),
        rules=dict(min_chars=MIN_CHARS, keep_chars=KEEP_CHARS, ngram_words=NGRAM,
                   probe_chars=PROBE_CHARS, wiki="unused WikiText test articles 49+ "
                   "(rows 2148/2150 skipped as in selection), then validation articles in order",
                   code="git ls-tree order of *.py (no __init__) under hardware/ and scripts/ "
                   "at code_commit; calibration uses experiments/eml_lm_scaling/",
                   math="consecutive GSM8K problems with worked answers packed to min_chars",
                   disjointness="first probe_chars share no 13-word gram with any selection, "
                   "calibration, or earlier document in the same split"),
        rejected=dict(heldout=held_rejected, calibration=cal_rejected),
        selection=dict(wiki=[k for k, _, _ in sel_wiki], code=[n for n, _ in sel_code]))
    MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return sha256(MANIFEST.read_bytes())


def verify(expected=None, folder=CORPUS):
    """Fail closed unless the manifest and every document match the frozen hashes."""
    manifest_bytes = (folder / "manifest.json").read_bytes()
    want = expected or MANIFEST_SHA256
    got = sha256(manifest_bytes)
    if got != want:
        raise ValueError(f"manifest sha256 {got} != frozen {want}")
    manifest = json.loads(manifest_bytes)
    splits = {}
    for name, digest in manifest["files"].items():
        data = (folder / name).read_text()
        if sha256(data) != digest:
            raise ValueError(f"{name} sha256 mismatch")
        docs = [json.loads(line) for line in data.splitlines()]
        if any(sha256(d["text"]) != d["text_sha256"] for d in docs):
            raise ValueError(f"{name} document hash mismatch")
        splits[name.split("_")[0]] = docs
    held, cal = splits["heldout"], splits["calibration"]
    if {d["text_sha256"] for d in held} & {d["text_sha256"] for d in cal}:
        raise ValueError("held-out and calibration overlap")
    return manifest, held, cal


def scoring_subset(calibration):
    out = []
    for domain, n in SCORING.items():
        out += [d for d in calibration if d["domain"] == domain][:n]
    return out


def openings(tokenizer, docs, length=128):
    """BOS plus the first ``length`` text tokens per document, as the prior studies."""
    seqs, rows = [], []
    for d in docs:
        ids = tokenizer.encode(d["text"])[:length + 1]
        if len(ids) != length + 1 or ids[0] != tokenizer.bos_token_id or ids in seqs:
            raise ValueError(f"opening {d['id']}")
        seqs.append(ids)
        rows.append(dict(id=d["id"], domain=d["domain"], tokens=length,
                         ids_sha256=sha256(np.asarray(ids, dtype="<i4").tobytes())))
    import torch
    return rows, torch.tensor(seqs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="one-time freeze from pinned sources")
    b.add_argument("rows_dir", type=Path)
    sub.add_parser("verify")
    args = parser.parse_args()
    if args.cmd == "build":
        print(build(args.rows_dir))
    else:
        m, h, c = verify()
        print(MANIFEST_SHA256, len(h), "held-out", len(c), "calibration")

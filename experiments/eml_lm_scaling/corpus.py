"""Byte windows never cross documents. Held-out material has priority during decontamination."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import random
import re
import subprocess
import urllib.request

import numpy as np
import torch


ROOT = Path(__file__).resolve().parents[2]
HUB = {
    "wikitext-2": ("Salesforce/wikitext","wikitext-2-raw-v1"),
    "wikitext-103": ("Salesforce/wikitext","wikitext-103-raw-v1"),
    "tinystories": ("roneneldan/TinyStories",None),
    "openwebtext": ("Skylion007/openwebtext",None),
}


def local_documents(root=ROOT, math_docs=1024, seed=19):
    try:
        raw_paths = subprocess.check_output(
            ["git", "-C", str(root), "ls-files", "-z"],
            stderr=subprocess.DEVNULL,
        ).split(b"\0")
        candidates = [root / raw.decode("utf-8", "surrogateescape") for raw in raw_paths if raw]
    except (subprocess.CalledProcessError, FileNotFoundError):
        # Fallback for remote RunPod containers uploaded via tar without .git metadata.
        skip = {".git", ".venv", "__pycache__", "target", "node_modules"}
        candidates = sorted(
            p for p in Path(root).rglob("*")
            if not any(part in skip for part in p.parts)
        )
    for p in candidates:
        if p.is_symlink() or not p.is_file() or p.suffix.lower() not in {".md",".rst",".lean",".rs",".py"}:
            continue
        if p.stat().st_size > 2_000_000:
            continue
        yield p.read_bytes()
    for i in range(math_docs):
        rng = random.Random(f"{seed}/{i}")
        a,b,c,k = (rng.randrange(2,10000) for _ in range(4))
        steps = [f"Let x = {a} and y = {b}."]
        x = a
        for _ in range(rng.randrange(3,8)):
            op = rng.choice(["+", "-", "*"])
            v = rng.choice([b,c,k,x%997+1])
            y = x+v if op=="+" else x-v if op=="-" else x*v
            steps.append(f"From x = {x}, substitute x {op} {v} = {y}.")
            x = y
        yield (" ".join(steps)+f" Thus the residue modulo {k} is {x%k}.").encode()


def benchmark_documents(name, revision, limit_bytes):
    """Use only upstream training data. Pin hub commit or SHA-256 of Shakespeare text."""
    if limit_bytes <= 0:
        raise ValueError("positive source byte budget required")
    if name == "tinyshakespeare":
        url = "https://raw.githubusercontent.com/karpathy/char-rnn/master/data/tinyshakespeare/input.txt"
        with urllib.request.urlopen(url, timeout=60) as response:
            data = response.read(2_000_000)
        if sha256(data).hexdigest() != revision:
            raise ValueError("TinyShakespeare SHA-256 mismatch")
        lines = data[:limit_bytes].splitlines(keepends=True)
        for i in range(0,len(lines),64):
            yield b"".join(lines[i:i+64])
        return
    if name not in HUB or not re.fullmatch(r"[a-f0-9]{40}",revision or ""):
        raise ValueError("select a supported dataset and pin its 40-character commit")
    from datasets import load_dataset
    repo, config = HUB[name]
    stream = load_dataset(repo, config, revision=revision, split="train", streaming=True)
    used, article = 0, []
    for row in stream:
        data = row["text"].encode("utf-8")
        if used+len(data)>limit_bytes:
            break
        used += len(data)
        if name.startswith("wikitext"):
            if re.fullmatch(rb"\s*= [^=\n]+ =\s*",data) and article:
                yield b"\n".join(article)
                article = []
            article.append(data)
        else:
            yield data
    if article:
        yield b"\n".join(article)


@dataclass
class Corpus:
    frames: dict
    manifest: dict

    def batches(self, split, tokens, batch_size, seed):
        size = self.manifest["context"]
        if tokens <= 0 or tokens % size or batch_size < 1:
            raise ValueError("token budget must be a positive multiple of context")
        n = tokens//size
        rows = self.frames[split]
        if n > len(rows):
            raise ValueError(f"{split} needs {n} unique windows, has {len(rows)}")
        ids = np.random.default_rng(seed).permutation(len(rows))[:n]
        for i in range(0,n,batch_size):
            block = torch.from_numpy(rows[ids[i:i+batch_size]].astype(np.int64))
            yield block[:,:-1], block[:,1:]


def pack(documents, context, split_seed=41):
    if context < 4:
        raise ValueError("context must be at least four bytes")
    docs = {s:{} for s in ("test","val","train")}
    for raw in documents:
        data = raw.replace(b"\r\n",b"\n").strip()
        if len(data)<=context:
            continue
        digest = sha256(data).digest()
        bucket = int.from_bytes(sha256(str(split_seed).encode()+digest).digest()[:8],"big")%100
        split = "test" if bucket<5 else "val" if bucket<10 else "train"
        docs[split][digest] = data
    # A common substring of 2*k-1 bytes contains at least one stride-k anchor
    # from the higher-priority frame. Probe every offset of the lower-priority frame.
    k = min(32,(context+2)//2)
    protected, frames, summary = set(), {}, {}
    for split, items in docs.items():
        chunks,seen,new = bytearray(),set(),set()
        rejected = 0
        for _,data in sorted(items.items()):
            for i in range(0,len(data)-context,context+1):
                frame = data[i:i+context+1]
                if frame in seen or (protected and any(frame[j:j+k] in protected for j in range(len(frame)-k+1))):
                    rejected += 1
                    continue
                seen.add(frame)
                chunks.extend(frame)
                if split != "train":
                    new.update(frame[j:j+k] for j in range(0,len(frame)-k+1,k))
        protected.update(new)
        frames[split] = np.frombuffer(chunks,dtype=np.uint8).reshape(-1,context+1)
        summary[split] = dict(documents=len(items),windows=len(frames[split]),rejected=rejected,
                              documents_sha256=sha256(b"".join(sorted(items))).hexdigest(),
                              bytes_sha256=sha256(chunks).hexdigest())
        if not len(frames[split]):
            raise ValueError(f"empty {split} after decontamination; increase source size")
    return Corpus(frames,dict(context=context,vocab=256,split_seed=split_seed,splits=summary,
                              excluded_cross_split_substring_length=2*k-1))

"""Measure pinned training splits without truncation. Downloads only on explicit --fetch."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from urllib.request import urlopen

SOURCES = {
    "gsm": ("openai/grade-school-math", "3101c7d5072418e28b9008a6636bde82a006892c",
            "grade_school_math/data/train.jsonl", "MIT",
            "17f347dc51477c50d4efb83959dbb7c56297aba886e5544ee2aaed3024813465"),
    "aqua": ("google-deepmind/AQuA", "26b64ed1f22208c6742f47df547dfd65088ec30d",
             "train.json", "Apache-2.0",
             "35b70c7cb1660c34d302bb932dfd3656ce3d05e8c982c797767fec31d7d1e0ba"),
}


def formats(name, row):
    prompt = row["question"]
    if name == "gsm":
        if "####" not in row["answer"]:
            raise ValueError("missing final answer")
        full = row["answer"]
        answer = full.rsplit("####",1)[-1].strip()
    else:
        prompt += "\n" + "\n".join(row["options"])
        answer = row["correct"]
        full = row["rationale"]+"\n"+answer
    return tuple(("Q: "+prompt+"\nA: "+solution+"\n").encode() for solution in (answer,full))


def audit(name, root, fetch=False):
    repo,rev,file,license_id,expected = SOURCES[name]
    url = f"https://raw.githubusercontent.com/{repo}/{rev}/"
    local = root/f"{name}.jsonl"
    if fetch:
        root.mkdir(exist_ok=True,parents=True)
        for remote,target in (("LICENSE",root/f"{name}.LICENSE"),(file,local)):
            with urlopen(url+remote,timeout=90) as response:
                data = response.read()
            if target==local and sha256(data).hexdigest()!=expected:
                raise ValueError("source mismatch")
            target.write_bytes(data)
    if sha256(local.read_bytes()).hexdigest()!=expected:
        raise ValueError("source mismatch")
    lengths = [[],[]]
    unique = set()
    with local.open("rb") as stream:
        for line in stream:
            row = json.loads(line)
            unique.add(row["question"])
            for dest, text in zip(lengths,formats(name,row)):
                dest.append(len(text))
    return dict(source=url+file,license_file=url+"LICENSE",license_id=license_id,
                sha256=expected,train_rows=len(lengths[0]),distinct_question_strings=len(unique),
                **{key:dict(median_bytes=median(values),fits={n:sum(l<=n+1 for l in values)
                         for n in (128,256,512,1024,2048)})
                   for key,values in zip(("answer_only","full"),lengths)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache",type=Path)
    parser.add_argument("--fetch",action="store_true")
    args = parser.parse_args()
    print(json.dumps({k:audit(k,args.cache,args.fetch) for k in SOURCES},indent=2))

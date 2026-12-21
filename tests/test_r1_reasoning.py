"""Offline checks for the fixed R1 choice suite. Never execute rendered code."""
from collections import Counter
import json
import math
import re

import pytest
import torch

from experiments.eml_lm_scaling import r1_reasoning as study


def oracle(row):
    text = row["question"]
    if row["domain"] == "math":
        a, b, c, *extra = map(int, re.findall(r"\d+", text))
        if text.startswith("A shop"):
            return str((a+sum(extra))*b-c)
        return str(a+b*(c-sum(extra)))
    if row["domain"] == "python":
        xs = json.loads(text.splitlines()[1].removeprefix("x = "))
        last = text.splitlines()[-1]
        if last == "print(n)":
            n = int(text.splitlines()[2].split()[-1])
            for v in xs:
                if v % 2 == 1:
                    n += v
            return str(n)
        if last == "print(x[0] * x[-1])":
            return str(xs[0]*xs[-1])
        k = int(last.split()[-1][:-1])
        if "reverse" in text:
            xs.reverse()
            return str(sum(xs[1::2])+k)
        return str(xs[1]+k)
    facts, question = text.split("\n")
    pairs = re.findall(r"(\w+) took a bag to (\w+)", facts)
    if not pairs:
        routes = dict(re.findall(r"The (\w+) bag went to (\w+)", facts))
        pairs = [(name, routes[color]) for name, color in
                 re.findall(r"(\w+) carried the (\w+) bag", facts)]
    matches = [v for a, b in pairs for k, v in ((a, b), (b, a)) if k in question.split("?")[0].split()]
    assert len(matches) == 1
    return matches[0]


def test_suite():
    rows = study.examples()
    smoke = study.examples(True)
    assert len(rows) == 120 and len(smoke) == 3
    assert len({r["question"] for r in rows[:96]+smoke}) == 99
    for row in rows+smoke:
        assert len(set(row["options"])) == 4
        assert row["options"][row["gold"]] == oracle(row)
    for domain in study.DOMAINS:
        for level in study.LEVELS:
            for control, count in [(False, 4), (True, 1)]:
                group = [r for r in rows if (r["domain"], r["level"], r["control"]) ==
                         (domain, level, control)]
                assert Counter(r["gold"] for r in group) == dict.fromkeys(range(4), count)
    for r in rows[96:]:
        original = rows[r["id"]]
        assert r["control"] and original["question"] == r["question"]
        assert r["options"][1:]+r["options"][:1] == original["options"]


@pytest.mark.parametrize("mode", study.MODES.values())
def test_projection(mode):
    p = torch.nn.Linear(5, 7, dtype=torch.bfloat16)
    x = torch.arange(-10, 10, dtype=torch.float32).reshape(2, 2, 5)
    expected = study.base.project(p, torch.cat([x, x]), mode)[2:]
    torch.testing.assert_close(study.project(p, x, mode), expected)


def test_position_only():
    rows = study.examples()
    for r in rows:
        r["logits"] = {k: [0]*4 for k in study.MODES}
    result = study.summarize(rows)
    for group in result["primary"].values():
        for score in group["scores"].values():
            assert score["accuracy"] == .25 and score["nll"] == pytest.approx(math.log(4))
        for pair in group["paired"].values():
            assert pair["nll"]["ci95"] == pair["accuracy"]["ci95"] == [0, 0]
    assert result["rotation"]["BF16"]["same_letter"] == 24
    assert result["rotation"]["BF16"]["same_answer"] == 0


def test_archive():
    data = json.loads(study.ARCHIVE.read_text())
    assert data["checkpoint"] == study.base.pilot.r1.SHA and not data["smoke"]
    assert data["choices"] == [362, 425, 356, 422]
    assert data.pop("draws") == study.base.DRAWS
    assert data.pop("summary") == study.summarize(data["rows"])
    timings = data.pop("timings")
    assert set(timings) == {f"{i}-{k}" for i in range(len(data["batches"])) for k in study.MODES}
    assert all(t["seconds"] > 0 and 0 < t["rss_kib"] < 7*1024**2 for t in timings.values())
    assert data["batches"] == list(study.batches([range(r["tokens"]) for r in data["rows"]]))
    assert len({r["sha256"] for r in data["rows"]}) == 120
    for r in data["rows"]:
        scores = r.pop("logits")
        assert scores.keys() == study.MODES.keys()
        assert all(len(v) == 4 and all(map(math.isfinite, v)) for v in scores.values())
    key = data.pop("plan_sha256")
    assert key == "61d1c572844817731eafc4c67bb3d5eac43fed7a4f5788f6416b415b475e5beb"
    assert study.base.digest((json.dumps(data, indent=2)+"\n").encode()) == key
    for r in data["rows"]:
        assert r.pop("tokens") > 0 and len(r.pop("sha256")) == 64
    assert data["rows"] == study.examples()


def test_paired_direction():
    rows = study.examples()
    for r in rows:
        right = [int(i == r["gold"]) for i in range(4)]
        wrong = [int(i != r["gold"]) for i in range(4)]
        r["logits"] = {"BF16": right, "INT8+A": wrong, "Log8+A": right}
    result = study.summarize(rows)
    pair = result["primary"]["all"]["paired"]["Log8+A minus INT8+A"]
    assert pair["accuracy"]["ci95"] == [1, 1]
    assert pair["nll"]["negative"] == 96
    assert pair["nll"]["delta"] == pytest.approx(math.log((math.e+3)/(1+3*math.e))-1)
    assert result["rotation"]["BF16"]["same_answer"] == 24

"""Explore a saved certificate by tree number, including its dependencies."""
import argparse
import gzip
import json
from pathlib import Path


def inspect(data, mode, family, index):
    run = data["runs"][mode][family]
    dag = data["trees"]
    if not 0 <= index < len(dag):
        raise ValueError(index)

    def expr(j):
        if j is None:
            return "?"
        parts = []
        for op, arg, n in run["expressions"][j]:
            term = op if arg is None else f"{op}({expr(arg)})"
            parts.append(term if n == 1 else f"{n}*{term}")
        return " + ".join(parts) or "0"

    seen = set()

    def visit(i):
        t = dag[i]
        label = "1xyz"[t] if isinstance(t, int) else f"E({visit(t[0])},{visit(t[1])})"
        if i not in seen:
            kind, rule, value, log = run["rows"][i]
            print(i, label, kind, rule, "value", expr(value), "log", expr(log))
            seen.add(i)
        return label

    visit(index)
    for key, groups in (("values", run["groups"]), ("states", run["states"]),
                        ("across families", data["shared"][mode])):
        print(key, next((g for g in groups if index in g), []))


if __name__ == "__main__":
    src = Path(__file__).with_name("eml_search.json.gz")
    data = json.loads(gzip.decompress(src.read_bytes()))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=int)
    parser.add_argument("--mode", choices=data["runs"], default="lifted")
    parser.add_argument("--family", choices=data["runs"]["lifted"], default="free")
    inspect(data, **vars(parser.parse_args()))

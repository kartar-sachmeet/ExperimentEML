"""Static invariants: no `*` or `/` operator in any RTL file of this design.
Comments, string literals, (* attributes *) and the always @* / @(*) event
control are removed first; whatever `*` or `/` remains would be an operator."""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RTL = ["lns_prims.v", "lns_cmul.v", "eml_bwd_lns_core.v", "eml_shift_adamw.v", "eml_lns_train_top.v"]


def strip(src):
    src = re.sub(r"/\*.*?\*/", " ", src, flags=re.S)
    src = re.sub(r"//[^\n]*", " ", src)
    src = re.sub(r'"[^"\n]*"', " ", src)
    src = re.sub(r"\(\*.*?\*\)", " ", src, flags=re.S)
    src = re.sub(r"@\s*\(\s*\*\s*\)", "@", src)
    src = re.sub(r"@\s*\*", "@", src)
    return src


def main():
    res = {}
    for f in RTL:
        s = strip((HERE / f).read_text())
        res[f] = {"star": s.count("*"), "slash": s.count("/"), "mod": s.count("%")}
    ok = all(v["star"] == 0 and v["slash"] == 0 and v["mod"] == 0 for v in res.values())
    print(json.dumps(res))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

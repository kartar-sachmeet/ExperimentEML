"""Untrusted driver: flat `.aag` file -> Lean modules proving it against the real-valued spec.

Module layout per netlist TAG (all in `build/`):
  TAG_Net.lean   netlist as packed data; kernel proofs that the `.aag` text strictly parses to it
                 (`parsed`) and that the shared term `dag` is its evaluation (`dag_eq`)
  TAG_Cnn.lean   exhaustive chunks (one theorem per 2^16 inputs)
  TAG.lean       real-valued theorem and `#print axioms`
A mistake here makes Lean reject the proof; it cannot make a false theorem pass."""
from __future__ import annotations

import hashlib
import json
import os
import re
import resource
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from experiments.certimath_flatten import sim  # noqa: E402
from experiments.verified_math_hw import aig_cert as ac  # noqa: E402

BUILD = HERE / "build"
ART = HERE / "artifacts"
LIBS = ["AigCore", "FlatCert", "Bulk", "Specs"]
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}

SPECS = {
    "exp16": dict(ni=16, no=17, stmt="|(circuit aag x : ℝ) / 2 ^ 16 - Real.exp (-(x : ℝ) / 2 ^ 12)| ≤ 49 / 2 ^ 22", use="exp16_real"),
    "exp24": dict(ni=24, no=25, stmt="|(circuit aag x : ℝ) / 2 ^ 24 - Real.exp (-(x : ℝ) / 2 ^ 20)| ≤ 1 / 2 ^ 23", use="exp24_real"),
    "rsqrt16": dict(ni=16, no=17, stmt="|(circuit aag x : ℝ) / 2 ^ 16 - 1 / Real.sqrt (rsqrtInput x)| ≤ 1 / 2 ^ 16", use="rsqrt16_real"),
}


def _key(src: str) -> str:
    """Hash of a module's source, everything it imports from `build/`, and every file it embeds."""
    h = hashlib.sha256(src.encode())
    for m in re.findall(r"^import (\w+)$", src, flags=re.M):
        h.update((BUILD / f"{m}.key").read_bytes())
    for f in set(re.findall(r'"(\w+\.aag)"', src)):
        h.update((BUILD / f).read_bytes())
    return h.hexdigest()


def lean(name: str, src: str | None = None) -> dict:
    """Compile a module into `build/`, or return the recorded run if nothing it depends on changed."""
    if src is None:
        src = (HERE / "lean" / f"{name}.lean").read_text()
    key = _key(src)
    kf, jf, olean = BUILD / f"{name}.key", BUILD / f"{name}.run.json", BUILD / f"{name}.olean"
    if kf.exists() and jf.exists() and olean.exists() and kf.read_text() == key:
        return json.loads(jf.read_text())
    kf.unlink(missing_ok=True)
    path = BUILD / f"{name}.lean"
    path.write_text(src)
    wrapper = ("import resource,subprocess,sys;r=subprocess.run(sys.argv[1:]);"
               "u=resource.getrusage(resource.RUSAGE_CHILDREN);"
               "print('@@',u.ru_utime+u.ru_stime,u.ru_maxrss);sys.exit(r.returncode)")
    t = time.time()
    p = subprocess.run([sys.executable, "-c", wrapper, ac.find_lean()[0], "-j1", "-o", str(olean), str(path)],
                       cwd=BUILD, env=ac.lean_env(BUILD), capture_output=True, text=True)
    wall = time.time() - t
    out = p.stdout + p.stderr
    m = re.search(r"@@ (\S+) (\d+)", out)
    r = dict(name=name, ok=p.returncode == 0, wall_s=round(wall, 1), cpu_s=round(float(m[1]), 1),
             rss_gb=round(int(m[2]) / 1e6, 2), out=re.sub(r"@@.*\n?", "", out).strip())
    if not r["ok"]:
        raise RuntimeError(f"{name}: {r['out'][:3000]}")
    jf.write_text(json.dumps(r))
    kf.write_text(key)
    return r


def build_libs() -> list[dict]:
    BUILD.mkdir(exist_ok=True)
    return [lean(n) for n in LIBS]


def codes(s: str) -> str:
    return "[" + ",".join(str(ord(c)) for c in s) + "]"


def net_def(aag: Path, name: str = "net") -> tuple[str, int]:
    ni, outs, gates = sim.read_aag(aag)
    assert 2 * (ni + len(gates)) + 1 < 65536
    d = (ni + len(gates)).bit_length()
    packed = []
    for i in range(0, len(gates), 64):
        g = gates[i:i + 64]
        packed.append((len(g), sum((b | c << 16) << (32 * j) for j, (b, c) in enumerate(g))))
    body = ",\n  ".join(f"({n}, {w})" for n, w in packed)
    return f"def {name} : Net := ⟨{d}, {ni}, {outs}, [\n  {body}]⟩\n", len(gates)


def want(ni: int, no: int) -> str:
    return "[" + ",".join([codes(f"i{i} x[{i}]") for i in range(ni)] + [codes(f"o{i} y[{i}]") for i in range(no)]) + "]"


HDR = "open VerifiedMathHW CertiFlat\n\n"


def mutate(aag: str) -> dict[str, str]:
    """The three planted faults of KT-1, at the same positions relative to the netlist."""
    ls = aag.split("\n")
    _, _, ni, _, no, na = ls[0].split()
    ni, no, na = int(ni), int(no), int(na)
    gate, port, out = list(ls), list(ls), list(ls)
    g = 1 + ni + no + na // 2
    a, b, c = map(int, gate[g].split())
    gate[g] = f"{a} {b ^ 1} {c}"
    i0 = next(i for i, l in enumerate(port) if l.startswith("i0 "))
    i1 = next(i for i, l in enumerate(port) if l.startswith("i1 "))
    port[i0], port[i1] = "i0 " + port[i1].split(" ", 1)[1], "i1 " + port[i0].split(" ", 1)[1]
    o = 1 + ni + no // 2
    out[o] = str(int(out[o]) ^ 1)
    return {"gate": "\n".join(gate), "port": "\n".join(port), "out": "\n".join(out)}


def write_net(tag: str, aag: Path, ni: int, no: int, workers: int = 2) -> tuple[list[dict], int]:
    """Definitions, then in parallel the strict-parse proof and the evaluation-term proof."""
    (BUILD / f"{tag}.aag").write_bytes(aag.read_bytes())
    d, na = net_def(aag)
    runs = [lean(f"{tag}_Def", f"import Specs\n{HDR}namespace {tag}\n\n"
                 f'def aag : String := include_str "{tag}.aag"\n{d}def want : List (List Nat) := {want(ni, no)}\n\nend {tag}\n')]
    mods = [(f"{tag}_Net", f"import {tag}_Def\n{HDR}namespace {tag}\n\ntheorem parsed : isNet aag net want = true := by krfl\n\nend {tag}\n"),
            (f"{tag}_Dag", f'import {tag}_Def\n{HDR}namespace {tag}\n\nmk_dag dag net "{tag}.aag"\n\nend {tag}\n')]
    with ThreadPoolExecutor(workers) as ex:
        runs += list(ex.map(lambda nb: lean(*nb), mods))
    return runs, na


def certify(tag: str, spec: str, aag: Path, workers: int = 2, per_file: int = 8) -> dict:
    s = SPECS[spec]
    ni, no = s["ni"], s["no"]
    runs, na = write_net(tag, aag, ni, no)
    m = ni - 16
    ck = f"{spec}Chunk dag"
    files = []
    for f, lo in enumerate(range(0, 1 << m, per_file)):
        body = "".join(f"theorem c0_{h} : {ck} {h} = true := by krfl\n" for h in range(lo, min(lo + per_file, 1 << m)))
        files.append((f"{tag}_C{f:02d}", f"import {tag}_Dag\n{HDR}namespace {tag}\n\n{body}\nend {tag}\n"))
    with ThreadPoolExecutor(workers) as ex:
        runs += list(ex.map(lambda nb: lean(*nb), files))
    joins = "".join(f"theorem j0_{h} : allB ({ck}) 0 {h} = true := leaf ({ck}) {h} c0_{h}\n" for h in range(1 << m))
    joins += "".join(f"theorem j{l}_{h} : allB ({ck}) {l} {h} = true := join ({ck}) {l-1} {h} j{l-1}_{2*h} j{l-1}_{2*h+1}\n"
                     for l in range(1, m + 1) for h in range(1 << (m - l)))
    fin = lean(tag, f"import {tag}_Net\n" + "".join(f"import {n}\n" for n, _ in files) + f"{HDR}namespace {tag}\n\n"
               "theorem leaf (f : Nat → Bool) (x : Nat) (h : f x = true) : allB f 0 x = true := h\n"
               "theorem join (f : Nat → Bool) (d x : Nat) (h1 : allB f d (2 * x) = true) (h2 : allB f d (2 * x + 1) = true) :\n"
               f"    allB f (d + 1) x = true := allB_join h1 h2\n{joins}\n"
               f"/-- The flat mapped netlist against the exact real function, on every input. -/\n"
               f"theorem real_error (x : Nat) (hx : x < 2 ^ {ni}) :\n    {s['stmt']} :=\n"
               f"  {s['use']} parsed dag_eq j{m}_0 x hx\n\nend {tag}\n\n#print axioms {tag}.real_error\n")
    runs.append(fin)
    res = dict(tag=tag, spec=spec, aag_sha256=hashlib.sha256(aag.read_bytes()).hexdigest(), ands=na, inputs=ni,
               statement=s["stmt"], proof_cpu_s=round(sum(r["cpu_s"] for r in runs), 1),
               strict_parse_cpu_s=runs[1]["cpu_s"], term_link_cpu_s=runs[2]["cpu_s"],
               exhaustive_check_cpu_s=round(sum(r["cpu_s"] for r in runs[3:-1]), 1),
               # estimate: critical path given `workers` parallel chunk processes
               est_wall_s=round(runs[0]["wall_s"] + max(runs[1]["wall_s"], runs[2]["wall_s"])
                                  + max(max(r["wall_s"] for r in runs[3:-1]), sum(r["wall_s"] for r in runs[3:-1]) / workers)
                                  + fin["wall_s"], 1),
               peak_rss_gb=max(r["rss_gb"] for r in runs), workers=workers, axioms=fin["out"].split("\n"))
    print(json.dumps(res, indent=1, ensure_ascii=False), flush=True)
    (BUILD / f"{tag}.result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


if __name__ == "__main__":
    build_libs()
    certify(sys.argv[1], sys.argv[2], Path(sys.argv[3]), workers=int(sys.argv[4]) if len(sys.argv) > 4 else 2)

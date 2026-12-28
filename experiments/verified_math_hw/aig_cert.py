"""Untrusted Yosys/ABC synthesis driver & flat-AIGER cone-cut certificate extractor.

Nothing in this file is in the trusted computing base:
  - Yosys + ABC synthesize and technology-map RTL to real standard cells (IHP SG13G2 or Nangate45).
  - The technology-mapped netlist is flattened into ONE flat ASCII AIGER file (`.aag`).
  - This module uses 128-bit random simulation signatures on the companion `.aig.json` to
    locate cut-wire AIGER literals and extract backward gate cones (`gateVars`).
  - Lean 4.19.0 (`AigCore.lean`) independently parses the flat `.aag` text and kernel-checks
    every gate equation, cone closure, port symbol, and truth table using ONLY
    `[propext, Classical.choice, Quot.sound]`.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import random
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LIB_IHP = Path("/tmp/ihp-sg13g2-pdk/ihp-sg13g2/libs.ref/sg13g2_stdcell/lib/sg13g2_stdcell_typ_1p20V_25C.lib")
DEFAULT_LIB_NANGATE = Path("/dev/shm/s2v2/cells.lib")


def find_yosys() -> str:
    env = os.environ.get("YOSYS")
    if env:
        return env
    hits = sorted(glob.glob("/nix/store/*-yosys-with-plugins-0.69/bin/yosys"))
    if not hits:
        hits = sorted(glob.glob("/nix/store/*-yosys-with-plugins-0.62/bin/yosys"))
    if not hits:
        raise FileNotFoundError("yosys not found in /nix/store or $YOSYS")
    return hits[0]


def find_iverilog() -> tuple[str, str]:
    env = os.environ.get("IVERILOG")
    if env:
        iv = env
    else:
        hits = sorted(glob.glob("/nix/store/*-iverilog-13.0/bin/iverilog"))
        if not hits:
            raise FileNotFoundError("iverilog not found in /nix/store or $IVERILOG")
        iv = hits[0]
    vvp = str(Path(iv).with_name("vvp"))
    return iv, vvp


def find_lean() -> tuple[str, str]:
    toolchain = (ROOT / "lean/lean-toolchain").read_text().strip().split(":", 1)[1]
    lean = str(Path.home() / f".elan/toolchains/leanprover--lean4---{toolchain}/bin/lean")
    if not Path(lean).is_file():
        raise FileNotFoundError(f"Lean binary not found at {lean}")
    return lean, toolchain


def lean_env(build_dir: Path) -> dict[str, str]:
    paths = [str(build_dir)]
    for pkg in sorted((ROOT / "lean/.lake/packages").iterdir()):
        lib = pkg / ".lake/build/lib/lean"
        if lib.is_dir():
            paths.append(str(lib))
    env = dict(os.environ)
    env["LEAN_PATH"] = ":".join(paths)
    return env


@dataclass
class SynthResult:
    name: str
    top: str
    mapped_v: Path
    aag_path: Path
    aig_json_path: Path
    stat_path: Path
    num_cells: int
    chip_area_um2: float
    longest_path_ns: float | None
    aig_header: tuple[int, int, int, int, int]  # (M, I, L, O, A)


def parse_yosys_stat(stat_text: str) -> tuple[int, float]:
    cells = 0
    area = 0.0
    m_cells = re.findall(r"^\s*(\d+)\s+(?:[0-9.eE+\-]+\s+)?cells\s*$", stat_text, flags=re.M)
    if m_cells:
        cells = int(m_cells[-1])
    else:
        m_old = re.findall(r"Number of cells:\s+(\d+)", stat_text)
        if m_old:
            cells = int(m_old[-1])
    m_top = re.findall(r"Chip area for top module '[^']+':\s+([0-9.]+)", stat_text)
    if m_top:
        area = float(m_top[-1])
    else:
        m_area = re.findall(r"Chip area for module '[^']+':\s+([0-9.]+)", stat_text)
        if m_area:
            area = float(m_area[-1])
    return cells, area


def parse_abc_delay_ns(log_text: str) -> float | None:
    # Look for ABC's "Delay = 1234.56 ps" or Yosys ltp output
    matches = re.findall(r"Delay\s*=\s*([0-9.]+)\s*ps", log_text)
    if matches:
        return round(max(float(x) for x in matches) / 1000.0, 4)
    return None


def synthesize_to_flat_aig(
    verilog_path: Path,
    top: str,
    build_dir: Path,
    name: str,
    *,
    lib_path: Path = DEFAULT_LIB_IHP,
    flatten_synth: bool = False,
) -> SynthResult:
    """Synthesize `verilog_path` to standard cells with Yosys+ABC, then export ONE flat ASCII AIGER.

    When `flatten_synth=False`, `synth -top <top>` preserves `(* keep_hierarchy *)` sub-modules
    during ABC mapping so cut-point wires remain intact for structural cone proofs, and then
    flattens the mapped netlist into a single flat `.aag` file (synthesis remains 100% untrusted).
    """
    build_dir.mkdir(parents=True, exist_ok=True)
    yosys = find_yosys()
    mapped_v = build_dir / f"{name}.mapped.v"
    aag_path = build_dir / f"{name}.aag"
    aig_json = build_dir / f"{name}.aig.json"
    stat_path = build_dir / f"{name}.stat"
    synth_log = build_dir / f"{name}.synth.log"
    aig_log = build_dir / f"{name}.aig.log"

    synth_cmd = f"synth -flatten -top {top}" if flatten_synth else f"synth -top {top}"
    script1 = (
        f"read_verilog {verilog_path}; "
        f"{synth_cmd}; "
        f"abc -liberty {lib_path}; "
        f"opt_clean; "
        f"tee -q -o {stat_path} stat -liberty {lib_path}; "
        f"write_verilog -noattr {mapped_v}"
    )
    p1 = subprocess.run([yosys, "-p", script1], capture_output=True, text=True, check=False)
    synth_log.write_text(p1.stdout + "\n" + p1.stderr)
    if p1.returncode != 0:
        raise RuntimeError(f"Yosys synth failed for {name}:\n{p1.stdout[-2000:]}\n{p1.stderr[-2000:]}")

    # Re-read the mapped standard-cell netlist + Liberty, flatten, convert to AIG, and write BOTH
    # the flat ASCII AIGER (what Lean verifies!) and the companion JSON (untrusted hint for cut IDs).
    script2 = (
        f"read_liberty -ignore_miss_func {lib_path}; "
        f"read_verilog -overwrite {mapped_v}; "
        f"hierarchy -check -top {top}; "
        f"flatten; "
        f"opt_clean; "
        f"aigmap; "
        f"opt_merge; "
        f"clean; "
        f"write_json {aig_json}; "
        f"write_aiger -ascii -symbols {aag_path}"
    )
    p2 = subprocess.run([yosys, "-p", script2], capture_output=True, text=True, check=False)
    aig_log.write_text(p2.stdout + "\n" + p2.stderr)
    if p2.returncode != 0:
        raise RuntimeError(f"Yosys aigmap failed for {name}:\n{p2.stdout[-2000:]}\n{p2.stderr[-2000:]}")

    cells, area = parse_yosys_stat(stat_path.read_text())

    hdr_parts = aag_path.read_text().splitlines()[0].split()
    assert hdr_parts[0] == "aag" and len(hdr_parts) == 6
    hdr = tuple(int(x) for x in hdr_parts[1:])  # type: ignore[assignment]
    delay_ns = parse_abc_delay_ns(p1.stdout)
    return SynthResult(
        name=name,
        top=top,
        mapped_v=mapped_v,
        aag_path=aag_path,
        aig_json_path=aig_json,
        stat_path=stat_path,
        num_cells=cells,
        chip_area_um2=area,
        longest_path_ns=delay_ns,
        aig_header=hdr,
    )


@dataclass
class ParsedAag:
    m: int
    ni: int
    nl: int
    no: int
    na: int
    inputs: list[int]
    outputs: list[int]
    ands: dict[int, tuple[int, int]]  # var -> (b_lit, c_lit)
    input_syms: dict[int, str]        # 0-based input idx -> "port[bit]"
    output_syms: dict[int, str]       # 0-based output idx -> "port[bit]"


def parse_aag_file(path: Path) -> ParsedAag:
    lines = path.read_text().splitlines()
    hdr = lines[0].split()
    assert hdr[0] == "aag"
    m, ni, nl, no, na = (int(x) for x in hdr[1:6])
    assert nl == 0, f"Expected combinational AIGER (L=0), got L={nl}"
    idx = 1
    inputs = [int(lines[idx + i]) for i in range(ni)]
    idx += ni
    outputs = [int(lines[idx + i]) for i in range(no)]
    idx += no
    ands: dict[int, tuple[int, int]] = {}
    for i in range(na):
        a, b, c = (int(x) for x in lines[idx + i].split())
        assert a % 2 == 0
        ands[a // 2] = (b, c)
    idx += na
    in_syms: dict[int, str] = {}
    out_syms: dict[int, str] = {}
    for line in lines[idx:]:
        if line == "c":
            break
        if line.startswith("i"):
            k_str, name = line[1:].split(" ", 1)
            in_syms[int(k_str)] = name
        elif line.startswith("o"):
            k_str, name = line[1:].split(" ", 1)
            out_syms[int(k_str)] = name
    return ParsedAag(m, ni, nl, no, na, inputs, outputs, ands, in_syms, out_syms)


def simulate_aag_bits(aag: ParsedAag, input_vecs: list[int], nbits: int = 2048) -> dict[int, int]:
    """Simulate all variables 0..M of `aag` on `nbits`-bit parallel input vectors."""
    mask = (1 << nbits) - 1
    vals: dict[int, int] = {0: 0}
    for j in range(aag.ni):
        vals[j + 1] = input_vecs[j]
    for v in range(aag.ni + 1, aag.ni + 1 + aag.na):
        b, c = aag.ands[v]
        vb = vals[b // 2] ^ (mask if (b & 1) else 0)
        vc = vals[c // 2] ^ (mask if (c & 1) else 0)
        vals[v] = vb & vc
    return vals


def simulate_aag_128(aag: ParsedAag, input_vecs: list[int]) -> dict[int, int]:
    return simulate_aag_bits(aag, input_vecs, nbits=128)


def simulate_yosys_aig_json_bits(
    aig_json_path: Path,
    top: str,
    input_port_vecs: dict[str, list[int]],
    nbits: int = 2048,
) -> tuple[dict[str, list[int]], dict[int, int]]:
    """Simulate Yosys's `$_AND_`/`$_NOT_` JSON netlist on `nbits`-bit parallel vectors.

    Returns (net_name -> list of `nbits`-bit signatures per bit, bit_id -> `nbits`-bit signature).
    """
    mask = (1 << nbits) - 1
    data = json.loads(aig_json_path.read_text())
    mod = data["modules"][top]
    ports = mod["ports"]
    cells = mod["cells"]
    netnames = mod["netnames"]

    sig: dict[Any, int] = {"0": 0, "1": mask, "x": 0, "z": 0}
    for pname, pinfo in ports.items():
        if pinfo["direction"] == "input":
            vecs = input_port_vecs[pname]
            bits = pinfo["bits"]
            assert len(vecs) == len(bits), f"Port {pname}: expected {len(bits)} bits, got {len(vecs)}"
            for b, v in zip(bits, vecs):
                sig[b] = v

    # Topological evaluation over $_AND_ / $_NOT_ / $_BUF_ cells
    pending = list(cells.values())
    while pending:
        nxt = []
        progressed = False
        for cell in pending:
            ctype = cell["type"]
            if ctype == "$scopeinfo":
                continue
            conns = cell["connections"]
            if ctype == "$_NOT_":
                a = conns["A"][0]
                y = conns["Y"][0]
                if a in sig:
                    sig[y] = sig[a] ^ mask
                    progressed = True
                else:
                    nxt.append(cell)
            elif ctype == "$_BUF_":
                a = conns["A"][0]
                y = conns["Y"][0]
                if a in sig:
                    sig[y] = sig[a]
                    progressed = True
                else:
                    nxt.append(cell)
            elif ctype == "$_AND_":
                a = conns["A"][0]
                b = conns["B"][0]
                y = conns["Y"][0]
                if a in sig and b in sig:
                    sig[y] = sig[a] & sig[b]
                    progressed = True
                else:
                    nxt.append(cell)
            else:
                raise ValueError(f"Unexpected non-AIG cell type in {aig_json_path}: {ctype}")
        if not progressed:
            raise RuntimeError(f"Unresolved combinational loop or undriven net in {aig_json_path}: {len(nxt)} cells left")
        pending = nxt

    net_sigs: dict[str, list[int]] = {}
    for nname, ninfo in netnames.items():
        bits = ninfo["bits"]
        if all(b in sig for b in bits):
            net_sigs[nname] = [sig[b] for b in bits]
    return net_sigs, sig


def simulate_yosys_aig_json_128(
    aig_json_path: Path,
    top: str,
    input_port_vecs: dict[str, list[int]],
) -> tuple[dict[str, list[int]], dict[int, int]]:
    return simulate_yosys_aig_json_bits(aig_json_path, top, input_port_vecs, nbits=128)


def _merkle_hash_and(ha: bytes, hb: bytes) -> bytes:
    if ha <= hb:
        return hashlib.blake2b(b"A" + ha + hb, digest_size=16).digest()
    return hashlib.blake2b(b"A" + hb + ha, digest_size=16).digest()


def _merkle_flip(h: bytes) -> bytes:
    # Flip MSB of byte 0 so `flip(flip(h)) == h` and `flip(h) != h`
    return bytes([h[0] ^ 0x80]) + h[1:]


_H0 = hashlib.blake2b(b"CONST0", digest_size=16).digest()
_H1 = _merkle_flip(_H0)


def _merkle_and(ha: bytes, hb: bytes) -> bytes:
    # Pure syntactic structural hash (no algebraic folding) so aig.json <-> .aag
    # correspond 1-to-1 even when a gate has a constant or redundant fanin!
    return _merkle_hash_and(ha, hb)


def _merkle_pi(idx: int) -> bytes:
    return hashlib.blake2b(f"PI:{idx}".encode(), digest_size=16).digest()


def merkle_hash_aag(aag: ParsedAag) -> dict[int, bytes]:
    """Exact structural Merkle hash for every variable `0..M` in `aag`."""
    h: dict[int, bytes] = {0: _H0}
    for j in range(aag.ni):
        h[j + 1] = _merkle_pi(j)
    for v in range(aag.ni + 1, aag.ni + 1 + aag.na):
        b, c = aag.ands[v]
        hb = _merkle_flip(h[b // 2]) if (b & 1) else h[b // 2]
        hc = _merkle_flip(h[c // 2]) if (c & 1) else h[c // 2]
        h[v] = _merkle_and(hb, hc)
    return h


def merkle_hash_yosys_aig_json(
    aig_json_path: Path,
    top: str,
    input_port_hashes: dict[str, list[bytes]],
) -> dict[str, list[bytes]]:
    """Exact structural Merkle hash for every net in Yosys's `$_AND_`/`$_NOT_` JSON netlist."""
    data = json.loads(aig_json_path.read_text())
    mod = data["modules"][top]
    ports = mod["ports"]
    cells = mod["cells"]
    netnames = mod["netnames"]

    h: dict[Any, bytes] = {"0": _H0, "1": _H1, "x": _H0, "z": _H0}
    for pname, pinfo in ports.items():
        if pinfo["direction"] == "input":
            vecs = input_port_hashes[pname]
            bits = pinfo["bits"]
            assert len(vecs) == len(bits), f"Port {pname}: expected {len(bits)} bits, got {len(vecs)}"
            for b, v in zip(bits, vecs):
                h[b] = v

    pending = list(cells.values())
    while pending:
        nxt = []
        progressed = False
        for cell in pending:
            ctype = cell["type"]
            if ctype == "$scopeinfo":
                continue
            conns = cell["connections"]
            if ctype == "$_NOT_":
                a, y = conns["A"][0], conns["Y"][0]
                if a in h:
                    h[y] = _merkle_flip(h[a])
                    progressed = True
                else:
                    nxt.append(cell)
            elif ctype == "$_BUF_":
                a, y = conns["A"][0], conns["Y"][0]
                if a in h:
                    h[y] = h[a]
                    progressed = True
                else:
                    nxt.append(cell)
            elif ctype == "$_AND_":
                a, b, y = conns["A"][0], conns["B"][0], conns["Y"][0]
                if a in h and b in h:
                    h[y] = _merkle_and(h[a], h[b])
                    progressed = True
                else:
                    nxt.append(cell)
            else:
                raise ValueError(f"Unexpected non-AIG cell type in {aig_json_path}: {ctype}")
        if not progressed:
            raise RuntimeError(f"Unresolved combinational loop or undriven net in {aig_json_path}: {len(nxt)} cells left")
        pending = nxt

    net_hashes: dict[str, list[bytes]] = {}
    for nname, ninfo in netnames.items():
        bits = ninfo["bits"]
        if all(b in h for b in bits):
            net_hashes[nname] = [h[b] for b in bits]
    return net_hashes


class FlatAigConeExtractor:
    """Maps named internal cut wires in a flat technology-mapped `.aag` to exact AIGER literals
    via exact structural AIG Merkle hashing (zero random simulation ambiguity!), and extracts
    minimal topological backward gate cones for Lean verification."""

    def __init__(
        self,
        aag_path: Path,
        aig_json_path: Path,
        top: str,
        seed: int = 20261226,
        sig_bits: int = 2048,
    ):
        self.aag = parse_aag_file(aag_path)
        self.aag_hashes = merkle_hash_aag(self.aag)

        # Map AIGER input symbols ("a[0]", "x[3]", ...) to Yosys port Merkle hashes
        port_hashes: dict[str, dict[int, bytes]] = {}
        for idx, sym in self.aag.input_syms.items():
            m = re.fullmatch(r"([^\[]+)\[(\d+)\]", sym)
            if m:
                pname, bit = m.group(1), int(m.group(2))
            else:
                pname, bit = sym, 0
            port_hashes.setdefault(pname, {})[bit] = _merkle_pi(idx)
        input_port_lists = {
            pname: [bmap[i] for i in range(len(bmap))]
            for pname, bmap in port_hashes.items()
        }

        self.sig_to_lits: dict[bytes, list[int]] = {}
        self.sig_to_lits.setdefault(_H0, []).append(0)
        self.sig_to_lits.setdefault(_H1, []).append(1)
        for v in range(1, self.aag.m + 1):
            hv = self.aag_hashes[v]
            self.sig_to_lits.setdefault(hv, []).append(2 * v)
            self.sig_to_lits.setdefault(_merkle_flip(hv), []).append(2 * v + 1)

        self.net_sigs = merkle_hash_yosys_aig_json(aig_json_path, top, input_port_lists)

    def net_lits(self, net_name: str, *, prefer_inputs: set[int] | None = None) -> list[int]:
        """Return exact AIGER literals for every bit of `net_name` (LSB first)."""
        if net_name not in self.net_sigs:
            matches = [k for k in self.net_sigs if k.endswith(net_name)]
            if len(matches) == 1:
                net_name = matches[0]
            else:
                raise KeyError(f"Net '{net_name}' not found in aig.json (candidates: {matches[:8]})")
        out: list[int] = []
        for s in self.net_sigs[net_name]:
            cands = self.sig_to_lits.get(s)
            if not cands:
                raise KeyError(f"Signature for net '{net_name}' not found in .aag (optimized away?)")
            if prefer_inputs is not None:
                # Prefer literals whose cone is closest to prefer_inputs
                chosen = cands[0]
                for lit in cands:
                    if (lit // 2) in prefer_inputs or lit in (0, 1):
                        chosen = lit
                        break
                out.append(chosen)
            else:
                out.append(cands[0])
        return out

    def extract_cone(self, in_lits: list[int], out_lits: list[int]) -> list[int]:
        """Backward DFS from `out_lits` stopping at `in_lits` (and const 0) -> topological `gateVars`."""
        stop_vars = {0} | {l // 2 for l in in_lits}
        visited: set[int] = set()
        order: list[int] = []

        def dfs(v: int) -> None:
            if v in stop_vars or v in visited:
                return
            if v <= self.aag.ni:
                raise RuntimeError(
                    f"Cone leak! Backward traversal from out_lits={out_lits[:4]}... reached "
                    f"primary input var {v} ({self.aag.input_syms.get(v-1, '?')}) outside in_lits={in_lits}"
                )
            visited.add(v)
            b, c = self.aag.ands[v]
            dfs(b // 2)
            dfs(c // 2)
            order.append(v)

        for o in out_lits:
            dfs(o // 2)
        return order

    def verify_cone_python(self, in_lits: list[int], out_lits: list[int], gate_vars: list[int], spec_fn) -> None:
        """Fast Python pre-check of a cone before handing it to Lean's kernel."""
        k = len(in_lits)
        assert k <= 15, f"Cone too wide for truth-table check: k={k}"
        n_rows = 1 << k
        mask = (1 << n_rows) - 1
        # Build O(k) truth tables
        tt: dict[int, int] = {0: 0}
        seen_vars = {0}
        for j, l in enumerate(in_lits):
            v = l // 2
            assert v > 0 and v not in seen_vars, f"Duplicate or zero input var in in_lits: {in_lits}"
            seen_vars.add(v)
            # bit-doubling ttVar(k, j)
            tv = 0
            block = 1 << j
            pat = ((1 << block) - 1) << block
            step = 1 << (j + 1)
            for pos in range(0, n_rows, step):
                tv |= pat << pos
            tt[v] = (tv ^ mask) if (l & 1) else tv
        for v in gate_vars:
            assert v not in seen_vars
            seen_vars.add(v)
            b, c = self.aag.ands[v]
            vb = tt[b // 2] ^ (mask if (b & 1) else 0)
            vc = tt[c // 2] ^ (mask if (c & 1) else 0)
            tt[v] = vb & vc
        out_tts = [tt[o // 2] ^ (mask if (o & 1) else 0) for o in out_lits]
        for inp in range(n_rows):
            got = 0
            for bi, w in enumerate(out_tts):
                if (w >> inp) & 1:
                    got |= 1 << bi
            want = spec_fn(inp)
            if got != want:
                raise AssertionError(f"Cone spec mismatch at inp={inp}: got={got}, want={want}")

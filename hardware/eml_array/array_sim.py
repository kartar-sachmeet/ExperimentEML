"""Build and run the eml_lane_array CXXRTL simulations.

Everything transient (generated C++, binaries, job files) lives under
/tmp/eml_array_build and is keyed by a hash of the sources, so repeated runs
reuse binaries and the repository only receives JSON results.
"""

from __future__ import annotations

import glob
import hashlib
import json
import math
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
LANE_V = ROOT / "hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v"
ARRAY_V = HERE / "eml_lane_array.v"
YOSYS = ROOT / ".venv/bin/yowasp-yosys"
BUILD = Path(os.environ.get("EML_ARRAY_BUILD", "/tmp/eml_array_build"))

Q22 = 1 << 22
Q24 = 1 << 24
LN2_Q22 = 2907270          # round(ln 2 * 2^22), as in the lane's finalizer
ZERO_FLAG = 1 << 33
SIGN_FLAG = 1 << 32
LANE_COUNTS = (1, 4, 16, 32, 64, 128)
WORD_BITS = 34              # {zero, sign, Q10.22 log}


def _cxxrtl_include() -> str:
    hits = glob.glob(str(ROOT / ".venv/lib/python*/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime"))
    if not hits:
        raise RuntimeError("CXXRTL runtime headers not found in .venv")
    return hits[0]


def _digest(*parts: bytes) -> str:
    h = hashlib.sha256()
    for p in parts:
        h.update(p)
    return h.hexdigest()[:16]


def _run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    p = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, **kw)
    if p.returncode != 0:
        raise RuntimeError(f"{cmd[0]} failed ({p.returncode}): {p.stderr[-3000:]}{p.stdout[-1000:]}")
    return p


def _yosys_cxxrtl(script: str, dest: Path, noflatten: bool = False) -> None:
    """YoWASP runs sandboxed to the working tree, so write_cxxrtl prints to
    stdout and the C++ is saved under /tmp from here."""
    p = _run([str(YOSYS), "-q", "-p", script + ("; write_cxxrtl -noflatten" if noflatten else "; write_cxxrtl")])
    dest.write_text(p.stdout)


def build_array(n_lanes: int, fifo_depth: int = 8) -> Path:
    """Generate CXXRTL for an N-lane array and compile the driver; cached."""
    if fifo_depth < 2 or fifo_depth & (fifo_depth - 1):
        raise ValueError("FIFO depth must be a power of two >= 2")
    srcs = [LANE_V.read_bytes(), ARRAY_V.read_bytes(), (HERE / "tb_eml_array.cc").read_bytes()]
    key = _digest(*srcs, f"{n_lanes}/{fifo_depth}".encode())
    out = BUILD / f"array_n{n_lanes}_f{fifo_depth}_{key}"
    exe = out / "tb"
    if exe.exists():
        return exe
    BUILD.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=BUILD))
    fifo_aw = max(1, int(math.log2(fifo_depth)))
    _yosys_cxxrtl(f"read_verilog -sv {LANE_V.relative_to(ROOT)} {ARRAY_V.relative_to(ROOT)}; "
                  f"chparam -set N_LANES {n_lanes} -set FIFO_DEPTH {fifo_depth} -set FIFO_AW {fifo_aw} eml_lane_array; "
                  f"hierarchy -check -top eml_lane_array; proc; opt_clean", tmp / "array_cxxrtl.cc", noflatten=True)
    _run(["g++", "-std=c++17", "-O2", f"-DN_LANES={n_lanes}", f"-DFIFO_DEPTH={fifo_depth}",
          "-I", str(tmp), "-I", _cxxrtl_include(), str(HERE / "tb_eml_array.cc"), "-o", str(tmp / "tb")])
    (tmp / "array_cxxrtl.cc").unlink()
    if out.exists():
        shutil.rmtree(tmp)
    else:
        tmp.rename(out)
    return exe


def build_lane_ref() -> Path:
    srcs = [LANE_V.read_bytes(), (HERE / "tb_lane_ref.cc").read_bytes()]
    out = BUILD / f"lane_ref_{_digest(*srcs)}"
    exe = out / "tb"
    if exe.exists():
        return exe
    BUILD.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=BUILD))
    _yosys_cxxrtl(f"read_verilog -sv {LANE_V.relative_to(ROOT)}; hierarchy -check -top eml_fused_signed4_lane; "
                  f"proc; flatten", tmp / "lane_cxxrtl.cc")
    _run(["g++", "-std=c++17", "-O2", "-I", str(tmp), "-I", _cxxrtl_include(),
          str(HERE / "tb_lane_ref.cc"), "-o", str(tmp / "tb")])
    (tmp / "lane_cxxrtl.cc").unlink()
    if out.exists():
        shutil.rmtree(tmp)
    else:
        tmp.rename(out)
    return exe


# -----------------------------------------------------------------------------
# Operand encoding and jobs
# -----------------------------------------------------------------------------

def encode(v: np.ndarray, neg_zero: np.ndarray | None = None) -> np.ndarray:
    """Real values -> 34-bit words {zero, sign, round(ln|v| * 2^22)}."""
    v = np.asarray(v, dtype=np.float64)
    zero = v == 0
    sign = np.signbit(v)
    with np.errstate(divide="ignore"):
        lg = np.where(zero, 0.0, np.log(np.abs(np.where(zero, 1.0, v))))
    q = np.clip(np.rint(lg * Q22), -(1 << 31), (1 << 31) - 1).astype(np.int64)
    word = (q & 0xFFFFFFFF).astype(np.uint64)
    word |= sign.astype(np.uint64) << np.uint64(32)
    word |= zero.astype(np.uint64) << np.uint64(33)
    if neg_zero is not None:
        word |= (neg_zero & zero).astype(np.uint64) << np.uint64(32)
    return word


def decode_terms(act: np.ndarray, w: np.ndarray, ref: int) -> tuple[np.ndarray, np.ndarray]:
    """Float64 terms from the quantized operands (no lane approximation), and |terms|."""
    def parts(word):
        q = (word & np.uint64(0xFFFFFFFF)).astype(np.int64)
        q = np.where(q >= 1 << 31, q - (1 << 32), q)
        return q.astype(np.float64) / Q22, ((word >> np.uint64(32)) & np.uint64(1)).astype(bool), \
            ((word >> np.uint64(33)) & np.uint64(1)).astype(bool)
    lx, sx, zx = parts(act)
    lw, sw, zw = parts(w)
    mag = np.exp(lw + lx[None, :] - ref / Q22)
    mag = np.where(zw | zx[None, :], 0.0, mag)
    sgn = np.where(sw ^ sx[None, :], -1.0, 1.0)
    return sgn * mag, mag


@dataclass
class Job:
    name: str
    act: np.ndarray        # uint64 [in_dim]
    w: np.ndarray          # uint64 [out_rows, in_dim]
    ref: int = 0           # Q12.22 broadcast ref_lse
    x_real: np.ndarray | None = None
    w_real: np.ndarray | None = None

    @property
    def in_dim(self) -> int:
        return int(self.act.shape[0])

    @property
    def out_rows(self) -> int:
        return int(self.w.shape[0])

    def write(self, path: Path) -> None:
        with open(path, "wb") as f:
            f.write(b"EMLA")
            f.write(np.array([self.in_dim, self.out_rows], dtype="<u4").tobytes())
            f.write(np.array([self.ref], dtype="<i8").tobytes())
            f.write(self.act.astype("<u8").tobytes())
            f.write(np.ascontiguousarray(self.w).astype("<u8").tobytes())


def job_file(job: Job) -> Path:
    BUILD.mkdir(parents=True, exist_ok=True)
    blob = job.act.tobytes() + job.w.tobytes() + str(job.ref).encode()
    path = BUILD / f"job_{job.name}_{_digest(blob)}.bin"
    if not path.exists():
        job.write(path)
    return path


def run_lane_ref(job: Job) -> tuple[np.ndarray, dict]:
    exe = build_lane_ref()
    jf = job_file(job)
    out = jf.with_suffix(".ref.i64")
    p = _run([str(exe), str(jf), str(out)])
    sums = np.fromfile(out, dtype="<i8")
    out.unlink()
    return sums, json.loads(p.stdout.strip().splitlines()[-1])


def run_array(job: Job, n_lanes: int, link_bits: list[int], ready_period: int = 1,
              fifo_depth: int = 8) -> tuple[np.ndarray, list[dict]]:
    exe = build_array(n_lanes, fifo_depth)
    jf = job_file(job)
    out = jf.with_suffix(f".n{n_lanes}.i64")
    p = subprocess.run([str(exe), str(jf), str(out), ",".join(map(str, link_bits)), str(ready_period)],
                       cwd=ROOT, text=True, capture_output=True)
    runs = [json.loads(line) for line in p.stdout.splitlines() if line.startswith("{")]
    if p.returncode not in (0, 1) or len(runs) != len(link_bits):
        raise RuntimeError(f"array sim failed rc={p.returncode}: {p.stderr[-2000:]}")
    sums = np.fromfile(out, dtype="<i8")
    out.unlink()
    for r in runs:
        r["rc"] = p.returncode
    return sums, runs


def float_check(job: Job, sums: np.ndarray, ref_stats: dict) -> dict:
    """Compare Q8.24 row sums with float64 sums of the same quantized operands
    and, when available, with the original real-valued product W @ x."""
    terms, mag = decode_terms(job.act, job.w, job.ref)
    exact = terms.sum(axis=1)
    hw = sums.astype(np.float64) / Q24
    err = np.abs(hw - exact)
    # Per-row budget: half an LSB of Q8.24 per term plus 1e-6 relative per term.
    budget = job.in_dim * 0.5 / Q24 + 1e-6 * mag.sum(axis=1)
    out = {
        "max_abs_err_vs_float64": float(err.max()),
        "rel_l2_err_vs_float64": float(np.linalg.norm(hw - exact) / (np.linalg.norm(exact) + 1e-300)),
        "max_err_over_budget": float((err / budget).max()),
        "rows_with_rail_terms": int(((mag >= 128.0)).any(axis=1).sum()),
    }
    if job.x_real is not None:
        scale = math.exp(job.ref / Q22)
        dense = job.w_real @ job.x_real / scale
        out["rel_l2_err_vs_dense_real"] = float(np.linalg.norm(hw - dense) / (np.linalg.norm(dense) + 1e-300))
    out["float_ok"] = bool(ref_stats["rail_terms"] == 0 and out["max_err_over_budget"] <= 1.0)
    return out


# -----------------------------------------------------------------------------
# Job generators
# -----------------------------------------------------------------------------

def _job_from_real(name: str, x: np.ndarray, w: np.ndarray, ref: int = 0,
                   x_negzero: np.ndarray | None = None, w_negzero: np.ndarray | None = None) -> Job:
    return Job(name, encode(x, x_negzero), encode(w, w_negzero), ref, x.astype(np.float64), w.astype(np.float64))


def edge_job(seed: int = 1) -> Job:
    """Zero/sign cases: +0, -0 (zero flag with sign set), zero on either or both
    operands, all four sign combinations, plus random magnitudes. 131 rows (not a
    multiple of any lane count > 1) and in_dim 37."""
    rng = np.random.default_rng(seed)
    in_dim, rows = 37, 131
    x = rng.normal(0, 1.0, in_dim)
    x[[0, 5, 9]] = 0.0
    x_nz = np.zeros(in_dim, bool)
    x_nz[[5, 9]] = True                         # negative zeros
    x[1], x[2] = 1.0, -1.0
    w = rng.normal(0, 0.3, (rows, in_dim))
    w[rng.random((rows, in_dim)) < 0.1] = 0.0
    w_nz = rng.random((rows, in_dim)) < 0.5     # half of the weight zeros carry a sign bit
    w[0, :] = 0.0                               # whole row zero
    w[1, :] = -1.0
    w[2, :] = 1.0
    w[3, 0] = -2.5                              # zero activation, nonzero weight
    w[4, 5] = 0.0                               # -0 activation, +0 weight
    w_nz[4, 5] = False
    w[5, 9] = 0.0                               # -0 activation, -0 weight
    w_nz[5, 9] = True
    return _job_from_real("edge", x, w, 0, x_nz, w_nz & (w == 0))


def stress_job(seed: int = 2) -> Job:
    """Products beyond the Q8.24 rail (>= 128) and below half an LSB (flush)."""
    rng = np.random.default_rng(seed)
    in_dim, rows = 16, 67
    x = rng.choice([-1, 1], in_dim) * np.exp(rng.uniform(-12, 5, in_dim))
    w = rng.choice([-1, 1], (rows, in_dim)) * np.exp(rng.uniform(-12, 3, (rows, in_dim)))
    return _job_from_real("stress", x, w)


def short_row_job(in_dim: int, rows: int = 200, seed: int = 3) -> Job:
    rng = np.random.default_rng(seed + in_dim)
    x = rng.normal(0, 1, in_dim)
    w = rng.normal(0, 0.5, (rows, in_dim))
    return _job_from_real(f"short{in_dim}", x, w)


# Qwen2.5-0.5B shapes (hidden 896, KV width 2 heads x 64, intermediate 4864).
QWEN = {"hidden": 896, "kv": 128, "ffn": 4864, "layers": 24, "vocab": 151936}
QWEN_MATS = {   # name: (out_rows, in_dim)
    "q_proj": (896, 896), "k_proj": (128, 896), "v_proj": (128, 896), "o_proj": (896, 896),
    "gate_proj": (4864, 896), "up_proj": (4864, 896), "down_proj": (896, 4864),
}


def qwen_job(name: str, seed: int = 7, shift: int | None = None) -> Job:
    """Synthetic operands with Qwen2.5-0.5B shapes (values are not Qwen weights).

    Weights: N(0, 0.02^2) with 0.1% outliers at 10x. Activations: Student-t(4)
    for post-RMSNorm inputs with two outlier channels at +/-40; for down_proj a
    heavy-tailed SwiGLU-like vector whose largest product reaches about 1,081
    (the observed layer-21 peak), so it needs a 5-bit shift to avoid the rail.
    """
    rows, in_dim = QWEN_MATS[name]
    rng = np.random.default_rng(seed + sum(map(ord, name)))
    w = rng.normal(0, 0.02, (rows, in_dim))
    out = rng.random((rows, in_dim)) < 1e-3
    w[out] *= 10.0
    if name == "down_proj":
        x = rng.standard_t(3, in_dim) * 0.3
        j = int(rng.integers(in_dim))
        r = int(np.argmax(np.abs(w[:, j])))
        x[j] = 1081.33 / abs(w[r, j]) * np.sign(rng.normal())
    else:
        x = rng.standard_t(4, in_dim)
        x[rng.choice(in_dim, 2, replace=False)] = [40.0, -40.0]
    ref = 0 if shift is None else shift * LN2_Q22
    tag = name if shift is None else f"{name}_s{shift}"
    return _job_from_real(tag, x, w, ref)


def summarize_run(r: dict, n_lanes: int) -> dict:
    cyc = r["cnt__cycles"]
    beat_bytes = n_lanes * WORD_BITS / 8
    link_bytes = r["link_bits"] / 8 if r["link_bits"] else None
    return {
        "n_lanes": n_lanes,
        "link_bytes_per_cycle": link_bytes,
        "cycles": cyc,
        "useful_terms": r["cnt__useful__terms"],
        "useful_terms_per_cycle": r["cnt__useful__terms"] / cyc,
        "lane_utilization": r["cnt__useful__terms"] / (cyc * n_lanes),
        "delivered_bytes_per_cycle": r["cnt__beats__in"] * beat_bytes / cyc,
        "demand_bytes_per_cycle_at_cpi1": beat_bytes,
        "starve_cycles": r["cnt__starve"],
        "out_stall_cycles": r["cnt__out__stall"],
        "drain_cycles": r["cnt__drain"],
        "link_wait_cycles": r["cnt__link__wait"],
        "link_backpressure_cycles": r["cnt__link__full"],
        "fifo_max_occupancy": r["fifo__max__occ"],
        "fifo_mean_occupancy": r["cnt__fifo__occ__sum"] / cyc,
        "bottleneck": classify(r),
    }


def classify(r: dict) -> str:
    cyc = r["cnt__cycles"]
    issued = r["cnt__issued"]
    if r["cnt__out__stall"] > 0.05 * cyc:
        return "result_port"
    if r["cnt__starve"] > 0.05 * cyc:
        return "link_bandwidth"
    if issued >= 0.95 * (cyc - r["cnt__drain"]):
        return "lane_compute"
    return "overhead"

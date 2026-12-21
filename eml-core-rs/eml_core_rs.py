"""NumPy/ctypes bridge to the release build (`libeml_core.so`).

Exposes:
- Frontier enumeration & SplitMix64 `value_keys`: `join`, `enumerate_trees`, `join_multi_probe`, `RustForest`, `value_keys`
- Gate-0 branch-cut-exact evaluation: `eval_tree_exact_bytes`
- Dual lossless Gödel codecs (Hash-Consed DAG + Legacy Exp 1-8 Tree):
  `dag_godel_encode_bytes`, `dag_godel_decode_bytes`,
  `tree_godel_encode_bytes`, `tree_godel_decode_bytes`
- DAG-optimized Gödel Card Equivalence Miner: `RustGodelCard`, `build_godel_cards`
- Bilinear Z-flip-graph, Alpha stack-VM, and DAG macro/law batch kernels.
"""
from __future__ import annotations

import ctypes as C
from dataclasses import dataclass
from pathlib import Path
import numpy as np

lib = C.CDLL(str(Path(__file__).parent / "target/release/libeml_core.so"))
size = C.c_size_t
array = np.ctypeslib.ndpointer
complex_buf = array(np.complex128, 1, flags="C_CONTIGUOUS,ALIGNED")
complex2d_buf = array(np.complex128, 2, flags="C_CONTIGUOUS,ALIGNED")
complex2d_out = array(np.complex128, 2, flags="C_CONTIGUOUS,ALIGNED,WRITEABLE")
complex1d_out = array(np.complex128, 1, flags="C_CONTIGUOUS,ALIGNED,WRITEABLE")
u32_out = array(np.uint32, 1, flags="C_CONTIGUOUS,ALIGNED,WRITEABLE")
u64_out = array(np.uint64, 1, flags="C_CONTIGUOUS,ALIGNED,WRITEABLE")
i8_out = array(np.int8, 1, flags="C_CONTIGUOUS,ALIGNED,WRITEABLE")
u8_out = array(np.uint8, 1, flags="C_CONTIGUOUS,ALIGNED,WRITEABLE")
keys_buf = array(np.uint64, 2, flags="C_CONTIGUOUS,ALIGNED,WRITEABLE")
doubles = array(np.float64, flags="C_CONTIGUOUS,ALIGNED")

lib.eml_join.argtypes = [complex_buf, size, complex_buf, size, keys_buf, size, C.c_uint8]
lib.eml_join.restype = C.c_ssize_t
lib.eml_join_multi_probe.argtypes = [
    complex2d_buf, size, complex2d_buf, size, size,
    C.c_uint32, C.c_uint32, size,
    complex2d_out, u32_out, u32_out, u64_out,
    size, C.c_uint8,
]
lib.eml_join_multi_probe.restype = C.c_ssize_t
lib.eml_flip.argtypes = [
    C.c_uint8, size, size, array(np.uintp, 1, flags="C_CONTIGUOUS"),
    array(np.int8, 3, flags="C_CONTIGUOUS"),
]
lib.eml_flip.restype = C.c_int
lib.eml_eval_alpha_batch.argtypes = [
    array(np.uint8, 2, flags="C_CONTIGUOUS"), size,
    doubles, doubles, doubles, C.c_double, size, size, doubles,
]
lib.eml_eval_alpha_batch.restype = C.c_int

_i64_2d = array(np.int64, 2, flags="C_CONTIGUOUS,ALIGNED")
_i64_2d_w = array(np.int64, 2, flags="C_CONTIGUOUS,ALIGNED,WRITEABLE")
_i64_3d_w = array(np.int64, 3, flags="C_CONTIGUOUS,ALIGNED,WRITEABLE")
_u32_1d = array(np.uint32, 1, flags="C_CONTIGUOUS,ALIGNED")
_u8_1d_w = array(np.uint8, 1, flags="C_CONTIGUOUS,ALIGNED,WRITEABLE")
_u8_2d_w = array(np.uint8, 2, flags="C_CONTIGUOUS,ALIGNED,WRITEABLE")
_f32_3d_w = array(np.float32, 3, flags="C_CONTIGUOUS,ALIGNED,WRITEABLE")


def _bind_optional(name: str, argtypes: list, restype):
    fn = getattr(lib, name, None)
    if fn is not None:
        fn.argtypes = argtypes
        fn.restype = restype
    return fn


_fn_dag_macro_subgoals = _bind_optional(
    "eml_dag_macro_subgoals_batch",
    [
        _i64_2d, _u32_1d, size, size,
        complex2d_buf, complex_buf, complex_buf,
        C.c_uint8, C.c_uint8, size,
        _i64_2d_w, _i64_2d_w, _i64_2d_w, _i64_2d_w, _i64_3d_w, _u8_2d_w,
        _f32_3d_w, _u8_2d_w, _i64_2d_w, _f32_3d_w, _u8_2d_w, _u8_1d_w,
    ],
    C.c_int,
)

_fn_dag_law_parse = _bind_optional(
    "eml_dag_law_parse_batch",
    [
        _i64_2d, _u32_1d, size, size, size,
        _i64_2d_w, _i64_2d_w, _i64_2d_w, _i64_2d_w, _i64_2d_w, _i64_3d_w, _u8_2d_w,
    ],
    C.c_int,
)

_fn_dag_law_probe = _bind_optional(
    "eml_dag_law_probe_batch",
    [
        _i64_2d, _u32_1d, size, size,
        complex_buf, complex_buf, size, size, C.c_double, size,
        _u8_1d_w,
    ],
    C.c_int,
)

_fn_value_keys_batch = _bind_optional(
    "eml_value_keys_batch",
    [complex2d_buf, size, size, C.c_uint32, C.c_double, u64_out],
    C.c_int,
)

_fn_eval_tree_exact = _bind_optional(
    "eml_eval_tree_exact",
    [
        C.c_char_p, size,
        complex_buf, complex_buf, C.c_void_p, size,
        complex1d_out, i8_out, u8_out,
    ],
    C.c_int,
)

_fn_tree_godel_encode = _bind_optional(
    "eml_tree_godel_encode_bytes",
    [C.c_char_p, size, C.c_void_p, size],
    C.c_ssize_t,
)

_fn_tree_godel_decode = _bind_optional(
    "eml_tree_godel_decode_bytes",
    [C.c_char_p, size, C.c_void_p, size],
    C.c_ssize_t,
)

_fn_dag_godel_encode = _bind_optional(
    "eml_dag_godel_encode_bytes",
    [C.c_char_p, size, C.c_void_p, size, C.POINTER(C.c_uint32)],
    C.c_ssize_t,
)

_fn_dag_godel_decode = _bind_optional(
    "eml_dag_godel_decode_bytes",
    [C.c_char_p, size, C.c_void_p, size],
    C.c_ssize_t,
)

_fn_build_godel_cards = _bind_optional(
    "eml_build_godel_cards",
    [
        C.c_char_p, size, size,
        complex_buf, complex_buf, C.c_void_p, size,
        C.c_uint32, C.c_double,
        C.c_void_p, C.c_void_p, C.c_void_p, C.c_void_p, C.c_void_p,
        C.c_void_p, size, C.c_void_p, size, C.c_void_p,
    ],
    C.c_ssize_t,
)


# ---- SplitMix64 relative value keys & cut-exact evaluation -----------------

def value_keys(v, bits: int = 40, tiny: float = 1e-12) -> np.ndarray:
    """Compute bit-exact SplitMix64 relative-mantissa keys matching ``eml.keys.value_keys``."""
    if _fn_value_keys_batch is None:
        raise RuntimeError("eml_value_keys_batch symbol not available in libeml_core.so")
    arr = np.asarray(v, dtype=np.complex128)
    if arr.ndim == 1:
        arr = arr[:, None]
    if arr.ndim != 2:
        raise ValueError(f"Expected 1D or 2D complex array, got shape {arr.shape}")
    if len(arr) == 0:
        return np.empty((0,), dtype=np.int64)
    arr = np.require(arr, np.complex128, ["C", "A"])
    out = np.empty((arr.shape[0],), dtype=np.uint64)
    rc = _fn_value_keys_batch(arr, arr.shape[0], arr.shape[1], int(bits), float(tiny), out)
    if rc != 0:
        raise ValueError(f"eml_value_keys_batch failed (rc={rc})")
    return out.view(np.int64)


def eval_tree_exact_bytes(tree_bytes: bytes, px, py=None, pz=None):
    """Evaluate prefix-serialized EML tree via Rust Gate-0 cut-exact DAG kernel.

    Returns ``(vals: complex128[P], k: int8[P], bad: bool[P], amb: bool[P])``.
    """
    if _fn_eval_tree_exact is None:
        raise RuntimeError("eml_eval_tree_exact symbol not available in libeml_core.so")
    b = bytes(tree_bytes)
    x = np.require(px, np.complex128, ["C", "A"])
    if x.ndim != 1 or len(x) == 0:
        raise ValueError("px must be a non-empty 1D complex array")
    y = x if py is None else np.require(py, np.complex128, ["C", "A"])
    if y.shape != x.shape:
        raise ValueError(f"py shape {y.shape} != px shape {x.shape}")
    if pz is not None:
        z_arr = np.require(pz, np.complex128, ["C", "A"])
        if z_arr.shape != x.shape:
            raise ValueError(f"pz shape {z_arr.shape} != px shape {x.shape}")
        pz_ptr = z_arr.ctypes.data_as(C.c_void_p)
    else:
        z_arr = None  # keep reference logic clear
        pz_ptr = C.c_void_p(0)

    p = len(x)
    out_vals = np.empty((p,), dtype=np.complex128)
    out_k = np.empty((p,), dtype=np.int8)
    out_flags = np.empty((p,), dtype=np.uint8)
    rc = _fn_eval_tree_exact(b, len(b), x, y, pz_ptr, p, out_vals, out_k, out_flags)
    if rc != 0:
        raise ValueError(f"eml_eval_tree_exact failed (rc={rc})")
    _ = z_arr
    bad = (out_flags & 1).astype(bool)
    amb = ((out_flags >> 1) & 1).astype(bool)
    return out_vals, out_k, bad, amb


# ---- Dual Lossless Gödel Codecs (DAG + Legacy Exp 1-8 Tree) ----------------

def tree_godel_encode_bytes(tree_bytes: bytes) -> int:
    """Lossless Exp 1-8 Catalan-Cantor Gödel integer via O(D) Rust DAG DP."""
    if _fn_tree_godel_encode is None:
        raise RuntimeError("eml_tree_godel_encode_bytes symbol not available")
    b = bytes(tree_bytes)
    need = _fn_tree_godel_encode(b, len(b), None, 0)
    if need < 0:
        raise ValueError("Invalid EML prefix tree bytes")
    buf = (C.c_ubyte * max(1, need))()
    wrote = _fn_tree_godel_encode(b, len(b), C.cast(buf, C.c_void_p), need)
    if wrote < 0:
        raise ValueError("eml_tree_godel_encode_bytes failed")
    return int.from_bytes(bytes(buf[:wrote]), "little")


def tree_godel_decode_bytes(token_id: int) -> bytes:
    """Decode an Exp 1-8 Catalan-Cantor Gödel integer to canonical prefix tree bytes."""
    if _fn_tree_godel_decode is None:
        raise RuntimeError("eml_tree_godel_decode_bytes symbol not available")
    if token_id < 0:
        raise ValueError("Gödel token_id must be non-negative")
    n_bytes = max(1, (token_id.bit_length() + 7) // 8)
    le = token_id.to_bytes(n_bytes, "little")
    need = _fn_tree_godel_decode(le, len(le), None, 0)
    if need < 0:
        raise ValueError("Invalid Catalan-Cantor Gödel token_id")
    buf = (C.c_ubyte * max(1, need))()
    wrote = _fn_tree_godel_decode(le, len(le), C.cast(buf, C.c_void_p), need)
    if wrote < 0:
        raise ValueError("eml_tree_godel_decode_bytes failed")
    return bytes(buf[:wrote])


def dag_godel_encode_bytes(tree_bytes: bytes) -> tuple[int, int]:
    """Encode prefix tree bytes into compact O(D log D)-bit ``(dag_godel_id, dag_size)``."""
    if _fn_dag_godel_encode is None:
        raise RuntimeError("eml_dag_godel_encode_bytes symbol not available")
    b = bytes(tree_bytes)
    dag_sz = C.c_uint32(0)
    need = _fn_dag_godel_encode(b, len(b), None, 0, C.byref(dag_sz))
    if need < 0:
        raise ValueError("Invalid EML prefix tree bytes")
    buf = (C.c_ubyte * max(1, need))()
    wrote = _fn_dag_godel_encode(b, len(b), C.cast(buf, C.c_void_p), need, C.byref(dag_sz))
    if wrote < 0:
        raise ValueError("eml_dag_godel_encode_bytes failed")
    return int.from_bytes(bytes(buf[:wrote]), "little"), int(dag_sz.value)


def dag_godel_decode_bytes(dag_godel_id: int) -> bytes:
    """Decode a compact DAG Gödel integer back into canonical pure-EML prefix tree bytes."""
    if _fn_dag_godel_decode is None:
        raise RuntimeError("eml_dag_godel_decode_bytes symbol not available")
    if dag_godel_id < 0:
        raise ValueError("dag_godel_id must be non-negative")
    n_bytes = max(1, (dag_godel_id.bit_length() + 7) // 8)
    le = dag_godel_id.to_bytes(n_bytes, "little")
    need = _fn_dag_godel_decode(le, len(le), None, 0)
    if need < 0:
        raise ValueError("Invalid or non-canonical DAG Gödel integer")
    buf = (C.c_ubyte * max(1, need))()
    wrote = _fn_dag_godel_decode(le, len(le), C.cast(buf, C.c_void_p), need)
    if wrote < 0:
        raise ValueError("eml_dag_godel_decode_bytes failed")
    return bytes(buf[:wrote])


# ---- DAG-Optimized Gödel Cards Miner ---------------------------------------

@dataclass
class RustGodelCard:
    value_key: int
    dag_size: int
    tree_internals: int
    depth: int
    class_size: int
    canonical_tree_bytes: bytes
    _dag_godel_id: int | None = None
    _tree_godel_id: int | None = None

    @property
    def dag_godel_id(self) -> int:
        if self._dag_godel_id is None:
            self._dag_godel_id, _ = dag_godel_encode_bytes(self.canonical_tree_bytes)
        return self._dag_godel_id

    @property
    def tree_godel_id(self) -> int:
        if self._tree_godel_id is None:
            self._tree_godel_id = tree_godel_encode_bytes(self.canonical_tree_bytes)
        return self._tree_godel_id


def build_godel_cards(
    max_internals: int,
    px,
    py=None,
    pz=None,
    *,
    leaves=(0, 1, 2),
    bits: int = 36,
    tiny: float = 1e-10,
) -> tuple[list[RustGodelCard], dict[str, int]]:
    """Mine cut-exact, DAG-canonical Gödel Cards up to ``max_internals`` in Rust."""
    if _fn_build_godel_cards is None:
        raise RuntimeError("eml_build_godel_cards symbol not available")
    if max_internals < 0:
        raise ValueError("max_internals must be >= 0")
    leaf_bytes = bytes(int(k) for k in leaves)
    if not leaf_bytes:
        raise ValueError("leaves must be non-empty")
    x = np.require(px, np.complex128, ["C", "A"])
    if x.ndim != 1 or len(x) == 0:
        raise ValueError("px must be a non-empty 1D complex array")
    y = x if py is None else np.require(py, np.complex128, ["C", "A"])
    if y.shape != x.shape:
        raise ValueError(f"py shape {y.shape} != px shape {x.shape}")
    if pz is not None:
        z_arr = np.require(pz, np.complex128, ["C", "A"])
        if z_arr.shape != x.shape:
            raise ValueError(f"pz shape {z_arr.shape} != px shape {x.shape}")
        pz_ptr = z_arr.ctypes.data_as(C.c_void_p)
    else:
        z_arr = None
        pz_ptr = C.c_void_p(0)

    stats = np.zeros((4,), dtype=np.uint64)
    count = _fn_build_godel_cards(
        leaf_bytes, len(leaf_bytes), int(max_internals),
        x, y, pz_ptr, len(x),
        int(bits), float(tiny),
        None, None, None, None, None,
        None, 0, None, 0,
        stats.ctypes.data_as(C.c_void_p),
    )
    if count < 0:
        raise ValueError("eml_build_godel_cards sizing call failed")
    n_cards = int(count)
    blob_bytes = int(stats[3])

    out_keys = np.empty((max(1, n_cards),), dtype=np.uint64)
    out_dag = np.empty((max(1, n_cards),), dtype=np.uint32)
    out_tree_int = np.empty((max(1, n_cards),), dtype=np.uint32)
    out_depths = np.empty((max(1, n_cards),), dtype=np.uint32)
    out_cls = np.empty((max(1, n_cards),), dtype=np.uint64)
    out_blobs = np.empty((max(1, blob_bytes),), dtype=np.uint8)
    out_offs = np.empty((n_cards + 1,), dtype=np.uint32)

    count2 = _fn_build_godel_cards(
        leaf_bytes, len(leaf_bytes), int(max_internals),
        x, y, pz_ptr, len(x),
        int(bits), float(tiny),
        out_keys.ctypes.data_as(C.c_void_p),
        out_dag.ctypes.data_as(C.c_void_p),
        out_tree_int.ctypes.data_as(C.c_void_p),
        out_depths.ctypes.data_as(C.c_void_p),
        out_cls.ctypes.data_as(C.c_void_p),
        out_blobs.ctypes.data_as(C.c_void_p),
        max(1, blob_bytes),
        out_offs.ctypes.data_as(C.c_void_p),
        n_cards,
        stats.ctypes.data_as(C.c_void_p),
    )
    _ = z_arr
    if count2 != n_cards:
        raise RuntimeError(f"eml_build_godel_cards count mismatch: {count2} != {n_cards}")
    raw_blob = out_blobs.tobytes()
    cards = [
        RustGodelCard(
            value_key=int(out_keys[i].view(np.int64)),
            dag_size=int(out_dag[i]),
            tree_internals=int(out_tree_int[i]),
            depth=int(out_depths[i]),
            class_size=int(out_cls[i]),
            canonical_tree_bytes=raw_blob[int(out_offs[i]) : int(out_offs[i + 1])],
        )
        for i in range(n_cards)
    ]
    summary = {
        "candidates": int(stats[0]),
        "bad": int(stats[1]),
        "ambiguous": int(stats[2]),
        "cards": n_cards,
        "blob_bytes": blob_bytes,
    }
    return cards, summary


# ---- Existing Frontier, Flip-Graph, Alpha-VM & DAG Kernels -----------------

def join(left, right, threads=8, *, raw=False):
    a, b = [np.require(v, np.complex128, ["C", "A"]) for v in (left, right)]
    if a.ndim != 1 or b.ndim != 1 or threads < 1:
        raise ValueError("Expected two frontier vectors and positive worker count")
    out = np.empty((len(a) * len(b), 2), np.uint64)
    if not out.size:
        return out
    used = lib.eml_join(a, len(a), b, len(b), out, threads, raw)
    if used < 0:
        raise ValueError("Invalid frontier")
    return out[:used]


def enumerate_trees(leaves, max_nodes, threads=8):
    """Frontiers by internal node count. Retain evaluated representatives for recursion."""
    if max_nodes < 0:
        raise ValueError("Negative tree size")
    levels = [np.unique(np.asarray(leaves, dtype=np.complex128))]
    for size_index in range(1, max_nodes + 1):
        splits = [
            join(levels[i], levels[size_index - 1 - i], threads, raw=True)
            for i in range(size_index)
        ]
        raw = np.concatenate(splits)
        values = raw.view(np.complex128).ravel()
        values = values[np.isfinite(values)]
        bits = values.view(np.uint64).reshape(-1, 2).copy()
        bits[values.view(np.float64).reshape(-1, 2) == 0] = 0
        bits &= np.uint64(0xFFFFFFFFFFFF0000)
        _, indices = np.unique(bits, axis=0, return_index=True)
        levels.append(values[indices])
    return levels


def join_multi_probe(left, right, *, base_a=0, base_b=0, max_out=None, threads=8, dedup=True):
    """Multi-probe frontier join returning ``(vals (K, P), left_idx (K,), right_idx (K,), hashes (K,))``.

    Uses SplitMix64 36-bit relative-mantissa keys (`tiny=1e-10`), eliminating FNV-1a
    sign-bit collisions (`f` vs `-f`), and guarantees deterministic output across thread counts.
    """
    a = np.require(left, np.complex128, ["C", "A"])
    b = np.require(right, np.complex128, ["C", "A"])
    if a.ndim != 2 or b.ndim != 2 or a.shape[1] != b.shape[1] or threads < 1:
        raise ValueError("Expected 2D (M, P) and (N, P) complex arrays with matching probe count")
    m, p = a.shape
    n = b.shape[0]
    cap = (m * n) if max_out is None else min(m * n, int(max_out))
    if cap <= 0:
        return (
            np.empty((0, p), np.complex128),
            np.empty((0,), np.uint32),
            np.empty((0,), np.uint32),
            np.empty((0,), np.uint64),
        )
    out_vals = np.empty((cap, p), np.complex128)
    out_left = np.empty((cap,), np.uint32)
    out_right = np.empty((cap,), np.uint32)
    out_hash = np.empty((cap,), np.uint64)
    used = lib.eml_join_multi_probe(
        a, m, b, n, p,
        int(base_a), int(base_b), cap,
        out_vals, out_left, out_right, out_hash,
        threads, 1 if dedup else 0,
    )
    if used < 0:
        raise ValueError("Invalid multi-probe frontier arguments")
    return out_vals[:used], out_left[:used], out_right[:used], out_hash[:used]


class RustForest:
    """Multi-probe EML tree forest built by Rust `eml_join_multi_probe` with exact parent pointers."""

    def __init__(self, vals, left, right, size_arr, hashes, offsets, leaf_tokens=("1", "x")):
        self.vals = vals
        self.left = left
        self.right = right
        self.size = size_arr
        self.hashes = hashes
        self.offsets = offsets
        self.leaf_tokens = tuple(leaf_tokens)

    def __len__(self):
        return len(self.size)

    def tokens(self, row: int) -> list[str]:
        """Reconstruct prefix token sequence over ``('E', *leaf_tokens)`` in O(size)."""
        out: list[str] = []
        n_leaves = len(self.leaf_tokens)
        stack = [int(row)]
        while stack:
            u = stack.pop()
            if u < n_leaves:
                out.append(self.leaf_tokens[u])
            else:
                out.append("E")
                stack.append(int(self.right[u]))
                stack.append(int(self.left[u]))
        return out

    @classmethod
    def build(
        cls,
        max_nodes: int,
        probes,
        *,
        probes_y=None,
        max_per_level: int | None = None,
        threads: int = 8,
        dedup_across_levels: bool = True,
    ) -> "RustForest":
        """Build deduplicated multi-probe EML forest over ``{1, x}`` (or ``{1, x, y}``)
        using SplitMix64 36-bit relative-mantissa keys."""
        probes = np.asarray(probes, dtype=np.complex128)
        p = len(probes)
        if probes_y is None:
            leaf_tokens = ("1", "x")
            v0 = np.vstack([np.ones(p, np.complex128), probes])
        else:
            py = np.asarray(probes_y, dtype=np.complex128)
            if len(py) != p:
                raise ValueError(f"probes_y length {len(py)} != probes length {p}")
            leaf_tokens = ("1", "x", "y")
            v0 = np.vstack([np.ones(p, np.complex128), probes, py])
        n_leaves = len(leaf_tokens)
        l0 = np.zeros(n_leaves, dtype=np.uint32)
        r0 = np.zeros(n_leaves, dtype=np.uint32)
        s0 = np.zeros(n_leaves, dtype=np.int8)
        h0 = value_keys(v0, bits=36, tiny=1e-10).view(np.uint64)

        all_vals = [v0]
        all_left = [l0]
        all_right = [r0]
        all_size = [s0]
        all_hash = [h0]
        offsets = [0, n_leaves]
        seen_hashes: set[int] = {int(h0[i]) for i in range(n_leaves)}

        for n in range(1, max_nodes + 1):
            lvl_v, lvl_l, lvl_r, lvl_h = [], [], [], []
            per_split_cap = None if max_per_level is None else max(1024, (max_per_level * 2) // n)
            for i in range(n):
                j = n - 1 - i
                if len(all_vals[i]) == 0 or len(all_vals[j]) == 0:
                    continue
                vs, ls, rs, hs = join_multi_probe(
                    all_vals[i],
                    all_vals[j],
                    base_a=offsets[i],
                    base_b=offsets[j],
                    max_out=per_split_cap,
                    threads=threads,
                    dedup=True,
                )
                if len(hs) > 0:
                    lvl_v.append(vs)
                    lvl_l.append(ls)
                    lvl_r.append(rs)
                    lvl_h.append(hs)
            if not lvl_h:
                all_vals.append(np.empty((0, p), np.complex128))
                all_left.append(np.empty((0,), np.uint32))
                all_right.append(np.empty((0,), np.uint32))
                all_size.append(np.empty((0,), np.int8))
                all_hash.append(np.empty((0,), np.uint64))
                offsets.append(offsets[-1])
                continue
            cat_v = np.concatenate(lvl_v, axis=0)
            cat_l = np.concatenate(lvl_l, axis=0)
            cat_r = np.concatenate(lvl_r, axis=0)
            cat_h = np.concatenate(lvl_h, axis=0)
            _, uniq_idx = np.unique(cat_h, return_index=True)
            uniq_idx.sort()
            if dedup_across_levels:
                keep = [int(k) for k in uniq_idx if int(cat_h[k]) not in seen_hashes]
            else:
                keep = [int(k) for k in uniq_idx]
            if max_per_level is not None and len(keep) > max_per_level:
                step = len(keep) / max_per_level
                keep = [keep[int(k * step)] for k in range(max_per_level)]
            keep_arr = np.asarray(keep, dtype=np.int64)
            fv = cat_v[keep_arr]
            fl = cat_l[keep_arr]
            fr = cat_r[keep_arr]
            fh = cat_h[keep_arr]
            if dedup_across_levels:
                seen_hashes.update(int(x) for x in fh)
            all_vals.append(fv)
            all_left.append(fl)
            all_right.append(fr)
            all_size.append(np.full(len(fh), n, dtype=np.int8))
            all_hash.append(fh)
            offsets.append(offsets[-1] + len(fh))

        return cls(
            np.concatenate(all_vals, axis=0),
            np.concatenate(all_left, axis=0),
            np.concatenate(all_right, axis=0),
            np.concatenate(all_size, axis=0),
            np.concatenate(all_hash, axis=0),
            offsets,
            leaf_tokens=leaf_tokens,
        )


def flip(symmetric, proposals, threads=8):
    if proposals < 0 or threads < 1 or symmetric not in (True, False):
        raise ValueError("Invalid flip search")
    stats, witness = np.empty(3, np.uintp), np.empty((27, 3, 9), np.int8)
    if lib.eml_flip(symmetric, proposals, threads, stats, witness):
        raise ValueError("Invalid flip buffers")
    rank, additions, moves = map(int, stats)
    return rank, additions, moves, witness[:rank]


def batch(formulas, features, returns, costs, threads=8, exit_cost=None):
    raw = np.asarray(formulas)
    if (
        raw.ndim != 2
        or raw.shape[1] != 15
        or raw.dtype.kind not in "ui"
        or raw.min(initial=0) < 0
        or raw.max(initial=0) > 255
        or threads < 1
    ):
        raise ValueError("Expected integer RPN rows of width 15")
    codes = np.ascontiguousarray(raw, dtype=np.uint8)
    x, y, c = [np.require(v, np.float64, ["C", "A"]) for v in (features, returns, costs)]
    if y.size < 2 or y.ndim != 1 or x.shape != (7, y.size) or c.shape != y.shape:
        raise ValueError("Expected 7 feature rows and aligned return/cost vectors")
    out = np.empty((len(codes), 2))
    status = lib.eml_eval_alpha_batch(
        codes,
        len(codes),
        x,
        y,
        c,
        c[-1] if exit_cost is None else exit_cost,
        len(y),
        threads,
        out,
    )
    if status:
        raise ValueError(f"Invalid formula or data (Rust status {status})")
    return out


def dag_macro_subgoals_batch(
    seqs,
    target_probes,
    probes_x,
    probes_y,
    *,
    pad_id: int = 14,
    use_exec: bool = True,
    use_y: bool = True,
    threads: int = 4,
) -> dict[str, np.ndarray]:
    """Multithreaded Rust Track 2 partial-tree parser + exact bidirectional subgoals + collate."""
    if _fn_dag_macro_subgoals is None:
        raise RuntimeError("eml_dag_macro_subgoals_batch symbol not available")
    B = len(seqs)
    if B == 0:
        raise ValueError("Empty batch")
    lens = np.array([len(s) for s in seqs], dtype=np.uint32)
    T = int(lens.max())
    toks = np.full((B, T), pad_id, dtype=np.int64)
    for bi, s in enumerate(seqs):
        toks[bi, : len(s)] = s

    px = np.require(probes_x, np.complex128, ["C", "A"])
    py = np.require(probes_y, np.complex128, ["C", "A"])
    if px.shape != (8,) or py.shape != (8,):
        raise ValueError(f"Expected probes_x and probes_y of shape (8,), got {px.shape} and {py.shape}")
    if target_probes is None:
        tp = np.zeros((B, 8), dtype=np.complex128)
        use_exec_u8 = 0
    else:
        tp = np.asarray(target_probes, dtype=np.complex128)
        if tp.ndim == 1:
            if tp.shape != (8,):
                raise ValueError(f"Expected 1D target_probes of shape (8,), got {tp.shape}")
            tp = np.broadcast_to(tp[None, :], (B, 8)).copy()
        elif tp.shape != (B, 8):
            raise ValueError(f"Expected 2D target_probes of shape ({B}, 8), got {tp.shape}")
        tp = np.require(tp, np.complex128, ["C", "A"])
        use_exec_u8 = 1 if use_exec else 0

    depth = np.empty((B, T), dtype=np.int64)
    role = np.empty((B, T), dtype=np.int64)
    scope = np.empty((B, T), dtype=np.int64)
    path = np.empty((B, T), dtype=np.int64)
    rel = np.empty((B, T, T), dtype=np.int64)
    active = np.empty((B, T), dtype=np.uint8)
    sub_f = np.empty((B, T, 64), dtype=np.float32)
    sub_ok = np.empty((B, T), dtype=np.uint8)
    sub_dir = np.empty((B, T), dtype=np.int64)
    eval_f = np.empty((B, T, 64), dtype=np.float32)
    eval_ok = np.empty((B, T), dtype=np.uint8)
    dead = np.empty((B,), dtype=np.uint8)

    rc = _fn_dag_macro_subgoals(
        toks, lens, B, T, tp, px, py,
        use_exec_u8, 1 if use_y else 0, max(1, int(threads)),
        depth, role, scope, path, rel, active,
        sub_f, sub_ok, sub_dir, eval_f, eval_ok, dead,
    )
    if rc != 0:
        raise RuntimeError(f"eml_dag_macro_subgoals_batch failed (rc={rc})")
    out = {
        "toks": toks,
        "depth": depth,
        "role": role,
        "scope": scope,
        "path": path,
        "rel": rel,
        "active": active.astype(bool),
        "dead": dead.astype(bool),
    }
    if use_exec_u8:
        out["sub_f"] = sub_f
        out["sub_ok"] = sub_ok.astype(bool)
        out["sub_dir"] = sub_dir
        out["eval_f"] = eval_f
        out["eval_ok"] = eval_ok.astype(bool)
    return out


def dag_law_parse_batch(seqs, *, pad_id: int = 19, threads: int = 4) -> dict[str, np.ndarray]:
    """Multithreaded Rust Track 1 partial DAG law parser + 6-way relation matrix collate."""
    if _fn_dag_law_parse is None:
        raise RuntimeError("eml_dag_law_parse_batch symbol not available")
    B = len(seqs)
    if B == 0:
        raise ValueError("Empty batch")
    lens = np.array([len(s) for s in seqs], dtype=np.uint32)
    T = int(lens.max())
    toks = np.full((B, T), pad_id, dtype=np.int64)
    for bi, s in enumerate(seqs):
        toks[bi, : len(s)] = s

    depth = np.empty((B, T), dtype=np.int64)
    role = np.empty((B, T), dtype=np.int64)
    side = np.empty((B, T), dtype=np.int64)
    scope = np.empty((B, T), dtype=np.int64)
    path = np.empty((B, T), dtype=np.int64)
    rel = np.empty((B, T, T), dtype=np.int64)
    active = np.empty((B, T), dtype=np.uint8)

    rc = _fn_dag_law_parse(
        toks, lens, B, T, max(1, int(threads)),
        depth, role, side, scope, path, rel, active,
    )
    if rc != 0:
        raise RuntimeError(f"eml_dag_law_parse_batch failed (rc={rc})")
    return {
        "toks": toks,
        "depth": depth,
        "role": role,
        "side": side,
        "scope": scope,
        "path": path,
        "rel": rel,
        "active": active.astype(bool),
    }


def dag_law_probe_batch(
    seqs,
    probes_x,
    probes_y,
    *,
    pad_id: int = 19,
    min_valid: int = 6,
    tol: float = 1e-6,
    threads: int = 8,
) -> np.ndarray:
    """Multithreaded Rust Track 1 law probe screener.

    Returns uint8 array `(B,)`: `0=invalid/insufficient`, `1=disproved`, `2=probe_true`.
    """
    if _fn_dag_law_probe is None:
        raise RuntimeError("eml_dag_law_probe_batch symbol not available")
    B = len(seqs)
    if B == 0:
        return np.empty((0,), dtype=np.uint8)
    lens = np.array([len(s) for s in seqs], dtype=np.uint32)
    T = int(lens.max())
    toks = np.full((B, T), pad_id, dtype=np.int64)
    for bi, s in enumerate(seqs):
        toks[bi, : len(s)] = s
    px = np.require(probes_x, np.complex128, ["C", "A"])
    py = np.require(probes_y, np.complex128, ["C", "A"])
    if px.ndim != 1 or py.ndim != 1 or len(px) == 0 or len(px) != len(py):
        raise ValueError(f"Expected 1D probes_x and probes_y of equal non-zero length, got {px.shape} vs {py.shape}")
    out = np.empty((B,), dtype=np.uint8)
    rc = _fn_dag_law_probe(
        toks, lens, B, T, px, py, len(px), int(min_valid), float(tol), max(1, int(threads)), out
    )
    if rc != 0:
        raise RuntimeError(f"eml_dag_law_probe_batch failed (rc={rc})")
    return out


if __name__ == "__main__":
    assert len(join([0], [-1, -1, 0])) == 1
    assert flip(True, 10000)[2] > 0
    formula = [[0] + [255] * 14]
    np.testing.assert_allclose(batch(formula, np.ones((7, 3)), [1, 2, 3], [0] * 3), [[2, 0]])


_common_input = [C.c_char_p, _u32_1d, _u32_1d, size, size]
_common_matrix = _bind_optional(
    "eml_commonalities_matrix",
    _common_input + [u32_out, u64_out, u32_out, C.POINTER(C.c_uint32)], C.c_int,
)
_common_json = _bind_optional(
    "eml_commonalities_report_json", _common_input + [size, C.c_void_p, size], C.c_ssize_t,
)


def analyze_commonalities_bytes(model_tree_bytes_list, *, top_k=25) -> dict:
    """Compare models in input order. Each model supplies one or more prefix byte strings."""
    import json
    from operator import index

    limit = index(top_k)
    if not 0 <= limit <= size(-1).value:
        raise ValueError("top_k must fit size_t")
    if _common_matrix is None or _common_json is None:
        raise RuntimeError("rebuild eml-core-rs with cargo build --release")
    offsets, ids, chunks = [0], [], []
    for model, outputs in enumerate(model_tree_bytes_list):
        if isinstance(outputs, bytes):
            outputs = (outputs,)
        for tree in outputs:
            if not isinstance(tree, bytes) or not tree:
                raise ValueError("each tree must be a nonempty prefix byte string")
            offsets.append(offsets[-1] + len(tree))
            ids.append(model)
            chunks.append(tree)
        if not ids or ids[-1] != model:
            raise ValueError("each model needs at least one output")
    if not ids or offsets[-1] > 0xffffffff:
        raise ValueError("expected nonempty models with at most 2^32-1 input bytes")
    n = ids[-1] + 1
    args = (b"".join(chunks), np.asarray(offsets, np.uint32), np.asarray(ids, np.uint32), len(ids), n)
    if limit == 0:
        sizes = np.empty(n, np.uint32)
        totals = np.empty(n, np.uint64)
        matrix = np.empty(n*n, np.uint32)
        joint = C.c_uint32()
        if _common_matrix(*args, sizes, totals, matrix, C.byref(joint)) != 0:
            raise ValueError("invalid model trees")
        return dict(model_dag_sizes=sizes.tolist(), model_tree_internals=totals.tolist(),
                    joint_dag_size=joint.value, pairwise_shared=matrix.tolist(), kernels=[], motifs=[])
    length = _common_json(*args, limit, None, 0)
    if length < 0:
        raise ValueError("invalid model trees")
    buf = C.create_string_buffer(length)
    if _common_json(*args, limit, buf, length) != length:
        raise RuntimeError("inconsistent native report length")
    return json.loads(buf.raw)


_gpu_backends = {"auto": 0, "cuda": 1, "vulkan": 2, "cpu_soa": 3}
_gpu_text_args = [C.c_void_p, size]
_gpu_info = _bind_optional("eml_gpu_info_json", _gpu_text_args, C.c_ssize_t)
_gpu_source = _bind_optional("eml_gpu_cuda_source", _gpu_text_args, C.c_ssize_t)
_gpu_keys = _bind_optional("eml_gpu_value_keys", [
    complex2d_buf, size, size, C.c_uint32, C.c_double, C.c_uint8, u64_out,
], C.c_int)
_gpu_eval = _bind_optional("eml_gpu_eval_dag_batch", [
    C.c_char_p, _u32_1d, size, complex_buf, complex_buf, C.c_void_p, size,
    C.c_uint8, complex1d_out, i8_out, u8_out, u32_out,
], C.c_int)
_gpu_join = _bind_optional("eml_gpu_join_frontier", [
    complex2d_buf, size, complex2d_buf, size, size, C.c_uint32, C.c_double,
    C.c_uint8, complex1d_out, u64_out, u8_out,
], C.c_int)


def _gpu_text(fn):
    if fn is None:
        raise RuntimeError("rebuild eml-core-rs with cargo build --release")
    n = fn(None, 0)
    buf = C.create_string_buffer(n)
    if fn(buf, n) != n:
        raise RuntimeError("inconsistent native text length")
    return buf.raw.decode()


def gpu_info() -> dict:
    """Discover usable backends after driver, feature and kernel initialization."""
    import json
    return json.loads(_gpu_text(_gpu_info))


def cuda_kernel_source() -> str:
    return _gpu_text(_gpu_source)


def _gpu_backend(name):
    if name not in _gpu_backends:
        raise ValueError(f"unknown GPU backend {name!r}")
    return _gpu_backends[name]


def _gpu_rows(vals):
    v = np.require(vals, np.complex128, ["C", "A"])
    if v.ndim == 1:
        v = v[:, None]
    if v.ndim != 2 or not v.shape[1]:
        raise ValueError("expected rows of one or more complex probes")
    return v


def _gpu_grid(bits, tiny):
    from operator import index
    bits = index(bits)
    if not 0 <= bits <= 61 or not np.isfinite(tiny) or tiny <= 0:
        raise ValueError("expected bits in [0,61] and finite positive tiny")
    return bits, float(tiny)


def gpu_value_keys(vals, bits=40, tiny=1e-12, backend="auto"):
    """Return signed int64 views of the SplitMix64 keys for each input row."""
    bits, tiny = _gpu_grid(bits, tiny)
    v = _gpu_rows(vals)
    code = _gpu_backend(backend)
    out = np.empty(len(v), np.uint64)
    if len(v) and _gpu_keys(v, *v.shape, bits, tiny, code, out):
        raise RuntimeError(f"value_keys failed on {backend}")
    return out.view(np.int64)


_gpu_stats = _bind_optional("eml_gpu_wavefront_stats", [C.c_char_p, _u32_1d, size, u32_out], C.c_int)


def _gpu_forest(trees):
    if isinstance(trees, bytes):
        trees = [trees]
    trees = tuple(trees)
    if not trees or any(not isinstance(t, bytes) or not t for t in trees):
        raise ValueError("expected nonempty prefix byte strings")
    ends = np.cumsum([0] + [len(t) for t in trees], dtype=np.uint64)
    if ends[-1] > 0xffffffff:
        raise ValueError("prefix blob exceeds uint32 offsets")
    return b"".join(trees), ends.astype(np.uint32), len(trees)


def gpu_eval_dag_batch(trees, px, py=None, pz=None, backend="auto"):
    """Return (complex values, int8 phase, uint8 flags, stats) for a shared forest.

    Arrays have shape (outputs, points). Flag bits 0 and 1 denote a bad
    value and an ambiguous cut respectively. Phase 99 means unknown.
    """
    blobs, offsets, count = _gpu_forest(trees)
    x = np.require(px, np.complex128, ["C", "A"])
    y = x if py is None else np.require(py, np.complex128, ["C", "A"])
    z = None if pz is None else np.require(pz, np.complex128, ["C", "A"])
    if x.ndim != 1 or not len(x) or y.shape != x.shape or (z is not None and z.shape != x.shape):
        raise ValueError("expected equal-length nonempty probe vectors")
    shape = (count, len(x))
    vals = np.empty(shape, np.complex128)
    k = np.empty(shape, np.int8)
    flags = np.empty(shape, np.uint8)
    stats = np.empty(4, np.uint32)
    if _gpu_eval(blobs, offsets, count, x, y,
                 None if z is None else z.ctypes.data, len(x), _gpu_backend(backend),
                 vals.ravel(), k.ravel(), flags.ravel(), stats):
        raise ValueError(f"DAG evaluation failed on {backend}")
    gates, levels, width, used = map(int, stats)
    return vals, k, flags, dict(dag_gates=gates, wavefront_levels=levels, max_level_width=width,
                                avg_parallelism=gates/levels if levels else 0., backend_used=used)


def wavefront_stats(trees):
    """Return (gates, levels, widest level, average gates per level)."""
    stats = np.empty(3, np.uint32)
    if _gpu_stats(*_gpu_forest(trees), stats):
        raise ValueError("invalid DAG forest")
    gates, levels, width = map(int, stats)
    return gates, levels, width, gates / levels if levels else 0.


def gpu_join_frontier(left, right, bits=40, tiny=1e-12, backend="auto"):
    """Cartesian join returning (values[m,n,p], keys[m,n], valid[m,n])."""
    bits, tiny = _gpu_grid(bits, tiny)
    a, b = _gpu_rows(left), _gpu_rows(right)
    if a.shape[1] != b.shape[1]:
        raise ValueError("probe counts must match")
    code = _gpu_backend(backend)
    shape = len(a), len(b)
    vals = np.empty((*shape, a.shape[1]), np.complex128)
    keys = np.empty(shape, np.uint64)
    valid = np.empty(shape, np.uint8)
    if keys.size and _gpu_join(a, len(a), b, len(b), a.shape[1], bits, tiny, code,
                               vals.ravel(), keys.ravel(), valid.ravel()):
        raise RuntimeError(f"frontier join failed on {backend}")
    return vals, keys.view(np.int64), valid.view(bool)


_eval_n = _bind_optional("eml_gpu_eval_dagn_batch", [
    C.c_char_p, _u32_1d, size, size, complex2d_buf, size, C.c_uint8, complex1d_out,
], C.c_int)
_roll_n = _bind_optional("eml_gpu_rollout_dagn", [
    C.c_char_p, _u32_1d, size, size, complex2d_buf, C.c_void_p, size, size, size,
    C.c_uint8, complex1d_out,
], C.c_int)
_encode_n = _bind_optional("eml_dagn_encode", [
    C.c_char_p, _u32_1d, size, C.c_uint64, C.c_void_p, size,
], C.c_ssize_t)
_decode_n = _bind_optional("eml_dagn_decode", [C.c_char_p, size], C.c_int)
_common_n = _bind_optional("eml_commonalities_n", _common_input + [size, C.c_void_p, size], C.c_ssize_t)


def _sized_n(fn, *args):
    if fn is None:
        raise RuntimeError("rebuild eml-core-rs with cargo build --release")
    n = fn(*args, None, 0)
    if n < 0:
        raise ValueError("invalid TreeN forest or arity")
    buf = C.create_string_buffer(n)
    if fn(*args, buf, n) != n:
        raise RuntimeError("native output length changed")
    return buf.raw


def _n_index(v, maximum):
    from operator import index
    v = index(v)
    if not 0 <= v <= maximum:
        raise ValueError("integer outside supported range")
    return v


def eval_dagn_batch(trees, values, *, backend="auto"):
    """Evaluate a prefix forest. Both input [B,N] and output [B,M] are batch-major."""
    blobs, offsets, m = _gpu_forest(trees)
    data = np.require(values, np.complex128, ["C", "A"])
    if data.ndim != 2 or not len(data):
        raise ValueError("expected a nonempty batch with shape [B,N]")
    result = np.empty((len(data), m), np.complex128)
    if _eval_n(blobs, offsets, m, data.shape[1], data, len(data), _gpu_backend(backend), result.ravel()):
        raise ValueError("DAG evaluation failed")
    return result


_f32_vector = array(np.float32, 1, flags="C_CONTIGUOUS,ALIGNED")
_eval_real = _bind_optional("eml_gpu_eval_real_f32", [
    C.c_char_p, _u32_1d, size, size, _f32_vector, size, C.c_uint8, _f32_vector, _u32_1d,
], C.c_int)


def eval_dagn_real_f32(trees, values, *, backend="auto"):
    """Return batch-major real outputs and invalid-gate counts per row."""
    blobs, offsets, m = _gpu_forest(trees)
    x = np.require(values, np.float32, ["C", "A"])
    if x.ndim != 2 or not len(x):
        raise ValueError("expected a nonempty batch with shape [B,N]")
    if _eval_real is None:
        raise RuntimeError("rebuild eml-core-rs with cargo build --release")
    result = np.empty((len(x), m), np.float32)
    counts = np.empty(len(x), np.uint32)
    if _eval_real(blobs, offsets, m, x.shape[1], x.ravel(), len(x),
                  _gpu_backend(backend), result.ravel(), counts):
        raise ValueError("real DAG evaluation failed")
    return result, counts


def rollout_dagn(trees, initial_states, params=None, *, n_steps, record_stride=1, backend="auto"):
    """Simultaneous state updates; snapshots include step zero and the final step."""
    blobs, offsets, m = _gpu_forest(trees)
    state = np.require(initial_states, np.complex128, ["C", "A"])
    fixed = None if params is None else np.require(params, np.complex128, ["C", "A"])
    if state.ndim != 2 or not len(state) or state.shape[1] != m:
        raise ValueError("expected [batch, number of step functions] initial states")
    if fixed is not None and (fixed.ndim != 2 or len(fixed) != len(state)):
        raise ValueError("expected one parameter row per trajectory")
    n_steps = _n_index(n_steps, size(-1).value - 1)
    stride = _n_index(record_stride, size(-1).value)
    if not stride:
        raise ValueError("record_stride must be positive")
    out = np.empty((1 + (n_steps + stride - 1)//stride, *state.shape), np.complex128)
    if _roll_n(blobs, offsets, m, 0 if fixed is None else fixed.shape[1], state,
               None if fixed is None else fixed.ctypes.data, len(state), n_steps, stride,
               _gpu_backend(backend), out.ravel()):
        raise ValueError("DAG rollout failed")
    return out


def dagn_godel_encode(trees, num_vars=None):
    """Return an arity-preserving, canonical multi-root DAG integer."""
    arity = (1 << 64)-1 if num_vars is None else _n_index(num_vars, 1 << 32)
    return int.from_bytes(_sized_n(_encode_n, *_gpu_forest(trees), arity), "little")


def dagn_registers(code):
    """Validate the Gödel integer in Rust, then expose its canonical register program."""
    from operator import index
    code = index(code)
    if code <= 0:
        raise ValueError("invalid DAG integer")
    data = code.to_bytes((code.bit_length()+7)//8, "little")
    if _decode_n(data, len(data)):
        raise ValueError("invalid or noncanonical DAG integer")
    def integers():
        value = shift = 0
        for b in data[:-1]:
            value |= (b & 127) << shift
            if b < 128:
                yield value
                value = shift = 0
            else:
                shift += 7
    stream = integers()
    arity, count = next(stream), next(stream)
    return arity, [(next(stream), next(stream)) for _ in range(count)], list(stream)


def dagn_godel_decode(code):
    """Return canonical macro-expanded prefix trees in output order."""
    arity, gates, roots = dagn_registers(code)
    result = []
    for root in roots:
        buf = bytearray()
        stack = [root]
        while stack:
            r = stack.pop()
            if r > arity:
                l, right = gates[r-arity-1]
                buf.append(255)
                stack.extend((right, l))
            elif r < 4:
                buf.append(r)
            else:
                buf.append(254)
                i = r-1
                while i >= 128:
                    buf.append((i & 127) | 128)
                    i >>= 7
                buf.append(i)
        result.append(bytes(buf))
    return result


def analyze_commonalities_n(model_tree_bytes_list, *, top_k=25):
    """Mine exact sub-DAGs and positional-hole motifs in arbitrary-arity models."""
    import json
    trees, ids = [], []
    for m, group in enumerate(model_tree_bytes_list):
        group = (group,) if isinstance(group, bytes) else tuple(group)
        if not group:
            raise ValueError("model has no trees")
        trees.extend(group)
        ids.extend([m]*len(group))
    blobs, offsets, count = _gpu_forest(trees)
    return json.loads(_sized_n(_common_n, blobs, offsets, np.asarray(ids, np.uint32),
                               count, ids[-1]+1, _n_index(top_k, size(-1).value)))


# ---- Multiplication-Free Continuous Transformer, JEPA & RTX Suite ----------

_f64_1d_in = array(np.float64, 1, flags="C_CONTIGUOUS,ALIGNED")
_f64_1d_out = array(np.float64, 1, flags="C_CONTIGUOUS,ALIGNED,WRITEABLE")

_cont_tf = _bind_optional("eml_continuous_transformer_eval", [
    size, _f64_1d_in, size, C.c_uint8, _f64_1d_out,
], C.c_int)
_cont_jepa = _bind_optional("eml_continuous_jepa_eval", [
    size, _f64_1d_in, size, C.c_uint8, _f64_1d_out,
], C.c_int)
_cont_jepa_ro = _bind_optional("eml_continuous_jepa_rollout", [
    size, _f64_1d_in, _f64_1d_in, size, size, size, C.c_uint8, _f64_1d_out,
], C.c_int)
_cont_rtx = _bind_optional("eml_continuous_rtx_render", [
    size, _f64_1d_in, size, C.c_uint8, _f64_1d_out,
], C.c_int)
_cont_suite = _bind_optional("eml_continuous_suite_json", [
    size, size, size, C.c_void_p, size,
], C.c_ssize_t)


def continuous_suite_info(n_streams: int = 3, latent_dim: int = 4, n_spheres: int = 3) -> dict:
    """Return circuit, wavefront, Gödel hex, GPU, and commonality metadata for the 3 continuous models."""
    import json
    if _cont_suite is None:
        raise RuntimeError("rebuild eml-core-rs with cargo build --release")
    ns, ld, sp = int(n_streams), int(latent_dim), int(n_spheres)
    need = _cont_suite(ns, ld, sp, None, 0)
    if need < 0:
        raise ValueError("invalid continuous suite parameters (require n_streams>=1, latent_dim>=2, n_spheres>=1)")
    buf = C.create_string_buffer(need)
    if _cont_suite(ns, ld, sp, buf, need) != need:
        raise RuntimeError("native continuous_suite_info length changed")
    return json.loads(buf.raw.decode())


def continuous_transformer_eval(inputs, *, n_streams: int, backend: str = "auto") -> np.ndarray:
    """Evaluate continuous-domain multiplication-free EML Transformer over continuous Gaussian-linear streams.

    ``inputs`` has shape ``(batch, 2 + 5 * n_streams)`` float64:
    ``[tau_q, lam_q, (mu_m, lam_m, log_bias_m, v_{m,0}, v_{m,1}) * n_streams]``.
    Returns ``(batch, 2 + n_streams)`` float64: ``[attended_value, log_Z, w_0, ..., w_{M-1}]``.
    """
    if _cont_tf is None:
        raise RuntimeError("rebuild eml-core-rs with cargo build --release")
    ns = int(n_streams)
    arr = np.require(inputs, np.float64, ["C", "A"])
    if arr.ndim == 1:
        arr = arr[None, :]
    expected_cols = 2 + 5 * ns
    if ns < 1 or arr.ndim != 2 or len(arr) == 0 or arr.shape[1] != expected_cols:
        raise ValueError(f"expected shape (batch, {expected_cols}) for n_streams={ns}")
    out = np.empty((len(arr), 2 + ns), np.float64)
    rc = _cont_tf(ns, arr.ravel(), len(arr), _gpu_backend(backend), out.ravel())
    if rc != 0:
        raise RuntimeError(f"eml_continuous_transformer_eval failed (rc={rc}) on {backend}")
    return out


def continuous_jepa_eval(inputs, *, latent_dim: int, backend: str = "auto") -> np.ndarray:
    """Evaluate continuous-time Laplace-encoded multiplication-free EML JEPA + Itakura-Saito Bregman energy.

    ``inputs`` has shape ``(batch, 3 * latent_dim + 3)`` float64:
    ``[ctx_amp_0..D-1, ctx_rate_0..D-1, target_z_0..D-1, laplace_s, horizon_delta, action_u]``.
    Returns ``(batch, 2 + latent_dim)`` float64: ``[total_energy, bregman_loss, z_pred_0..D-1]``.
    """
    if _cont_jepa is None:
        raise RuntimeError("rebuild eml-core-rs with cargo build --release")
    ld = int(latent_dim)
    arr = np.require(inputs, np.float64, ["C", "A"])
    if arr.ndim == 1:
        arr = arr[None, :]
    expected_cols = 3 * ld + 3
    if ld < 2 or arr.ndim != 2 or len(arr) == 0 or arr.shape[1] != expected_cols:
        raise ValueError(f"expected shape (batch, {expected_cols}) for latent_dim={ld}")
    out = np.empty((len(arr), 2 + ld), np.float64)
    rc = _cont_jepa(ld, arr.ravel(), len(arr), _gpu_backend(backend), out.ravel())
    if rc != 0:
        raise RuntimeError(f"eml_continuous_jepa_eval failed (rc={rc}) on {backend}")
    return out


def continuous_jepa_rollout(
    init_states,
    params,
    *,
    n_steps: int,
    record_stride: int = 1,
    backend: str = "auto",
) -> np.ndarray:
    """Roll out the multiplication-free continuous EML JEPA world-model predictor on GPU/CPU.

    ``init_states`` has shape ``(batch, latent_dim)``; ``params`` has shape ``(batch, 2)`` ``[horizon_delta, action_u]``.
    Returns ``(1 + ceil(n_steps / record_stride), batch, latent_dim)`` float64 trajectory snapshots.
    """
    if _cont_jepa_ro is None:
        raise RuntimeError("rebuild eml-core-rs with cargo build --release")
    st = np.require(init_states, np.float64, ["C", "A"])
    pr = np.require(params, np.float64, ["C", "A"])
    if st.ndim != 2 or len(st) == 0 or st.shape[1] < 2:
        raise ValueError("init_states must have shape (batch, latent_dim >= 2)")
    if pr.ndim != 2 or pr.shape != (len(st), 2):
        raise ValueError("params must have shape (batch, 2) [horizon_delta, action_u]")
    steps = int(n_steps)
    stride = int(record_stride)
    if steps < 0 or stride <= 0:
        raise ValueError("require n_steps >= 0 and record_stride >= 1")
    snaps = 1 + (steps + stride - 1) // stride if steps > 0 else 1
    out = np.empty((snaps, len(st), st.shape[1]), np.float64)
    rc = _cont_jepa_ro(
        st.shape[1], st.ravel(), pr.ravel(), len(st), steps, stride, _gpu_backend(backend), out.ravel()
    )
    if rc != 0:
        raise RuntimeError(f"eml_continuous_jepa_rollout failed (rc={rc}) on {backend}")
    return out


def continuous_rtx_render(inputs, *, n_spheres: int, backend: str = "auto") -> np.ndarray:
    """Render continuous 3D rays through continuous 3D Gaussian radiance spheres via pure EML gates (0 multiplications).

    ``inputs`` has shape ``(batch, 9 + 8 * n_spheres)`` float64:
    ``[ox, oy, oz, dx, dy, dz, lx, ly, lz, (cx, cy, cz, log_sharp, log_dens, r, g, b) * n_spheres]``.
    Returns ``(batch, 4)`` float64: ``[hdr_R, hdr_G, hdr_B, transmittance]``.
    """
    if _cont_rtx is None:
        raise RuntimeError("rebuild eml-core-rs with cargo build --release")
    sp = int(n_spheres)
    arr = np.require(inputs, np.float64, ["C", "A"])
    if arr.ndim == 1:
        arr = arr[None, :]
    expected_cols = 9 + 8 * sp
    if sp < 1 or arr.ndim != 2 or len(arr) == 0 or arr.shape[1] != expected_cols:
        raise ValueError(f"expected shape (batch, {expected_cols}) for n_spheres={sp}")
    out = np.empty((len(arr), 4), np.float64)
    rc = _cont_rtx(sp, arr.ravel(), len(arr), _gpu_backend(backend), out.ravel())
    if rc != 0:
        raise RuntimeError(f"eml_continuous_rtx_render failed (rc={rc}) on {backend}")
    return out


# ---- Pure-EML Autodiff, Causal EML-LM, Hardware Stress & Tiled RTX ---------

_cont_grad = _bind_optional("eml_continuous_eval_and_grad", [
    C.c_uint8, size, size, size, _f64_1d_in, _f64_1d_in, size, _f64_1d_out, _f64_1d_out,
], C.c_int)
_cont_lm_info = _bind_optional("eml_continuous_causal_lm_info_json", [
    size, size, size, C.c_void_p, size,
], C.c_ssize_t)
_cont_hw = _bind_optional("eml_continuous_hardware_eval", [
    C.c_uint8, size, size, size, _f64_1d_in, size, C.c_uint8, C.c_double, C.c_uint64, _f64_1d_out, _f64_1d_out,
], C.c_int)
_cont_rtx_tiled = _bind_optional("eml_continuous_rtx_tiled_render", [
    size, size, C.c_double, _f64_1d_in, _f64_1d_in, _f64_1d_in, size, size, C.c_uint8, _f64_1d_out, _f64_1d_out,
], C.c_int)

_cont_rtx_adaptive = _bind_optional("eml_continuous_rtx_adaptive_render", [
    size, size, C.c_double, _f64_1d_in, _f64_1d_in, _f64_1d_in, size, C.c_double, C.c_uint8, _f64_1d_out, _f64_1d_out,
], C.c_int)

_MODEL_KINDS = {"transformer": 0, "jepa": 1, "rtx": 2, "causal_lm": 3}
_HW_MODES = {"fp64": 0, "fp32_sfu": 1, "lns_q8": 2, "analog_bjt": 3, "fxp_q16": 4}


def continuous_causal_lm_info(n_ctx: int, d_model: int, vocab: int) -> dict:
    """Return compiled pure-EML circuit metadata for Causal Continuous Wavepacket EML-LM."""
    import json
    if _cont_lm_info is None:
        raise RuntimeError("rebuild eml-core-rs with cargo build --release")
    need = _cont_lm_info(int(n_ctx), int(d_model), int(vocab), None, 0)
    if need < 0:
        raise ValueError("invalid causal EML-LM dimensions")
    buf = C.create_string_buffer(need)
    if _cont_lm_info(int(n_ctx), int(d_model), int(vocab), buf, need) != need:
        raise RuntimeError("native continuous_causal_lm_info length changed")
    return json.loads(buf.raw.decode())


def _model_dims(model: str, p0: int, p1: int = 0, p2: int = 0) -> tuple[int, int, int]:
    if model == "transformer":
        return 0, 2 + 5 * p0, 2 + p0
    if model == "jepa":
        return 1, 3 * p0 + 3, 2 + p0
    if model == "rtx":
        return 2, 9 + 8 * p0, 4
    if model == "causal_lm":
        return 3, 1 + p0 * (2 + p1) + p2 * (2 * p1 + 1), p2 + 1
    raise ValueError(f"unknown model {model!r}")


def continuous_eval_and_grad(inputs, seeds, *, model: str, p0: int, p1: int = 0, p2: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Evaluate forward outputs and 100% multiplication-free pure-EML reverse-mode gradients."""
    if _cont_grad is None:
        raise RuntimeError("rebuild eml-core-rs with cargo build --release")
    kind, nv, no = _model_dims(model, int(p0), int(p1), int(p2))
    arr = np.require(inputs, np.float64, ["C", "A"])
    sd = np.require(seeds, np.float64, ["C", "A"])
    if arr.ndim == 1:
        arr = arr[None, :]
    if sd.ndim == 1:
        sd = sd[None, :]
    if arr.shape[1] != nv or sd.shape != (len(arr), no):
        raise ValueError(f"expected inputs (B, {nv}) and seeds (B, {no})")
    out = np.empty((len(arr), no), np.float64)
    gr = np.empty((len(arr), nv), np.float64)
    rc = _cont_grad(kind, int(p0), int(p1), int(p2), arr.ravel(), sd.ravel(), len(arr), out.ravel(), gr.ravel())
    if rc != 0:
        raise RuntimeError(f"eml_continuous_eval_and_grad failed (rc={rc})")
    return out, gr


def continuous_hardware_eval(
    inputs,
    *,
    model: str,
    p0: int,
    p1: int = 0,
    p2: int = 0,
    hw_mode: str = "fp64",
    hw_param: float = 0.0,
    hw_seed: int = 1,
) -> tuple[np.ndarray, dict]:
    """Evaluate any continuous model under fp64, fp32_sfu, lns_q8, analog_bjt, or fxp_q16 hardware simulation."""
    if _cont_hw is None:
        raise RuntimeError("rebuild eml-core-rs with cargo build --release")
    kind, nv, no = _model_dims(model, int(p0), int(p1), int(p2))
    if hw_mode not in _HW_MODES:
        raise ValueError(f"unknown hw_mode {hw_mode!r}")
    arr = np.require(inputs, np.float64, ["C", "A"])
    if arr.ndim == 1:
        arr = arr[None, :]
    if arr.shape[1] != nv:
        raise ValueError(f"expected inputs (B, {nv})")
    out = np.empty((len(arr), no), np.float64)
    diag = np.zeros(4, np.float64)
    rc = _cont_hw(
        kind, int(p0), int(p1), int(p2), arr.ravel(), len(arr),
        _HW_MODES[hw_mode], float(hw_param), int(hw_seed), out.ravel(), diag,
    )
    if rc != 0:
        raise RuntimeError(f"eml_continuous_hardware_eval failed (rc={rc})")
    info = {
        "min_ln_arg": float(diag[0]),
        "max_exp_arg": float(diag[1]),
        "pole_violations": int(round(diag[2])),
        "nonfinite_outputs": int(round(diag[3])),
    }
    return out, info


def continuous_rtx_tiled_render(
    spheres,
    *,
    width: int = 256,
    height: int = 256,
    fov: float = 0.58,
    cam_pos=(0.0, 0.0, -3.2),
    light_dir=(0.55, 0.70, -0.65),
    top_k: int = 6,
    precision_mode: str = "gpu_fp64",
    adaptive_tolerance: float | None = None,
) -> tuple[np.ndarray, dict]:
    """Render fixed top_k by default. For 32 spheres, adaptive_tolerance
    overrides top_k with the smallest of 5, 12, 32 whose discarded
    candidates sum to at most this optical depth after visibility filtering.
    This is not a guarantee on pixel error. Adaptive gate counts are means.
    """
    if _cont_rtx_tiled is None:
        raise RuntimeError("rebuild eml-core-rs with cargo build --release")
    modes = {"gpu_fp64": 0, "fp32_sfu": 1, "cpu_fp64": 2, "gpu_fp32_sfu": 3}
    if precision_mode not in modes:
        raise ValueError(f"unknown precision_mode {precision_mode!r}")
    sp = np.require(spheres, np.float64, ["C", "A"])
    if sp.ndim != 2 or sp.shape[1] != 8:
        raise ValueError("spheres must have shape (n_spheres, 8)")
    cp = np.require(cam_pos, np.float64, ["C", "A"]).ravel()
    ld = np.require(light_dir, np.float64, ["C", "A"]).ravel()
    if cp.size != 3 or ld.size != 3:
        raise ValueError("cam_pos and light_dir require three components")
    adaptive = adaptive_tolerance is not None
    render = _cont_rtx_tiled
    if adaptive:
        if len(sp) != 32 or not np.isfinite(adaptive_tolerance) or adaptive_tolerance < 0:
            raise ValueError("adaptive rendering requires 32 spheres and finite nonnegative tolerance")
        if _cont_rtx_adaptive is None:
            raise RuntimeError("rebuild eml-core-rs with cargo build --release --lib")
        render = _cont_rtx_adaptive
    ld = ld / np.linalg.norm(ld)
    rgba = np.empty((int(height), int(width), 4), np.float64)
    st = np.zeros(7 if adaptive else 4, np.float64)
    rc = render(
        int(width), int(height), float(fov), cp, ld, sp.ravel(),
        len(sp), float(adaptive_tolerance) if adaptive else int(top_k), modes[precision_mode], rgba.ravel(), st,
    )
    if rc != 0:
        raise RuntimeError(f"eml_continuous_rtx_tiled_render failed (rc={rc})")
    stats = {
        "culled_ratio": float(st[0]),
        "avg_active_spheres_per_ray": float(st[1]),
        "elapsed_ms": float(st[2]),
        "active_dag_gates": float(st[3]) if adaptive else int(round(st[3])),
    }
    if adaptive:
        stats["rays_by_k"] = dict(zip((5, 12, 32), map(int, st[4:])))
        stats["mean_k"] = 32 / stats["culled_ratio"]
    return rgba, stats

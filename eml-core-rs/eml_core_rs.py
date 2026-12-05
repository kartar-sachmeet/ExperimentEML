"""NumPy/ctypes bridge to the release build. Features are feature-major."""
import ctypes as C
from pathlib import Path
import numpy as np

lib = C.CDLL(str(Path(__file__).parent / "target/release/libeml_core.so"))
size = C.c_size_t
array = np.ctypeslib.ndpointer
complex_buf = array(np.complex128, 1, flags="C_CONTIGUOUS,ALIGNED")
keys_buf = array(np.uint64, 2, flags="C_CONTIGUOUS,ALIGNED,WRITEABLE")
doubles = array(np.float64, flags="C_CONTIGUOUS,ALIGNED")
lib.eml_join.argtypes = [complex_buf, size, complex_buf, size, keys_buf, size, C.c_uint8]
lib.eml_join.restype = C.c_ssize_t
lib.eml_flip.argtypes = [C.c_uint8, size, size, array(np.uintp, 1, flags="C_CONTIGUOUS"),
                         array(np.int8, 3, flags="C_CONTIGUOUS")]
lib.eml_flip.restype = C.c_int
lib.eml_eval_alpha_batch.argtypes = [array(np.uint8, 2, flags="C_CONTIGUOUS"), size,
                                      doubles, doubles, doubles, C.c_double, size, size, doubles]
lib.eml_eval_alpha_batch.restype = C.c_int


def join(left, right, threads=8, *, raw=False):
    a, b = [np.require(v, np.complex128, ["C", "A"]) for v in (left, right)]
    if a.ndim != 1 or b.ndim != 1 or threads < 1:
        raise ValueError("Expected two frontier vectors and positive worker count")
    out = np.empty((len(a)*len(b), 2), np.uint64)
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
        splits = [join(levels[i], levels[size_index-1-i], threads, raw=True)
                  for i in range(size_index)]
        raw = np.concatenate(splits)
        values = raw.view(np.complex128).ravel()
        values = values[np.isfinite(values)]
        bits = values.view(np.uint64).reshape(-1, 2).copy()
        bits[values.view(np.float64).reshape(-1, 2) == 0] = 0
        bits &= np.uint64(0xffffffffffff0000)
        _, indices = np.unique(bits, axis=0, return_index=True)
        levels.append(values[indices])
    return levels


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
    if (raw.ndim != 2 or raw.shape[1] != 15 or raw.dtype.kind not in "ui"
            or raw.min(initial=0) < 0 or raw.max(initial=0) > 255 or threads < 1):
        raise ValueError("Expected integer RPN rows of width 15")
    codes = np.ascontiguousarray(raw, dtype=np.uint8)
    x, y, c = [np.require(v, np.float64, ["C", "A"]) for v in (features, returns, costs)]
    if y.size < 2 or y.ndim != 1 or x.shape != (7, y.size) or c.shape != y.shape:
        raise ValueError("Expected 7 feature rows and aligned return/cost vectors")
    out = np.empty((len(codes), 2))
    status = lib.eml_eval_alpha_batch(codes, len(codes), x, y, c, c[-1] if exit_cost is None else exit_cost, len(y), threads, out)
    if status:
        raise ValueError(f"Invalid formula or data (Rust status {status})")
    return out


if __name__ == "__main__":
    assert len(join([0], [-1, -1, 0])) == 1
    assert flip(True, 10000)[2] > 0
    formula = [[0]+[255]*14]
    np.testing.assert_allclose(batch(formula, np.ones((7, 3)), [1, 2, 3], [0]*3), [[2, 0]])

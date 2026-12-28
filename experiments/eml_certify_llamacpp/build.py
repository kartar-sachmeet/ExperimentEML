"""Build the pinned upstream ggml and the C harness. Usage: build.py [native|scalar|debug|all]

native : shared, Release, -march=native, as llama.cpp builds it      -> /tmp/llamacpp_build
scalar : static, Release, baseline x86-64 (no AVX/FMA/F16C)          -> /tmp/llamacpp_build/variant_scalar
debug  : static, Debug, -march=native, so upstream assert()s are on  -> /tmp/llamacpp_build/variant_debug
"""
import os
import subprocess
import sys
from pathlib import Path

SHA = "b95d4dc4cb72b8a12559b8a853e03345957bcd19"
SRC = Path(os.environ.get("LLAMACPP_AUDIT_SRC", "/tmp/llamacpp_audit"))
BUILD = Path(os.environ.get("LLAMACPP_AUDIT_BUILD", "/tmp/llamacpp_build"))
HERE = Path(__file__).resolve().parent
NOSIMD = [f"-DGGML_{f}=OFF" for f in ("NATIVE", "SSE42", "AVX", "AVX2", "BMI2", "FMA", "F16C")]
STATIC = ["-DBUILD_SHARED_LIBS=OFF", "-DCMAKE_POSITION_INDEPENDENT_CODE=ON", "-DGGML_OPENMP=OFF"]
VARIANTS = {
    "native": (BUILD, ["-DBUILD_SHARED_LIBS=ON", "-DCMAKE_BUILD_TYPE=Release"]),
    "scalar": (BUILD / "variant_scalar", STATIC + NOSIMD + ["-DCMAKE_BUILD_TYPE=Release"]),
    "debug": (BUILD / "variant_debug", STATIC + ["-DCMAKE_BUILD_TYPE=Debug"]),
}


def _run(cmd):
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"{cmd}\n{p.stdout[-3000:]}\n{p.stderr[-3000:]}")
    return p.stdout


def ensure_source():
    """Use the existing checkout, or fetch only ggml/ at the pinned commit. Fails if it is not the pinned, clean tree."""
    if not (SRC / "ggml" / "src").exists():
        SRC.mkdir(parents=True, exist_ok=True)
        _run(["git", "-C", SRC, "init", "-q"])
        _run(["git", "-C", SRC, "sparse-checkout", "set", "ggml"])
        _run(["git", "-C", SRC, "fetch", "-q", "--depth", "1", "--filter=blob:none",
              "https://github.com/ggml-org/llama.cpp", SHA])
        _run(["git", "-C", SRC, "checkout", "-q", SHA])
    check_source()


def check_source():
    head = _run(["git", "-C", SRC, "rev-parse", "HEAD"]).strip()
    dirty = _run(["git", "-C", SRC, "status", "--porcelain", "--", "ggml"]).strip()
    if head != SHA or dirty:
        raise RuntimeError(f"{SRC} is not a clean checkout of {SHA}: HEAD={head} dirty={dirty!r}")


def lib_path(variant="native"):
    return VARIANTS[variant][0] / "libaudit_harness.so"


def build(variant="native", force=False):
    so = lib_path(variant)
    if so.exists() and not force and so.stat().st_mtime > (HERE / "harness.cpp").stat().st_mtime:
        return so
    ensure_source()
    d, flags = VARIANTS[variant]
    d.mkdir(parents=True, exist_ok=True)
    _run(["cmake", "-S", HERE / "build_wrap", "-B", d, f"-DGGML_SRC={SRC / 'ggml'}",
          f"-DHARNESS={HERE / 'harness.cpp'}", *flags])
    _run(["cmake", "--build", d, "-j", str(min(8, os.cpu_count() or 4))])
    so.touch()
    return so


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    for v in VARIANTS if which == "all" else [which]:
        print(v, build(v, force=True))

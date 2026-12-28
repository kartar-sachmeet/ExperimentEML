"""Compile a few literal vLLM CUDA kernels for the CPU, without importing torch."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "cuda_host")]
import build  # noqa: E402
import upstream  # noqa: E402

PRELUDE = """
using bf16 = c10::BFloat16; using fp16 = c10::Half; using e4m3 = c10::Float8_e4m3fn;
using namespace vllm;
"""


def kernels(names, glue):
    lib = build.compile_library(build.source(("base", *names), PRELUDE + 'extern "C" {\n' + glue + "\n}"),
                                "-O0", "-ffp-contract=off", "-mf16c")
    return lib


def finish(reproduced, text):
    print(text)
    print("REPRODUCED" if reproduced else "NOT REPRODUCED")
    raise SystemExit(0 if reproduced else 1)

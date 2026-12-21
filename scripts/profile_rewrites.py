"""Run with python -m scripts.profile_rewrites. Uses the compiler regression fixtures."""

import hashlib
import json
import platform
import runpy
from dataclasses import asdict
from pathlib import Path
from statistics import median

import numpy as np

from eml.compiler_pipeline import compile_and_mine_suite
from eml.hardware_feedback import ProfileBatch

ROOT = Path(__file__).resolve().parents[1]


def main():
    suite = runpy.run_path(str(ROOT / "tests/test_compiler_pipeline.py"))[
        "profile_workload"
    ]()
    rows = []
    for backend in ("cpu_soa", "vulkan"):
        for n in (7, 1024):
            x = np.linspace(0.2, 0.4, n)
            profile = ProfileBatch(x, x + 0.35, x + 0.94, backend=backend)
            for label, programs in [
                ("joint", suite),
                ("add", suite[7:8]),
                ("nested", suite[-1:]),
            ]:
                result = compile_and_mine_suite(
                    programs, verified_rewrites=True, profile=profile
                )
                audit = result["rewrite_audit"]
                m = audit.measurement
                gates = result["schedule"].total_dag_gates
                assert result["commonalities"].overall.joint_dag_size == gates
                assert gates == (m.candidate_gates if m.accepted else m.baseline_gates)
                rows.append(
                    dict(
                        workload=label,
                        selected_gates=gates,
                        baseline_us=median(m.baseline_ns) / 1000,
                        candidate_us=median(m.candidate_ns) / 1000,
                        **asdict(m),
                    )
                )
    library = ROOT / "eml-core-rs/target/release/libeml_core.so"
    print(
        json.dumps(
            {
                "platform": platform.platform(),
                "native_sha256": hashlib.sha256(library.read_bytes()).hexdigest(),
                "lean_source_sha256": audit.source_sha256,
                "rows": rows,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

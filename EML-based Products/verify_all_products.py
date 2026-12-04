"""Master end-to-end verification runner for all 5 EML-based Products."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

PROD_DIR = Path(__file__).resolve().parent


def _run(cmd: list[str], label: str) -> None:
    print(f"--- [{label}] ---", flush=True)
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr)
        raise SystemExit(f"FAILED: {label} (exit {proc.returncode})")
    # Print concise last 3 non-empty lines
    lines = [ln for ln in proc.stdout.strip().splitlines() if ln.strip()]
    for ln in lines[-3:]:
        print(" ", ln)


def main() -> None:
    py = sys.executable

    # 1. eml-integrators (Python + Arb + C99)
    _run([py, str(PROD_DIR / "eml-integrators" / "benchmark_real_world.py")], "Product 1: eml-integrators (Python/Arb)")
    with tempfile.TemporaryDirectory() as td:
        exe = Path(td) / "test_int"
        src = Path(td) / "test_int.c"
        src.write_text(
            f'#include <math.h>\n#include "{PROD_DIR / "eml-integrators" / "eml_integrators.h"}"\n'
            'static void g(const double *q, double *out, size_t n, void *c){(void)c; for(size_t i=0;i<n;++i) out[i]=q[i];}\n'
            'int main(void){double q[2]={1,0},p[2]={0,1},b[2];'
            'for(int k=0;k<500;++k) eml_symplectic_step(q,p,b,2,0.05,1.0,g,0,&EML_SCHEME_RKN_4S);'
            'return fabs(0.5*(q[0]*q[0]+q[1]*q[1]+p[0]*p[0]+p[1]*p[1])-1.0)<1e-8?0:1;}\n'
        )
        _run(["gcc", "-O2", "-std=c99", str(src), "-lm", "-o", str(exe)], "Product 1: eml-integrators C99 compile")
        _run([str(exe)], "Product 1: eml-integrators C99 run")

    # 2. eml-fast-bilinear (11 kernels: Python FHE/block + RTL area + pytest + C99 90k checks)
    _run([py, str(PROD_DIR / "eml-fast-bilinear" / "benchmark_fhe_and_block.py")], "Product 2: eml-fast-bilinear (11 Kernels FHE/Block)")
    _run([py, str(PROD_DIR / "eml-fast-bilinear" / "rtl_area_report.py")], "Product 2: RTL DSP48/R1CS Area Report")
    _run([py, "-m", "pytest", "-q", str(PROD_DIR / "eml-fast-bilinear" / "test_eml_fast_bilinear.py")], "Product 2: pytest suite")

    # 3. eml-certify (256-bit Arb DualArb continuum verifier + synthesizer + adversarial pytest)
    _run([py, str(PROD_DIR / "eml-certify" / "eml_certify.py"), "builtin"], "Product 3: eml-certify (8 Kernels Arb 256b)")
    _run([py, "-m", "pytest", "-q", str(PROD_DIR / "eml-certify" / "test_eml_certify.py")], "Product 3: pytest adversarial suite")
    rep3 = json.loads((PROD_DIR / "eml-certify" / "certification_report.json").read_text())
    assert rep3["all_passed"], "Not all eml-certify kernels passed!"

    # 4. eml-qec-scheduler (Clifford + Stim + PyMatching)
    _run([py, str(PROD_DIR / "eml-qec-scheduler" / "qec_scheduler.py")], "Product 4: eml-qec-scheduler (Stim/PyMatching)")

    # 5. eml-quantum-circuits (OpenQASM 3.0 + Arb)
    _run([py, str(PROD_DIR / "eml-quantum-circuits" / "export_qpu_circuits.py")], "Product 5: eml-quantum-circuits (Arb/QASM3)")
    qasm_files = list((PROD_DIR / "eml-quantum-circuits" / "openqasm3").glob("*.qasm"))
    assert len(qasm_files) >= 5, f"Expected >=5 QASM files, got {len(qasm_files)}"

    print("\nALL 5 EML-BASED PRODUCTS VERIFIED SUCCESSFULLY.")


if __name__ == "__main__":
    main()

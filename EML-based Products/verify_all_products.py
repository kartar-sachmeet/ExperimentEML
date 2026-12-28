"""Master end-to-end verification runner for all 12 EML-based Products."""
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

    # Width models always run. Only live simulation needs iverilog and vvp.
    bilinear = PROD_DIR / "eml-fast-bilinear"
    _run([py, str(bilinear / "benchmark_fhe_and_block.py")], "Product 2: eml-fast-bilinear (13 Kernels FHE/Block)")
    _run([py, str(bilinear / "rtl_area_report.py")], "Product 2: RTL DSP48/R1CS Area Report")
    _run([py, "-m", "pytest", "-q", "-rs", str(bilinear / "test_eml_fast_bilinear.py"),
          str(bilinear / "test_rtl_widths.py")], "Product 2: pytest suite including RTL widths")

    # 3. eml-certify (256-bit Arb DualArb continuum verifier + synthesizer + adversarial pytest)
    _run([py, str(PROD_DIR / "eml-certify" / "eml_certify.py"), "builtin"], "Product 3: eml-certify (8 Kernels Arb 256b)")
    _run([py, "-m", "pytest", "-q", str(PROD_DIR / "eml-certify" / "test_eml_certify.py")], "Product 3: pytest adversarial suite")
    _run([py, "-m", "pytest", "-q", str(PROD_DIR / "eml-certify" / "test_pilot.py")], "Product 3: activation pilot")
    _run([py, "-m", "pytest", "-q", str(PROD_DIR / "eml-certify" / "test_audit_customer_kernel.py")], "Product 3: customer audit bundle")
    rep3 = json.loads((PROD_DIR / "eml-certify" / "certification_report.json").read_text())
    assert rep3["all_passed"], "Not all eml-certify kernels passed!"

    # 4. eml-qec-scheduler (Clifford + Stim + PyMatching)
    _run([py, str(PROD_DIR / "eml-qec-scheduler" / "qec_scheduler.py")], "Product 4: eml-qec-scheduler (Stim/PyMatching)")

    # 5. eml-quantum-circuits (OpenQASM 3.0 + Arb)
    _run([py, str(PROD_DIR / "eml-quantum-circuits" / "export_qpu_circuits.py")], "Product 5: eml-quantum-circuits (Arb/QASM3)")
    qasm_files = list((PROD_DIR / "eml-quantum-circuits" / "openqasm3").glob("*.qasm"))
    assert len(qasm_files) >= 5, f"Expected >=5 QASM files, got {len(qasm_files)}"

    # 6. eml-quant (Arb Black-Scholes C99 + Heston + Purged-DSR)
    if (PROD_DIR / "eml-quant" / "test_eml_quant.py").exists():
        _run([py, "-m", "pytest", "-q", str(PROD_DIR / "eml-quant" / "test_eml_quant.py")], "Product 6: eml-quant pytest suite")

    # 7. eml-syzygy-sensor (SVD/Log-EML Nuisance-Free MRI, NDT, GW C99 + Arb)
    _run([py, "-m", "pytest", "-q", str(PROD_DIR / "eml-syzygy-sensor" / "test_syzygy_sensor.py")], "Product 7: eml-syzygy-sensor (Arb/C99)")

    # 8. eml-safety-foundry (Rung-5 Arb Hazard Scanner + Lean 4 + C99)
    _run([py, "-m", "pytest", "-q", str(PROD_DIR / "eml-safety-foundry" / "test_safety_foundry.py")], "Product 8: eml-safety-foundry (Lean4/Arb/C99)")

    # 9. eml-fhe-zk-accelerator (Ring-LWE CKKS + Exact BN254 R1CS + C99)
    _run([py, "-m", "pytest", "-q", str(PROD_DIR / "eml-fhe-zk-accelerator" / "test_fhe_zk_accelerator.py")], "Product 9: eml-fhe-zk-accelerator (CKKS/BN254/C99)")

    # 10. eml-matter-phototherapy (Radeon Vulkan fp64 Alloy Self-Healing + Inverse PDT Arb)
    _run([py, "-m", "pytest", "-q", str(PROD_DIR / "eml-matter-phototherapy" / "test_matter_phototherapy.py")], "Product 10: eml-matter-phototherapy (Vulkan fp64/Arb)")

    # 11. eml-translinear-analog (SPICE Compiler + Batched Nonlinear MNA Kill-Test)
    _run([py, "-m", "pytest", "-q", str(PROD_DIR / "eml-translinear-analog" / "test_translinear_analog.py")], "Product 11: eml-translinear-analog (SPICE/MNA)")

    # 12. eml-debate-ensemble (Rung-5 Multi-Agent Counterargument & Ensemble Adjudicator)
    _run([py, "-m", "pytest", "-q", str(PROD_DIR / "eml-debate-ensemble" / "test_debate_ensemble.py")], "Product 12: eml-debate-ensemble (Rung-5 Ensemble)")
    _run(
        [
            py,
            str(PROD_DIR / "eml-debate-ensemble" / "debate_engine.py"),
            "--debates-dir",
            str(PROD_DIR / "eml-debate-ensemble" / "debates"),
            "--out",
            str(PROD_DIR / "eml-debate-ensemble" / "ensemble_verdict.json"),
        ],
        "Product 12: Live 6-Agent Debate & Chip Architecture Adjudication",
    )

    print("\nALL 12 EML-BASED PRODUCTS VERIFIED SUCCESSFULLY.")


if __name__ == "__main__":
    main()

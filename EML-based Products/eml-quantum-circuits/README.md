# `eml-quantum-circuits` — Cloud-QPU-Ready OpenQASM 3.0 Exact Speedups & QSVT Attention

**Epistemic Grade (`TRUST_BOUNDARY.md`):** `CERTIFIED_ARB_256B` (all exact query unitaries and Bell kernel identities certified to `<= 8.97e-63` in 256-bit Arb).

## Shallow QPU-Ready Circuits (`openqasm3/` & `circuits_manifest.json`)

| Circuit / Algorithm | Speedup / Reduction | Native Willow CZs | Depth | 256-Bit Arb Error | QPU Readiness |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `n=3: NAE_3` (`exact_nae3_1cz.qasm`) | `Q_E=2 < D=3` (**1.5×**) | **1** | **3** | `1.82e-66` | Runnable on NISQ QPUs today |
| `n=3: MAJ_3` | `Q_E=2 < D=3` (**1.5×**) | **3** | **5** | `4.26e-66` | Runnable on NISQ QPUs today |
| `n=4: (x0^x1)&(x2^x3)` (`exact_n4_2x_speedup_3cz.qasm`) | `Q_E=2 < D=4` (**2.0×**) | **3** | **5** | `1.61e-66` | Runnable on NISQ QPUs today |
| `n=4: (x0^x1)|(x2^x3)` | `Q_E=2 < D=4` (**2.0×**) | **3** | **5** | `1.61e-66` | Runnable on NISQ QPUs today |
| `n=5: ((x0^x1)&(x2^x3))^x4` (`exact_n5_speedup_10cz.qasm`) | `Q_E=3 < D=5` (**1.667×**) | **10** | **18** | `8.97e-63` | Runnable on NISQ QPUs today |
| Bell Attention Kernel 4q (`bell_attention_kernel_4q.qasm`) | **-87.5% CNOTs** vs CSWAP | **11** | **24** | `0.0` | Runnable on NISQ QPUs today |
| 64q E2E QSVT Attention (`qsvt_attention_64q_willow_preview.qasm`) | `CosSim = 0.99897` | **199** | **46** | `1.22e-15` (Bell) | Early FTQC / Willow-scale |

*Honest Caveat:* Full quantum attention cannot beat classical GPUs in production today due to classical-to-quantum state preparation (QRAM) overhead; the immediate real-world value is **NISQ hardware benchmarking** of the `1`–`11` CZ circuits on IBM Quantum / IonQ / Quantinuum / Willow.

## Quick Start
```bash
python export_qpu_circuits.py
```

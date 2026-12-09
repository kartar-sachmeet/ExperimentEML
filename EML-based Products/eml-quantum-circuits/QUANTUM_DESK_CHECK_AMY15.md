# Quantum Fault-Tolerant T-Count Published Desk Check (15 Fixed Amy Benchmarks)

**Date:** 2026-12-08
**Compute Used:** `0` GPU-hours (pure primary-source literature check, zero touch to `eml-certify`).
**Primary Sources (Extracted Verbatim from arXiv TeX):**
1. **Kissinger & van de Wetering (2020)**, *"Reducing the number of non-Clifford gates in quantum circuits"*, *Phys. Rev. A* 102, 022406 (`arXiv:1903.10477`, Table I) — **strictly ancilla-free** `PyZX` and `PyZX + TODD` T-counts across **all 15** circuits.
2. **Ruiz et al. (2024/2025)**, *"Quantum Circuit Optimization with AlphaTensor"*, *Nature Machine Intelligence* (`arXiv:2402.14396`, Table 1) — `AlphaTensor-Quantum` (without gadgets). Only included in the **ancilla-free** column where `Compiled #Qubits == Original #Qubits` (`Mod 5_4`, `GF(2^4)-Mult`, `GF(2^5)-Mult`, `GF(2^8)-Mult`). The remaining 11 circuits use Hadamard-gadgetization ancillas (`Compiled > Original`) and are shown separately as non-comparable context only.
3. **Quarl (Li et al., OOPSLA 2024):** Optimizes NISQ total/CNOT gates on Nam/IBM gate sets rather than Clifford+T T-count; excluded cleanly from T-count table.

---

## Same-Measurement Comparability Check (Frozen Rule)
- **All `15 / 15` circuits** have exact, identically measured **ancilla-free** `PyZX` and `PyZX + TODD` / ancilla-free SOTA counts from primary arXiv tables $\implies$ **COMPLETE (NOT inconclusive)**.

## Verbatim 15-Circuit Ancilla-Free T-Count Table

| Circuit | Orig $n$ | Orig $T$ | `PyZX` (anc-free) | `PyZX+TODD` (anc-free) | Best Anc-Free SOTA | Headroom vs `PyZX` | *Info Only: With-Ancilla SOTA (compiled $n$)* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `Mod 5_4` | 5 | 28 | 8 | 7 | **7** *(PyZX+TODD / ATQ)* | `12.5%` | *7 (n=5, anc-free)* |
| `VBE-Adder_3` | 10 | 70 | 24 | 24 | **24** *(Tpar / PyZX)* | `0.0%` | *19 (n=14, +4 anc)* |
| `CSLA-MUX_3` | 15 | 70 | 62 | 45 | **45** *(PyZX+TODD)* | `27.4%` | *39 (n=21, +6 anc)* |
| `CSUM-MUX_9` | 30 | 196 | 84 | 72 | **72** *(PyZX+TODD)* | `14.3%` | *71 (n=42, +12 anc)* |
| `QCLA-Com_7` | 24 | 203 | 95 | 91 | **91** *(PyZX+TODD)* | `4.2%` | *59 (n=42, +18 anc)* |
| `QCLA-Mod_7` | 26 | 413 | 237 | 216 | **216** *(PyZX+TODD)* | `8.9%` | *165 (Heyfron w/ anc; ATQ=199 split)* |
| `QCLA-Adder_10` | 36 | 589 | 162 | 158 | **158** *(PyZX+TODD)* | `2.5%` | *116 (Heyfron w/ anc; ATQ=135 split)* |
| `Adder_8` | 24 | 399 | 173 | 167 | **167** *(PyZX+TODD)* | `3.5%` | *129 (Heyfron w/ anc; ATQ=139 split)* |
| `RC-Adder_6` | 14 | 77 | 47 | 47 | **47** *(RM / PyZX)* | `0.0%` | *37 (n=24, +10 anc)* |
| `Mod-Red_21` | 11 | 119 | 73 | 73 | **73** *(Tpar / PyZX)* | `0.0%` | *51 (n=28, +17 anc)* |
| `Mod-Mult_55` | 9 | 49 | 35 | 20 | **20** *(PyZX+TODD)* | `42.9%` | *17 (n=11, +2 anc)* |
| `GF(2^4)-Mult` | 12 | 112 | 68 | 52 | **39** *(ATQ, n=12)* | `42.6%` | *39 (n=12, anc-free)* |
| `GF(2^5)-Mult` | 15 | 175 | 115 | 86 | **59** *(ATQ, n=15)* | `48.7%` | *59 (n=15, anc-free)* |
| `GF(2^8)-Mult` | 24 | 448 | 264 | 214 | **123** *(ATQ, n=24)* | `53.4%` | *123 (n=24, anc-free)* |
| `HWB_6` | 7 | 105 | 75 | 72 | **72** *(PyZX+TODD)* | `4.0%` | *51 (n=27, +20 anc)* |
| **TOTAL (15/15)** | — | **2,975** | **1,522** | **1,344** | **1,213** | **`20.30%`** *(vs PyZX+TODD: `11.70%`)* | *982 (NOT comparable: uses ancillas)* |

---

## Exact Aggregate & Structural Analysis

- **All 15 Circuits (Ancilla-Free):**
  - `PyZX` vs `PyZX + TODD`: **`1,522 → 1,344 T`** $\implies$ **aggregate headroom = `11.70%`**, **per-circuit median = `8.86%`**.
  - `PyZX` vs Best Ancilla-Free SOTA (incl. `AlphaTensor-Quantum` on `GF(2^k)`): **`1,522 → 1,213 T`** $\implies$ **aggregate headroom = `20.30%`**, **per-circuit median = `8.86%`**.
- **Crucial Structural Breakdown (Why a 3-Qubit Peephole Plugin Still Fails Commercially):**
  - **12 Non-`GF(2^k)` Circuits:** `PyZX = 1,075 T` vs Best Ancilla-Free SOTA `= 992 T` $\implies$ **`7.72%` headroom (`< 10%`!)**, with `0%–4.2%` across 7 of the 12 circuits.
  - **3 `GF(2^k)-Mult` Circuits (`12–24` qubits):** Account for **`226 / 309` (`73.1%`)** of all ancilla-free T-gate savings over `PyZX`, coming entirely from **global 12–24 qubit symmetric-tensor / Karatsuba factorizations** (`TODD` + `AlphaTensor-Quantum`) that a **3-qubit local peephole window cannot represent**!

## Commercial Verdict (Zero Compute Spent)
1. Under the frozen `10%` aggregate threshold (`20.30% > 10%`), the target bar shifts from `PyZX` (`1,522 T`) to **published SOTA (`PyZX+TODD` `1,344 T` / `AlphaTensor-Quantum` `1,213 T`)** — **NOT** `PyZX`.
2. Because `73%` of the gap is global 12–24q `GF(2^k)` tensor factorization, the non-`GF` 12-circuit headroom is only **`7.72%`** (`< 10%`), and magic-state cultivation (Gidney et al. 2024) has sharply reduced per-T cost, **keep the Quantum 3-qubit-window plugin PARKED** (zero compute until a buyer provides real circuits demanding beats over `PyZX+TODD` / `AlphaTensor-Quantum`).

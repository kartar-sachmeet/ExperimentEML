# Trust Boundary & Epistemic Policy

Modeled on strict formal-verification standards (inspired by [Monogate](https://monogate.org/about/)): **evidence first, claims second.** Every result in `ExperimentEML` carries an explicit epistemic grade indicating what has been machine-proved, what has been certified in arbitrary-precision interval arithmetic, and what remains empirical optimization or a bounded finite check.

---

## 1. Epistemic Grades Used Across This Repository

| Grade Badge | Meaning | What Is Trusted | What Is *Not* Claimed |
| :--- | :--- | :--- | :--- |
| **`PROVED_LEAN4`** | Verified by the Lean 4.19.0 kernel (`lake env lean`) under `lean/EML/*.lean` | Lean kernel, Mathlib (pinned in `lean/lake-manifest.json`), standard axioms `{propext, Classical.choice, Quot.sound}` | Never skips proofs (`sorry_count == 0` verified by `eml/ledger.py`); only applies under the theorem's explicit hypotheses/domain. |
| **`CERTIFIED_ARB_256B`** | Verified to `< 1e-55` error bound in 256-bit `python-flint` complex Arb ball arithmetic | FLINT / Arb ball arithmetic (`mpmath` for PSLQ root finding) | Unless paired with a algebraic polynomial degree bound or **Khovanskii finite-zero certificate** (`eml/khovanskii.py`), a single complex probe point is rigorous on its enclosure rather than a universal quantifier $\forall x \in \mathbb{R}$. |
| **`VERIFIED_EXACT_CLIFFORD`** | Exhaustive binary symplectic $GF(2)$ Clifford simulation & hook-fault injection (`eml/willow_105.py`) | Exact stabilizer tableau algebra over $n=17, 49, 105$ qubits | Applies strictly to Clifford stabilizer cycles and injected Pauli faults; does not simulate non-Clifford analog crosstalk noise. |
| **`OPTIMIZED_EMPIRICAL_FLOAT`** | Continuous gradient descent (`PyTorch` Adam + L-BFGS) achieving residual $< 10^{-6}$ (`eml/unnamed_quantum_discovery.py`) | IEEE-754 float64 tensor evaluation | Numerical witness only until coordinates snap to exact algebraic expressions and pass 256-bit Arb / Lean verification. |
| **`BOUNDED_FINITE_CHECK`** | Exhaustive EML predicate verification over an explicit finite range | Python + Arb evaluation on tested inputs | Never extrapolated beyond the checked bound (e.g., Collatz $\le 300$, Goldbach $\le 1000$, Brocard $\le 40$). |

---

## 2. Live Axiom & Verification Audit Rules

- **Lean 4 Standard Axiom Boundary:** Live verifications in `eml/lean_verify.py` enforce `ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}` and reject `sorryAx` or custom axioms.
- **Standalone Lean CI** runs `cd lean && lake env python3 ../scripts/audit_standalone.py` after fetching Mathlib. It compares tracked standalone paths with the manifest, compiles fresh copies with warnings as errors and checks per-module theorem counts and transitive axiom dependencies with the same compiled audit. These declarations remain separate from the EML ledger totals.
- **Branch-Cut Discipline (`mod 2πi`):** `Log(-1) = πi` obeys principal-branch semantics in both Arb (`flint.acb`) and Lean's `Complex.log`. Any equality holding only up to $2\pi i k$ is explicitly partitioned into sheet-sensitive / `mod 2πi` classes rather than global identities.
- **No Hand-Typed Numbers:** Live dashboard telemetry (`GET /api/ledger`, `GET /api/atlas`) is emitted directly from `eml/ledger.py` scanning `lean/EML/*.lean` and persisted experiment JSONs on disk.

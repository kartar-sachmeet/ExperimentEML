# Independent Blinded Curator Report — Phase 0 Funnel (`INSUFFICIENT_EVIDENCE`)

- **Protocol Lock:** Commit A2 (`ec653bf373a38e1830b9c06d4d26678d9841b308`)
- **Curator Determination:** **`STATUS: INSUFFICIENT_EVIDENCE`** (Rule 2 triggered honestly prior to any GPU rental or Scorer execution)
- **Blinding Attestation:** Contains **aggregate funnel counts ONLY** — zero commit SHAs, zero parent SHAs, zero PR numbers, zero commit dates, zero subject lines, zero bug descriptions, and zero file-level candidate identifiers.

---

## 1. Aggregate Candidate Funnel Summary

| Candidate Pool | Tier | Inspected | Admitted | Excluded | Frozen Target | Outcome |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| Bug / Fix Pairs | `1_primary` (`triton_elementwise`) | 15 | **3** | 12 | — | — |
| Bug / Fix Pairs | `2_conditional` (`forward_native_only` + `fixed_scale_elementwise_only`) | 20 | **0** | 20 | — | — |
| **Bug / Fix Pairs (Total)** | **All Frozen Tiers** | **35** | **3** | **32** | **10** | **FAIL (`3 < 10`)** |
| Accepted Control Pairs | `1_primary` (`triton_elementwise`) | 3 | **1** | 2 | — | — |
| Accepted Control Pairs | `2_conditional` (`forward_native_only` + `fixed_scale_elementwise_only`) | 31 | **0** | 31 | — | — |
| **Accepted Control Pairs (Total)** | **All Frozen Tiers** | **34** | **1** | **33** | **5** | **FAIL (`1 < 5`)** |

---

## 2. Aggregate Exclusion Reason Breakdown

### Bug Candidates Excluded (`32 / 35`)

| Exclusion Reason Code | `1_primary` | `2_conditional` | Total |
| :--- | :---: | :---: | :---: |
| `FORMATTING_OR_COMMENT_ONLY` | 4 | 1 | **5** |
| `IMPORT_OR_API_COMPAT_ONLY` | 3 | 0 | **3** |
| `NEW_KERNEL_ADDED_NOT_DEFECT_FIX` | 1 | 1 | **2** |
| `NON_KERNEL_BOILERPLATE_OR_DEVICE` | 1 | 5 | **6** |
| `NON_NUMERICAL_LAUNCH_OR_SHAPE_CRASH` | 2 | 0 | **2** |
| `OUT_OF_SCOPE_DYNAMIC_OR_GEMM` | 0 | 7 | **7** |
| `OUT_OF_SCOPE_NON_NATIVE_PATH` | 0 | 6 | **6** |
| `PERF_ONLY_NO_NUMERICAL_BUG` | 1 | 0 | **1** |

### Control Candidates Excluded (`33 / 34`, post-`mining.py` 180-day + D7 filter)

| Exclusion Reason Code | `1_primary` | `2_conditional` | Total |
| :--- | :---: | :---: | :---: |
| `BIT_IDENTICAL_NOOP_REFACTOR` | 0 | 3 | **3** |
| `FORMATTING_OR_COMMENT_ONLY` | 0 | 5 | **5** |
| `IMPORT_OR_API_COMPAT_ONLY` | 0 | 3 | **3** |
| `NEW_KERNEL_ADDED_NO_PARENT` | 1 | 6 | **7** |
| `NON_KERNEL_BOILERPLATE_OR_DEVICE` | 1 | 3 | **4** |
| `OUT_OF_SCOPE_NON_NATIVE_PATH` | 0 | 11 | **11** |

---

## 3. Protocol Compliance & Disposition

- Frozen `mining.py` (Commit A2) was executed unmodified with `--i-am-independent-curator`.
- Every candidate (`35` bug + `34` control = `69` total) was mechanically vetted in exact frozen sorted order via `gh api` (zero repo clones, zero GPU compute).
- Both Phase 0 sample-size bars (`>= 10` eligible B1–B5 bug pairs AND `>= 5` non-trivial accepted control pairs) failed decisively across the entire narrowed + conditional pool (`3 < 10` bug pairs, `1 < 5` control pairs).
- Per `AUDIT_PROTOCOL_FROZEN.md` §0, §5, and §7 Rule 2, no rules were relaxed, no pairs were padded or invented, and no sealed wrapper bundle was created. The Scorer may record Rule 2 (`INSUFFICIENT_EVIDENCE`).

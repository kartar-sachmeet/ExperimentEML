# Round 2 adversarial audit (Claude) of the torchao `eml-certify` findings

**Audited:** [`EML_CERTIFY_TORCHAO_AUDIT.md`](EML_CERTIFY_TORCHAO_AUDIT.md) (Gemini, Round 1), against `pytorch/ao` at `3e2683f61744f8de603b58414ce5ef837eb593d9`, still the tip of `main` on 28 December 2026.
**Data:** [`AUDIT_R2_TORCHAO_CLAUDE.json`](AUDIT_R2_TORCHAO_CLAUDE.json). **Measurements:** `experiments/eml_certify_torchao/r2_claude.py`.

## Verdict: pass with corrections

All 11 defects reproduce, and the cited lines are right. Round 1 overstated how many are new and useful to report: **2 are worth a PR**, 4 are already tracked, 5 are real but low severity, and none is a complete false positive.

| Classification | Count | Findings |
|---|---|---|
| `CONFIRMED_PR_WORTHY_UNREPORTED` | 2 | F7 (narrowed), F11 |
| `CONFIRMED_ALREADY_TRACKED` | 4 | F1, F2, F3, F4 |
| `CONFIRMED_REAL_LOW_SEVERITY` | 5 | F5, F6, F8, F9, F10 |
| `DOWNGRADED_NOT_A_BUG` | 0 | One sub-claim of F9 is retracted |

## The two worth reporting

**F7: `fp16` weight scales reduce small-magnitude rows to their signs.** `IntxWeightOnlyConfig(scale_dtype=torch.float16)` and `Int8DynamicActivationIntxWeightConfig(weight_scale_dtype=torch.float16)` cast the scale to `fp16` without a floor and requantize (`quant_api.py:1390-1411`). Below about `1.5e-5`, `1.0 / scale` is infinite.

- Measured on an `int8` per-channel layer with one small row (`amax = 4.1e-4`): two distinct codes and relative error `1.68`, against `0.006` with the default scale dtype. Other rows are unaffected.
- Limits: `fp16` scales are opt-in, and the absolute error is small because the row is small.
- A report should use this path, not `dynamically_quantize_per_channel`, which PR `#5241` already fixes. PR `#5242` handles the mixed-dtype floor in the `pt2e` copy only, so it is worth citing.

**F11: the MSE observer loses to plain MinMax on one-sided data.** `AffineQuantizedMSEObserver.line_search` tries only `[-t, +t]`, even with `ASYMMETRIC` mapping, which wastes half the grid.

| Input (`int4`, 20 seeds) | Seeds worse than MinMax | Mean MSE ratio |
|---|---|---|
| relu | 20/20 | 2.87× |
| gelu | 20/20 | 2.59× |
| sigmoid | 20/20 | 3.47× |
| randn_control | 0/20 | 0.79× |

- Limits: the class is public in `torchao.quantization.observer`, but no built-in config uses it.
- Open PRs `#5106`, `#5110` and `#5111` edit this observer without touching the search range. A PR should expect to rebase on them.

## Verdict per finding

| ID | Classification | Severity | Reason |
|---|---|---|---|
| F1 | `CONFIRMED_ALREADY_TRACKED` | medium-high | Default Float8 path, real. Open PR #5234 also covers the fp16 vectors Round 1 called additional; #4714 does not. |
| F2 | `CONFIRMED_ALREADY_TRACKED` | high | Real on ordinary data, QAT-only. Round 1 missed the open fix, PR #5194. |
| F3 | `CONFIRMED_ALREADY_TRACKED` | medium-high → medium | Real; config path rejects unsigned dtypes, but QAT PerTensor uint8 reaches it. Round 1 missed open PR #5231, which rejects this input. |
| F4 | `CONFIRMED_ALREADY_TRACKED` | medium | Round 1's 'unreported' was false. Open PR #5002 covers the all-zero NaN; a comment on it reports the 1e-36 case with identical values. |
| F5 | `CONFIRMED_REAL_LOW_SEVERITY` | medium-low → low | Opt-in EVEN mode, block max near fp32 max. With a correct scale the maximum still decodes to inf; the avoidable harm is NaN in the other elements. |
| F6 | `CONFIRMED_REAL_LOW_SEVERITY` | medium-low → low | Reachable through a public fp16 config, but only when a token's activation span exceeds 65504. |
| F7 | `CONFIRMED_PR_WORTHY_UNREPORTED` | medium | Round 1's headline caller is fully fixed by open PR #5241 (6139 -> 0 failing rows). The same root cause is live and unreported through two public configs with fp16 weight scales. |
| F8 | `CONFIRMED_REAL_LOW_SEVERITY` | low-medium → low | Private helper, never a default. Round 1 understated the mechanism: every range excluding zero fails, not only constants. |
| F9 | `CONFIRMED_REAL_LOW_SEVERITY` | medium-low → low | Zero-block 'corruption' retracted: its error (0.248) is below that of ordinary neighbour blocks (0.348). The overflow is real but needs a deviation above dtype_max/2. |
| F10 | `CONFIRMED_REAL_LOW_SEVERITY` | low-medium → low | Private, no caller outside its unit test. The 5/20 randn rate is specific to 4-row inputs (0/20 from 8 rows). The overflowing factor is scale_row, not scale_col. |
| F11 | `CONFIRMED_PR_WORTHY_UNREPORTED` | low-medium → medium | Round 1 understated it: fails on 20/20 seeds for ReLU, GELU and sigmoid. Public module, small fix, no matching issue or PR. |

## Round 1 claims that did not hold

1. **F4 was not unreported.** Open PR [#5002](https://github.com/pytorch/ao/pull/5002) is titled "Fix NaN from all-zero input in two-level scaling". A comment dated `2026-12-28T03:29:09Z` reports the second half with the same `1e-36` input and `-2.5e-37` output. Filing F4 would have been a duplicate.
2. **Open fixes were missed for two tracked findings:** PR `#5194` for F2, and PR `#5231` for F3.
3. **PR `#5241` was misdescribed.** It fixes all `6,139` failing rows of its helper, not only the zero row.
4. **F9's zero-block "corruption" is ordinary quantization error.** The zero block is off by `0.248`; its nonzero neighbours are off by `0.348`. A realistic weight with a zero row decodes that row to exactly `0`.
5. **F10's `5/20` rate comes from its 4-row test shape.** It is `0/20` at 8, 32 and 128 rows.

## Baseline and Arb claims

- **20-seed `randn` baseline: confirmed** at 2 of 11 (F2, F3). It uses zero-mean data, so it cannot see F11.
- **`arb_unique_findings = 0`: true, but it was not measured.** The `float64_catches` and `arb_catches` flags were hard-coded to `True` for all 11. Only F3, F6 and F7 compute a reference. The claim holds because every repro detects its defect with plain torch assertions. Totals now read 3 and 3.
- **Double rounding: confirmed.** `128,768` cases checked against exact Arb midpoints, `0` disagreements, `0` undecided.
- **Continuum bounds: overstated.** The range follows from monotonicity and two endpoints. The `5.9605e-8` error bound is a textbook constant that never uses the interval. The text no longer says only Arb can establish it.
- **"Passed" checks are partly weak.** Several (including `SYMMETRIC`, the MinMax observer and `to_nf4`) assert finiteness, not accuracy. Measured `SYMMETRIC` `int8` error is at most `0.50` steps in `fp32`, `0.57` in `fp16` and `1.11` in `bf16`.

## Unpromoted lead

`IntxFakeQuantizeConfig(torch.uint8, PerGroup(8))` with `SYMMETRIC` mapping uses zero_point 0 on [0, 255], so negatives become 0 (max error 2.61 on randn). Needs its own duplicate and intent check.

## Limits

- CPU only. No CUDA, Triton or MSLK kernel was run.
- Fix coverage for `#4714`, `#5002`, `#5234` and `#5241` was measured by emulating each PR's formula, not by running its branch.
- The duplicate search covers public GitHub issues, PRs and related PR threads. Meta-internal trackers are not visible.
- Nothing was filed upstream or committed.

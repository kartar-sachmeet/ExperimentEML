# Discrete-log experiments

Run the experiments from the repository root with Python 3. The counts below come from generated targets.

| Module (run with `python -m`) | Result |
|---|---|
| `experiments.secp256k1_orbit` | Sixfold symmetry represented 384 generated secp256k1 candidates with 64 keys. |
| `experiments.secp256k1_rho_benchmark` | Orbit normalization reduced walk additions by factors of 2.05 to 2.48 on three toy curves. The module also compares signed and unsigned interval searches. |
| `experiments.inverse_tree_counts` | Counts cross-depth matches by solving the affine equations for each target label. |
| `experiments.inverse_tree_points` | Affine-point scans reproduced the counts for group orders 1,093, 4,243 and 16,693. Quotient lookups accepted the correct branch for all 22,029 targets. |
| `experiments.inverse_tree_points --early-exit` | On the largest toy group, mean additions including verification were 165.00 for full scans, 118.21 for early exit and 70.48 for quotient leaves alone. |
| `experiments.interval_table_budget` | On the Galbraith–Ruprai curve with interval width 2³⁴, both table sizes solved all 32 targets. Charging a fresh table per target gave 720,522 mean additions with 6,100 entries and 139,701 with 92,682 entries. |

The table-budget experiment uses a locally selected generator and targets. The 6,100-entry budget estimates distinguished-point hits from the published rate. The paper reports mean group operations and gives no measured peak table size. [Galbraith and Ruprai, section 5](https://eprint.iacr.org/2010/615)

The experiments establish no improvement in the full-range square-root exponent. Knowing that a canonical secp256k1 scalar has 78 decimal digits restricts it to the interval from 10⁷⁷ through the group order minus one. The square root of that interval width is approximately 2¹²⁶·⁵⁶ before algorithm constants.

## Separate integer factorization

FLINT verified the primality of the following factors and their product.

```text
814253701383462311402250471990364038456157716784204462411140086613408549798918
= 2 × 3² × 162801446531253997807822289554247 × 277861884567723353954565121850262368467684733
```

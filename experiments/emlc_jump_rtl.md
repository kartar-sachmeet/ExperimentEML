# Guarded binary32 power

Ported from `7dd907e` and rechecked on 21 December 2026. [Lowering](../eml/gate_jump.py) · [Arb sweep](emlc_near_one_jump.py) · [Tests](../tests/test_emlc_gate_jump.py)

## Guard and scope

**BOUNDED_FINITE_CHECK.** Supply `lower_power(ctx, x, n, binary32_bounds=(lo, hi))` only with bounds enclosing every real binary32 input at launch. The expression builder emits `exp((-n) * eml(-inf, x))`. This avoids losing a small logarithm when subtracting nearly equal rounded values. The scalar `binary32_power` checks representability at runtime and rounds the product to binary32, including for exponents other than powers of two.

The guard accepts integral 3 ≤ n ≤ 2²⁴, 0.5 ≤ lo ≤ hi ≤ 1 and n(1 − lo) ≤ 7.9921875. This keeps the original 4096 interval, permits wider ranges for smaller powers and represents n exactly. Since −log(x) ≤ 2(1 − x) on this interval, the exact exponential stays above exp(−16). This range argument alone gives no accuracy guarantee. Missing evidence, invalid ranges, nonintegral powers and trivial cases including squaring delegate to the existing power operation.

## Software results for n = 4096

The exhaustive check covers all 32,737 consecutive binary32 encodings from 0.9980487823486328 through 1 inclusive.

Each reference is a 256-bit Arb enclosure of the integer power of the exact dyadic input. Failure means absolute error strictly greater than the rational 5/1,000,000. The chip error includes the imaginary component. Every threshold and maximum comparison was decided by disjoint or ordered enclosures.

| Target | Kernel | Failures | Maximum absolute error (rounded) | Maximizing input bits |
|---|---|---:|---:|---|
| Native binary32 | Stock | 11,602 | 0.00024411083237696525010 | 0x3f7fffff |
| Native binary32 | Direct | 0 | 4.5319603208802749804e-8 | 0x3f7ff7a7 |
| Chip e11m23 | Stock | 14,738 | 0.00050183475674957573182 | 0x3f7ffff3 |
| Chip e11m23 | Direct | 0 | 1.9228159078551348303e-7 | 0x3f7ff1d6 |

For an exact specification of each maximum, decode the input bits in its row as the dyadic number 𝑎. The maximum is √((𝑟 − 𝑎⁴⁰⁹⁶)² + 𝑖²), with the following exact hexadecimal floating-point components in table order.

| Target and kernel | 𝑟 | 𝑖 |
|---|---|---|
| Native stock | 0x1p0 | 0 |
| Native direct | 0x1.2fdbd4p-1 | 0 |
| Chip stock | 0x1.fe1ee2p-1 | -0x1.3c2684p-29 |
| Chip direct | 0x1.a678b2p-2 | -0x1.3175bcp-23 |

Native log and exp use the host math library followed by binary32 rounding. Stock recovers the rounded log from a rounded intermediate via subtraction from 1. Direct retains the signed negative log. Both native paths scale by an exact power of two. On the chip, stock uses EMLC's own shifted-log template (shift by exp(1)) and direct emits `eml(-inf, a)`. Both compile the subsequent multiply and exponential to EML gates using the chip compiler. Binary32 describes the common inputs. The chip executes complex e11m23 arithmetic.

## Additional finite sweeps

Each row covers every binary32 word between the endpoints inclusive. Both direct paths had zero failures at the same threshold. The two small-exponent samples cover short windows near the listed lower bounds. The following results make no claim about unswept words or other compiler backends.

| n | Inputs | Count | Native stock failures | Native direct max | Chip stock failures | Chip direct max |
|---:|---|---:|---:|---:|---:|---:|
| 3 | 0.5 to 0.50006103515625 | 1,025 | 0 | 2.43336e-8 | 0 | 7.13660e-8 |
| 17 | 0.75 to 0.75006103515625 | 1,025 | 0 | 3.54945e-9 | 0 | 1.22656e-8 |
| 4095 | 0.9980487823486328 to 1 | 32,737 | 11,603 | 4.96070e-8 | 14,743 | 2.40979e-7 |
| 8192 | 0.99951171875 to 1 | 8,193 | 6,899 | 4.47079e-8 | 7,630 | 1.69999e-7 |
| 16777216 | 0.9999999403953552 to 1 | 2 | 1 | 2.01134e-8 | 2 | 4.68442e-7 |

Reproduce each row with `experiments.emlc_near_one_jump.sweep(include_chip=True, exponent=n, bounds=(lo, hi))` using the listed endpoints. Omit `include_chip` for native only.

## Verilator results for n = 4096

The supplied four-lane multiprocessor testbench executed one 64-thread warp per kernel. The 64 distinct binary32 inputs include both endpoints and all four software argmax inputs. The generator fills the largest remaining gaps by bisection.

| Kernel | Compiled EML gates/thread | RTL cycle counter/warp | Complex outputs compared | Word-pair mismatches |
|---|---:|---:|---:|---:|
| Stock | 8 | 563 | 64 | 0 |
| Direct | 6 | 435 | 64 | 0 |

Twelve successive squarings compiled to 85 gates. Software checked that baseline against Arb at four distinct inputs. RTL coverage comprises only the two jump kernels on the selected warp. Cycles come from the simulated multiprocessor's execution counter and exclude host program loading. Physical chip timing, energy, and throughput remain unmeasured.

## Reproduction

Run from the worktree root with python-flint installed. Set `EML_CHIP` to the optional external reference checkout to enable chip compilation and vector export. Without it, the native sweep still runs and chip-only tests skip.

```sh
python experiments/emlc_gate_jump.py
python experiments/emlc_near_one_jump.py
python experiments/emlc_jump_rtl_vectors.py
pytest -q tests/test_emlc_gate_jump.py
```

The vector script writes the input encodings, instruction bundles, register preloads and expected complex output words to `build/emlc_jump/{stock,direct}.txt`. It runs the prebuilt Verilator executable from the chip directory so the testbench can read its ROMs. This run used reference checkout HEAD `d7238aa632d45efd8a5e5df9e38250bf9473c2ae` and testbench SHA-256 `57107986fb8e821c81e9912c0353524393a7c9665bd73478fb4e942b08d8ca97`. The bench was used as supplied.

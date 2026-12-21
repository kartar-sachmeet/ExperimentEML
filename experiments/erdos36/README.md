# A sparse refinement for Erdős problem 36

## EML exp/log refinement

The stronger verified upper bound is

    C ≤ 183454195269422265876668323549041782318587 / 481689600000000000000000000000000000000000
      < 0.380855628332897919899.

Starting with the 320-cell witness below, we transferred integer height between 256 disjoint pairs of interior cells. For the 8,192 leading shifts we minimized a smooth approximation to the largest predicted overlap, peak + τ log Σ exp((score − peak)/τ). Both the exponential weights used for the gradient and the logarithm used for line-search values were evaluated by the repo’s EML gate circuits at 128 bits and passed to the numerical optimizer. Temperatures decreased from 0.06 to 0.0007 in units of 10⁷D integer overlap. The linear overlap model, small-weight cutoff and floating optimizer only select the candidate.

The exact maximum is 1834541952694222658766683235490417823185870 at signed shift +2,353,672. The original all-shift verifier passed all three negative controls and the direct integer re-sum. Separately, a sparse update of the previous exact scores localized the maximum to 5,846 potentially competitive shifts and gave the same maximum. The improvement over our previous exact value is 1.79169930659 × 10⁻¹⁹. This is a local computational result.

Follow the reproduction commands below, passing `--eml` to materialize.py for the stronger witness. Its raw SHA-256 is `1fd9e9fb4cdf45025a16516c0970f011c75bcf3a74b104b9a9ffd7c7cb048ebd`. To replay the numerical search itself, materialize the previous witness without that flag and run the following from the repo root:

```sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m experiments.erdos36.eml_refine "$work/witness.bin" "$work/proposed.json"
```

The bundled compressed peak table records the previous witness’s exact overlaps in descending order. It is used only by the search. Certification needs only the original Pang witness, both sparse changes files and the exact verifier.

## Previous linear-programming witness

On 10 December 2026 we obtained an exact upper bound for the minimum overlap constant,

    C ≤ 122302796846281510641981743853549850195059 / 321126400000000000000000000000000000000000
      < 0.380855628332897920078.

The [bounds registry](https://teorth.github.io/optimizationproblems/constants/1b.html) lists the [Pang2026b construction](https://github.com/pangjiea/erdos-1b-record/tree/dfaf8cba427598fbaf4c753db1b40b0671238596) at 0.380855628332897921489899219051… . Our construction changes 320 of its 9,633,792 heights and preserves its denominator and total mass. It improves that particular bound by 1.4123791401865772 × 10⁻¹⁸. The optimum remains open.

## What is certified

Use equal cells of width 2/N on an interval of length two. Cell i has height qᵢ/D, where D=10¹⁸. The complement has height 1−qᵢ/D on that interval, and both are zero outside. For signed grid shift k, sum T(k)=Σ qᵢ(D−qᵢ₋ₖ) over indices for which both cells exist. The normalized overlap is 2T(k)/(ND²). Between adjacent grid shifts the overlap interpolates linearly, so checking the grid proves the bound over every real shift. The step-function formulation yields the upper bound for the discrete asymptotic problem. [Haugland](https://arxiv.org/abs/1609.08000)

The exact maximum over all 19,267,583 signed shifts is **1834541952694222659629726157803247752925885**, attained at **+3,309,800**. Pang’s unmodified three-prime NTT/CRT checker verified all shifts, the mass, height bounds, a direct re-sum at the maximizing shift, and three negative controls. A second check used the exact original overlaps, updated the competitive shifts from the sparse changes, and re-summed the new winning shift with Python integers.

## Search

We started from the 8,192 largest original overlaps. At a trial set of interior cells we used the exact overlap derivatives, converted to floating point, to build a linear program: minimize the highest predicted overlap subject to zero total height change and a per-cell move limit. Successive iterations added violated shift constraints. We tried sets of 80, 160 and 320 cells using NumPy's default RNG seeded with 36. Changes were rounded to integers and balanced exactly. The rounded 320-cell construction was then rescored from scratch. Linear programming proposed the changes. The result depends only on the integer witness.

## Reproduce

Run from the repository root with Python 3 and a C compiler supporting OpenMP. Use a fresh temporary directory. The base and verifier come from Pang’s pinned revision.

```sh
work=$(mktemp -d)
base=https://raw.githubusercontent.com/pangjiea/erdos-1b-record/dfaf8cba427598fbaf4c753db1b40b0671238596
curl -fsSL "$base/heights_9633792_D1e18_u64.bin.gz" -o "$work/base.gz"
curl -fsSL "$base/verify_exact_ntt.c" -o "$work/verify.c"
(cd "$work" && echo '6d7ccab914a0449fa4c63ec25a1bfc89870951e476e3a9d4fa16fc39e2144856  verify.c' | sha256sum -c -)
python3 experiments/erdos36/materialize.py "$work/base.gz" "$work/witness.bin"
cc -O3 -fopenmp "$work/verify.c" -o "$work/verify"
OMP_NUM_THREADS=12 "$work/verify" "$work/witness.bin" 9633792 1000000000000000000 --negative-controls
```

The reconstructed raw witness has SHA-256 `bdd00d40366688df28e9379f1dadb43b083a9eda3a9e8eb5f54952dd70c87201`. The changes file uses zero-based indices and signed integer increments in units of 1/D.

# Lean verification for EML

This project adds a proof boundary to the existing numerical search. Python
exports its exact EML tree to Lean, which checks an identity for every input in
an explicitly stated domain. A certificate includes proof source and an axiom
audit; seven-probe numerical agreement is not a certificate.

## Setup

Install [elan](https://github.com/leanprover/elan#installation), then from this
directory run:

```bash
lake update
lake exe cache get
lake build
```

Lean and mathlib are pinned to v4.19.0, with dependency revisions recorded in
`lake-manifest.json`. The mathlib cache is large; `.lake/` is ignored by Git.
In the current development session the isolated toolchain is under `/tmp`:

```bash
export ELAN_HOME=/tmp/eml-elan
export EML_LAKE=/tmp/eml-elan/bin/lake
```

That installation is temporary. A normal elan installation allows simply using
`lake`; when working with the temporary installation pass `--lean-lake "$EML_LAKE"`
to the search drivers.

## Verify a tree or registry token

From the repository root (no PyTorch needed for these commands):

```bash
# eml(x, 1) = exp(x), for every complex x/y/z.
python -m eml.lean_verify --tree-hex ff0100 --target 'exp(x)' \
  --out-dir /tmp/eml-exp-proof

# The registered ln(x) tree, with explicit branch assumptions.
python -m eml.lean_verify --token-id 111 --target 'ln(x)' \
  --domain off_cut --out-dir /tmp/eml-log-proof

# Compare two exact trees; both must be defined throughout the domain.
python -m eml.lean_verify --tree-hex ff0100 --rhs-tree-hex ff0100
```

The second command uses the registry's existing `ln(x)` token 111. Both produce
`Candidate.lean` and `result.json`. Registry reads are read-only and do not mint
or rename anything. Recheck saved source from this directory with:

```bash
lake env lean /tmp/eml-log-proof/Candidate.lean
```

The command exits 0 only for `verified`. Other outcomes are `unproven`,
`unavailable`, `timeout`, or `error`. **Unproven does not mean disproven.**
The current tactic is a bounded simplifier using checked lemmas, not a complete
decision procedure. More lemmas/tactics can be added to cover deeper discoveries.
The CLI's named target list is explicit; no user text is interpolated as arbitrary
Lean code. Arbitrary EML trees can be compared to those named targets or to each
other using `--rhs-tree-hex`. Tree equivalence requires definedness on both sides.

## Semantics and domains

`EML.Basic` defines the same operator as the Python evaluator:
`Complex.exp a - Complex.log b`, with principal complex logarithm. Leaves are
`1`, `x`, `y`, `z`. Structural markers are rejected.

Each theorem proves that the entire tree and its target are defined and that
their values agree. Definedness recursively requires every logarithm argument to
be nonzero. This prevents mathlib's totalized `log 0 = 0` from certifying a tree
that Python cannot evaluate. Named logarithm and reciprocal targets also require
nonzero inputs; nested logarithms require a nonzero inner logarithm. The square
root target uses mathlib's principal complex power, including its value at zero.

| CLI domain | Assumption on each variable x/y/z |
|---|---|
| `all_complex` | No restrictions |
| `off_cut` | Nonzero and `Im(log z) < π`; excludes the negative real axis |
| `principal_strip` | `−π < Im(z) < π` |
| `x_real` | Only x: `Im(x) = 0` |
| `x_positive` | Only x: real and `Re(x) > 0` |
| `x_gt_one` | Only x: `Im(x) = 0` and `Re(x) > 1`; y/z unrestricted |
| `x_gt_e` | Only x: real and `Re(x) > exp(1)` |

The `off_cut` and `principal_strip` domains apply to all three variables, even unused ones. These conservative
domains are explicit in the generated theorem. The log template is proved on
`off_cut`; the existing `ln(exp(x))` template is proved on `principal_strip`.
Neither is certified globally. Deeper compositions may require conditions on
intermediate values that the present domains do not supply.

## Compositional proofs and intermediate conditions

The bridge now builds a structural proof plan. It recognizes the logarithm
template with an arbitrary subtree argument, the exponential template, and
ordinary EML composition. Each distinct subtree gets a reusable local certificate
for its value and definedness; repeated subtrees share that certificate.

`EML.Substitution` proves generic evaluation and definedness preservation under
tree substitution, substitution composition, and EML congruence. Its general
definedness implication conservatively requires every replacement tree to be
defined. The generated logarithm certificates use `EML.Domains` to check only
the actual argument subtree, avoiding assumptions about unused variables.

For the existing depth-6 `ln_ln_x` tree, `x_gt_one` supplies two proved facts:
`OffCut x` and `OffCut (log x)`. The resulting theorem proves the exact expression
is defined and equals `log (log x)` for every real x > 1. For example:

```bash
python -m eml.lean_verify --token-id 3486250186 --target ln_ln_x \
  --domain x_gt_one --out-dir /tmp/eml-log-log-proof
```

`EML.Examples` contains a generated version of this proof and is checked by
`lake build`. The domain is encoded as `RealGtOne (env 0)`, leaving y and z
arbitrary complex values.

Reports include `obligations`, each with its intermediate subtree, Lean condition,
status, and reason. `available_fact` means the planner has selected an applicable
lemma; `unresolved` means it lacks a structural rule and will try bounded
simplification. These are planning annotations. Only a successful full Lean check
makes the result `verified`, even if a fallback tactic discharges an obligation
the planner initially labeled unresolved.

The planner recursively reuses domain lemmas for real values, positive values,
values above one, and values above e. For example, real inputs yield positive
exponentials; positive inputs yield exponentials above one; inputs above e yield
logarithms above one. Positive logarithm arguments are off the complex branch cut.
These rules apply to intermediate expressions, including EML compositions whose
left argument is real and right argument is positive.

The depth-9 triple logarithm is now certified under `x_gt_e`. It does not inherit
the same guarantee under `x_gt_one`: for 1 < x < e, log(log x) is negative, and
at x = e it is zero. The proof catalog retains that unsuccessful attempt so its
missing intermediate condition can be inspected. Nested exp/log round trips also
use the generic `log_exp_of_real` lemma for arbitrary real intermediate values.

Proofs concern exact mathematical values, not floating-point accuracy, overflow
behavior, or signed-zero conventions exactly on branch cuts. Those remain
separate numerical-engine obligations.

## Primitive-free constants

`EML.Arithmetic` proves that exponentiating the generated log template recovers
every nonzero complex input, including points on the negative real axis. This
does not assert that the generated log itself is the principal log everywhere.
The resulting subtraction template is proved with explicit real/strip conditions
on its second operand. It supplies finite trees for −1 and positive integers.

`EML.PiDiscovery` checks the imaginary component of a depth-5 constant-only tree:
it equals −π, and the extracted angle satisfies the Euler identity with value −1.
`EML.ComplexConstants` goes further and proves standalone trees evaluate to i and
real π. All these trees have only the terminal `Tree.one`; π and i occur on the
right-hand sides of the identification theorems, never as construction leaves.

From the root, `python -m eml.certify_constants` checks each Python AST equals
the corresponding Lean definition by `rfl`, then verifies definedness and exact
value. Its axiom audit covers that bound theorem. Raw `cmath` evaluation of the
i tree can return the opposite sign because small rounding errors cross a log
branch cut. The dashboard explicitly separates this numerical behavior from the
exact theorem; no branch correction is silently applied to the evaluator.

## Real arithmetic and guarded angles

`EML.RealArithmetic` supplies reusable `Defined` and evaluation lemmas for
all-real negation, addition, subtraction, and multiplication. The zero axes
are covered by the general statements and explicit corollaries. Intermediate
left operands are positive exponentials or `exp(r)-r`, whose positivity follows
from `r+1 ≤ exp(r)`; division is currently restricted to positive real inputs.

`EML.Trigonometry` constructs `i*x` for real `0 ≤ x ≤ 1`, including zero.
Its decomposition uses positive `exp(x)` and `exp(x)-x`; the interval discharges
the principal-log strip bound needed for the final complex subtraction.
`certify_functions` and `certify_trigonometry` bind the expanded Python syntax
to the theorem's tree by `rfl` before applying any semantic theorem. Their
axiom audits reject missing audits and `sorryAx`.

`EML.EulerTrig` proves the sine and cosine recipes are defined and equal the
real trigonometric functions on `[0,1]`. `EML.TrigIdentities` proves their zero
values, `sin²(x)+cos²(x)=1`, `0 ≤ sin(x) ≤ 1`, and `0 < cos(x) ≤ 1` on that
interval. The numerical parity benchmarks also probe negative inputs; those
sampled checks do not extend the formal domain.

## Search integration

Both Experiment 5 drivers accept `--lean-domain` and `--lean-lake`:

```bash
python -m experiments.exp5_inverse_search --lean-domain off_cut
python -m experiments.exp5_gpu_search --target x_minus_1 --max-depth 4 \
  --lean-domain off_cut
```

The existing `verified` field continues to mean numerical verification.
`formal_proof.status == "verified"` means Lean accepted the generated theorem
on `formal_proof.domain`. In formal mode, the CPU driver checks the root and
each reference-named subtree before minting it. Both drivers include only
formally accepted roots in their discovery logs. Omit `--lean-domain` to retain
the historical numerical-only behavior. This proof layer does not fix search
incompleteness or establish globally minimal construction depth.

## Trust and tests

No `sorry`, extra axioms, or unchecked numerical oracle is used. The bridge
accepts only Lean's standard `propext`, `Classical.choice`, and `Quot.sound`
axioms. The trust boundary includes Lean, pinned mathlib, and the local
`EML.Basic`, `EML.Domains`, and `EML.Substitution` libraries. Reports are provenance records, not signed attestations:
recheck the Lean source before trusting a report received from another party.

```bash
python -m unittest tests.test_lean_verifier tests.test_compositional_verifier tests.test_domain_rules tests.test_dashboard -v
```

Kernel integration tests run when `lake` or the executable named by `EML_LAKE`
is available. They check known identities, refuse missing branch assumptions
and false claims, and refuse a tree containing a zero logarithm argument.

## Compact constructions (`EML.Compact`)

`EML/Compact.lean` proves the smallest known constructions from the Exp 6
and Exp 7 searches. Each theorem states definedness (every logarithm argument
is nonzero) and the exact value, with its domain as explicit hypotheses.
Examples: `x_plus_one` (13 operations, minimal by exhaustive search), `mul_xy`
(8), `ln_x` (23, principal log including the negative real axis), `sqrt_x`
(41), `add_xy_real` (9, real inputs), `natTree_spec` (every natural `k` in
`5k − 1` operations) and `sinh_x` / `cosh_x` / `tanh_x`.

```bash
lake build EML.Compact                 # prints the axiom audit of every theorem
python -m eml.certify_compact          # binds each Python tree to its Lean template by rfl
```

`certify_compact` writes one record per construction to `function_proofs/`.
The minimality claims come from the Python enumerations, not from Lean (see
the Exp 7 section of the top-level README).

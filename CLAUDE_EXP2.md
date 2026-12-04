# CLAUDE.md — EML Enumeration & Clustering Engine

**Project:** Gödel-Indexed Tokenization for Mathematical Language Models
**Owner:** Ricky (Sachmeet Singh Bhatia), Kartar AI Labs Pvt Ltd
**Phase:** 1 of 6 — Foundation Architecture
**Experiment:** 2 — Systematic enumeration and equivalence clustering at depth ≤ 4

(Experiment 1 spec archived as `CLAUDE_EXP1.md`.)

---

## What this experiment is

Turn the substrate from Experiment 1 into a **search**. Enumerate every EML tree of depth ≤ 4 with leaves drawn from `{1, x, y}`, evaluate each at Schanuel probe points, cluster trees by numerical equivalence, and match clusters against a library of known elementary functions.

This is the first experiment where the system **discovers** — not new mathematics, but the structure of the small-depth EML landscape, without being told what's in it.

## Convention note

`depth(leaf) = 0`, `depth(EML(a,b)) = 1 + max(depth(a), depth(b))`. So `exp(x) = eml(x,1)` is depth 1; `ln(x) = eml(1, eml(eml(1,x), 1))` is depth 3; `x = ln(exp(x))` is depth 4. (This matches `eml/tree.py` and the paper.)

## Pragmatic enumeration bound

Counting trees of depth ≤ d with L leaves: T(0)=L, T(d)=L+T(d-1)². With L=3 that gives 3, 12, 147, 21 612, 467 078 547 — depth ≤ 4 is half a billion trees. Not laptop-tractable.

Therefore the enumerator also accepts `max_internals` (number of `eml` applications). With L=3 and ≤ 4 internals: 3 + 9 + 54 + 405 + 3 402 = **3 873 trees**, all of depth ≤ 4. This is the default sweep. It still includes every reference identity below.

## What this experiment is NOT

- Depth > 4 enumeration.
- Gödel token minting (Experiment 3).
- RIES / WolframAlpha auto-naming.
- Training Compose on signatures.
- Parallel or GPU-accelerated enumeration.
- Database persistence — JSON output is sufficient.
- Any LLM work.
- DAG compression.

If ideas from these surface, park them in `FUTURE.md`.

## Reference

Odrzywołek (2026), arXiv:2603.21852v2.

- **Eq. 3**: the EML operator definition.
- **Section 2**: numerical bootstrapping with algebraically independent transcendental constants (Euler-Mascheroni γ, Glaisher-Kinkelin A, etc.) as probes.
- **Schanuel's conjecture**: coincidental numerical equality between exp-log expressions is vanishingly unlikely.

---

## The four components

### 1. Tree enumerator (`eml/enumerate.py`)

Generates every structurally distinct EML tree with depth ≤ `max_depth` and at most `max_internals` internal `eml` nodes, drawing leaves from a configurable set.

Recursive generator. Reuses `Leaf` and `EML` from `eml/tree.py`. Deduplicates by structural hash as it emits (the dataclasses are frozen, so they hash by value).

```python
def enumerate_trees(
    max_depth: int,
    leaves: Sequence[int],
    max_internals: int | None = None,
) -> Iterator[Node]: ...
```

### 2. Schanuel probe evaluator (`eml/signature.py`)

Evaluates a tree at multiple algebraically-independent complex probe points and returns a canonical signature.

**Probe set:**
- `x = γ + 0.3i`, `y = A + 0.7i` (γ Euler-Mascheroni, A Glaisher-Kinkelin)
- `x = Ω + 1.1i`, `y = 1.4 + 0.2i` (Ω Omega constant)
- `x = 0.4 + 0.9i`, `y = 1.6 + 0.5i`
- `x = 1.7 + 0.5i`, `y = 0.8 + 1.3i`
- `x = -0.6 + 0.8i`, `y = 2.1 + 0.4i`

All probes have non-trivial imaginary parts and `|y| > 0.5` to stay safely off the principal-branch cut of `ln`.

**Signature:** tuple of `(real, imag)` pairs rounded to 12 decimal places.

**Failures:** trees producing `inf`/`nan` get signature `None` and are excluded from clustering. Their count is reported.

```python
PROBES: list[dict[str, complex]]

def signature(tree: Node) -> Signature | None: ...
```

### 3. Equivalence clustering (`eml/cluster.py`)

```python
@dataclass
class EquivalenceClass:
    signature: Signature
    canonical: Node
    members: list[Node]
    @property
    def size(self) -> int: ...

def cluster_trees(trees: Iterable[Node]) -> list[EquivalenceClass]: ...
```

Canonical = smallest tree by node count, ties broken lexicographically on the pretty-printed string.

### 4. Reference identification (`eml/reference.py`)

Hand-curated library: each entry is `(name, lambda env: complex)` evaluating the named function directly in Python (NOT via a guessed EML tree). Signatures are computed from those lambdas at the same probe points.

Initial library: `1, x, y, e, exp(x), exp(y), 0, ln(x), ln(y), exp(x)-1, exp(exp(x)), x+y, x*y, -x`.

```python
REFERENCE_FUNCTIONS: dict[str, Callable[[dict[str, complex]], complex]]
REFERENCE_SIGNATURES: dict[str, Signature]

def identify(cluster: EquivalenceClass) -> str | None: ...
```

---

## Driver script

**`experiments/exp2_depth4_sweep.py`** runs the pipeline and prints a report. Also writes `experiments/exp2_results.json`.

---

## Deliverables

1. `eml/enumerate.py`
2. `eml/signature.py`
3. `eml/cluster.py`
4. `eml/reference.py`
5. `experiments/exp2_depth4_sweep.py`
6. `tests/test_experiment2.py`

---

## Validation checks

### Check 1 — Enumerator counts

- `max_depth=0, leaves={1,x,y}`: 3 trees.
- `max_depth=1, leaves={1,x,y}`: 12 trees (3 + 9).
- `max_depth=2, leaves={1,x,y}`: 147 trees.
- No duplicates (hashing the output set returns the same count).

### Check 2 — Clustering soundness

All 7 hand-coded identities from Experiment 1 (`eml/identities.py`) appear in the enumeration output and cluster correctly:
- `exp(x)` clusters with itself; does NOT cluster with `ln(x)`.
- `ln(x)` and any other depth-≤4 tree evaluating to `ln(x)` end up in the same cluster.

### Check 3 — Rediscovery (the moment of truth)

With only `max_depth=4, max_internals=4, leaves={1,x,y}`, the resulting clusters match at least:
`e`, `exp(x)`, `exp(y)`, `0`, `ln(x)`, `ln(y)`, `exp(x)-1`, `exp(exp(x))`.

The depth-4 tree `eml(1, eml(eml(1, eml(x,1)), 1))` (= `ln(exp(x)) = x`) appears in the `x` cluster.

### Check 4 — Negative control

A signature built from random complex values does NOT match any reference function.

### Check 5 — Branch-cut robustness

Every reference identity produces a finite, non-NaN signature at every probe point.

### Check 6 — Report sanity

Driver script produces both the text report and the JSON output; the JSON is loadable and contains the full enumeration → clusters → matches chain.

---

## Known failure modes

**Branch cuts.** Mitigated by all probes having non-trivial imaginary parts and `|y| > 0.5`.
**FP non-determinism.** Mitigated by 12-digit rounding before hashing. Escalate to `mpmath` only if Check 3 fails on precision.
**Symmetry explosion.** Expected. Large clusters are signal — report sizes, don't dedupe semantically.
**Unidentifiable clusters.** At depth ≤ 4 these are mostly arbitrary compositions, not new mathematics. Report counts honestly; don't romanticize.

---

## Compute

Laptop, CPU only. Default sweep (3 873 trees × ~9 probes) runs in seconds.

## Dependencies

Same as Experiment 1. `mpmath` only if precision becomes a problem.

---

## Working agreement with Claude

Same as Experiment 1, plus:

6. **Honest reporting.** If Check 3 fails on some functions, do NOT bend probes or tolerance to force matches. Investigate; report.

## Definition of done

- All six deliverables exist and are importable.
- All six validation checks pass (or failures are documented and understood).
- Driver produces text report + JSON.
- `FUTURE.md` updated with anything worth capturing for later phases.
- At least 5 named functions rediscovered purely by enumeration, with their canonical EML trees.

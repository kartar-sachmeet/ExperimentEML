# Track C · Sheet recovery and wire-typed law generation

**Typed MITM recovered 20/20 targets. Flat MITM recovered 13/20.** With the same training budget, the flat denoiser found 49 distinct nonreflexive laws and the typed denoiser found two. Both grammars produced valid syntax on every draw. These are finite numerical checks in a single seeded experiment. They establish neither universal identities nor minimal formulas.

[Machine-readable results and canonical equation lists](FSQ_TRACK_C_MITM_DIFF.json) · [Implementation](../../experiments/fsq_discovery_experiment/track_c_mitm_diff/) · [Tests](../../tests/test_fsq_track_c_mitm_diff.py)

## Inverse search

| CPU decoder | Strip | Exact floor | Scaled | Total | Sheet aliases | ms/target |
|---|---:|---:|---:|---:|---:|---:|
| Flat principal | 10/10 | 0/4 | 3/6 | 13/20 | 8/24 (33.33%) | 60.019 |
| Typed | 10/10 | 4/4 | 6/6 | 20/20 | 0/24 (0%) | 10.548 |

Both arms use the same expressions, search order and budgets. Leaves cost zero. The forward bank goes to cost one, binary joins to cost three, and the shared log-of-difference wrapper to cost four. Maximum depth is three. The flat arm is a CPU implementation of principal-branch inverse search following the bank/join pattern in `ir_mitm_decoder.py`. It keeps argument classes for matching templates, hashes projections and evaluates candidates with principal logs. The comparison does not time the native GPU decoder. Wall times include bank construction, target evaluation and confirmation. Flat reconstruction overhead and 320 rejected projection matches contribute to the timing difference.

The typed banks round complex components to seven decimal places. S keeps the unwrapped log coordinate, F the value, and Q the primitive's balanced scale, residual and projection derivatives for x, y, s and t. The negative-difference join reverses the Jet sign. Collisions count insertions into a Sheet bucket already containing a different unwrapped coordinate vector (maximum difference above 1e−6). Algebraically identical entries do not count. All bucket entries remain available.

The search uses `invert_subgoal` on both operand positions. Only EXACT returns generate inverse lookups. INFEASIBLE rules out that slot. UNKNOWN and periodic families provide no exact lookup and do not establish impossibility. This bounded search can miss solutions. The four floor cases multiply a shifted Sheet by a second Sheet with shifts −2, −1, +1 and +2. The scaled suite includes both orders of log(s − t), log(exp(x) − exp(y)), an exponential difference, a shifted difference and a negated difference. Flat search missed the reversed log, shifted difference and negated difference. This exercises the branch issue behind E-007 without replaying the full erratum corpus.

Five search points and seven held-out points use seeds 42 and 43. Every candidate passing the vector filter must match the target via `eval_dag_mp` at 120 dps on all 12 points, within 1e−90 times max(1, target magnitude). S and Q also require matching root logs, including definedness. The flat oracle uses the principal log of the output projection. The typed arm accepted 20 of 20 checked candidates and the flat arm 13 of 333. Zero returned candidates failed these checks. No bound on unseen false positives follows from this experiment.

## Law diffusion

Both arms used 66,499 parameters, two 48-wide bidirectional layers, four heads, 320 AdamW steps, batch 24, learning rate 0.003 and one Torch CPU thread. Training took 18.404 s flat and 20.225 s typed. The full diffusion comparison including data preparation, generation and verification took **65.401 s**. Seed 73 selected 1,038 training and 251 held-out records from all 1,289 corpus rows. Equations grouped by lowered typed representation, side exchange and x/y exchange stay together. The holdout was excluded from training. This measures free generation, not holdout prediction accuracy.

Both use `DagMacroExpansionDiffusion` with 19 output classes, the same randomly revealed subtree training procedure and masked random-hole sampling at temperature 0.85 with a 42-token cap. Flat uses the repository's scope and macro grammar with domain headers drawn from training frequencies. For the 1,x,i alphabet, y temporarily stands for i during encoding and becomes a distinct i token before training. All flat records round-tripped. Typed uses sort-specific equality headers and the scope embedding for expected wire sort. It unfolds prefixes and hash-conses repeated nodes at decode time. It collapses base-dependent log gadgets to a single sorted log and projects Q when comparing Q to S. The comparison changes both the representation and masks, so it cannot isolate their individual effects.

| Yield per 192 draws | Flat | Typed |
|---|---:|---:|
| Valid syntax | 192 (100%) | 192 (100%) |
| Projection PASS including self-equalities | 61 (31.77%) | 49 (25.52%) |
| CONGRUENT including self-equalities | 57 (29.69%) | 49 (25.52%) |
| Self-equalities | 2 | 47 |
| Nonreflexive projection PASS | 59 (30.73%) | 2 (1.04%) |
| Nonreflexive CONGRUENT | 55 (28.65%) | 2 (1.04%) |
| Verified novel draws | 35 (18.23%) | 1 (0.52%) |
| Unique verified / unique novel | 49 / 32 | 2 / 1 |
| After normalizing gadget bases, unique / unique novel | 43 / 28 | 2 / 1 |

Both arms lower through `lower_dag_to_eml` and score the emitted EML with `verify_law_fsq_and_jet` on eight Sheet probes alternating narrow and wide phases. PASS requires at least four mpmath confirmations at 120 dps with the verifier's escalation to 350. CONGRUENT uses the verifier's root-log verdict. All nonreflexive projection passes also passed Jets. The score concerns lowered equations, since lowering and re-lifting can change representation and branch behavior. Four flat projection passes lacked a CONGRUENT verdict.

Canonical keys sort equation sides and minimize over x/y exchange. Novelty excludes canonical raw and lowered training pairs and normalized training forms. The stricter count also canonicalizes generated log gadgets to base one and excludes newly reflexive pairs. This measures syntactic novelty against training only. A law can be a held-out example, constant identity or familiar consequence. The typed model's large self-equality count explains much of its raw PASS yield. Its discovery deficit remains after collapsing flat gadget variants.

## Reproduction

Run from the repository root. The runner rewrites the JSON and prints the summary. Timings vary with host load.

```bash
PYTHONPATH=. .venv/bin/python -m experiments.fsq_discovery_experiment.track_c_mitm_diff.run
PYTHONPATH=. .venv/bin/python -m unittest discover -s tests -p test_fsq_track_c_mitm_diff.py
```

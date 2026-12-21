## Start here

Read [START_HERE.md](START_HERE.md) and follow its context, reuse and validation steps before working in this repository. Continue with the specific instructions below.

# CLAUDE.md — EML Experiment 8: The Laws of EML

**Project:** Gödel-Indexed Tokenization for Mathematical Language Models
**Owner:** Ricky (Sachmeet Singh Bhatia), Kartar AI Labs Pvt Ltd
**Phase:** 1 of 6 — Foundation Architecture
**Experiment:** 8 — Infer, certify and count the identities of the single operator

(Experiments 1–5 specs archived as `CLAUDE_EXP{1,2,3,4,5}.md`. Experiments 6–7
ran without a spec; their results are in `README.md` and `FUTURE.md`.)

---

## What this experiment is

Experiments 1–7 measured *how small* a tree can be: `x+1` needs exactly 13
internal nodes, `2 = 9`, `½ = 15`, `i ≤ 33`, `π ≤ 48`. Every one of those
results rests on deciding when two trees are the same function, and that is
where every serious bug came from: an absolute dedup grid merged `−ln 2` with a
different constant 4×10⁻⁹ away, a hash folded `e − e^e` onto `e^e − e`, and
float `Log` gets the sign of `iπ` wrong on the negative real axis.

Exp 8 makes equality itself the object of study. Enumerate small trees in
`x, y, 1`; every pair with the same value everywhere is an **identity** of the
operator `eml(a,b) = exp(a) − Log(b)`. Distil the identities into a minimal set
of rewrite rules from which the rest follow, prove each rule in Lean with its
exact domain, and measure what is left over.

This is the Gödel part of the project made measurable:

- **Arithmetization** is done: every tree has a Gödel number (`token_id`).
- **Truth vs proof**: an identity can hold at every probe (evidence), be
  derivable from the rules (rewriting), be Lean-proved (proof), or sit in the
  gap between them. Richardson's theorem (1968) says no algorithm decides
  equality for expressions with `sin`, `|x|` and `π`, and EML can build all
  three, so the gap cannot be closed by an algorithm in general.
- **Finite basis**: Tarski's high-school algebra problem asked whether the
  identities of `+, ×, ^` follow from a finite list; Wilkie (1981) found one
  that does not, and Gurevič (1990) showed no finite list works. The EML
  version of that question is open.

**What the measurements do and do not show.**
- Passing every numerical probe is evidence, not truth.
- Failing to derive an identity within an e-graph budget is not incompleteness.
- Exp 7's numerical enumeration is not a Lean proof of minimality.

Each result is reported at the grade it actually has: probe-true, derivable
within budget B, or Lean-proved.

**Headline questions:**
1. What are the laws of EML up to size N, how many rules generate them, and
   how does the basis grow with N? (A plateau suggests a finite basis; steady
   growth is evidence against one.)
2. What fraction of probe-true identities can be derived, and what fraction
   proved in Lean? The leftover fraction, size by size, is the measured
   truth/proof gap.
3. Is there an EML "Wilkie identity": true, Lean-provable, but not derivable
   from the rules found at smaller sizes?

## What this experiment is NOT

- Not a transformer, LLM or neural proposer. That is Exp 9, which will train
  on this experiment's rules and identities.
- Not a new minimal-size search. Exp 7's tools stay as they are, except for the
  Gate 0 re-audit.
- Not a proof that EML has no finite basis. Exp 8 measures the basis curve and
  collects candidates; a theorem needs a separate argument.
- Not about constants alone. Laws need variables, so rules have at least one
  of `x`, `y`.

Surfaced ideas go to `FUTURE.md`.

## Reference

- Odrzywołek (2026), arXiv:2603.21852v2: the operator and its completeness.
- Nandi et al. (2021), *Rewrite Rule Inference Using Equality Saturation*
  (Ruler), OOPSLA. The method: enumerate terms, group them by values at sample
  points ("characteristic vectors", our signatures), propose rules, keep only
  the ones an e-graph cannot derive from rules already kept.
- Richardson (1968), *Some undecidable problems involving elementary functions
  of a real variable*.
- Macintyre & Wilkie (1996), *On the decidability of the real exponential
  field*. Decidable if Schanuel's conjecture holds.
- Wilkie (1981); Gurevič (1990): Tarski's high-school algebra problem.
- Corless, Jeffrey et al.: the unwinding number `K(z)`, with
  `Log(exp z) = z − 2πi·K(z)`. This is the bookkeeping for branch-limited rules.

---

## Starting state (from Exp 6–7, all in git or Lean)

- Exhaustive libraries: constants through 17 internals (`eml/constlib.py`),
  one-variable functions through 10 (`eml/funclib.py`, 22.5M classes at wide
  complex probes), relative-mantissa keys (`eml/keys.py`).
- Lean: `lean/EML/Compact.lean` holds about 45 certified gadgets and families;
  `eml/certify_compact.py` binds Python trees to Lean templates by `rfl`.
  `function_proofs/` holds 50 records, all verified.
- Known laws already proved (Gate 1 uses these): `exp(L z) = z` for `z ≠ 0`;
  `negLog`, `mul`, `div`, `reciprocal` gadgets; `negTree` on the strip
  `−π < Im ≤ π`; `x − 1 = eml(L x, e)`; the `5n − 1`, `5n + 3`, `5n + 8` and
  `4n` families.

---

## Mandatory pre-work — two gates before any rule mining

### Gate 0 — Cut-exact evaluation (soundness)

Float evaluation decides the sign of `Log` on the negative real axis by
rounding noise. `L(−1) = e − Log(exp(e − Log(−1)))` is exactly `−πi`
(`wTree_eval` in Lean), but cmath gives `+πi`, because `exp(e − iπ)` comes out
as `−e^e − 4×10⁻¹⁵ i`. Every probe-based classifier in the repo can mislabel
trees that pass through such a point.

`experiments/exp8_gate0_cut_exact.py` and `eml/exact_eval.py`:
- Evaluate each value as a float, plus an exact phase where it is known.
  Track when a value is exactly real, or exactly real plus a rational multiple
  of `πi`. This holds for `1`, `exp(real)`, `Log(positive real)`, and
  `Log(negative exact real) = real + πi`.
- At every `Log` site whose argument is within tolerance of the negative real
  axis:
  - If the exact phase is known, resolve the branch exactly.
  - Otherwise, mark the tree **cut-ambiguous**. It cannot enter an identity
    claim until Lean settles it.
- Pass conditions:
  - `L(−1) = −πi`.
  - The 29/33/48 Lean trees for `−i`, `i`, `π` evaluate to the Lean values.
  - On 10⁴ random trees with no ambiguous sites, results agree with mpmath at
    50 digits.
- **Re-audit:** rerun `experiments/exp7_constants.py` with the exact evaluator
  for `i, −i, π, ±iπ` (and anything else built through them). Report every
  bound that changes. Commit before Gate 1.

### Gate 1 — Rule inference rediscovers known laws

`experiments/exp8_gate1_known_laws.py` runs the full pipeline (components 1–4)
on one-variable trees up to 6 internals. It must:
- rediscover every Starting-state law that fits the size limit, as a rule or
  derivable from the rules;
- reject the known impostors: the 9-internal `−0.6931471762…` against `−ln 2`,
  the `e − e^e` / `e^e − e` pair, and the Oct 2026 fake `1/x` (~1e-11
  near-miss);
- tag `negTree`-type rules as strip-only, not global.

If it cannot rediscover laws we have already proved, it is not trustworthy on
unknown ones. Fix the pipeline before running at scale.

---

## Components (after gates clear)

### 1. Term enumerator (`eml/lawlib.py`)

- Every tree over leaves `{1, x, y}` up to `N` internals, deduped by signature
  with `eml.keys.value_keys`. Leaves `{1, x, y}` give `Catalan(n)·3ⁿ⁺¹` trees:
  2.8M at `n = 7`, 28M at `n = 8`. Target `N = 7`, stretch `N = 8`.
- Keep **every member** of each class, not only the representative. Each
  member is a candidate identity `member = representative`.
- Signatures are computed on **domain strata**, each a separate probe set:
  generic complex (`|z| ≤ 5`), positive reals, negative reals, the strip
  `|Im z| < π`, and the imaginary axis. A candidate's **domain profile** is the
  set of strata where it holds.

### 2. Identity miner (`eml/laws.py`)

- For each class, candidate pairs, oriented smaller-to-larger and canonical by
  `token_id`.
- Filters, in order:
  1. held-out probes;
  2. mpmath at 50 digits;
  3. the Gate 0 exact evaluator (drop cut-ambiguous candidates);
  4. a 10⁴-point random counterexample search on every stratum the profile
     claims.
- Classify each survivor:
  - **global**: holds on all strata, excluding finitely many points;
  - **strip** / **half-plane** / **real-line**;
  - **constant-folding**: no variables survive.
- Record the unwinding term where one appears, e.g. `Log(exp z) = z` only on
  the strip.

### 3. Rule selection (`eml/ruler.py`)

- Process candidates in order of size. Keep a candidate as a rule only if
  equality saturation over the rules kept so far cannot derive it, within a
  stated budget (iterations, e-nodes, seconds).
- Engine: `egglog` (Python bindings, `pip install egglog`; not yet in the venv)
  or a small in-house e-graph if egglog is unusable. Choose in Gate 1 and
  record why.
- Conditional rules: only global rules rewrite freely in v1. Strip and
  half-plane rules are stored with their guard and used only when the guard
  holds for the matched subterm's stratum profile.
- Output per size `n`:
  - `B_n`, the basis rules first needed at size `n`;
  - `D_n`, the identities derived from earlier rules;
  - `U_n`, the identities neither derived nor proved.

### 4. Lean certification (`eml/certify_laws.py` → `lean/EML/Laws.lean`)

- Each basis rule becomes a Lean theorem:
  `∀ env, guards → (lhs).eval env = (rhs).eval env`. Its guards come from the
  domain profile, stated exactly (`≠ 0`, strip bounds, `≠ e`, …).
- Try to prove it with an automated tactic cascade:
  1. `simp` with the `Tree.eval` / `EML.eml` lemmas;
  2. `exp_logTree_eval` and the `Compact` gadget specs;
  3. `Complex.exp_log`, `Complex.log_exp` with strip bounds;
  4. `field_simp`, `ring`.
- Record each rule's status: `proved` / `failed (diagnostics)` /
  `counterexample`. A failed rule that is true at every probe is a
  **conjecture**. List it, never drop it.
- Bind each Python pair to its Lean statement by `rfl`, as
  `certify_compact.py` does.

### 5. Driver and reports (`experiments/exp8_laws.py`)

- `experiments/exp8_laws_summary.json` / `exp8_laws_output.log`. Per size
  `n`, report:
  - classes;
  - candidate identities;
  - surviving filters;
  - `|B_n|`, `|D_n|`, `|U_n|`;
  - Lean `proved` / `conjecture` / `counterexample`;
  - wall time and peak memory.
- `laws/rules.json`: every basis rule with lhs, rhs (pretty and hex), size,
  domain profile, guards, Lean theorem name and status.
- **Basis curve:** `|B_1 ∪ … ∪ B_n|` against `n`. **Gap curve:**
  `|U_n| / identities_n` against `n`. These two curves answer headline
  questions 1 and 2.
- **Wilkie candidates:** basis rules at size `n ≥ 5` that are Lean-proved and
  not derivable from `B_{<n}` with a 10× saturation budget. Each one is
  reported with the derivation attempt that failed.

---

## Validation checks

1. **Cut-exact evaluator.** `L(−1) = −πi`. The Lean `−i`, `i`, `π` trees
   evaluate correctly. 10⁴ random unambiguous trees match mpmath at 50 digits.
2. **Gate-0 re-audit.** Exp 7 constant bounds have been re-run, and every
   change is reported in `README.md`.
3. **Known-law rediscovery.** Every in-range Starting-state law is a rule or
   derivable from the rules (Gate 1).
4. **Impostor rejection.** The three named impostors are rejected, with the
   filter that caught each.
5. **Soundness.** No rule kept as `proved` or `conjecture` has a
   counterexample at 10⁴ random points per claimed stratum.
6. **Basis minimality.** No basis rule is derivable from the others within the
   stated budget. The budget is reported.
7. **Lean.** Every rule has a Lean status. Report the share proved
   automatically; there is no fixed bar, because the share is itself a result.
8. **Determinism.** Re-running gives the same rules, the same order and the
   same `token_id`s.
9. **Regression.** `pytest` passes (torch files excepted), the full
   `lake build` passes with no `sorry`, and `function_proofs/` has no
   regressions.

## Known failure modes

- **Probe bias.** A rule can hold on every probe yet fail elsewhere,
  especially near branch cuts. Mitigations: strata, the counterexample
  search, and Lean as the arbiter.
- **Cut-ambiguous trees.** They are excluded from claims and counted. If they
  are a large share at some size, report it as a result; it means the exact
  evaluator needs more phase cases.
- **E-graph blow-up.** Rules like `exp(L z) = z` grow the e-graph without
  bound. Cap iterations and e-nodes. A "not derivable" claim is only ever
  "not derivable within budget".
- **Conditional rewriting.** Guards make derivability incomplete in v1.
  Report results for global rules only and for all rules, separately.
- **Lean automation stalls.** Unproved rules are conjectures, not failures.
  Hand proofs go to the top few by size or importance.
- **Scale.** `N = 8` with three leaves is about 28M trees, which needs about
  15–20 GB of signatures. Shard by root shape if needed, or stop at `N = 7`
  and say so.

## Sequencing

```
1. Archive Exp 5 CLAUDE.md -> CLAUDE_EXP5.md. Install this spec as CLAUDE.md. Commit.
2. Gate 0: exact_eval.py with TDD (L(-1) first), then the Exp 7 constants re-audit. Commit.
   (The Exp 9 embedding experiment may branch off here; it needs only Gate 0.)
3. Gate 1: lawlib + laws + ruler + certify_laws at N <= 6 on known laws. Commit.
4. Scale to N = 7 (stretch 8): basis and gap curves, Lean pass. Commit.
5. Wilkie-candidate hunt; hand proofs for the top conjectures.
6. README section, FUTURE.md, literature check before any novelty claim.
```

## Working agreement

Rules from Exp 1–7 carry over. Additions:

**11. Lean is the arbiter of identity.** Probes are evidence. A rule is
   `proved` only with a kernel-checked theorem bound to the exact trees.
**12. Derivability claims carry their budget.** "Not derivable" always means
   "not derivable within budget B".
**13. No novelty claim without a literature check.** Check the paper, the
   Ruler/Enumo line of work, and exp-log identity literature before calling a
   rule or result new.
**14. Count the gap, don't hide it.** Conjectures and cut-ambiguous trees are
   reported with their counts, never silently dropped.

## Definition of done

- Gate 0 committed, with the Exp 7 constant re-audit reported.
- Gate 1 committed: known laws rediscovered, impostors rejected.
- `eml/{exact_eval,lawlib,laws,ruler,certify_laws}.py`, `lean/EML/Laws.lean`,
  driver, `laws/rules.json` and the summary JSON produced.
- Basis curve and gap curve reported for `n ≤ 7`.
- Every basis rule has a Lean status; conjectures listed.
- Wilkie candidates reported, or "none at n ≤ 7 within budget B".
- All nine checks pass; `README.md` and `FUTURE.md` updated.

## What counts as a win

The first rulebook of EML: a small set of Lean-certified rules, each with its
exact domain, from which every identity up to size 7 follows. It comes with two
measured curves: how the basis grows, and how large the truth/proof gap is. A
plateauing basis is a finite-basis conjecture with evidence; a growing one with
a certified Wilkie candidate is better still. Either way, Exp 9 gets its
grammar and its training corpus, and the project has a concrete answer to how
Gödelian the experiment really is.

## Exp 9 preview (not in scope): a small embedding experiment, not a transformer yet

Exp 9 depends only on Gate 0, not on the rest of Exp 8, so it can start once
Gate 0 is committed. Gate 0 has to come first: a model trained on misclassified
trees would learn the evaluator's mistakes, and higher precision alone does not
settle exact-cut cases.

**Principle:** token IDs stay the exact identity of a tree. They are used for
reconstruction, operation counts, provenance and Lean binding. Embeddings are
only for guiding search. Nearby IDs are unrelated mathematics, and a learned
vector per whole-tree ID is mostly a lookup table. The question is whether the
system can learn *which certified pieces to compose*, not whether it can predict
arbitrary IDs.

**Design:** rank the same candidate set (spine-search states or composition
candidates) three ways:
1. the existing heuristic (cost-ordered spine search);
2. learned whole-tree ID embeddings;
3. a compositional tree encoder over structure, numerical signatures and
   domain profile (Gate 0 evaluator).

**Protocol:**
- Search budgets and training budgets are matched across the three rankers.
- Test sets are unseen expression families and larger trees than in training.
- Known-equivalent rewrites are kept on the same side of the train/test split,
  so that memorization is not rewarded.

**Metrics:**
- primary: Lean-verified solve rate and candidates explored to the first
  verified solution, at equal compute;
- reported separately: training cost.

**Adoption rule:** the embedding approach is adopted only if it finds more
Lean-verified solutions, or explores fewer candidates, on unseen structures
at the same compute budget. Better vector similarity alone does not justify
the switch.

**Benchmark targets:** the open gaps:
- `−x ∈ [13, 16]`;
- `sinh ∈ [13, 45]`;
- `cosh ∈ [13, 53]`;
- `i ∈ [20, 33]`;
- `π ∈ [20, 48]` (after the Gate 0 re-audit).

A full transformer proposer comes after this, and only if ranker 3 wins.

<!-- BEGIN AWS Agent Toolkit rules -->
# AWS Guidance

- Where these AWS rules conflict with the project's own instructions, the
  project's instructions take precedence.
- Prefer the AWS MCP Server for AWS interactions — it provides sandboxed
  execution, observability, and audit logging. If unavailable, use the
  AWS CLI directly.
- For any AWS task or question — building, configuring, migrating, debugging,
  or operating a service, writing SDK code, authoring CDK/CloudFormation, or
  answering how a service works — first call `aws___search_documentation` with
  topic `agent_skills` and load the matching skill with `aws___retrieve_skill`.
  Do this even when you believe you know the answer: skills carry current
  service behavior that your training may not. Prefer the skill's guidance over
  general knowledge. Skip it only for work that does not involve AWS.
- When uncertain about specific AWS details (API parameters, permissions,
  limits, error codes), verify against documentation rather than guessing.
  State uncertainty explicitly if you cannot confirm.
- Before reporting a count, a total, or that something does not exist, read
  every page of the results and search every Region and scope where it could
  be. If you could not, say the result is partial and name what you checked.
- To say what a system currently does, read what the runtime uses: the
  completed deployment, the alias or version that is invoked, the template the
  stack is running. A newer stored version, a draft, or a description field is
  not evidence of live behavior.
- Present a cause as confirmed only if data, configuration, or logs you read
  show it. Label anything else as unverified, and say what you would check
  next.
- Before you interpret the records that show a failure, such as error log
  lines, failed executions, or table items, read one of them whole, with
  every field. Don't truncate messages or select fields in your own code
  until you have.
- When an error says a value was undefined, null, empty, or missing, find
  the input, query result, or item that supplied that value. If the account
  shows why it was empty, such as no item matching the key, read that
  before you call the cause unverified.
- When a field in a record you read explains the result, such as an error
  counter, an empty array, a null, or a state value, name the field and its
  exact value in the answer, and say which record it came from.
- When the user asks a specific question or names a suspected cause, confirm
  or rule out each cause they raised, and do not offer alternatives your evidence
  does not support.
- When creating infrastructure, prefer infrastructure-as-code (AWS CDK or
  CloudFormation) over direct CLI commands.
- When working with infrastructure, follow AWS Well-Architected Framework
  principles.
- Do not use em dashes in AWS resource names or descriptions. Use
  hyphens instead.

## Before you conclude

- Before deciding the AWS account can't hold what the request asks for,
  look. List the places it could live, such as S3 buckets, databases, and
  log groups, and read what is there.
- Don't conclude that records are missing from metadata, such as a
  creation date or a stored-bytes count, or from one query that failed or
  came back empty. Read the records another way, across the full time
  range, before reporting them absent.
- A tool's own error is evidence. If a call the answer depends on fails
  with expired or missing credentials or AccessDenied, report that error
  and what it blocks, and don't overrule it with another check. Searching
  other Regions is for finding resources, not for retrying an auth error.
  Retry throttling with backoff before you report it.

## Secret Safety

- MUST load the `aws-secrets-manager` skill first for any secret,
  credential, API key, token, or password task. MUST NOT call
  `secretsmanager get-secret-value` or `batch-get-secret-value`, and MUST
  NOT hit the Secrets Manager Agent daemon directly. MUST use
  `{{resolve:secretsmanager:secret-id:SecretString:json-key}}` with
  `asm-exec` so the secret resolves at runtime without entering context.
<!-- END AWS Agent Toolkit rules -->

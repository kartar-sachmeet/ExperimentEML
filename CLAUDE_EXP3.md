# CLAUDE.md — EML Gödel-Indexed Token Registry

**Project:** Gödel-Indexed Tokenization for Mathematical Language Models
**Owner:** Ricky (Sachmeet Singh Bhatia), Kartar AI Labs Pvt Ltd
**Phase:** 1 of 6 — Foundation Architecture
**Experiment:** 3 — Persistent Gödel-indexed registry of canonical trees

(Experiments 1 and 2 specs archived as `CLAUDE_EXP1.md` and `CLAUDE_EXP2.md`.)

---

## What this experiment is

Take the ~3,540 equivalence classes from Experiment 2 and give each one a stable, persistent identity. Every canonical tree gets a Gödel integer token ID, stored in a SQLite registry that survives across runs.

After Experiment 3, EML trees stop being transient values and become first-class registered objects. The clusters become the vocabulary.

## What this experiment is NOT

- Pushing beyond depth 4 (Experiment 4).
- Using the registry in any LLM or tokenizer (Phase 2+).
- Smarter search; enumeration is still blind.
- Mid-search registry growth.
- Schema migrations beyond a `schema_version` row.
- Using Gödel IDs as embedding indices.
- Dynamic vocabulary growth, COMPOSE training, transformers.

Park surfaced ideas in `FUTURE.md`.

## Reference

Odrzywołek (2026) §3 — EML expressions are isomorphic to full binary trees, counted by Catalan numbers. The Gödel encoding exploits this directly.

---

## Components

### 1. Canonical serialization (`eml/canonical.py`)

Prefix-byte serialization:
- `Leaf(k)` → single byte `k` (k ∈ 0..7).
- `EML(L, R)` → `0xFF` ++ serialize(L) ++ serialize(R).

`canonical_of_cluster(members)` = `min(members, key=lambda t: (node_count(t), serialize(t)))` — fully deterministic, no Python iteration order, no pretty-print strings. Update `cluster.py` to use this rule.

### 2. Gödel encoding (`eml/godel.py`)

Two-layer Catalan-product:

- **Shape index** (recursive Cantor pairing on subtree shapes):
  - `shape_to_index(Leaf) = 0`
  - `shape_to_index(EML(L, R)) = 1 + pair(shape_to_index(L), shape_to_index(R))`
  - `pair(a, b) = (a+b)(a+b+1)/2 + b`

- **Leaf assignment integer**: walk leaves left-to-right DFS, treat IDs as base-8 digits (MSB first).

- **Full Gödel number**: `godel(tree) = pair(leaf_assignment_int, shape_index)`.
  This injection is deterministic, structure-only, and yields:
  - `godel(Leaf(0)) = 0`
  - `godel(Leaf(1)) = 1`
  - `godel(EML(Leaf(0), Leaf(0))) = 2`

`godel_decode(n)` recovers the structure: unpair → shape index → reconstruct shape → fill leaves from base-8 digits of leaf_int.

### 3. Registry (`eml/registry.py`)

SQLite, single file, content-addressable.

```sql
CREATE TABLE tokens (
    token_id          INTEGER PRIMARY KEY,
    canonical_bytes   BLOB    NOT NULL UNIQUE,
    signature_json    TEXT    NOT NULL,
    name              TEXT,
    depth             INTEGER NOT NULL,
    node_count        INTEGER NOT NULL,
    class_size        INTEGER NOT NULL,
    source_experiment TEXT    NOT NULL,
    created_at        TEXT    NOT NULL
);
CREATE INDEX idx_signature ON tokens(signature_json);
CREATE INDEX idx_name      ON tokens(name) WHERE name IS NOT NULL;

CREATE TABLE schema_version (version INTEGER PRIMARY KEY);
INSERT INTO schema_version VALUES (1);
```

`mint(cluster, name, source_experiment)` is idempotent via `INSERT ... ON CONFLICT DO NOTHING` keyed on `canonical_bytes`. Re-running the driver against the same DB does NOT change row count or token IDs.

API: `mint`, `get`, `lookup_by_tree`, `lookup_by_signature`, `lookup_by_name`, `all_tokens`, `stats`, `close`.

### 4. Driver (`experiments/exp3_build_registry.py`)

Runs Exp 2 pipeline, mints one token per class, prints depth distribution and named-token table, writes JSON summary.

---

## Validation checks

1. **Serialization determinism** — same bytes across calls; serialize iff structurally identical; deserialize is left-inverse of serialize over identities + 50 random enumerated trees.
2. **Gödel bijection on the image** — `decode(encode(t)) == t` for all 3540 canonical trees; distinct trees ⇒ distinct integers; hard-coded sanity values for `Leaf(0)`, `Leaf(1)`, `EML(Leaf(0), Leaf(0))`.
3. **Registry content-addressability** — round-trip identity on token_id, tree, signature, name.
4. **Persistence round-trip** — close, reopen in fresh `Registry`, identical contents.
5. **Mint idempotency** — second driver run leaves row count and IDs unchanged.
6. **Cross-run stability** — delete DB, rebuild from scratch; named tokens get the same IDs.
7. **Named-token sanity** — all 11 Exp 2 named tokens present and correct; the 3 missing reference functions absent as named tokens.

## Known failure modes

- **Tie-break drift.** Lock canonical = `min(members, key=lambda t: (node_count(t), serialize(t)))`. No iteration-order dependence.
- **Float drift across platforms.** Primary content-address is `canonical_bytes`; signature index is convenience only.
- **SQLite concurrency.** Single-writer; document only.
- **Gödel size at depth 5+.** Verify all depth-4 IDs fit signed int64. Note in FUTURE.md that depth 5 may need a TEXT column for arbitrary-precision IDs.

## Compute

Laptop, sqlite3 stdlib. Adds ~1 s to Exp 2's runtime.

## Definition of done

- All four deliverables exist and are importable.
- All seven checks pass.
- `registry.db` exists, contains ~3540 tokens.
- Fresh process can load and query it.
- Re-running gives same IDs.
- `FUTURE.md` updated, especially the depth-5 Gödel-size decision.

## Working agreement

Same six rules, plus:

7. **Idempotency over cleverness.** If you can't convince yourself in 30 seconds that a registry op is idempotent and deterministic, simplify.

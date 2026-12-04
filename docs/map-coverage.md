# How much of mathematics has an address?

The Gödel encoder gives a reversible address to every finite tree in its grammar. That answers “can we name this recipe?” A mathematical atlas also needs ways to find a recipe from a question, recognize different recipes for the same object, and record the domains and proofs that justify moving between them. Each of those has a different measurable frontier. There is no agreed inventory that would turn their sum into a percentage of mathematics.

| Layer | Measured reach | Frontier |
|---|---|---|
| Syntax | The first bounded registry stored 3,540 representatives, including 11 with reference names. An address can also be assigned outside the registry. | Relating unnamed trees to known objects and finding new routes to them. |
| Formula compilation | In a frozen 60-topic Fungrim selection, 678 of 2,230 equalities compiled to finite circuits (30.4%). | The run classified 545 as needing more than a finite circuit, 983 as unsupported, and 24 as having no valid variant. |
| Identities and proofs | For one finite sum/product study, 112 of 115 nontrivial identities received Lean proofs. | This tally covers one family. Domains, exceptional inputs and proofs must accompany new identities elsewhere. |
| Beyond elementary trees | The repo has examples of repeated-step programs, differentiation, matrix and quaternion operations, and numerical approximations for special functions. | A numerical Bessel value at one argument and a general, domain-qualified theorem about Bessel functions are separate atlas entries. General structures, including topological spaces and abstract groups, need representations for their objects and maps. |
| Navigation | A learned encoder placed a numerical match at a median of 34 checks on the larger held-out functions of one small-tree benchmark. | Recover named targets outside enumeration and verify equivalence across their domains. |

Recorded sources include the [registry](../experiments/exp3_registry_summary.json), [dictionary run](../experiments/dictionary_circuits_summary.json), [family proofs](../experiments/exp8_family_laws_summary.json), [numerical examples](../experiments/math_map_all_summary.json) and [ranking benchmark](../experiments/exp9_rankers_summary.json).

## Which keys let the map grow in bigger chunks?

This pilot compares five keyboards on the same nine existing unary or constant recipes. Each keyboard has E, 1 and x. Four get one extra key apiece. Each key costs one written token per use. The table counts the shortest exact spelling of the specified tree, with the key's definition supplied in advance.

| Extra key | Arithmetic (3 recipes) | Trigonometry (3) | Phase and Fourier (3) | Total tokens | Exact targets reached in 100,000 spellings |
|---|---:|---:|---:|---:|---:|
| None | 67 | 1,355 | 343 | 1,765 | 0 |
| i | 67 | 1,025 | 343 | 1,435 | 0 |
| π | 67 | 1,259 | 151 | 1,477 | 0 |
| −πi | 67 | 1,135 | 233 | 1,435 | 0 |
| E(1,E(a,1)) | 46 | 857 | 211 | 1,114 | 1 (square, guess 55,953) |

The i key took the cosine recipe from 271 tokens to 139. The π key took the Gaussian from 147 to 51. The −πi key helped in both families and tied i across the panel. The learned fragment removed 651 tokens overall. Summed totals give more weight to longer recipes. If each keyboard also pays once for its definition, add 67, 97, 23 and 4 body tokens respectively (argument placeholders are free). The panel was curated from repo constructions and includes arithmetic like that used to learn the fragment. This is a reuse benchmark with no claim of independent generalization.

Each search visits spellings in increasing token length and counts duplicate expansions against the budget. A hit means the expanded tree matches the stored recipe exactly. Other trees can compute the same function. The pilot does not detect those, and its token counts give no lower bound on the size of such alternatives. Re-running reproduced the saved result. Independent enumeration through nine tokens also matched the reported minimum-cost algorithm for every expansion at those sizes. [Pilot code](../experiments/map_key_pilot.py) · [Per-target results](../experiments/map_key_pilot_summary.json)

## A milestone with a denominator

Freeze the 2,230-equality set and track separate counts for finite circuits, convergent programs with stated error bounds, and formally proved identities. A concrete first bridge is the complete elliptic integral K. The dictionary lists EllipticK among its compilation obstacles and the program library already evaluates K(0.5) by the arithmetic–geometric mean. A reusable entry needs a parameter domain, a stopping rule with a certified error bound and a binding from the source expression to the program. Replaying the same dictionary after that work would measure exactly which entries gained coverage. Multiple obstacles can occur in one entry.

From the repo root, reproduce the keyboard pilot with `.venv/bin/python -m experiments.map_key_pilot`.

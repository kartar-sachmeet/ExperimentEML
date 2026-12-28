# KT-2 pre-registration (locked before any KT-2 kernel proof or P&R run)

**Hypothesis.** A fully flattened Yosys+ABC netlist can be proved directly against `Real.exp` /
`1/Real.sqrt` in Lean's kernel, so verification needs no `keep_hierarchy` boundaries.

**Method chosen.** Bit-sliced exhaustive evaluation in the kernel: 2^16 input lanes per wire (one
`Nat`), up to 256 chunks for a 24-bit input, then a pointwise integer check of the *specification*
(no functional model, no structural twin, no SAT solver). LRAT is the fallback if 2^24 is too slow.

**Subjects.** The exact KT-1 `.aag` files, by SHA-256:
- `exp16_r3_pruned_flat`  37dda77c492ea39dc0898860d20c05917163ed6c1832b3ad6f2dab4b23dc6486, bound 49/64 ULP
- `rsqrt16_pruned_flat`   6f1b343750225f90aea2365015de29395c7da5e96c5d3b72fce84d79118b5007, bound 1 ULP
- `exp24_csa_flat`        ae54a37456c7fd97b10cdffe3ca86ec3efd6262b01c9aec88745929ba3cc03de, bound 2 ULP

**Formal gate (PASS needs all).** `#print axioms` within {propext, Classical.choice, Quot.sound} for
every claimed theorem; 3/3 planted faults (gate polarity, port swap, output inversion) per proved
netlist proved `false`; AIGER parser hardened (exact header, each symbol exactly once, strict
EOF/comment boundary) with malformed files proved rejected.

**Commercial PPA gate (PASS).** `flat_proved` area <= 1.00x AND delay <= 1.00x `unpruned_flat` on
>= 2/3 benchmarks, same OpenROAD flow for both arms.

**Declared before running: the PPA gate is not blind.** KT-1 already measured these same netlists at
0.922x/0.944x, 0.925x/0.952x and 0.867x/0.951x (global route). Re-running KT-1's flow can only confirm
that. The new information is (a) whether the proofs go through, (b) whether the ordering survives
detailed routing.

**Also declared.** The method is indifferent to pruning, so it should prove `unpruned_flat` as well.
If it does, PPA gains belong to the arithmetic, and the verification tax is zero, not negative.

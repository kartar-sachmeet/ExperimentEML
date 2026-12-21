# What survives a second EML node?

The old eight collision groups depended on assigning z = exp x. Here x, y and z range independently. A three-node tree recovers a selected logarithm, and its four-node extension recovers the input even when the logarithm wraps. The two-node limit result below uses unrestricted parameters tailored to each pair. They encode the reference log and the scale at which a near-zero logarithm magnifies the difference.

## A sharp change from one node to two

Write E(a,b) = exp(a) − L(b). Compare continuous complex units f,g with marked continuous logs F,G on a shared real tail. Allow arbitrary fixed continuous complex parameter leaves (units with specified logs where consumed on the right). Parameters may depend on the pair but are fixed across the two evaluations. Count internal E nodes, allow repeated input, and observe only the sphere limit including nonconvergence. The separating probes below are defined on both inputs.

**Lift rule for the theorem.** Leaves retain their marks. For computed units fix one selector on value germs. Use the principal Log whenever eventually continuous, and otherwise fix one continuous lift per remaining unit germ, once for all evaluations. Such lifts exist on an interval. Equal computed germs receive the same selected log. In principal mode use pointwise Log with argument in (−π,π] throughout. This theorem concerns a richer language than the search calculus. The latter supplies induced lifts for exponentials formed by subtracting a certified zero log, and generally returns unknown when asked for a log of E(v,X).

**Theorem.** For lifted evaluation on complex units, or principal evaluation on positive real inputs, the exact equivalence through one node is
`F−G → 0` and `exp(f)−exp(g) → 0`.
Through two nodes it is eventual equality of the marked logs. This second statement also holds for principal evaluation on complex inputs with eventually continuous principal logs F,G. The observation is just a sphere limit. The pair-specific parameters supply the amplification by positioning the inner value near zero.

**One node.** E(X,exp(exp g)) with right lift exp g centers the exponential (in principal mode g is positive here, so exp g is real). E(v,X) centers the log to vanishing error if exp v approximates G to o(1). Such a nonvanishing approximant exists by the avoidance argument below. Conversely the two differences control every one-node output by addition. At the bare input, f/g → 1 preserves all sphere limits in both directions.

For positive inputs exp v = G + i/t works directly. Extending the first centering to general principal inputs would require exp g to stay in the principal strip, which can fail.

**Two nodes.** Suppose d = F−G is not eventually zero. Pick tₙ increasing to infinity at least one apart with d(tₙ) nonzero. Interpolate a positive continuous r ≤ 1/4 with r(tₙ) ≤ |d(tₙ)|/(4n). Choose ε = r s with |s−1| < 1/2 so that G+ε and ε−d never vanish. Take continuous u,v with

    exp v = G + ε,        exp u = Log ε.

The avoidance condition makes G+ε nonzero, so v exists. Since ε stays in the right half-plane with modulus below one, Log ε is continuous and nonzero, so u exists. Evaluate E(u,E(v,X)). At g the inner result is ε and the output is identically zero with its small-argument log. At f the inner result is ε−d. For **any** log there, the output real part is

    log |ε| − log |ε−d| ≤ −log(8n/3 − 1)   at tₙ.

This precludes convergence to zero. Conversely, equality of marked germs propagates by induction using the fixed selector or pointwise principal rule. The probes use two free left parameters, which can be expensive to represent. This is a worst-case information result for that parameter language. It gives no lower bound for the fixed alphabet with a fixed assignment, nor for encoding size in bits.

**Avoidance detail.** In the complete sup-norm space of bounded continuous complex functions on a closed tail, avoiding one continuous curve h pointwise on a fixed compact interval is open and dense. Approximate s−h uniformly there by a polygonal path and translate it arbitrarily little to miss zero (a finite union of segments has empty interior). Extend the small correction constantly past each endpoint. Apply Baire to a compact exhaustion and the two curves −G/r and d/r inside the open ball of radius 1/2 about 1. This also supplies the one-node approximation with r tending to zero.

**Real examples.** For real F,G set ε = i r with r > 0 and exp u = Log(i r). Both inner values have positive imaginary part. With g=t, f=t exp(d) and d>0, the output at g is zero. At f it is exactly

    Log(i r) − Log(i r − d) = −½ log(1 + (d/r)²) − i arctan(d/r).

For both choices below F−G=d → 0 and exp(f)−exp(g) is asymptotic to exp(t) t d → 0 by two applications of exp(h)−1 ~ h. Thus one node cannot distinguish these positive inputs.

* For d=exp(−2t), set r=exp(−4t). The output real part tends to −∞.
* For d=exp(−t²), **change the scale** to r=exp(−t²−1). Now d/r=e and the real part is the constant −½ log(1+e²) < −1. Reusing exp(−4t) would give d/r → 0 and both outputs would tend to zero.

[Lean](BoundedEML.lean) proves nonvanishing, the pointwise bound for |d| ≥ e r and its specialization to the second example for arbitrary sheets. The general limit and avoidance proofs are analytic.

## The tree search

[branch_eml.py](branch_eml.py) uses the original eml.tree fold and [search_eml.py](search_eml.py) uses the ordered enumeration from discovery.py. Each variable is exp(Hⱼ). In the free family the Hⱼ are arbitrary independent continuous complex logs. In the other families Hⱼ = Rⱼ + kⱼπi with independent real Rⱼ and triples (0,0,0), (2,−4,6), (−1,1,3). These are diagnostic restrictions of the free family, not independent statistical trials.

An exact result stores an integer sum and optionally a log. The empty sum certifies zero. Only leaves and nodes subtracting a certified zero log receive a log. Use the induced exponent in lifted mode. Principal mode uses parity for real cores plus integer multiples of πi and otherwise keeps wrap(h) = Log(exp h). Integer sums of wraps may be unwrapped **under exp** since their difference is in 2πiℤ pointwise. Collecting equal atoms and taking parity of explicit πi terms then preserves values. Induction proves soundness on the stated inputs. A zero right value proves invalidity. Missing witnesses give unknown, and proven failure of either required subtree dominates uncertainty. A nonempty sum need not denote a unit or even a nonzero germ. Unequal forms do not certify inequality.

All 15,764 trees through four internal nodes were run in every row (4, 16, 128, 1,280, 14,336 by size).

| Mode and family | Exact | Invalid | Unknown | Per-family value groups | Per-family groups with equal values and present, matching logs |
|---|---:|---:|---:|---:|---:|
| Lifted, each | 3,236 | 16 | 12,512 | 20 | 4 |
| Principal, free | 3,236 | 4 | 12,524 | 16 | 1 |
| Principal, each real-core family | 3,236 | 16 | 12,512 | 20 | 4 |

Each count is within one family. Groups contain at least two trees. The archive retains its original `states` partition by value and log field, including equal null markers. This gave 24 groups (13 for principal free). The last column excludes missing logs, retaining log ID zero when present. Separately, intersecting **value** matches across all four families gives 20 lifted and 16 principal groups. Neither unknown nor invalid results enter these partitions.

### Accounting for every shared group

Put R(a,b) = E(a,E(E(a,b),1)), with log 1 = 0. Write h = L(b), w = L(exp(exp a − h)). Then R = exp a − w. The induced w gives R = h. For every choice of w, exp R = b. Lean verifies both algebraic steps. Thus E(R(a,b),c) = b − L(c). For example with a = log 4 + iπ/2 and b = 1, induced R is zero while principal R is 2πi. A further exponential erases that difference. A separate leaf example uses −1 with lift −iπ versus principal +iπ, shifting E(1,−1) by 2πi.

For a,b ranging over the four leaves, the 20 lifted groups are four R groups indexed by b, four groups containing b, E(R(a,b),1) and R(a,E(b,1)), and twelve E(R(a,b),c) groups with c a variable. The 16 principal groups keep the twelve and the four copies of b via exponentiation, including R(1,E(1,1)) in the group for 1. The schema test reconstructs the exact memberships without the normalizer. These are consequences of selected logs and exponential periodicity. No historical priority or completeness is claimed.

### Exact branch-cut checks

For real a and b = −exp(B), principal L(b) = B + iπ. The intermediate exponential exp(exp a − L(b)) is negative real, so its principal log is exp a − B + iπ. Hence R(a,b) = B − iπ. For positive b = exp(B) the result is B. The [exact suite](test_eml_review.py) checks symbolic odd and even offsets of both signs, all four principal R groups in each of cut and shifted, and the corresponding lifted values. The four groups per family are absent from the shared principal partition.

## Replay and inspection

Run from infinity_algebra/ using the existing environment. The first command replays and compares saved evidence in memory, checks all three Lean files, Python tests, UI and saved benchmark summary. The final three commands regenerate only the new evidence.

    bash verify_eml.sh
    python -B inspect_eml.py 360
    python -B inspect_eml.py 360 --mode principal
    python -B inspect_eml.py 11492 --family shifted
    ../.venv/bin/python -B search_eml.py
    ../.venv/bin/python -B check_eml_balls.py
    ../.venv/bin/python -B check_eml_review.py

[Search evidence](eml_search.json.gz) is compressed JSON. Each tree is a leaf ID or two earlier tree indices. Per run, rows are [status, rule, value ID, log ID] with null for missing data. Expressions list [atom, argument ID, integer coefficient] triples. The replay uses the same calculus. Independently, [Acb checks](check_eml_balls.py) interpret raw candidate trees with no expression IDs on three fresh families at 2, 5 and 11. All 1,197 representative-to-member differences contained zero with modulus below 2⁻¹⁵⁰ at 256 bits. [Balls](eml_balls.json) also cover the wrap counterexample and real probe with |d| = exp(−t), r = exp(−2t). Finite overlap checks cannot prove identities or limits.

The original 1,197 checks cover shared groups only. They have no negative-real leaves and do not test cut parity or the family-specific R groups. A complex enclosure straddling the cut cannot select the boundary value reliably. The [supplemental checks](check_eml_review.py) instead keep the imaginary part exactly zero by evaluating the intermediate exponential as exp(exp a)/b in real arithmetic. They check the principal leaf logs and 32 recovery values at 256 bits. This tests the boundary using the algebraic rewrite, not direct complex exponentiation across the cut. [Supplemental evidence](eml_review.json) also evaluates both EML nodes at 1024 bits for t = 5, 8, 12, 16 with the corrected and reused scales.

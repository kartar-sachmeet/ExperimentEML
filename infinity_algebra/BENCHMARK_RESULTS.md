# Limit experiments

## Data and analytic oracle

[results.json](results.json) contains 112 distinct generated expressions, 16 per form. [controls.json](controls.json) adds two independently chosen examples per form. These are mathematical stress tests with shared templates. They are neither a random population nor 126 independent algorithms. Restrict the clock to positive reals tending to infinity. Here ∞ in an operand means divergence in modulus. A signed output tracks the actual real ray, and an imaginary pole the positive imaginary ray. All poles coincide on the sphere.

Let i=0,…,6 index forms in table order, j=0,…,15 index the targets in benchmark.py, M=(j+2)t³ and H=F+i_imag G with i_imag²=−1. Add (i+1)/t³ to the target's real coordinate to obtain F. This distinguishes the residual functions without changing any classified limits. Every H is O(t²), hence H/M→0. In the table exp means the ordinary entire exponential.

| Form | Left operand | Right operand | Decisive residual information |
|---|---|---|---|
| 0/0 | exp(−M+H) | exp(−M) | subtract lifted logs |
| ∞/∞ | exp(M+H) | exp(M) | subtract lifted logs |
| 0·∞ | exp(−M+H) | exp M | add lifted logs |
| ∞−∞ | exp(M)(1+exp(H−M)) | exp M | retain the exponentially small relative correction through multiplication |
| 0^0 | exp(−M) | −H/M | multiply exponent by selected log |
| ∞^0 | exp M | H/M | same |
| 1^∞ | exp(H/M) | M | keep the base log through order 1/M for finite residuals |

Every row reduces exactly to exp H. For the last row |Im(H/M)|<π eventually, so the principal log is H/M. The preceding two bases are positive. An extra fixed sheet contributes exp(2πik times the exponent), tending to one in the two small-exponent rows, generally oscillating in the last. For example (exp(1/t))^t has principal value e but the next lift gives e exp(2πit). Exact subtraction uses no log of a zero. The generated outputs never vanish identically. Exact zero is tested separately in the algebra and tree tests.

Minimal information depends on the requested observation. For ordinary sphere limits record the escape sign of F when it diverges, or its finite limit together with convergence and limiting direction of exp(iG). For ray labels keep direction at a pole too. Persistent rotation and the listed oscillatory classes use extra path information. A full residual expression is sufficient, often redundant. Theorem 2 establishes minimality for a uniform context language, not for every individual formula.

The target list in code is a finite oracle by construction. The perturbation tends to zero. For j=0,1 the modulus vanishes. For 2–5 take the exponential of the limiting log. For 6–9 the modulus escapes with directions 1, −1, i and endlessly rotating. For 10,11 the cluster set is the unit circle by phase crossings. For 12 the cluster set is [1/e,e] and for 13 the arc exp(i[−1,1]), by periodic subsequences and the vanishing perturbation. For 14,15 use sine peaks and troughs to obtain subsequences tending to opposite poles. The angle is irrelevant to this failure of convergence.

## Recorded run

The restricted normalizer matched 112/112 target labels. It receives the form and two operands, combines exponential factors and recognizes a short list of sine patterns. The expected labels were supplied along with the generator. This is a regression test, not independent validation of a general solver. The 14 controls exercise only the reference engines.

| Measurement on generated cases | Restricted by construction | SymPy limit | Direct gruntz |
|---|---:|---:|---:|
| Sum of measured calls (s) | 0.159 | 16.554 | 6.827 |
| Median call (ms) | 1.105 | 63.066 | 8.516 |
| Timeouts (1 s alarm) | 0 | 4 | 1 |
| Literal matches on 63 scalar or fixed-ray cases | 63 | 54 | 54 |

The comparable subset has 14 zeros, 28 finite nonzero limits and 21 fixed rays. Six limit calls and seven gruntz calls reported unsupported imaginary sign for decaying spirals. One limit call returned nan for the remaining such spiral. Both timed out on one imaginary ray and returned oo on one negative ray. Other rows are left unscored because accumulation bounds, unevaluated expressions and rotating poles have different output semantics. The references share SymPy internals. Positive oo is incorrect for a negative real limit even though the sphere projects both rays to the same pole.

Each reference matched 22 of 27 comparable power expressions and 32 of 36 remaining expressions. SymPy often reduces exp(a+iπ) or exp(a+iπ/2) immediately to −exp(a) or i exp(a). The first four forms can therefore expose an explicit sign to the engine. The power comparison preserves the unevaluated outer power. These scores include constructor simplification.

The saved timings precede a guard added after cross-review. The current solver checks that the imaginary part of the proposed base logarithm tends to zero before unwrapping a principal power. It returns UNKNOWN for unproved cases. The regression suite rechecks all 112 labels with this guard.

**Reproducible discrepancy in the saved run.** With M=9t³, H=t+7/t³+iπ, both references returned oo for (exp(H/M))^M. For t≥1 the imaginary part of the base log is π/(9t³) in (0,π). The principal power equals −exp(t+7/t³), so the signed real limit is −∞. This diagnoses an output discrepancy for this expression and version only. It does not identify an internal cause. [balls.json](balls.json) independently evaluates the complex principal power at 2,8,32,128 using 192-bit Arb/Acb. Each enclosure has strictly negative real part, contains zero in its imaginary interval and overlaps the analytic value. Overlap alone is not equality. The second ball check encloses t(exp(1/t)−1) strictly between 1 and 1+1/t at those clocks.

## Independent controls and cost

In controls.py order, with u=1/t, sin u/u→1 and (exp u−1−u)/u²→1/2 by Taylor remainders. Log grows slower than √t, and sin t/t→0. Dividing √(t²+1) by t gives √(1+u²), while exp(t)/t escapes. Rationalizing √(t²+t)−t gives 1/(√(1+u)+1). The cosine difference multiplied by t is O(1/t). The next four principal powers have exact logs −1, −√t, i and −√(log t). The final two logs are t log(1+u)→1 and t² log(1−u)→−∞. Both references matched 14/14 literal answers.

The generated SymPy expression operation counts sum to 1470, median 13 and maximum 21 after ordinary construction simplifications. Timings use perf_counter_ns converted to microseconds including stringification, excluding input construction, with a POSIX real timer per call. Order is fixed and caches are shared. These are not speedup estimates. SymPy can pre-simplify products and quotients, and powers are held unevaluated. A sparse dictionary with n terms can sort in O(n log n) comparisons and merge sorted lists in O(n) coefficient operations. The implementation delegates expansion to SymPy, where expression growth and rational bit costs fall outside that bound. Tree counts for four labels and n internal nodes are Catalan(n)·4^(n+1).

## Identically zero versus limit zero

On the real tail with t>0, the algebra tests include 0/exp(−t), 0·exp(t) and exp(t)−exp(t). These are identically zero and involve no logarithm of zero. They exercise 0/0, 0·∞ and ∞−∞ when eventually zero operands are admitted. By comparison exp(−2t)/exp(−t) is an invertible germ with limit zero. A quotient of two eventually infinite magnitudes cannot vanish on a tail. None of the three power forms can vanish identically within the stated domain because a defined power exp(y Log x) is nonzero at every point. Excluding exact zero operands also rules out identical zero for the first two examples. These controls are separate from the timing table.

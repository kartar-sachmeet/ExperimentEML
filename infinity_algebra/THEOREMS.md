# Observations determine the quotient

Analytic proofs except where explicitly indicated. A context is a finite expression with one replaceable input, possibly repeated, and fixed parameters. Operational equality means identical observations for every allowed context. Closing a context language under substitution makes that equality a congruence for its internal operations. It is the largest congruence preserving the observations, since a valid identification must survive each context. “Smallest” refers to this quotient up to injective recoding, independent of byte representation.

## 1. Limits and sheets

For a continuous unit exp(F+iG), convergence to the sphere's north pole is equivalent to F→+∞ and convergence to zero to F→−∞, by the modulus identity and monotonicity. A finite nonzero limit requires F→log|z₀| and exp(iG)→z₀/|z₀|. Eventually the phase lies over a small open arc. Its inverse image consists of disjoint intervals. By connectedness the continuous lift stays in one interval, hence G converges to one real argument. Conversely these limits suffice. A continuous unbounded tail phase crossing arbitrarily high levels hits both antipodal directions arbitrarily late. These facts prove the dictionary limit rule including all zero coefficients and constant or decaying powers.

With A=±√t+it or it, both A/t and A/|A| tend to i. The exponential limits respectively are ∞, 0 and nonexistent. Unit normalization after exponentiation gives exp(it) in all cases. Reciprocal sends F,G to −F,−G, interchanging the poles and reversing turns on units. At exact zero sphere inversion is a geometric extension, unavailable as a ring inverse.

## 2. Sharp relative precision theorem

Let U be any subgroup of continuous units closed under conjugation. Fix a real continuous weight w≥1 eventually. Permit words W in the input, arbitrary constants from U, products, inverses and conjugation. Observe the sphere limit, with a distinct failure flag, of

    v (W − 1),      1 ≤ v ≤ w,

where v is real continuous and w itself is allowed. The entire centered expression is a terminal observation. Then precisely

    f ≡ g   iff   w(f/g − 1) → 0.

Necessity uses W(X)=X/g at full weight. For sufficiency, a fixed word evaluated at f differs from its value at g by a multiplicative factor D=1+o(1/w). Indeed this condition survives finite products, conjugation and inversion by direct expansion. If Y=v(W(g)−1), then the other output is DY+v(D−1). The multiplier tends to one and translation to zero, preserving any finite limit and escape in modulus. Applying the inverse affine transformation gives the converse, including no limit. Thus this kernel is exact even for oscillatory inputs. Equivalently the quotient is U modulo U intersected with 1+o(1/w). The proof also works for arbitrary specified sets of weights by intersecting kernels. Uncentered sphere limits follow by v=1 and translation.

For w=t^B, rational B≥0, the exact signature on the dictionary is both spectra down through t^(−B), **including** constants, omitting the integral sheet. To see this, the kernel forces f/g→1, so by §1 the log difference tends to 2πik. Remove that constant. Locally (exp h−1)/h→1 with removable value one, so the remaining log difference must be o(t^(−B)). Leading-scale uniqueness gives exactly the stated cutoff. The converse follows by the same estimate. In particular the B=0 signature is minimal for uncentered product limits alone by the reciprocal test. If chosen logarithms themselves are observable, an integer turn can be distinguished by subtracting the reference lift.

The executable probe evaluates the full-weight test. At B>0 a divergent real difference or nonzero constant real difference forces a pole. If the real part tends to zero, unbounded phase gives arbitrarily late even and odd π crossings. At even crossings the amplified magnitude is asymptotic to the amplified absolute real part when nonzero. At odd crossings it escapes. Thus there is escape precisely when the amplified absolute real part tends to infinity, using |exp(F+iG)−1|≥|exp F−1|. The Lift dictionary requires rational coefficients in G, so a nonzero limiting constant cannot be 2πk. The integral sheet is separate. The π-valued targets in the benchmark lie outside this dictionary. For a vanishing log difference use the removable quotient above. At B=0 just translate the sphere limit.

## 3. Separation with stronger probes

On all continuous germs, allow translation by any germ, multiplication by any continuous positive weight, and just the observation “tends to zero”. Then operational equality is eventual equality. If d=f−g is nonzero as a germ, pick tₙ→∞ with tₙ₊₁>tₙ+1 and d(tₙ)≠0. Interpolate w(tₙ)=max(1,1/|d(tₙ)|) linearly, extending constantly to the left. The probe w(X−g) vanishes on g and has magnitude at least one along that sequence on f. This proof requires neither division by a zero divisor nor exact equality tests. On units §2 with all weights gives the same conclusion via d=f/g−1.

With exact zero observations and translations the proof is algebraic. Translate by −x to isolate x. Separation.lean **formally verifies** this variant and injectivity of any adequate encoding for any additive group. It does not formalize the limit arguments.

No fixed finite algebraic precision is enough for unrestricted amplification. For N>B take f=exp(t+t^(−N)), g=exp(t). Their signatures agree, yet t^N(f/g−1)→1. For any fixed prefix length prepend arbitrarily many identical higher terms. Even all polynomial budgets miss exp(exp(−t)) versus 1, distinguished at exp t. These results concern truncation and contextual collapse. They give no bit lower bound for arbitrary exact symbolic expressions.

## 4. EML erasure and recovery

With E(x,y)=exp x−Log y, a chosen witness for the right operand suffices. For x=log t, y=exp(at+i b t²+c), real parameters and sheet k, the output is

    (1−a)t − i b t² − c − 2πik.

It escapes if b≠0 or a≠1. Otherwise the constant remains, zero exactly when c=k=0. Principal evaluation instead wraps b t². For a=1 and b≠0 there is no limit, by phase subsequences, and the result need not be a continuous germ. A power-growth signature alone loses c and k. Changing the right lift by 2πik subtracts that amount. A further left exponential erases it. E(x,1)=exp x with zero log witness for 1. E(u,E(x,1))=exp u−x only when the induced witness is x. These identities justify a limited rewrite with side conditions.

With log t supplied as a leaf, the depth-one tree E(log t,y) separates every fixed jet under terminal amplification. Choose y=exp(t+t^(−N)) versus exp(t), with real logs. Multiply the output by t^N to obtain −1 versus 0. With an exact domain observation E(1,E(log t,y)) already separates them (negative nonzero has a continuous log, zero has none). The conservative evaluator may decline to supply the negative witness. The interpreter is sound for lifted semantics, assuming every leaf witness exponentiates to its value. Each internal node subtracts that chosen logarithm and carries a valid witness when it can construct one. This induction does not establish principal-branch semantics. Agreement at every node follows if every logarithm used has imaginary part in (−π,π]. For y = −1, a witness −iπ gives E(1,y) = e + iπ, whereas the principal branch gives e − iπ. It is incomplete whenever a witness cannot be synthesized.

## 5. A decidable finite-limit extension beyond single lifts

**Analytically proven using a classical transcendence theorem.** Consider finite sums c exp(P(t)), with c in ℚ(i) and P a polynomial over ℚ(i). Combine identical polynomials and remove zero coefficients. Then a finite complex limit exists exactly when each remaining polynomial is constant or has real part tending to −∞. Sum the constant terms for the answer. This is implemented in blocks.py. ZERO denotes identical cancellation, distinct from a computed numeric limit 0.

Proof. Split each P=R+iQ+d, with R,Q real polynomials vanishing at 0 and d constant. Order the finitely many R by eventual size. Distinct ones differ by a polynomial escaping to one of the two real infinities. Within each R combine the equal Q. Each resulting coefficient is a sum of c exp(d) over distinct algebraic d with nonzero algebraic c, hence nonzero by the linear independence form of Lindemann–Weierstrass (see [Eberl's formalization](https://isa-afp.org/browser_info/current/AFP/Hermite_Lindemann/outline.pdf)). The application code uses exact polynomial equality and does not approximate these coefficients.

For a nonconstant real polynomial S, the average of exp(iS) on [T,2T] tends to zero. On this interval eventually S' has fixed sign, monotone absolute value and minimum m bounded below by a positive constant. Integrating by parts with factor 1/(iS') bounds the integral by 2/m plus the variation of 1/S', at most 1/m. Divide by T. Expanding the squared modulus of a phase block now gives limiting mean square equal to the sum of squared coefficient magnitudes. A nonempty block cannot tend to zero. It can tend to a constant only if all nonconstant phases are absent, by subtracting that constant and repeating.

If the largest R grows, divide by exp(R). A finite limit would force the normalized sum to zero. Lower blocks vanish uniformly on late tails because phase sums are bounded, contradicting the mean square test. If all R decay the sum vanishes. Otherwise the top R is zero and the constant-limit criterion applies. This proves the rule and also precludes hidden exact zero identities after grouping. Failure of a finite limit leaves both sphere escape and nonconvergence possible, as exp(t) and exp(t)(1+exp(it)) demonstrate.

## Formal scope

ExpLimits.lean **formally verifies** the two real-part criteria in §1 by specializing mathlib's complex exponential filter results. Escape is expressed by the cobounded filter on ℂ. It also verifies exp(E(log t,y))·y=exp(t) given witnesses for t and y, with the EML node expanded in the statement. This yields an invariant even when changing the right sheet. These results supplement Separation.lean. The sharp weighted quotient, continuous interpolation, geometry and polynomial sum theorem remain analytic proofs.

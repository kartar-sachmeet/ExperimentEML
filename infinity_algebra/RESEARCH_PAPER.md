# How much information must survive a pole?

### Relative precision, complex tail germs and lifted exponential-minus-logarithm trees

**Abstract.** A limit identifies all paths escaping in modulus. This identification fails as soon as one allows interactions between divergent and vanishing paths. We characterize the coarsest adequate equivalence for a family of multiplicative experiments on continuous complex units. At a prescribed amplification w the invariant is relative agreement to little-o of 1/w. On finite logarithmic spectra this becomes an inclusive coefficient cutoff. With arbitrary amplification even eventual equality can be recovered from zero-limit observations. A separate obstruction rules out continuous access to all relative-limit tests on a compact metric enrichment for real rates.

## 1. An operational question

At t→+∞ let f=exp(t+1/t) and g=exp t. Both point north and have positive direction. Even f/g→1. Yet t(f/g−1)→1 and t(g/g−1)=0. Whether they may share a record depends on what a later computation can ask. Throughout, records are compared by the identifications they make. We do not minimize storage in bits.

A germ is a continuous complex function on a tail modulo eventual equality. A unit has a continuous logarithm on some tail. Its log magnitude F is unique and its real phase G is unique up to an integral number of turns. The ambient ring has zero divisors. It cannot be replaced without loss by a field whose every nonzero element admits division. See [foundations](MATHEMATICAL_FOUNDATIONS.md).

## 2. Exact precision

Take words made of a variable, synchronized unit parameters, multiplication, inversion and conjugation. Observe only the sphere limit of v(W−1), including failure to converge, with 1≤v≤w. Then the exact equivalence is

    w(f/g−1) → 0.

Necessity follows by comparing to g itself. For sufficiency the relative perturbation of any fixed word is D=1+o(1/w). Its centered output Y becomes DY+v(D−1). This change and its inverse preserve every sphere limit. The argument is valid even for paths that wind indefinitely. The quotient resembles valued-field leading-term structures, particularly [Flenner's RV](https://arxiv.org/pdf/0910.2682), but the observation test here is a limit on a continuous shared clock.

For w=t^B in the implemented rational dictionary, retain every coefficient of both log coordinates at or above t^(−B), modulo the constant integral turn. A quotient converging to one has a small continuous log after removing a fixed integral turn, and exp h−1 is asymptotic to h near zero. Ordered scales now give the cutoff. Sheet-sensitive logarithm contexts require separate data.

With arbitrary weights there is no fixed cutoff. Even if a difference is supported in ever narrower intervals, choose late points where it is nonzero and interpolate a positive continuous amplifier making its magnitude at least one there. Translation and the test for convergence to zero then separate any two distinct germs. The [full proofs](THEOREMS.md) also show why allowing only polynomial weights is strictly weaker.

## 3. Arithmetic and discovery

Expanding the class by addition demands care. The sum 1+exp(it) has recurring zeros. A certified disk around one permits a factored logarithm in a restricted dominant-term case. Beyond single lifts, a separate finite-limit test handles sums of polynomial exponentials over Gaussian rationals. It combines equal terms exactly, groups by real growth and uses orthogonality in long-interval means to rule out cancellation of distinct polynomial phases. Theorem 5 states the proof and the role of Lindemann–Weierstrass.

In an EML tree a right log witness carries a sheet. At x=log t and y=exp(at+i b t²+c) the selected node value is (1−a)t−i b t²−c−2πik. The output exposes offsets and sheets after leading cancellation. Its exponential times y always equals exp t. The computational search found eight collision groups among 148 specialized trees, all accounted for by z=exp x in that environment. They do not establish new universal identities.

## 4. Geometry

An oriented cylinder keeps direction at each pole. Compactified coefficients and a residual phase yield a finite-dimensional compact space of marked observations. The continuous projection forgets the marks. Universal continuous relative-limit readout is impossible in a second-countable space for the real family exp(at). Testing against a fixed a gives 1 at that rate and either zero or infinity at every other rate. Therefore each rate would be isolated, producing an uncountable discrete subspace. The [geometric analysis](GEOMETRY.md) specifies the product topology, dimensions and group actions. The [viewer](sphere.html) illustrates the distinction between projected and retained data.

## 5. Evidence and limitations

The tailored normalizer recovered all 112 constructed targets. SymPy limit and direct gruntz each matched 54 of the 63 directly comparable scalar or fixed-ray labels and all 14 additional controls. Both returned a positive pole on one analytically negative principal power. This is a signed discrepancy, invisible after sphere projection. Shared templates, cache effects and the narrow input language prohibit general performance claims. See [measurements and derivations](BENCHMARK_RESULTS.md).

Lean verifies the translation separation lemma, its encoding consequence, the two exponential pole criteria and the lifted EML invariant. The main precision and geometry arguments are analytic. Arb gives finite-clock enclosures. These levels of evidence are distinct. The [hypothesis ledger](CONJECTURES.md) records H1–H7 and the [literature comparison](LITERATURE_REVIEW.md) explains why no priority claim follows.

The answer changes with the operations. For fixed relative precision a quotient suffices. For unrestricted amplification a lossless encoding of the germ is necessary. A geometric display can preserve selected marks while leaving exact limiting comparisons to a discontinuous symbolic operation.

# A decorated sphere and a continuity obstruction

**Analytic construction.** Distinguish the ordinary sphere, a direction boundary and a space of marked states. For x=tanh F, u=exp(iG), define

    P(x,u) = (sqrt(1−x²) Re u, sqrt(1−x²) Im u, x).

For finite F this is inverse stereography with zero south. Numerically put e=exp(−|F|) and use 2e/(1+e²) in place of the square root, avoiding cancellation near the poles. The height may round to ±1 prematurely. The retained spectrum is authoritative. Very large arguments also lose machine phase precision. The viewer bounds |G|≤4·80^1.5+3<2866. Its trails include earlier nonnegative clocks, while the theory uses only tails.

The closed cylinder C=[−1,1]×S¹ is a compact Hausdorff two-manifold with boundary, the oriented direction resolution of both poles. P is continuous, bijective off the ends and collapses each boundary circle. It gives a quotient map by compactness and Hausdorffness. Direction at infinity here is the phase of z, opposite to the angle of local coordinate 1/z. Persistent winding does not converge on this cylinder.

For fixed positive p,q consider marked states

    D = C × [−1,1]² × S¹,
    marks = (a/(1+|a|), b/(1+|b|), exp(id)),

recording F=a t^p+c, G=b t^q+d. The forgetful map drops marks and applies P. This product is a compact Hausdorff manifold with corners of dimension five, pole fibers of dimension four. With Euclidean product metrics these are also Hausdorff dimensions by local bi-Lipschitz charts. The box endpoints include ideal infinite coefficients. Finite marked states over the interior are dense. This construction enriches the interior too. It is a compactification of independent marked observations, not a claim that every boundary point occurs on a fixed family trajectory. For example negative a cannot lead to the north pole. An arbitrary initial phase mark is independent of the instantaneous direction in the ambient space.

For a convergent record of the particular family, replace instantaneous u by the demodulated phase exp(i(G−b t^q)) and retain the clock to reconstruct u at finite times. Along each trajectory that phase is constant, even for b≠0. At a pole it gives a residual circle. With this modification P applied to the residual angle is a demodulated projection and only agrees automatically with the original projection at the ends. Storing a real lift instead of its phase introduces a noncompact real axis. Finite dictionaries can append more compactified coefficients. A countably infinite product remains compact metrizable, but contains cubes of every finite dimension and cannot be a finite-dimensional manifold. Dimensions always refer to the specified ambient model, never to a unique geometry of infinity.

**Symmetry.** Rotations of z shift instantaneous and residual angles together, conjugation reverses both and negates b, inversion negates x, both angles and both coefficients. These generate O(2) × C₂ on marked states since inversion composed with conjugation is the commuting radial flip. On the sphere this is the full orthogonal stabilizer of the unordered pole pair (preserve the axis and its orthogonal complement). On the cylinder positive dilation adds a constant to F, extending continuously to the ends. Including these gives the transformations z↦λz, λ/z, λ conjugate(z), λ/conjugate(z), λ∈ℂ*, the holomorphic and antiholomorphic Möbius stabilizer by the zero/pole locations. Full sphere rotations moving the marked poles cannot act equivariantly by homeomorphisms on C because singleton and circle fibers differ.

**Obstruction.** No continuous arithmetic on the ordinary compact sphere can extend multiplication at (∞,0). The paths (t,c/t) give arbitrary nonzero c. Even retaining both directions leaves distinct positive c unresolved. More strongly, suppose states encode f_a=exp(at) for a in a real interval, and each test X↦lim X/f_a into the sphere extends continuously on the encoded subspace. The open disk about 1 of radius 1/2 isolates a, since every other output is 0 or ∞. An uncountable discrete subspace is impossible in a second-countable space (choose a distinct basis element for each singleton). Thus no compact metric enrichment, even one with additional interior marks, supports all these tests continuously. This concerns real rates and continuity of limiting observations. Exact rational symbolic comparison is compatible with discontinuity. The product D stores data but does not evade the obstruction.

**Viewer scope.** sphere.html renders P plus a side inspection of the synchronized family a,0,−a with common phase bt and zero offsets. The marks appear as text, not five spatial axes. Inversion and conjugation affect all three paths. The separate cancellation microscope always uses its labeled fixed pair.

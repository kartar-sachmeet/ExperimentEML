# Exact operations and practical mappings

**Established identity.** For E(a,b)=exp(a)−log(b) over real b>0, E(a,1)=exp(a) and E(x,e)=expm1(x). For positive a, E(log a, E(b,1))=a−b. The repository's [Lean arithmetic](../lean/EML/Arithmetic.lean) extends generated logarithm recovery to nonzero complex inputs after exponentiation. Branch and nonzero hypotheses matter. A real log of a negative activation is invalid.

**Implementation.** The frozen path normalizes the pooled vector, multiplies by three, optionally changes geometry, applies E(x,e) via expm1 with a safety clip at ±8 and normalizes again. Zero maps to zero. Shared numerical processing is deliberately small. Hashes, FFT, pattern extraction, normalization, PCA, fitting and dense projections use host arithmetic. This is an EML nonlinearity test, not an all-EML training pipeline.

| Operation | Reusable implementation | Extra work |
|---|---|---|
| Measurement | Patch extraction and small EML projection in models_jepa2 | New host renderer, histogram, hash and spectrum. A native FFT, tree traversal or phase unit would need a different implementation. |
| Projection and aggregation | Sign and zero flags, addition of log magnitudes, exponentiation, signed reduction. Native LogMuP uses paired exponentials. | New adapter weights and padding. The fixed R1 schedule does not expose arbitrary 192×16 products. |
| Attention | Existing R1 causal QKV, RoPE, softmax and value reduction | Preserve one-dimensional order or train positional features upstream. Symmetric masks or geodesic bias require new support. |
| Normalization | Existing model RMS scaling and residual additions | Experimental unit norm and PCA are different. Keep them external. |
| Reconstruction | Existing vocabulary projection for text | A patch decoder, inverse spectrum or graph head needs new weights and output handling. |

**Numerical observation.** benchmark.py expands signed-log products on the learned adapter and compares their float64 sum with dense multiplication. See the maximum gap in BENCHMARK_RESULTS. This test pays for logs and an exponential per product without table reuse. It does not bound integer accumulation error. The repository's Qwen datapath instead uses base-two logs with 18 fractional bits, explicit zero tags, lookup interpolation and shift-add arithmetic. Mapping to zero DSPs still consumes logic and bandwidth.

**Geometry.** Write z=a+ib, r=|z|=exp(u). Substitution gives (2a,2b,r²−1)/(1+r²) = (sech(u)cos θ,sech(u)sin θ,tanh(u)); the squared length is one. Reciprocal maps (X,Y,Z) to (X,−Y,−Z). Rotation changes longitude. At zero use the south pole without a phase. The numerical implementation uses bounded inputs and subtracts the zero image before the EML transform. Each adjacent pair gives a separate sphere. The polar arm uses log1p(r) and circular features with a zero mask. Adjacency does not establish physical quadrature. Real vectors keep simple distances, complex channels allow rotations, unit normalization removes global scale, product spheres bound individual channels, and hyperbolic distance may suit trees at the cost of metric and precision changes. Hyperbolic and mixed curved kernels were not benchmarked.

**Counterexamples.** At r=10¹⁰ float64 Z rounds to one while X can still be nonzero. For larger unbounded inputs compute sech via 2exp(−|u|)/(1+exp(−2|u|)) and retain original u and phase when needed. Even this can underflow. In binary64 (10¹⁸+1)−10¹⁸ is zero. A separate residual channel would preserve the unit term before cancellation. As in Infinity Information Algebra, a pole alone cannot encode arbitrary subleading corrections. A finite hierarchy can run out of precision.

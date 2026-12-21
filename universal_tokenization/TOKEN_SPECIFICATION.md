# Token and observability contract

Use a finite list of (v,x,s,p,c) with sequence-level domain axes and units. A fixed lattice may imply x by index and s by convention. Phase p is optional when encoded in v. Confidence c is absent for exact observations and needs a calibrated noise model when supplied. Missingness requires a mask distinct from physical zero. The in-memory reference uses sparse-valued dense 192-vectors for clarity. Pooling sums contributions and discards metadata. Only pooled values enter the frozen computation. Python object size and working buffers exceed the reported serialized sizes.

| Domain | Minimal sufficient data under stated objective | Trade-off |
|---|---|---|
| Text | Ordered bytes with known encoding for exact strings. For the finite caption grid eight bits identify all states. | Character or subword dictionaries must be reversible for losslessness. Here SHA-256 modulo 192 word counts lose order. |
| Images | On a fixed grid exact pixels suffice. Seven bits classify the still equivalence classes in this world. | 4×4 block means in position-indexed RGB slots. Follow-up replaces green with normalized counts of six-neighbor patterns around chromatic pixels, weighted by 8. |
| Video | Eight bits on this grid. General video needs timing and spatial samples. | Three frames compressed to middle red and blue plus signed temporal difference of summed channels. Motion sign would be ambiguous after temporal averaging. |
| Audio | Four bits for the 16 different impact waveforms. General waveforms require sample rate and samples, or an invertible complex transform. | Eight nonoverlapping windows of 256 samples, first 120 FFT magnitudes averaged in fives. Phase and high frequencies are lost. |
| Symbolic expressions | Eight bits for these scene programs. General syntax needs ordered operators, arity and leaves, plus references for shared DAG nodes. | The pilot hashes words and drops brackets, so nested structure is not recoverable in general. |
| Point clouds and manifolds | Coordinates and features modulo any required permutation symmetry. Add connectivity if the task distinguishes meshes with the same points. | Local charts need transition rules. Spherical patches need seam and measure conventions. |
| Sensors and scientific fields | Samples, units, calibration and time or grid unless fixed. A known d-dimensional linear field admits d independent scalar measurements. | Irregular sampling needs quadrature weights. Error bars matter for likelihood tasks. |

The finite bit counts are exact minima for fixed-length classification under the enumerated renderer, via counting and indexing distinct outputs. They do not price the dictionary. Other rows give conditional sufficiency or necessary distinctions, with no claim of a universal minimum. No geometry, sensor or general program dataset was trained.

A common width permits batching. A common number format permits bit interchange. A common operator set permits kernel reuse. A shared coordinate frame also fixes axes, origin, units and order. Shared semantics additionally require agreement on the factors of interest. Weight sharing constrains functions, while a world model needs compatible dynamics. The same physical path requires a compatible schedule, memory and instruction stream. None of these stronger properties follows solely from tensor shape.

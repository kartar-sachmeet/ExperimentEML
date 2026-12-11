# Resident argon force core

The historical EML resource counts predate the ROM-content check. The updated synthesis and routing scripts verify the lookup tables before mapping. The previously reported EML mapping needs a fresh run for hardware comparisons.

This experiment streams one unordered pair per clock for 108 atoms. Coordinates enter once per force call. Periodic minimum-image distances, the cutoff, the C4-switched Lennard–Jones potential, and equal-and-opposite force accumulation all run in RTL. The host advances PEFRL using the returned forces.

The EML configuration uses two pipelined real lanes from the companion chip. They implement the same reciprocal DAG as the earlier compiler experiment, with a negative logarithm followed by an exponential. This backend wires those gates directly. The matched control replaces the two gates with a normalized fixed-point reciprocal and three Newton refinements. Both configurations use the same pair traversal and force hardware.

## Reproduce

From the ExperimentEML root, use a companion checkout with generated lane headers and ROMs in `build/lane`, a C++ compiler, and Verilator 5.

```sh
python -m experiments.argon_resident_force --chip /path/to/eml-chip --trajectory
YOSYS=yosys experiments/argon_resident/synth.sh /path/to/eml-chip
```

The first command prints JSON. It accepts `--verilator /path/to/verilator`. Omitting `--trajectory` runs the three snapshots and the invalid-frame recovery test. The synthesis command targets Xilinx 7-series with Yosys and the slang plugin. Set `USE_EML=0` to map the Newton control. Set `OUT_EDIF=/absolute/path/core.edif` to export the mapped core for place and route. The out-of-context map omits I/O and clock buffers. Its counts cover the core and its scalar interface. A board transport and pin/timing constraints still have to be supplied.

## Interface and limits

- Coordinates and box length use signed 48-bit fixed point with 30 fractional bits. The host reduces positions into the periodic box. A call writes 324 coordinates, samples the box on start, clears the accumulators, considers all 5,778 pairs, and drains the pipeline. The benchmark reads 324 force components and one potential energy through 64-bit scalar reads. Forces and energy also have 30 fractional bits.
- The specialized core admits a box length up to 8 and minimum squared separation of 0.75 in reduced Lennard–Jones units. A closer pair or an out-of-domain coordinate invalidates the frame. The benchmark rejects invalid frames and tests recovery on the next valid frame.
- The three snapshots use the original binary64 force routine as the accuracy reference and the optimized native periodic wrapper as the timed CPU baseline. The optional trajectory uses independent binary64 energy diagnostics and the original fine-step Verlet radial-distribution reference. Every EML force in that trajectory is computed by RTL.
- The time projection charges one clock per interface word, compute and drain cycles, and measured host coordinate packing and result unpacking. Physical link latency, board timing, power, and host–device software overhead require measurements. The implementation retains quadratic pair enumeration as the atom count grows.

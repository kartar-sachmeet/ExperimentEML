# Particle trajectory and spatial Fourier measurements

The Verilator experiment loads 108 positions and velocities, starts one trajectory, and runs 700 PEFRL steps of length 1/70. Positions and velocities use signed Q30 fixed point. The box is periodic, the mass is one, and the force core retains its squared-distance guard of 0.75 and cutoff of 6.25. Within each update, three arithmetic paths advance x, y, and z together. Each of four force evaluations per step still visits all 5,778 candidate pairs.

Every seventh step, six accumulators read one particle per clock for 108 clocks. Along each axis they sum the complex exponential of the particle phase at wavelengths L and L/6. The ROM rounds phases to the nearest of 1,024 bins and stores sine scaled by 32,767. The wave sums are diagnostics. The force calculation uses the particle positions.

## Reproduce

From the repository root, with the companion eml-chip checkout and its generated lane tables available, run

```sh
python -m experiments.argon_trajectory_run --chip /path/to/eml-chip --verilator /path/to/verilator
python -m experiments.argon_synthesis /path/to/eml-chip /tmp/argon-map --yosys /path/to/yosys
python -m experiments.wave_chain
python -m experiments.wave_phase_eml --chip /path/to/eml-chip
```

The simulation checks the uploaded state, a double-precision PEFRL step, trajectory energy drift, the radial distribution against a 10,000-step Verlet reference, and all 600 complex coefficients against direct double-precision sums on the same positions. It also checks termination on overlapping particles and restart with zero steps. Snapshot reads used by the test harness consume zero simulated clocks and never feed back into the integrator. The cycle count starts at launch and ends at completion. A real transfer would add framing, serialization and host costs. Endpoint positions and velocities require 7,776 payload bytes total for upload and download. Exporting all wave samples adds 4,800 bytes.

The mapper checks every lookup table against its source hex file before technology mapping. The standalone trajectory core has a word interface. Board wiring, physical timing, and serial transport for this top are separate work.

The spring-chain experiment uses a separate CPU implementation. The forward FFT maps periodic displacements and velocities into independent linear modes. The direct formula advances each mode by a specified number of discrete Verlet steps. The doubling variant squares the same two-by-two update matrix repeatedly. Both inverse-transform the result and compare positions and velocities against a compiled C loop. The benchmark measures one requested endpoint. Computing every intermediate state is a different workload.

The phase probe uses the companion four-lane compiler and its built Verilator multiprocessor testbench. It samples 64 chain modes and replays the emitted programs against bit-exact model outputs. Its error metric compares against the double-precision 4,096-step phase factor. For the one-gate variant the host supplies the final wrapped angle. FFTs, transforming state, transfers, and phase preparation are outside the measured kernel cycles.

## Compiling a force expression

The endpoint compiler takes one-dimensional velocity Verlet dynamics, a fixed time step, a boundary condition, and the requested step count. For example,

```python
from eml.verlet_compile import compile_verlet

plan = compile_verlet("(right-center) + (left-center)", sites=4096, dt=.05, steps=4096)
q_final, v_final = plan.run(q_initial, v_initial)
```

It collects the coefficients of the three neighboring positions and checks for a periodic, symmetric, restoring force with constant coefficients. It derives one rotation per spatial frequency using the discrete Verlet update. The zero-frequency mode of an unpinned chain advances by uniform translation. Recognized plans can emit a four-lane phase kernel via `plan.compile_eml_phase(emlc, target)`. For other supported expressions and fixed boundaries the host executes ordinary Verlet steps. The compiler currently selects by mathematical applicability. Short horizons can favor a compiled stepping loop.

## Buffered nonlinear forces

Use `python -m experiments.argon_trajectory_run --chip /path/to/eml-chip --compare-buffered` to simulate both pair schedules. The comparison checks the positions and velocities of every atom at the end of all 700 steps, plus the energy, radial-distribution, and Fourier diagnostics. Use `--buffered` with the synthesis command to map this variant.

A rebuild issues all 5,778 pairs through the existing force pipeline and stores pairs within radius 2.7. A reuse call streams those stored indices; it recomputes periodic distances and applies the original 2.5 cutoff and nonlinear EML force. During the normal force-accumulator clear, the controller compares each coordinate to its saved position using periodic minimum-image displacement. It rebuilds when any component moves more than 0.057. This bounds each atom’s motion by sqrt(3) times 0.057 and the change in pair distance by less than the 0.2 buffer. A box change, a previous error, or an empty list also triggers a full scan. Timings include saving the reference coordinates and draining the force pipeline.

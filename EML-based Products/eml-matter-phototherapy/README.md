# Matter and phototherapy inverse-design benchmark

Two reduced kinetic models run on the native DagArenaN engine. The first finds irradiation and temperature combinations that keep predicted excess vacancies below an assumed limit. The second searches synthetic optical phantom settings that produce a large modeled tumor response while limiting healthy-tissue response and oxygen depletion.

## Run

From this directory, use the repository virtual environment and the built native library in `../../eml-core-rs`. The recorded benchmark requires the Radeon NAVI14 Vulkan device with fp64 support. Each run also executes the native CPU backend.

```bash
../../.venv/bin/python matter_phototherapy.py alloy --regime WTaCrV
../../.venv/bin/python matter_phototherapy.py pdt --depth-mm 4 8 12
../../.venv/bin/python benchmark_matter_phototherapy.py
../../.venv/bin/python -m pytest test_matter_phototherapy.py -v
```

The benchmark writes all grid curves, equilibrium certificates, response intervals and optima to [matter_phototherapy_report.json](matter_phototherapy_report.json). Device capabilities, timing and the experimental accelerator proposal are in [hardware_profile.json](hardware_profile.json).

## Radiation-damage model

The state variables are excess vacancy and interstitial site fractions. In reduced time, the common generation-minus-recombination term is

$$
G=F(1-C_v)(1-C_i)-2(D_v+D_i)C_v C_i.
$$

The rates are $\dot C_v=G-sD_v C_v$ and $\dot C_i=G-sD_i C_i$. Here $F$ is 0.001 times normalized flux, combining incident flux and displacement cross-section. Mobilities follow $D_j=D_{0,j}\exp[-E_j/(k_BT)]$. The prefactors are chosen so the reduced mobilities at 1,200 K are 0.20 and 0.90. Comparisons across temperatures retain the Arrhenius ratio. Irradiation drives this system out of thermal equilibrium.

| Scenario | Vacancy / interstitial migration barriers (eV) | Reduced sink strength | Assumed creep ceiling |
|---|---:|---:|---:|
| W host | 1.66 / 0.013 | 1.0 | 1,480 K |
| EUROFER-like Fe host | 0.67 / 0.34 | 1.4 | 1,100 K |
| WTaCrV-like sink scenario | 1.66 / 0.013 | 3.0 | 1,480 K |

The alloy names identify benchmark regimes. The Fe and W vacancy barriers are published host-material values. The interstitial choices follow published Fe and W mobility studies. The WTaCrV-like case deliberately keeps the W barriers to isolate sink strength. Prefactors, sinks, swelling proxy and creep ceilings are scenario assumptions. Measured material qualification requires composition-specific transport, stress, exposure history, thermal equilibrium vacancy data and creep/swelling measurements. [Fe/W rate-theory table](https://escholarship.org/content/qt7nd7n47c/qt7nd7n47c_noSplash_d5b6b7c95a890c781e54e29477cada26.pdf) · [W interstitial mobility](https://doi.org/10.1007/s42864-026-00388-7) · [Fe interstitial barrier comparison](https://www.sciencedirect.com/org/science/article/pii/S2633540925004761)

Each scenario covers 32 temperatures at 20 K spacing and 32 fluxes. The GPU advances both species for 48 explicit Euler steps per trajectory and records every eighth step. Each trajectory uses a fixed rate-scaled step reported in the JSON. The window uses the analytic steady state, so it does not assume the transient converged. Its lower boundary is the first sampled temperature below the excess-vacancy threshold of 0.025. A null lower boundary means the grid supplied no qualifying point at that flux.

At equilibrium the two sink losses agree, hence $C_i=(D_v/D_i)C_v$. Substitution gives a quadratic. The solver uses the cancellation-resistant smaller-root formula, encloses both rate residuals around zero to below $10^{-55}$, and checks both continuous-time Jacobian eigenvalues are strictly negative using 256-bit Arb. Zero flux gives zero excess defects. This is homogenized mean-field rate theory. Spatial displacement cascades, defect clusters, void nucleation and grain-resolved molecular dynamics require additional models.

## Oxygen-dependent phantom

Depth is in millimeters at the interface and centimeters inside the attenuation law. The remaining optical controls, exposure time, uptake and response are normalized. The benchmark supplies no mapping from those controls to a patient light source or drug dose.

1. With $L=\exp(-\mu z)$, the local light field is $I=I_0 L[1+0.2(1-L)]$.
2. A quasi-steady sensitizer triplet drives a Type-II production coefficient $q=c_{PS}U I/(1+I)$. Tumor uptake is 1 and synthetic healthy uptake is 0.07.
3. Oxygen starts at 1 and cumulative reacted dose at 0. The equations are $\dot O=p(1-O)-qO$, $\dot D=qO$, with $p=0.65$. The GPU compiles optical transport, the exact constant-rate propagator, coupled state updates and the Hill readout into EML forests. Increasing irradiance can reduce oxygen and reacted dose per incident fluence.
4. The response proxy is $D^4/(1+D^4)$. It represents a synthetic cooperative apoptosis switch. Its calibration determines how reacted dose translates into cell survival. [Macroscopic singlet-oxygen dosimetry](https://pmc.ncbi.nlm.nih.gov/articles/PMC3071971/) · [Preclinical fluence-rate and oxygenation study](https://pubmed.ncbi.nlm.nih.gov/9652753/)

The optimizer ranks 96 control triples by worst-case tumor response. It requires tumor response at least 0.90, healthy response at most 0.05, and oxygen at least 0.40 in tumor, adjacent healthy tissue and overlying tissue. It reports an empty window when no candidate qualifies. The baseline assumes uniform perfusion and selective uptake. Setting `--healthy-uptake 1` tests how much the window depends on that assumption.

### Interval interpretation

The effective attenuation coefficient varies continuously from 0.85 to 1.15 times 0.9 per cm. The buildup-adjusted light decreases with attenuation and depth because the derivative of $L(1+0.2-0.2L)$ with respect to $L$ is positive on $[0,1]$. Oxygen decreases with increasing $q$. The balance $D(t)=1-O(t)+p\int_0^t (1-O(s))\,ds$ shows that cumulative dose increases with $q$. Oxygen reaches its time minimum at the end of exposure. Thus endpoint evaluations enclose the entire attenuation interval, the healthy surface bounds overlying tissue, and the deepest tumor bounds minimum response. The shallowest tumor bounds maximum depletion. Arb evaluates those endpoints at 256 bits and takes their interval hull. Interval widths include the prescribed physical-parameter variation.

Both engines carry the grade **MEAN_FIELD_RATE_THEORY_SIMULATION**. **CERTIFIED_ARB_256B** applies to the mathematical enclosures under the stated inputs. GPU parity is a finite fp64 replay. Clinical translation would require measured optical and uptake distributions, tissue-mimicking phantom validation, oxygen and singlet-oxygen dosimetry, biological endpoint validation and independent device validation. There is no device-control interface.

## Recorded results

All 3,072 alloy trajectories passed the GPU/CPU tolerance of $10^{-11}$. Qualifying windows occurred at 32 of 32 fluxes for W, 8 for the Fe-host scenario and 32 for the engineered-sink scenario. Eight normalized PDT settings passed across the full 4–12 mm slab, with all other phantom assumptions fixed. The DAG comparison uses independent input registers across stages. Shared output and constant subcircuits reduced 1,289 independent gates to 784 in the combined forest. Each stage executes on its actual input batch.

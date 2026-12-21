# R1 latency on one RTX 4090 and the F2 design

**The RTX 4090 was 217.5× faster on the two-decision test.** On a physical F2 the R1 arithmetic self-check passed in three runs, but the control guard also detected a denied command on all three. Treat these as diagnostic measurements. The image fails the full acceptance check.

## Physical board on December 17, 2026

[Board register dumps and host log](r1_shell/half/board.txt) · [calculated metrics](r1_bounds.json) · [comparison script](../../hardware/r1_cloud/compare.py)

One f2.6xlarge in us-east-1b, slot 0, private image agfi-04341ae4b9db030fa, 50 MHz R1 and 250 MHz HBM. Each run started from a cleared and reloaded slot and freshly verified memory. A single start command requested BOS 151646, greedy choice 692, then cached choice 151649. The [counter](../../hardware/r1_f2/smoke.sv) advances from launch until done or fault. The 64-lane fixed-point design and the BF16 GPU agree on these two decisions. That does not establish general model parity.

| Observation | Core clocks | At 20 ns per clock | Final status |
|---|---:|---:|---|
| 1 | 568,604,400 | 11.372088 s | 0xaf |
| 2 | 568,557,228 | 11.371145 s | 0xaf |
| 3 | 568,510,216 | 11.370204 s | 0xaf |

The third run also measured **11.370741 s** with the host monotonic clock from the launch write to observed completion, including polling. The first two host processes exited on the guard before completion and their final register dumps were read separately. The third host preserved the error, waited for completion and returned failure after recording the result. Upload took 2.821075 s and verification 3.264315 s on that run. Both are excluded from the speed ratio, as are GPU setup and upload. Comparing one diagnostic host interval with a warmed GPU median applies only to this short, batch-one workload.

- Initial staging failed with a 1 MiB XDMA timeout at 0x1000100000. Adding the pinned SDK's aws_clkgen_deassert_resets call and reloading allowed all three staging and full readback checks to complete.
- [Status decoding](../../hardware/r1_f2/atg.sv) gives 0x2f for both memories ready, launched, done and arithmetic passed. Actual 0xaf also sets 0x80 (command denied). The core and AXI error bits are clear. Both token registers and all 169,027,168 weight beats matched in every run. No physical training was performed.
- The three implementations and physical image used crossing.sv SHA-256 `5531ca56185378a2be0248cf82311fd3448f8b0b265ee7ae7ebd4d8f2fc96ce8`. A [reverse patch](r1_shell/half/restore_measured.patch) reproduces that file from the corrected source in a scratch checkout. The source correction requires a new build, image and board validation. The existing AFI remains diagnostic only.

### Duplicate command regression

The pinned HDK [OCL decoder](https://github.com/aws/aws-fpga/blob/c0671419010779e0ebcc136987ba2c8fd167b063/hdk/cl/examples/cl_mem_perf/design/cl_mem_ocl_dec.sv#L254-L284) registers its request and then observes the registered strobe to set slv_did_req. The prior [crossing](../../hardware/r1_f2/crossing.sv) queued every asserted cycle. With a one-shot core, the first launch can execute while a repeated write sets denied. The board has no per-command trace, so the exact bus sequence is inferred from the RTL and controlled replay.

The enhanced [control test](../../hardware/r1_f2/test_r1_control.sv) issues three reads and one intentionally invalid write without starting inference. The old design passed the data checks but delivered six reads and two writes. The source correction captures a new assertion once and retains the pending request until accepted. The same Xsim test then counted three reads and one write and passed. See the [before and after log](r1_shell/half/control.txt). The corrected host still returns failure for a denied command even when the token checks pass. Its AWS mock tests detected the wrong signature and corrupted readback and passed the clean case.

To reproduce the negative control apply the reverse patch in a disposable copy before preparing the half variant and run the HDK control test below. Require both the transfer counts and the pass marker. Rebuild the corrected source in a separate checkout. The measured image cannot validate the correction. For physical tests use [board.sh](../../hardware/r1_cloud/board.sh) only on a dedicated slot with the matching SDK checkout and verified files. The three runs described above used the original image with a corrected host. Preserve their failure flag.

## Resources

The campaign watchdog estimated $4.3589 for the builder and $1.0197 for the board, totaling $5.38 of the $20 AWS compute budget for this cycle. The prior standalone build was a separate $0.37 estimate. The RunPod estimate was about $0.12 of $5. These are runtime estimates, excluding incidental storage, transfer and taxes. Both EC2 instances reached terminated and the pod was deleted. The temporary private bucket was removed after archiving the findings. The private diagnostic AFI remains available for inspection.

## GPU measurement on December 17, 2026

One RunPod Secure Cloud RTX 4090, driver 595.112.13, PyTorch 2.4.1+cu124, Transformers 4.48.3, BF16, SDPA, batch one. The [raw record](r1_runpod.json) includes checkpoint SHA-256, per-call samples, losses and peak allocated tensor bytes. The timed intervals begin with inputs and weights on device and end after a CUDA synchronization. They include Python dispatch and exclude setup, compilation outside the call, tokenization, weight upload and returning the result to the host.

| Workload | Warmups | Measured | Median | Peak allocated |
|---|---:|---:|---:|---:|
| Prefill ID 151646 and feed back one greedy choice using KV cache | 3 | 15 | 52.277 ms | 3.57 GB |
| Full BF16 SGD update of 1,777,088,000 parameters | 2 | 7 | 116.770 ms | 7.13 GB |

All measured inferences returned 692 then 151649. Training then used the sequence [151646, 692, 151649] repeatedly, with three input positions and two supervised next-token predictions. Each step zeroed gradients, computed causal language modeling loss, ran backpropagation and applied SGD with learning rate 0.0001, no momentum and no FP32 master weights. A check found 1,121 changed entries across two output rows after nine updates. Small updates can round away in BF16. This tiny repeated example measures step cost only. It supplies no estimate of tokens needed to train a useful model, sustained long-context throughput or time to convergence.

## FPGA bound

The [smoke test](../../hardware/r1_f2/smoke.sv) requires 169,027,168 accepted 32-byte weight beats for the same decisions. The [adapter](../../hardware/r1_f2/bridge.sv) asserts at most one valid output per cycle, even when both halves of its 64-byte input line are used. The standalone core includes weight readers, KV transfers and a constant interface. It has four 256-bit weight interfaces. The full-shell [adapter](../../hardware/r1_f2/atg.sv) arbitrates those four reads, KV reads and constants through one AXI read path. One weight beat per core tick is the best case even with zero memory latency. The following times are [calculated floors](r1_bounds.json) for two decisions, excluding compute, crossing delays, arbitration and transfers to the device.

| Core and HBM clocks | Worst setup / hold slack (ns) | Setup failures | Weight floor | Ratio to 4090 median |
|---|---:|---:|---:|---:|
| [83⅓ MHz from main](r1_shell/div3/summary.txt), H2 | −1.965 / 0.000 | 592 | 2.028 s | 38.8× |
| [100 MHz reference](r1_shell/ref/summary.txt), H2 450 MHz | −0.052 / +0.008 | 236 | 1.690 s | 32.3× |
| [50 MHz divided reference](r1_shell/half/summary.txt), H0 250 MHz | +0.050 / +0.005 | 0 | 3.381 s | 64.7× |

[100 MHz checkpoint](r1_shell/ref/record.txt) timing failed entirely in the 450 MHz HBM domain. The reference domain itself achieved +0.259 ns setup slack. A further experiment could keep the 100 MHz core and change only HBM to H0. The two existing variants change both clocks. The [50 MHz checkpoint](r1_shell/half/record.txt) passed all specified timing constraints. All [529,376 routable nets](r1_shell/half/route.rpt) routed. Its [R1 hierarchy](r1_shell/half/core.txt) used zero DSPs. [DRC](r1_shell/half/drc.rpt) reported three warnings including a cascaded buffer on the divider and one advisory. The timing audit also flags 35 PCIe clock pins without a clock and 883 endpoints unconstrained due to constant clock. These qualifications matter when interpreting the pass.

Only the 50 MHz checkpoint was submitted for private AWS image creation. The package used clock recipes A1/B2/C0/H0 and shell 0x10052623. The [host](../../hardware/r1_f2/host.c) verifies all three staged regions, both output tokens and the accepted beat count. Host launch-to-done includes polling. The hardware counter covers a separate interval.

The earlier [adapter replay](r1_atg_replay.txt) took 289,941,078 simulated core clocks with a synthetic memory model. At 12 ns per clock this would take 3.479 seconds. This is a projection, not a physical result. The R1 FPGA inference controller has no backward pass, weight-gradient path or optimizer. FPGA training time and a training speed ratio are therefore unavailable.

## What training already works

[Training reuse map](../TOOL_INVENTORY.md) · [AWS adapter and trace record](r1_adapter.json) · [R1 block measurements](R1_SOFTWARE.md)

1. A frozen, freshly initialized LogMuP byte LM accepted a trainable linear projection of 24 real DeepSeek embedding rows. AdamW updated all 49,152 projection parameters. Loss on the same synthetic labels fell from 5.5602 to 3.3205 in 16 updates. This verifies gradient flow only. The 256-output head still predicts bytes.
2. Independently, one bounded scalar per row drove the existing B1+B2 trainer in CXXRTL. Sixteen updates used 166,032 simulated cycles. The existing board.check oracle compared 4,194,304 words across memory snapshots with zero mismatches. This second test uses a scalar teacher and different weights. It cannot time the adapter or a DeepSeek training step.
3. For real decoder gradients start with hardware/r1_cpu_block and hardware/r1_gpu_block. Their 16-position layer-zero SGD timings and the full-model CUDA timings use different targets and workloads.

Run the adapter in a disposable builder checkout with the pinned checkpoint, a Python 3.12 .venv containing NumPy, PyTorch, safetensors and yowasp-yosys, and g++ available. The original run staged only the selected bytes from the verified model. The revised row reader uses safetensors and the shared checkpoint check. The slicing function passed a round trip with the archived rows on AWS, including reordered duplicates. Compare rows_sha256 before comparing losses.

```bash
set -eo pipefail
t=hardware/eml_training/integrated_b1_b2
.venv/bin/python -m hardware.r1_cloud.rows /tmp/eml-r1/model.safetensors > rows.bin
mkdir -p output
bash "$t/build.sh" sim output
bash "$t/build.sh" bench output
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python hardware/r1_cloud/adapter.py
.venv/bin/python -m hardware.r1_cloud.compare
```

## Reproduction

On an authorized remote GPU in the RunPod PyTorch 2.4.0 Python 3.11 CUDA 12.4.1 Ubuntu 22.04 image, run `bash hardware/r1_cloud/gpu.sh` from a fresh checkout. The [wrapper](../../hardware/r1_cloud/gpu.sh) now imports the existing R1 revision and downloads the tokenizer files as well so [gpu.py](../../hardware/r1_cloud/gpu.py) can use deepseek_r1.check. The recorded run checked the identical model and config digests directly. No timed code changed. The revised downloader has not been rerun on a GPU. Save result.json before releasing the pod. The original single-stream download was too slow. The measured run used HTTP range requests for the remaining checkpoint bytes and verified the assembled digest before executing the same Python benchmark. The wrapper for the original download was cancelled after the result was saved. The pod was deleted and absence verified. No AWS GPU was used.

## Reproducing the AWS shell work

Use a dedicated, automatically terminated FPGA Developer AMI builder with Vivado 2025.2 and the [pinned AWS HDK](https://github.com/aws/aws-fpga/tree/c0671419010779e0ebcc136987ba2c8fd167b063). The following commands run on the builder. Each variant needs a fresh checkout. Keep the simulation overlay through synthesis because the ROM paths are absolute. The actual parallel runs used distinct directory names to prevent collisions. They used the same source variants and project layout.

```bash
set -eo pipefail
repo=$PWD
cd "$HOME/aws-fpga"
source hdk_setup.sh
export hdk="$PWD/hdk"
cd "$repo"
variant=half  # div3, ref or half
recipe=H2
if [[ $variant == half ]]; then recipe=H0; fi
python3 -m hardware.r1_cloud.prepare "$hdk" "$variant"
export CL_DIR="$hdk/cl/examples/cl_r1_64"
cd "$CL_DIR/verif/scripts"
make TEST=test_r1_control AXI_MEMORY_MODEL=1 >"$HOME/control.log" 2>&1
grep -F 'R1 OCL accepted writes=1 reads=3' "$HOME/control.log"
grep -F 'R1 CONTROL PASS' "$HOME/control.log"
export CL_DIR="$hdk/cl/r1stage/cl_mem_perf"
cd "$CL_DIR/build/scripts"
tag=$(date -u +%Y_%m_%d-%H%M%S)
for flow in SynthCL ImplCL; do
    ./aws_build_dcp_from_cl.py --cl=cl_mem_perf --mode=xdma_shell --aws_clk_gen \
        --flow="$flow" --tag="$tag" --clock_recipe_hbm="$recipe"
done
ls -lh ../checkpoints/*"$tag".post_route*.dcp
```

Inspect status, timing, DRC and route reports before packaging. Vivado can exit successfully while producing a VIOLATED checkpoint. Never submit that checkpoint. The [HDK control test](../../hardware/r1_f2/test_r1_control.sv) checks the signature, idle bits and invalid-command response. The seven-stream test exercises the actual XPM FIFO types with artificial stalls. Neither test transfers the full weights through the AWS shell. The separate [serialized memory replay](R1_HDK.md) tested the arithmetic and routing of memory requests before clock crossings.

The first synthesis failed inside encrypted AXI wrapper sources. Including their definition header explicitly exposed the next issue. An unencrypted diagnostic synthesis showed that the AWS compilation unit's default net type rejected R1 inputs declared with logic. The [staging script](../../hardware/r1_f2/shell_stage.py) restores the standalone default for these files only, includes the AXI header, and preserves the expected cl_mem_perf directory name. Final synthesis used encryption. The [first floorplan](r1_shell/floorplan.txt) assigned a large core to the former test master's region with 621 required RAMB36 blocks and 516 available. Removing that assignment left all customer logic inside the AWS customer area. No timing exceptions were added.

The [div3 build record](r1_shell/build.txt) includes the tool version and source hashes. Vivado reported missing constraints for three unused DDR variants, two DDR exceptions that matched no pins and two attempts to set IOSTANDARD on GT terminals. The [route report](r1_shell/div3/route.rpt) shows all 530,645 routable nets connected. The [timing summary](r1_shell/div3/summary.txt) shows 592 setup failures. The largest delay violation was the DDR-ready crossing. The failed image stayed off the board. The [R1 hierarchy](r1_shell/div3/core.txt) used zero DSPs. The surrounding design includes vendor logic with DSPs.

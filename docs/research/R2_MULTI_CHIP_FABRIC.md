# R2 multi-chip inference and Q10 sharding

[Simulator](../../hardware/r2_fabric/simulator.py) · [Full grid, sensitivity and verification](R2_MULTI_CHIP_FABRIC.json) · [Tests](../../tests/test_r2_fabric.py)

**Start with eight chips for the 70B collective experiment.** With 64 tiles per die, B=4, T=2,048 and center8+k2, eight-way ring TP gives 27.45 modeled tokens/s. Switching to a binary tree gives 28.16. Doubling the ring's bandwidth at fixed startup gives 27.46. Measure collective startup and row utilization before budgeting more lanes. For V3, test expert balance first. At 16 chips, balanced EP gives 13.90 tokens/s versus TP's 5.90 and single-batch PP's 2.98. Pure CP cannot hold the replicated weights.

These are analytic scenarios using [R2 pre-layout activity](R2_SILICON_ARCHITECTURE.md). Only the sharding arithmetic ran on real weights. There is no routed multi-chip system, measured inference rate or equal-quality result. The [64-document study](R1_FULL_BLOCK_LOG8_64DOC.md) tested Q10 **residuals** with Q14 products. Its quality estimates do not transfer to the proposed Q10 products below.

## Decode scaling

Aggregate tokens/s across the batch, NVLink4 ring, center8+k2, B=4 and T=2,048. A dash means insufficient HBM. The last two columns give minimum TP counts at 80 decimal GB per die, first for this case and then B=32, T=32,768.

| Model | 1 | 4 | 8 | 16 | 64 | Min | Min long |
|---|---:|---:|---:|---:|---:|---:|---:|
| DeepSeek-R1-Distill-Qwen-1.5B | 82.47 | 152.85 | 170.90 | 176.96 | 106.16 | 1 | 1 |
| Llama 3 8B | 34.74 | 97.72 | 96.36 | 108.51 | 78.59 | 1 | 2 |
| Llama 3 70B | 6.00 | 18.25 | 27.45 | 26.57 | 24.07 | 1 | 6 |
| DeepSeek V3 671B | — | — | — | 5.90 | 5.07 | 10 | 64 |

### Time to first token and energy

Same workload at eight chips except V3 at 64 to fit BF16. TTFT is seconds for one causal prompt batch through final logits. Compute includes idle leakage. Energy is mJ per decoded token across all chips. Totals use unrounded values.

| Model | TTFT | Compute | SRAM | HBM | Mesh | Fabric | Total | center8 total | INT8 / FP8 proxy | BF16 total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R1 1.5B | 43.13 | 20.82 | 1.74 | 18.98 | 0.093 | 0.116 | 41.75 | 37.16 | 40.75 | 62.95 |
| 8B | 80.72 | 43.53 | 5.88 | 66.36 | 0.249 | 0.353 | 116.37 | 108.86 | 115.91 | 195.34 |
| 70B | 288.46 | 223.00 | 49.31 | 569.18 | 1.243 | 1.762 | 844.50 | 823.65 | 858.19 | 1543.62 |
| V3 | 517.14 | 4915.53 | 145.43 | 1590.57 | 17.98 | 50.92 | 6720.43 | 6570.84 | 7586.04 | 9566.04 |

INT8 and BF16-input Q14 use their own tile activity. FP8 uses INT8 byte layout, scales and identical logic as a proxy because there is no FP8 tile trace. BF16 uses no peaks on the wire. Center8+k2 costs slightly more than INT8 on the two smaller models. Large TP groups can waste power on replicated heads, small row blocks and waiting.

JSON `grid` crosses all four models, five formats, B in {1,4,16,32}, T in {2048,32768} and each applicable standalone mode. `by_chips` reports 1/4/8/16/64 ranks. Invalid PP depths and failures to fit have no speculative rates. `minimum_chips` searches integer counts, including beyond the grid. Null means no count fits that layout. `sensitivity` crosses both tiers, ring/tree and one-at-a-time perturbations for 70B TP8 and V3 TP16. For 70B the NVLink4 ring gives 9.21, 27.45, 30.15 and 30.15 tokens/s at 16, 64, 128 and 256 tiles. The final doubling raises energy from 931 to 1,122 mJ/token.

## Physical assumptions

| Interface | Send GB/s | Startup ns | pJ/bit | Basis |
|---|---:|---:|---:|---|
| UCIe | 500 | 2 | 0.5 | One mm at an assumed 1 TB/s/mm aggregate. [Consortium energy range](https://www.uciexpress.org/post/how-ucie-will-enable-broad-chiplet-adoption) and [revision 1 targets](https://tmng-al.uspto.gov/resting2/api/casedoc/cms/case/99231699/tmdocument/20250612064611159321SPE0013.pdf#page=25) |
| NVLink4 | 450 | 1,500 | 3 | [900 GB/s bidirectional](https://www.nvidia.com/en-us/data-center/nvlink/), 2–4 pJ/bit scenario with [secondary estimate near 4](https://blog.doubleword.ai/nvlink-scale-up) |
| NVLink5 | 900 | 1,500 | 3 | [1,800 GB/s bidirectional](https://www.nvidia.com/en-us/data-center/nvlink/), same latency and energy for isolation |
| InfiniBand NDR | 50 | 3,000 | 10 | [400 Gb/s port](https://docs.nvidia.com/networking/display/400g100gpam4ovdev/Linking-DGXs%2C-Switches%2C-ConnectX-7-%26-ConnectX-8-Adapters%2C-and-BlueField-3-DPUs-Overview), assumed remote path |

NVLink and NDR startups and NDR energy are explicit engineering assumptions. Startup includes logical message overhead. Each logical edge costs one transfer, with full send bandwidth, independent receive and no contention, framing, switches or retries. UCIe is a short-reach chiplet comparison. Extending that rate across a switched package would require validating reach and bisection. Vary bandwidth, startup and bit energy separately by ½× and 2×, except NVLink energy at 2 and 4.

On die, use 4×4, 8×8, 8×16 or 16×16 meshes. One router and one link cycle per hop follow the [Garnet model](https://www.gem5.org/documentation/general_docs/ruby/garnet-2/). Assume 16 B/cycle and 0.06 pJ/bit/hop using the 1 mm [NoD wire estimate](https://people.kth.se/~mebr/assets/files/y-%20NoD%20Network-on-Die%20as%20a%20Standalone%20NoC%20for%20Heterogeneous%20Many-core%20Systems%20in%202.5D%20ICs.pdf#page=5) as an optimistic proxy. Sweep all three independently by ½× and 2×. A corner multicast takes (X+Y−2) hops plus serialization, with one copy per spanning-tree edge for energy. Each tile holds 64 complete output rows for four contexts, consuming one Log8 byte per input component plus a 4-byte vector peak. **Zero inter-tile partial sums.** Charge full-tree broadcast even with idle leaves. Assume distributed local weight banks and direct HBM feeds. Router logic, collecting finished outputs, weight routing and fabric staging are excluded.

## Schedules and accounting

Every inter-chip path uses rounds × α + critical bytes / send GB/s in ns. Energy uses total transmitted bytes × 8 × pJ/bit. With P ranks and N elements per collective:

- **TP** shards attention heads and MLP channels. O and down each require a linear 4N-byte AllReduce, including separate shared and selected expert outputs. A ring takes 2(P−1) rounds of 4 ceil(N/P) bytes per rank. A binary tree takes 2 ceil(log₂ P) full-message rounds on its critical path and 2(P−1) messages systemwide. Scaled formats also reduce a maximum per token before split-input dots so shards agree on a peak. Assume global weight peaks precomputed. Vocabulary rows split for final logits. Sampling, embedding fanout and local collective arithmetic are excluded.
- **PP** assigns contiguous floor-divided layer ranges. One unsplit batch traverses P−1 boundaries serially. This measures latency without pipeline overlap. At hidden size H, Log8 sends H+4 bytes versus BF16's 2H. At H=4096 that saves 49.95% in payload and proportional SerDes energy.
- **EP** stripes sequences over owners and partitions routed experts. Pairwise all-to-all dispatch and return cost two sets of P−1 rounds per routed layer. Each top-k assignment sends the PP vector both ways with expected remote fraction (P−1)/P. Critical bytes use the busiest source's batch fraction. Balanced cyclic expert selection touches min(256,8 × tokens) weight sets per layer, with padded tail groups. No skew, routing IDs, dropped tokens or overlap. B=1 degenerates to one source.
- **CP** partitions positions with replicated weights. Prefill circulates KV blocks for P−1 rounds as in [ring attention](https://arxiv.org/abs/2310.01889), charging communication serially. Decode gathers remote blocks to one query owner. Centered keys share the first reference, provisioned on each rank. For equal K/V widths the payload is 1, 1.5 or 2 B/component for center8, center8+k2 or BF16, plus a 4-byte peak per scaled head and pass. V3 uses 192 K and 128 V components, giving 1.6 B/component with k2 before scales.

Dimensions come from the local R1 config, [8B](https://huggingface.co/ByteResearch/Llama-3-8B-Instruct/blob/main/config.json), [70B](https://huggingface.co/NousResearch/Meta-Llama-3-70B/blob/main/config.json) and [V3](https://huggingface.co/deepseek-ai/DeepSeek-V3/blob/main/config.json). V3 represents the [671B total, 37B active](https://arxiv.org/abs/2412.19437) family. Three dense layers precede 58 routed layers with one shared and eight selected experts of 256. Cache **expanded** heads, duplicating the rotary key, with replicated low-rank input projections. Compressed MLA could substantially change the capacity ranking. Long Llama contexts are stress tests beyond original Llama 3 training length.

Capacity is exact for the specified persistent layout. Count both embedding and head, row scales, norms, QKV biases where present, all resident experts, KV, scales and 32-bit center anchors. TP pads head groups and intermediate widths uniformly, replicating KV above the KV group count. PP uses the largest stage. EP replicates dense weights. Reserve no HBM workspace, allocator slack, or runtime buffers. The 80 GB budget and the inherited 256 GB/s are independent design choices.

Reuse [R2 system assumptions](../../hardware/r2_tile/system_energy.py) at 10 ns, 101 clocks per 64 issues, 18 vector clocks per drain, 5/32 pJ/bit SRAM and 3.97 pJ/bit HBM. Each projection stages weights once per active matrix and rereads per quartet. Serialize tile and scalar work, divide by occupied row blocks with whole waves, overlap HBM and multicast via their maximum with compute, then sum phases. Charge leakage on every tile throughout. Causal prefill uses mean history (T+1)/2, ideal KV reuse and balanced CP work. Decode reads T−1 and writes one. Attention parallelism and vector operations are proxies. Long dots assume local depth extension. SRAM capacity, spill, process scaling, thermal feasibility, host, cooling and control remain unmodeled.

## What zero divergence establishes

[Verifier](../../hardware/r2_fabric/verify_sharded.py) uses the [R1 kernel](../../experiments/eml_lm_scaling/r1_q14_kernel.cpp) sign, exponent and coefficient table. For exponent sum e, truncate each unsigned Q14 magnitude by four bits before applying sign, giving Q10. Zero codes contribute zero. Normalize full rows once before slicing. A shard never rounds a partial sum. The successor ring reduces then gathers padded chunks. Each term belongs to exactly one shard and integer addition is associative within range, so every completed chunk equals its unsharded sum. Reapply the same pair of peaks, divide by 1024, cast to float32, then encode once per output vector.

A term is bounded by 1024. At depth 8,960 the absolute bound 9,175,040 fits signed 25 bits, including every intermediate subset. At 28,672 it does not. Use signed 32-bit transport and accumulation for wider model dots. The verifier rejects overflow at 25 bits on every shard and reduction step.

Layer 14 Q, O and MLP down use real BF16 weights converted to float32, with four seeded Gaussian inputs each. An independent direct dot oracle matched single-chip 64×4 tiles. All 18,432 outputs at each of TP 2, 4 and 8 matched on every replica, **zero differing bits** in sums, Log8 bytes and float32 peaks. Maximum absolute Q10 codes were 11,566, 14,645 and 21,947 respectively. Hashes are in the JSON. This checks partition invariance for the proposed arithmetic, without claiming numerical equivalence to the existing Q14 RTL.

## Local reproduction

From this worktree use the parent checkout's environment. The report reruns the real-weight check. Pytest regenerates the analytic results without a checkpoint.

```bash
export PYTHONPATH=/tmp/r1-timing.DRR1XM/lib OMP_NUM_THREADS=2
py=../../.venv/bin/python
model=/tmp/r1-timing.DRR1XM/model
"$py" -m hardware.r2_fabric.verify_sharded "$model"
"$py" -m hardware.r2_fabric.report "$model"
"$py" -m pytest -q tests/test_r2_fabric.py
git diff --check
```

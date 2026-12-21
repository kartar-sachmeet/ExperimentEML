# Direct32 native read reset candidate

**HOLD. Local RTL demonstrator for 2026_12_19-101811 only.** This exercises the native read boundary and a proposed main-clock status filter. It is separate from the overlay, host executable and routed build. See the [split-reset evidence](cdc_review.md) for the original failures and timing holds.

## Why freeze both queues

Direct32 records a descriptor when the AR FIFO accepts a request. Physical acceptance may come much later. Resetting the return FIFO alone loses a stalled beat. Resetting only the reader and request path can leave a return for a discarded descriptor. An empty descriptor queue after reset cannot prove the slave has stopped sending responses. Physical IDs are zero, so the next run cannot distinguish an old response by tag.

[guard.sv](../../../hardware/r1_f2/reset_candidate/guard.sv) captures three independent requests in each domain using separate asynchronous-assert, synchronous-release reset synchronizers and sticky fault flops. The roots are active-high core reset, active-low native rst_n and active-low hbm_axi_rst_n. There is no raw cross-domain reset OR. Only a separate supervised cold reset clears the latch with the request inactive. A trip after startup locks out the entire run, including idle ports.

[kernel.svh](../../../hardware/r1_f2/reset_candidate/kernel.svh) replaces the native kernel fragment in the fixture. It keeps the archived converter reset logic. A trip blocks new pushes and pops, masks return VALID, resets the Direct32 descriptor state and asserts h_fault. Contents can remain on invalid buses. Consumers must share the reader reset because a stalled internal VALID can disappear. A registered physical AR stage keeps address, length and VALID through a core or request trip until handshake or shared bus reset. No second AR replaces it. RREADY stays low in quarantine. Once claimed, ownership stays with the kernel until cold, even if h_owner falls. A stopped slave or an outstanding response can therefore block progress indefinitely by design.

At the modeled main-domain status boundary, safe_status overrides even raw_status 47 (done and passed) with 0x40. This sets protocol fault and clears ready, done and passed. The current host checks mask 0x50 before accepting done. The fixture drives a synthetic status word. Integration must apply this filter at the final status reply, qualify launch and reset the reader client, preserve fault visibility outside the resetting controller, and abort on lost replies. ATG normally latches launched and the controller can retain FINISH. Simply lowering ready cannot implement this contract. The host reads status before counters and tokens. A reply already consumed cannot be recalled. A real design needs end-to-end invalidation through result acceptance, including any pending configuration replies.

## Required full restart

1. Invalidate the run and all outputs. Stop DMA and new launches. Use a supervisor independent of the three local requests. Assert cold with the core, request and physical resets. Cold must also reset or isolate the physical peer, mux, outstanding interconnect traffic, master queues and status path. Establish that no old response can arrive after release. A software retry, elapsed delay or overlap of the three requests alone is insufficient.
2. Keep clocks running through reset. Cold closes the interfaces and drives each FIFO reset via two write-clock registers. Hold cold through the required FIFO reset interval and local reset releases. Allow each trip synchronizer to clear and its latch to sample cold. The fixture holds all resets for 48 ref periods, then cold alone for 16 more. These are simulation stimuli, not qualified pulse limits. Do not reassert FIFO reset during a prior reset-busy sequence.
3. Release cold. Each domain uses an eight-stage reset synchronizer. Ref and AXI report local flush completion and inactive local FIFO busy flags. Main waits for both synchronized reports and converter ready, then returns release to both domains and waits for acknowledgements before exposing normal status. Keep the client and host inactive through startup. Reload and verify memory before a fresh launch. No independent warm restart is supported.

The supervisor and peer guarantee are **new integration requirements**. No such signal or guarantee was established in the archived shell. Never wire cold to a local reset or derive it from coincident requests.

## Local reproduction and observations

From the repository root run

```bash
source ~/.local/share/r1-direct32/20261219-timing/env
python3 -B -m unittest discover -s tests -p test_r1_reset_candidate.py -v
TMPDIR=/tmp bash hardware/r1_f2/check_direct32.sh
```

The [test runner](../../../tests/test_r1_reset_candidate.py) stages in /tmp. It checks the reference-clock crossing and reader against the two staged build hashes. The baseline uses the existing CDC reproducer. The candidate exposes the existing channel busy wires as outputs in scratch, leaving FIFO parameters and handshake logic unchanged. The archived direct.tgz extraction passed cloud/inputs.sha256 locally. Compared crossing, reader, test_native, both native fragments, native.py, reference_clock.py, ATG and HDK adapter byte-for-byte with the checkout.

Icarus reproduced the baseline live AR, stranded descriptor and stale R, plus the passing joint restart. The [candidate fixture](../../../hardware/r1_f2/reset_candidate/test.sv) passed the following checks with 10 ns ref and 4 ns main and AXI clocks, AXI offset 0.5 ns.

| Stimulus | Observed at candidate boundary |
|---|---|
| AXI clock paused for 36 ref periods during cold release | No join or reader acceptance until clock resumed |
| 32 ports, one 16-beat burst each, AR and R stalls | 512 checked beats, correct tags, data, last and counts |
| Physical reset during stalled AR | VALID cleared, status fault, no reissue |
| Request reset with two descriptors per port | First AR held through 16 stalled AXI cycles and accepted once, second blocked, late R backpressured |
| Physical reset with stalled single beat, then all three local resets without cold | No restart or data delivery |
| Final beat stalled after one beat consumed, 2 ns physical, core plus request, core-only or request-only pulse | Synthetic success suppressed, sticky fault, no valid return, empty descriptors and zero counters through 80 ref cycles of attempted reuse |
| Full cold restart and distinct fresh payload, then bad physical RID | One fresh beat per port, then reader fault on bad RID |

The separate unchanged Verilator reader regression passed 12,800 independently stalled bursts (108,181 words), consecutive transfers, partial reset, eleven faults and stalled VALID checks. It does not include the candidate wrapper.

## Open gates

The ideal queue and synthetic busy delays cannot establish vendor XPM behavior, minimum pulse capture, reset recovery/removal, metastability safety, clock-loss handling or hardware ordering at coincident edges. Verify reset distribution, enable timing, busy sequencing and the added AR register with vendor simulation, CDC/RDC analysis and physical timing. The run assumes legal initial ownership transfer and actual physical reset on hbm_axi_rst_n. It does not exercise the HDK mux, DMA, independent master AW/W/B, the full controller, queued OCL transport or real host. No throughput equivalence, synthesis, routed timing or board result is claimed. The original FIFO payload override by FP 283 remains unresolved. No constraint or waiver changes.

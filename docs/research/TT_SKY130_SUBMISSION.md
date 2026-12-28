# R1 Log8 SKY130 submission checklist

The [standalone package](../../hardware/tt_r1_log8_reuse/) targets one digital
1×1 tile. It uses the [SKY Verilog template at 9b7c4c5](https://github.com/TinyTapeout/ttsky-verilog-template/tree/9b7c4c5441c83268b3e53596b471a4e92a3e2ab5)
and its `ttsky27a` actions.

**Official CI update (23 December 2026):** Published to [kartar-sachmeet/tt-r1-log8](https://github.com/kartar-sachmeet/tt-r1-log8) (`commit 5f6ad2f`) — **all official Tiny Tapeout SKY130 GitHub Actions PASSED** (`test` [51289819349](https://github.com/kartar-sachmeet/tt-r1-log8/actions/runs/51289819349), `docs` [51289819560](https://github.com/kartar-sachmeet/tt-r1-log8/actions/runs/51289819560), and `gds` [51289819399](https://github.com/kartar-sachmeet/tt-r1-log8/actions/runs/51289819399): `2,490` cells, `16,493.3 µm²`, `+6.973 ns` worst-case 9-corner setup slack at `25 MHz / 40 ns`, `+0.120 ns` hold slack, `0.264 mW`, `gl_test` PASS, **`19/19` official precheck PASS**). For actual wafer fabrication, the design was also ported and **submitted to `Tiny Tapeout IHP 27a` (`ihp-sg13cmos5l`, `50 MHz`, `tt_um_kartar_r1_log8`)** — see [TT_IHP27A_SUBMISSION.md](TT_IHP27A_SUBMISSION.md). Physical chip delivery and RP2040 bring-up remain pending fabrication.

## Local checks

From the ExperimentEML root with pytest, PyYAML and Docker available, run

```sh
python3 -m pytest -q tests/test_tt_submission.py
cd hardware/tt_r1_log8_reuse
test/run_icarus.sh --verilator
python3 host/run_tiny_llm.py
python3 host/verify_deepseek_slice.py
python3 host/verify_deepseek_slice.py --fixture
# With native Icarus and make in a Python 3.11 virtual environment
python -m pip install -r test/requirements.txt
make -C test
python -m cocotb_tools.check_results test/results.xml
```

The local LibreLane 3.0.17 image ran the endpoint test in both Icarus and
Verilator. Yosys checked for zero $mul cells after hierarchy selection,
process lowering and optimization. The exact archived pe.sv also contains
uninstantiated INT8 and BF16 alternatives. Only Log8 is reachable. Native
Icarus 13 and cocotb 2.1 passed the 60-edge protocol test.
[Support tools a329b99](https://github.com/TinyTapeout/tt-support-tools/tree/a329b99ef7e38e8c7953c06e2a02fb94bf67dbdd)
passed --check-docs and --create-user-config with SKY130A, generating the
161 × 111.52 µm outline. Generated configuration stays out of the export.

| Workload | Local result |
|---|---|
| Seed 730, one layer, width 8, FFN 16, two query heads, one KV head, vocabulary 16, initial ID 1 | All 64 packed binary64 logits identical, greedy IDs 6, 4, 1, 2 in both runs |
| Local /tmp/r1-timing.DRR1XM/model/model.safetensors | First 8 rows × 128 columns of model.layers.0.self_attn.q_proj.weight, BF16 quantized to Log8, synthetic seed 417 input, 2,084 clocks, 0 differing output bits |
| Signed Q14 slice outputs | -16065, -35732, 6860, 5518, 8774, -10297, 7, -11919 |

The independent scalar product oracle rounds the fractional power before
shifting. Both decodes use the same host RMSNorm, rotary positions, causal
GQA with KV caching, SwiGLU and residual arithmetic. All seven linear
maps and the tied output projection go through real Icarus pin transfers
in the device run. Equality concerns this quantized fixture. Language
quality, full stories260K checkpoint inference and original BF16 logits
remain untested. See the [host instructions](../../hardware/tt_r1_log8_reuse/README.md)
for the optional checkpoint format, serial setup and USB framing.

### Timing limits

The micro-model takes 7,072 rising edges in 336 frames for four tokens.
Each output pair costs one reset, eight cold loads and 16 edges per
four-term block including bank count and result reads. Reads carry the
next bank. At 25 MHz (40 ns) the ideal pin-only ceiling is 14,140 tokens/s.
That assumes one transfer per clock with zero host delay.

The MicroPython bridge single-steps the clock. An illustrative budget of
100 µs per edge, 2 ms round-trip overhead per frame and 100,000 bytes/s
of aggregate USB payload gives 0.7072 + 0.672 + 0.5792 seconds, or 2.04
tokens/s before host work. These are adjustable assumptions, not board
measurements. Use --edge-us, --frame-ms and --usb-Bps for calibrated
values. The measured line on --backend rp2040 includes host inference and
serial waits. The sim line measures local simulator wall time. Only a
mock exercised the board API and serial framing here.

## Export and publish

1. Choose a new output directory outside the worktree. Run the following
   from the ExperimentEML root. The script refuses an existing destination
   and stages only the standalone files on a fresh main branch.

   ```sh
   hardware/tt_r1_log8_reuse/scripts/export_tt_repo.sh "$HOME/tt-r1-log8"
   cd "$HOME/tt-r1-log8"
   git status --short
   git diff --cached --check
   test/run_icarus.sh
   python3 host/run_tiny_llm.py
   ```

2. Confirm the author, project name, license and optional Discord field
   in info.yaml and review the datasheet. The project author defaults to
   the repository license attribution. Check top-module uniqueness on the
   selected shuttle. Compare all workflow tags with its official template.
3. Create an empty public GitHub repository named tt-r1-log8 without
   starter files. Enable Actions and select GitHub Actions as the Pages
   source under Settings → Pages for the viewer. Use the actual owner below.

   ```sh
   git add -A
   git diff --cached --check
   git commit -m "Submit R1 Log8 2x4 for Tiny Tapeout SKY130"
   git remote add origin https://github.com/OWNER/tt-r1-log8.git
   git push -u origin main
   git rev-parse HEAD
   ```

4. Inspect the test, docs and gds workflows on that exact SHA. Require
   successful hardening, precheck, gate-level cocotb and viewer jobs.
   Download and archive the GDS and reports. Check pinout, outline,
   power, DRC, LVS, antenna, utilization and setup/hold at every required
   corner. Placement targets 70% given the [prior local 61% layout](R1_CHIP_LOG8_REUSE.md).
   The project clock is set to 25 MHz (`CLOCK_PERIOD: 40` ns in `src/config.json`
   and `clock_hz: 25000000` in `info.yaml`), matching that local 40 ns physical
   trial (`+12.532 ns` slow-corner setup slack with nominal RC; `+24.567 ns`
   typical; `+29.228 ns` fast). Official shuttle hardening, multi-corner RC
   extraction, gate-level cocotb and precheck remain required on the pushed SHA.

## Shuttle submission

1. Follow the [official guide](https://www.tinytapeout.com/guides/advanced-workshop/submit-your-design/).
   Sign in with GitHub at [Create project](https://app.tinytapeout.com/projects/create).
   Paste the standalone repository URL and choose Create Project.
2. Select the matching open SKY130 shuttle. Verify the imported commit,
   digital 1×1 allocation, documentation, clock, project identity and
   action artifacts. Check the deadline and review pricing, terms and
   any optional board order before authorizing checkout.
3. Submit the project and confirm its accepted status in the portal.
   Record the shuttle, project ID, SHA and receipt. After any new push,
   rerun all checks and explicitly update the portal submission before
   the deadline. Verify its SHA again.
4. When hardware arrives, confirm the matching firmware and project
   index. Run the [manual ±4 test](../../hardware/tt_r1_log8_reuse/docs/info.md)
   first, then repeat the fixture and slice over USB. Record actual
   wall times separately from the 25 MHz target.

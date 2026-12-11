# Arty A7-100T board experiment

The historical route in `result.json` predates the ROM-content check. Replaying its original elaboration command produced unknown bits throughout the EML lookup tables. Rebuild with the updated route script before using its clock estimate for a performance comparison.

The board wrapper sends a complete 108-atom force call through the onboard USB-UART. The serial path is for checking numerical results on a board. The native 100 MHz oscillator drives the core; the UART uses 100 clocks per bit. Button 0 resets the frame parser and the core.

## Reproduce

Use the companion chip checkout with its generated lane headers and ROMs. From the ExperimentEML root:

```sh
python experiments/argon_resident/arty/verify.py /path/to/eml-chip build/argon_resident/arty
YOSYS=/path/to/yosys NEXTPNR=/path/to/nextpnr-xilinx \
  experiments/argon_resident/arty/route.sh /path/to/eml-chip build/argon_resident/arty
```

The first command uses Verilator 5 and accepts an explicit executable via `--verilator`. It simulates the UART start, data, and stop bits for the middle snapshot, compares the resulting forces and potential with the original binary64 force routine, and exports the transmitted and received bytes. The routing command uses Yosys with the slang plugin and openXC7 nextpnr with the XC7A100T device database. It requests a 100 MHz clock and retains timing reports even when the target is missed. Inspect `route.log` and `route.json` before using any generated configuration.

## Board protocol

Use 1,000,000 baud, 8N1, little-endian, and one request at a time. The request consists of a single byte `0xA7`, a signed 48-bit Q30 box length, and 324 signed 48-bit Q30 coordinates in atom-major XYZ order. The response consists of a status byte (0 means valid), 324 signed 64-bit Q30 force components in the same order, and one signed 64-bit Q30 potential energy. A truncated frame can be cleared with button 0. Send the next request after the last stop bit of the previous response.

On a programmed board, `check_board.py PORT build/argon_resident/arty` uses pyserial to send the verified fixture, time the transaction, and compare every returned word with the simulation. This script opens only the named serial port. Neither build script programs a board.

Pin assignments follow the [Digilent Arty A7-100 master constraints](https://github.com/Digilent/digilent-xdc/blob/master/Arty-A7-100-Master.xdc).

"""Replay host commands against RTL or an exported zero-delay gate netlist."""
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import argparse
import shutil
import subprocess
from hardware.r1_chip.host import (Cycle, ReferenceChip, encode_dot_transaction,
                                   quantize_int8, quantize_log8)

HERE = Path(__file__).resolve().parent


def stimulus(paired, dots):
    rng = Random(417)
    yield Cycle(rst_n=0, ena=0)
    # Random protocol traffic plus deterministic full dots and disabled writes.
    for i in range(1024):
        yield Cycle(rng.randrange(256), rng.randrange(256), rng.randrange(2), int(i % 91 != 0))
    for n in range(dots):
        x, w = rng.randbytes(16), rng.randbytes(16)
        if n < 4:
            x = bytes([1, 128, 129, 127][n:n+1])*16
            w = bytes([129, 127, 1, 128][n:n+1])*16
        for cycle in encode_dot_transaction(n % 2 if paired else 0, x, w, check_count=True):
            if rng.random() < 0.12:
                yield Cycle(rng.randrange(256), 3, 0)
            yield cycle


def workload(mode, dots):
    """Identical real-valued input streams, pre-encoded per lane."""
    rng = Random(417)
    encode = quantize_int8 if mode else quantize_log8
    yield Cycle(rst_n=0)
    for _ in range(dots):
        operands = [encode(rng.uniform(-1, 1)) for _ in range(32)]
        yield from encode_dot_transaction(mode, operands[:16], operands[16:])


def replay(paired=True, dots=128, gates=None, cells=None, trace=None):
    model = ReferenceChip(with_int8=paired)
    stream = stimulus(paired, dots) if trace is None else workload(trace, dots)
    pairs = ((c, model.step(c).uo_out) for c in stream)
    params = '' if gates else f'#(.WITH_INT8({int(paired)}))'
    simulate(pairs, gates, cells, trace is not None, params=params)


def simulate(pairs, gates, cells, dump, *, top="tt_um_r1_dot", params=""):
    """Compare all three output buses after every command, optionally tracing gates."""
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        with (folder/'vectors').open('w') as f:
            for count, (c, expected) in enumerate(pairs, 1):
                print(c.ui_in, c.uio_in, c.ena, c.rst_n, expected, file=f)
        (folder/'replay.sv').write_text("""
`timescale 1ns/1ps
module replay;
  supply0 VSS;
  supply1 VDD;
  reg clk=0, ena, rst_n;
  reg [7:0] ui_in, uio_in, expected;
  wire [7:0] uo_out, uio_out, uio_oe;
  integer file_id, n=0;
  TOP PARAMS dut(.*);
  initial begin
    TRACE
    file_id=$fopen("vectors","r");
    while ($fscanf(file_id,"%d %d %d %d %d",ui_in,uio_in,ena,rst_n,expected)==5) begin
      #10 clk=1; #20;
      if ({uo_out,uio_out,uio_oe} !== {expected,16'b0})
        $fatal(1,"cycle %d opcode %h expected %h got %h %h %h",n,uio_in,expected,uo_out,uio_out,uio_oe);
      clk=0; #10; n=n+1;
    end
    if (n!=COUNT) $fatal(1,"short replay");
    $display("PASS cycles %d", n);
    $finish;
  end
endmodule
""".replace('TRACE', '$dumpfile("gate.vcd"); $dumpvars(0,dut);' if dump else '')
             .replace('TOP', top).replace('PARAMS', params).replace('COUNT', str(count)))
        sources = ([Path(gates).resolve(), Path(cells).resolve()] if gates else
                   [HERE.parent/'r1_local/pe.sv', HERE/'tt_um_r1_dot.sv'])
        subprocess.run(['iverilog','-g2012','-s','replay','-o','sim','replay.sv',*sources],
                       cwd=folder, check=True)
        subprocess.run(['vvp','sim'], cwd=folder, check=True)
        if dump:
            with (folder/'gate.vcd').open('rb') as source, Path("gate.vcd").open('xb') as out:
                shutil.copyfileobj(source, out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--log-only', action='store_true')
    parser.add_argument('--gates', nargs=2, metavar=('NETLIST', 'CELL_MODELS'))
    parser.add_argument('--trace', choices=[0, 1], type=int)
    args = parser.parse_args()
    if args.trace is not None and (not args.gates or (args.log_only and args.trace)):
        parser.error("trace needs a compatible gate netlist")
    replay(not args.log_only, 128, *(args.gates or []), trace=args.trace)

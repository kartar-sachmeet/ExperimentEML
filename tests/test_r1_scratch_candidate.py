"""Compare queued Direct32 port and isolated candidate on the same edges."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from tests.test_r1_ram_mapping import BUILD, EXEC, ROOT, bundled_source

HERE = ROOT / "hardware/r1_f2/scratch_candidate"
RTL = HERE / "r1_scratch_candidate.sv"


def bench():
    rtl = bundled_source() if BUILD else (ROOT / EXEC).read_text()
    start = rtl.index("    localparam integer X=")
    task = rtl.index("    task automatic write_word")
    port = rtl[start:rtl.index("    typedef enum", start)]
    port += rtl[task:rtl.index("    endtask", task) + len("    endtask")]
    return TB.replace("/*PORT*/", port)


TB = r"""
`timescale 1ns/1ps
module tb #(parameter LATENCY=1);
    localparam integer CAP=131072, BANKS=16;
    reg clk=0, rst=1, issue=0;
    reg [31:0] addr;
    reg [63:0] value;
    /*PORT*/
    wire [63:0] got;
    r1_scratch_candidate #(.LATENCY(LATENCY)) dut(.clk,.rst,.rd,.wr,.wd,.we,.mem(got));
    always @(posedge clk) begin
        we <= 0;
        if (issue && !rst) write_word(addr,value);
    end
    function automatic [63:0] pattern(input [31:0] a);
        pattern=64'h9e3779b97f4a7c15*(a+1);
    endfunction
    // Delay the independent flat RAM response and its check tag together.
    // Reset cancels writes, but an in-flight read still reaches the output.
    reg check_d=0;
    reg [18:0] rd_d;
    reg [63:0] expected_d;
    task tick(input [18:0] r, input check);
        begin
            rd=r;
            #5 clk=1; #4;
            if (LATENCY==1 && check && (^mem===1'bx || got!==mem))
                $fatal(1,"mismatch rd=%0d ref=%h got=%h",rd,mem,got);
            if (LATENCY==2 && check_d && (^expected_d===1'bx || got!==expected_d))
                $fatal(1,"mismatch rd=%0d ref=%h got=%h",rd_d,expected_d,got);
            check_d=check; rd_d=r; expected_d=mem;
            clk=0; #1;
        end
    endtask
    integer i;
    initial begin
        if (SIZE!=316288 || AW!=19) $fatal(1,"geometry");
        tick(0,0); rst=0;
        // Same bank, distinct rows, then simultaneous read and write across banks.
        issue=1; addr=0; value=pattern(0); tick(0,0);
        addr=1; value=pattern(1); tick(0,0);
        addr=1024; value=pattern(1024); tick(0,1);
        issue=0; tick(1,1); tick(1024,1);
        // Fill without relying on the contents of any unwritten word.
        issue=1;
        for(i=0;i<SIZE;i=i+1) begin
            addr=i; value=pattern(i); tick(0,i>=2);
        end
        issue=0; tick(0,1);
        // Cross banks at equal row indices, cancel queued writes and read
        // through reset. Drive different data while we is low.
        for(i=0;i<SIZE;i=i+1) if(i%1024==0 || i%1024==1023 || i==SIZE-1) begin
            issue=1; addr=i; value=~pattern(i); tick(i,1);
            issue=0; rst=1; tick(i==0 ? 1024 : 0,1);
            rst=0; tick(i,1); tick(i,1);
        end
        // Check old data on consecutive same-address collisions, then
        // read the new data back in reverse order.
        issue=1;
        for(i=0;i<SIZE;i=i+1) begin
            addr=i; value=~pattern(i); tick(i==0 ? SIZE-1 : i-1,1);
            if (i && mem!==pattern(i-1)) $fatal(1,"old data");
        end
        issue=0; tick(SIZE-1,1);
        if (mem!==pattern(SIZE-1)) $fatal(1,"last collision");
        for(i=SIZE-1;i>=0;i=i-1) begin
            tick(i,1);
            if (mem!==~pattern(i)) $fatal(1,"readback");
        end
        // Drain the final read while switching banks. The padded tail must
        // reject writes without aliasing the first or last logical word.
        issue=1; addr=SIZE; value=0; tick(SIZE-1,1);
        issue=0; tick(0,1); tick(SIZE-1,1); tick(0,1);
        $display("PASS 316288");
        $finish;
    end
endmodule
"""


@unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"), "Icarus required")
class ScratchCandidate(unittest.TestCase):
    def simulate(self, source, latency=1, extra_defines=()):
        with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
            Path(tmp, "tb.sv").write_text(bench())
            Path(tmp, "dut.sv").write_text(source)
            subprocess.run(["iverilog", "-g2012", "-DR1_PAGED", *extra_defines, "-s", "tb",
                            f"-Ptb.LATENCY={latency}", "-o", "sim",
                            HERE / "model.sv", "dut.sv", "tb.sv"], cwd=tmp, check=True)
            return subprocess.run(["vvp", "sim"], cwd=tmp, capture_output=True,
                                  text=True, timeout=600)

    def test_match(self):
        run = self.simulate(RTL.read_text())
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("PASS 316288", run.stdout)

    def test_ultra_registered_output(self):
        run = self.simulate(RTL.read_text(), latency=2, extra_defines=("-DR1_ULTRA_SCRATCH",))
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("PASS 316288", run.stdout)

    def test_registered_output(self):
        run = self.simulate(RTL.read_text(), latency=2)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("PASS 316288", run.stdout)

    def test_fault(self):
        source = RTL.read_text()
        needle = ".dina(wd)"
        self.assertEqual(source.count(needle), 1)
        mutant = source.replace(needle, ".dina(wr[18:10]==0 ? wd ^ 64'h2 : wd)")
        run = self.simulate(mutant)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("mismatch rd=0 ", run.stdout + run.stderr)


def stage(destination):
    """Export only offline probe inputs. Refuse to reuse an existing tree."""
    if not BUILD:
        raise RuntimeError("set R1_RAM_BUILD to verify the original sources")
    tb = bench()
    start = tb.index("    reg [63:0] ram")
    end = tb.index("    task automatic write_word", start)
    original = tb[start:end]
    ram = original[:original.index("    reg [AW-1:0] rd,wr;")]
    process = original[original.index("    always @(posedge clk)"):]
    baseline = """module r1_scratch_baseline(
    input wire clk, rst, we,
    input wire [18:0] rd, wr,
    input wire [63:0] wd,
    output reg [63:0] mem
);
    localparam integer SIZE=316288;
""" + ram + process + "endmodule\n"
    destination.mkdir()
    for variant, source in (("baseline", baseline), ("candidate", RTL.read_text())):
        folder = destination / variant
        folder.mkdir()
        (folder / f"r1_scratch_{variant}.sv").write_text(source)
        shutil.copyfile(HERE / "probe.tcl", folder / "probe.tcl")
    (destination / "candidate/tb.sv").write_text(tb)

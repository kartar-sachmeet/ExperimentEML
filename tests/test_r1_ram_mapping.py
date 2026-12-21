"""Direct32 scratch port regression. Set R1_RAM_BUILD for the saved route audit."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
EXEC = "hardware/r1_exec/r1_exec.sv"
BUILD = os.getenv("R1_RAM_BUILD")
ENGINE = "WRAPPER/CL/CL_DRAM_HBM_DMA_AXI_MSTR/core/atg/core/core/engine/"


def bundled_source():
    base = Path(BUILD) / "cloud"
    archive = base / "direct.tgz"
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == (
        "f512f946454c1bf3f020184bc34eab7f4e04ecdab67c6eff9a781fe31d6af9c0"
    )
    manifest = (base / "results/evidence/inputs.sha256").read_text().splitlines()
    original = (base / "inputs.sha256").read_text().splitlines()
    with tarfile.open(archive) as bundle:
        for name in ("hardware/r1_f2/smoke.sv", "hardware/r1_system/system.sv", EXEC):
            raw = bundle.extractfile(name).read()
            assert f"{hashlib.sha256(raw).hexdigest()}  {name}" in original
            assert raw == (ROOT / name).read_bytes()
            staged = b"`default_nettype wire\n" + raw
            leaf = "/r1_" + name.removeprefix("hardware/").replace("/", "_")
            assert [s.split()[0] for s in manifest if s.endswith(leaf)] == [
                hashlib.sha256(staged).hexdigest()
            ]
    return staged.decode()


class Scratch(unittest.TestCase):
    @unittest.skipUnless(BUILD, "set R1_RAM_BUILD for local route evidence")
    def test_routed_inventory(self):
        base = Path(BUILD)
        evidence = base / "cloud/results/evidence"
        rows = {}
        for line in (evidence / "wea.txt").read_text().splitlines():
            cell, width, *nets = line.replace("{", "").replace("}", "").split()
            self.assertNotIn(cell, rows)
            self.assertEqual(len(nets), 4)
            rows[cell] = int(width), nets
        self.assertEqual(Counter(w for w, _ in rows.values()), {1: 640, 36: 16})
        loads = Counter()
        split = set()
        for group in range(10):
            prefix = ENGINE + f"ram_reg_{group}_"
            pins = []
            for lane in range(64):
                cell = prefix + str(lane)
                width, nets = rows[cell]
                self.assertEqual(width, 1)
                pins.extend(nets)
                loads.update(nets)
                a, b, c, d = nets
                self.assertEqual((a, c), (b, d))
                self.assertEqual(a != c, lane % 5 == 1)
                if a != c:
                    split.add(cell)
                    self.assertEqual(rows[prefix + str(lane-1)][1], [a]*4)
                    self.assertEqual(rows[prefix + str(lane+1)][1], [c]*4)
            # In numeric cell order each group starts with six pins on one net,
            # then 25 runs of ten. Check every pin including unflagged siblings.
            self.assertEqual(pins, [pins[0]] * 6 + [n for n in pins[6::10] for _ in range(10)])
        self.assertEqual(Counter(loads.values()), {6: 10, 10: 250})
        self.assertEqual(len(split), 130)
        for folder in (evidence, base / "signoff/evidence/reports"):
            report = (folder / "drc.rpt").read_text()
            hits = re.findall(
                r"^REQP-1773#\d+ Warning\s+RAMB36E2_WRITE_WIDTH_A_9_or_less_doesnt_use_WEA31"
                r"\s+The RAMB36E2 cell (\S+) has WRITE_WIDTH_A set to 9 or less\.",
                report, re.M)
            self.assertCountEqual(hits, split)
            self.assertEqual(report.count("REQP-1773#"), 130)

    @unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"), "Icarus required")
    def test_write_port(self):
        rtl = bundled_source() if BUILD else (ROOT / EXEC).read_text()
        # Keep the actual geometry, clocked RAM and write task. Replace the FSM
        # with a driver so even addresses unused by the two-token replay are hit.
        start = rtl.index("    localparam integer X=")
        port = rtl[start:rtl.index("    typedef enum", start)]
        task = rtl.index("    task automatic write_word")
        port += rtl[task:rtl.index("    endtask", task) + len("    endtask")]
        store = "ram[wr] <= wd;"
        self.assertEqual(port.count(store), 1)
        with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
            for fault in (False, True):
                # Suppress one bit only on overwrites to the second 32K region.
                body = port.replace(store, "ram[wr] <= overwrite && wr[18:15]==1 ? "
                                    "{wd[63:2],ram[wr][1],wd[0]} : wd;") if fault else port
                Path(tmp, "tb.sv").write_text(BENCH.replace("/*PORT*/", body))
                subprocess.run(["iverilog", "-g2012", "-DR1_PAGED", "-o", "sim", "tb.sv"],
                               cwd=tmp, check=True)
                run = subprocess.run(["vvp", "sim"], cwd=tmp, capture_output=True,
                                     text=True, timeout=90)
                output = run.stdout + run.stderr
                if fault:
                    self.assertNotEqual(run.returncode, 0, output)
                    self.assertIn("readback address=32768", output)
                else:
                    self.assertEqual(run.returncode, 0, output)
                    self.assertIn("PASS 316288", output)


BENCH = r"""
module tb;
    localparam integer CAP=131072, BANKS=16;
    reg clk=0, rst=1, issue=0, overwrite=0;
    reg [31:0] addr;
    reg [63:0] value;
    /*PORT*/
    always @(posedge clk) begin
        we<=0;
        if (issue) write_word(addr,value);
    end
    task tick;
        begin #1 clk=1; #1 clk=0; end
    endtask
    function automatic [63:0] pattern(input [31:0] a);
        pattern=64'h9e3779b97f4a7c15*(a+1);
    endfunction
    integer i;
    initial begin
        if (SIZE!=316288 || AW!=19) $fatal(1,"geometry");
        rd=0; tick(); rst=0;
        // Queue consecutive writes. Each commits on the next rising edge.
        issue=1;
        for(i=0;i<SIZE;i=i+1) begin
            addr=i; value=pattern(i); tick();
            if (we!==1 || wr!==i || wd!==value) $fatal(1,"queue %d",i);
        end
        issue=0; tick();
        // Overwrite with the complement, checking the old word on collision.
        overwrite=1;
        for(i=0;i<SIZE;i=i+1) begin
            issue=1; addr=i; value=~pattern(i); tick();
            issue=0; rd=i; tick();
            if (mem!==pattern(i)) $fatal(1,"collision %d",i);
        end
        // Cancel a pending overwrite at every region end and start.
        for(i=0;i<SIZE;i=i+1) begin
            if (i%32768==0 || i%32768==32767 || i==SIZE-1) begin
                issue=1; addr=i; value=pattern(i); tick();
                issue=0; rst=1; tick(); rst=0;
                if (we!==0) $fatal(1,"idle");
                tick();
            end
        end
        for(i=0;i<SIZE;i=i+1) begin
            rd=i; tick();
            if (mem!==~pattern(i)) $fatal(1,"readback address=%0d",i);
        end
        $display("PASS %0d",SIZE);
        $finish;
    end
endmodule
"""

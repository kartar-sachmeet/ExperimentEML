"""Exercise baseline and candidate with local behavioral primitives only."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from hardware.r1_f2.direct_signoff import guarded_crossing

F2 = Path(__file__).resolve().parents[1] / "hardware/r1_f2"
CANDIDATE = F2 / "reset_candidate"


@unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"), "needs Icarus")
class ResetCandidate(unittest.TestCase):
    def test_native_reset(self):
        with tempfile.TemporaryDirectory(dir="/tmp", prefix="r1-reset-") as tmp:
            root = Path(tmp)

            def run(*args):
                proc = subprocess.run(args, cwd=root, timeout=40, text=True,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                self.assertEqual(proc.returncode, 0, proc.stdout)
                return proc.stdout

            design = root / "design"
            rtl = design / "r1"
            rtl.mkdir(parents=True)
            (design / "cl_mem_perf.sv").write_text("r1_shell CL_DRAM_HBM_DMA_AXI_MSTR\n  (\n")
            crossing = rtl / "r1_r1_f2_crossing.sv"
            shutil.copyfile(F2 / "crossing.sv", crossing)
            run(sys.executable, "-B", F2 / "reference_clock.py", root)
            prefix = "`default_nettype wire\n"
            source = prefix + crossing.read_text()
            reader = prefix + (F2 / "direct32.sv").read_text()
            self.assertEqual(hashlib.sha256(source.encode()).hexdigest(),
                             "2f8a58bf4fc8a016e67d1492c94b587aabe9ff915f6f5e9e5842044cb9001edc")
            self.assertEqual(hashlib.sha256(reader.encode()).hexdigest(),
                             "f9517c52718ebb41f6173408fa429c1cfcbf12a45577858569619b6f94010966")
            (root / "reader.sv").write_text(reader)
            channel = source.split("module r1_shell", 1)[0]
            (root / "channel.sv").write_text(channel)
            model = (F2 / "test_native.sv").read_text().split("module test_native", 1)[0]
            (root / "queue.sv").write_text(model.replace("module r1_channel", "module model_queue"))
            baseline = F2 / "test_direct32_cdc_reset.sv"
            flags = ["iverilog", "-g2012", "-DR1_MODEL_CDC", "-I", F2, "-I", CANDIDATE,
                     "-o", "sim", "queue.sv", "channel.sv", "reader.sv", baseline]
            run(*flags, "-s", "test_direct32_cdc_reset")
            result = run("vvp", "sim")
            for obs in ("kernel ARVALID", "used=1 beats=0 fault=0", "stale R", "PASS joint"):
                self.assertIn(obs, result)

            guarded_crossing(crossing)
            channel = crossing.read_text().split("module r1_shell", 1)[0]
            (root / "channel.sv").write_text(channel)
            run(*flags, CANDIDATE / "guard.sv", CANDIDATE / "test.sv", "-s", "test_candidate")
            result = run("vvp", "sim")
            for obs in ("32 ports", "HBM reset", "request reset", "stalled single",
                        "four split", "fresh restart"):
                self.assertIn("PASS " + obs, result)

            control = crossing.read_text().split("    // One outstanding OCL", 1)[1]
            control = control[control.index("    wire strobe"):control.index("    assign cl_axi_mstr_bus.arid")]
            (root / "staged_control.svh").write_text(control)
            run(*flags, CANDIDATE / "test_control.sv", "-s", "test_guarded_control")
            self.assertIn("PASS queued status quarantine", run("vvp", "sim"))

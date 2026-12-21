"""Check the Vivado object-report probe with Tcl stubs, without a vendor install."""
from pathlib import Path
import tempfile
import unittest

try:
    import tkinter
except ImportError:
    tkinter = None

PROBE = Path(__file__).resolve().parents[1] / "hardware/r1_cloud/coverage.tcl"


@unittest.skipIf(tkinter is None, "needs a Tcl interpreter")
class ProbeTests(unittest.TestCase):
    def test_protected_and_visible_objects(self):
        with tempfile.TemporaryDirectory() as directory:
            tcl = tkinter.Tcl()
            tcl.setvar("out", directory)
            tcl.eval("""
                proc get_cells {args} {
                    if {[string match SL/* [lindex $args end]]} {return {}}
                    return obj
                }
                proc get_pins {args} {return p}
                proc get_property {args} {return val}
                proc get_nets {args} {return n}
                proc get_clocks {args} {return {}}
                proc all_fanout {args} {
                    if {[lindex $args end] eq "all"} {error "protected"}
                    return {sink1 sink2}
                }
                proc get_bel_pins {args} {return A1}
                proc get_drc_checks {args} {return [lindex $args end]}
                proc report_drc {args} {set ::requested 1}
                proc get_drc_violations {args} {
                    if {!$::requested} {error "run DRC first"}
                    return [string map {* #1} [lindex $args end]]
                }
            """)
            tcl.call("source", str(PROBE))
            roots = Path(directory, "coverage_objects.txt").read_text()
            self.assertRegex(roots, r"ROOT SL/\S+ 0")
            self.assertRegex(roots, r"ROOT WRAPPER/\S+ 1")
            self.assertEqual(roots.count("SINK timing"), 2)
            self.assertIn("UNAVAILABLE", roots)
            checks = Path(directory, "violation_objects.txt").read_text()
            self.assertIn("NET RTSTAT-10#1 n", checks)
            self.assertIn("LUTPIN p A1 n", checks)
            self.assertEqual(checks.count("COUNT "), 4)
            with self.assertRaises(tkinter.TclError):
                tcl.call("source", str(PROBE))

    def test_payload_rejects_missing_and_duplicate_paths(self):
        probe = PROBE.with_name("payload.tcl")
        for mode in ("missing", "duplicate", "complete"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                tcl = tkinter.Tcl()
                tcl.setvar("out", directory)
                tcl.setvar("mode", mode)
                tcl.eval("""
                    proc get_cells {args} {return object}
                    proc get_pins {args} {
                        if {$::mode eq "missing"} {return {}}
                        return [lrepeat 10785 pin]
                    }
                    proc get_timing_paths {args} {
                        if {[lsearch -exact $args -user_ignored] < 0} {error "not ignored"}
                        if {$::mode eq "duplicate"} {return [lrepeat 10785 ep]}
                        set items {}
                        for {set i 0} {$i < 10785} {incr i} {lappend items ep$i}
                        return $items
                    }
                    proc get_property {args} {
                        if {[lindex $args 0] eq "ENDPOINT_PIN"} {return [lindex $args end]}
                        return 0.5
                    }
                    proc report_timing {args} {}
                """)
                if mode != "complete":
                    with self.assertRaisesRegex(tkinter.TclError, "Incomplete payload coverage|Unexpected FIFO selection"):
                        tcl.call("source", str(probe))
                else:
                    tcl.call("source", str(probe))
                    for edge in ("max", "min"):
                        data = Path(directory, f"payload_{edge}.tsv").read_text().splitlines()
                        self.assertEqual(len(data), 10786)

    def test_payload_stress_enters_cl_from_root(self):
        script = PROBE.with_name("payload_stress.tcl").read_text()
        for mode in ("absent", "rejected", "inactive", "restored", "missing"):
            with self.subTest(mode=mode):
                tcl = tkinter.Tcl()
                tcl.setvar("mode", mode)
                tcl.eval("""
                    set scope WRAPPER/CL
                    set sources pins
                    set targets cells
                    set src pins
                    set data data
                    set out out
                    set calls 0
                    proc current_instance {{name ""}} {
                        if {$name ne "" && $::scope ne ""} {error "nested CL"}
                        set ::scope $name
                    }
                    if {$mode ne "absent" && $mode ne "missing"} {
                        proc reset_path args {
                            if {$::mode eq "rejected"} {error unsupported}
                        }
                    }
                    proc set_max_delay args {
                        if {$::scope ne "WRAPPER/CL"} {error "wrong hierarchy"}
                        incr ::calls
                    }
                    proc measure tag {
                        if {$::scope ne ""} {error "measurement outside root"}
                        expr {$tag eq "restored" ? $::mode eq "restored" : $::mode ne "missing"}
                    }
                    proc inventory tag {}
                    proc note args {}
                    proc report_timing args {}
                """)
                tcl.eval(script[script.index("proc apply_bounds"):script.index("set failed")])
                if mode == "missing":
                    with self.assertRaisesRegex(tkinter.TclError, "no complete active"):
                        tcl.call("apply_bounds")
                else:
                    tcl.call("apply_bounds")
                self.assertEqual(tcl.eval("set scope"), "")
                self.assertEqual(tcl.eval("set calls"), "0" if mode == "restored" else "1")

    def test_payload_explicit_targets_must_be_a_subset(self):
        script = PROBE.with_name("payload_stress.tcl").read_text()
        tcl = tkinter.Tcl()
        tcl.eval(script[script.index("proc unique_targets"):script.index("proc probe")])
        self.assertEqual(tcl.eval("unique_targets {a[0] a[1]} {a[1]}"), "{a[0]} {a[1]}")
        with self.assertRaisesRegex(tkinter.TclError, "unexpected explicit"):
            tcl.eval("unique_targets {a[0] a[1]} {a[2]}")

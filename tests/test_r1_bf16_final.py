"""Exercise the single-driver plan without requiring the routed database."""
from pathlib import Path
import re
import tkinter
import unittest

PLAN = Path(__file__).resolve().parents[1] / "hardware/r1_tile/bf16_final.tcl"


class FinalPlanTest(unittest.TestCase):
    def setUp(self):
        self.tcl = tkinter.Tcl()
        self.tcl.eval("""
            unset env
            set env(TILE_MODE) bf16-final
            set dir .
            set changes {}
            set block block
            set bad none
            proc exec {cmd path} {return $::hash([file tail $path])}
            proc block {op name} {
                if {$op ne "findInst" || $name ne "_08203_"} {error "wrong instance"}
                return object
            }
            proc object {op args} {
                switch $op {
                    getMaster - getMTerm - getNet {return object}
                    findITerm {
                        if {$args ne "ZN"} {error "wrong pin"}
                        return object
                    }
                    getName {return [expr {$::bad eq "driver" ? "AOI222_X2" : "AOI222_X1"}]}
                    getIoType {return [expr {$::bad eq "input" ? "INPUT" : "OUTPUT"}]}
                    getSigType {return [expr {$::bad eq "clock" ? "CLOCK" : "SIGNAL"}]}
                    isSpecial {return [expr {$::bad eq "special"}]}
                    default {error "unexpected operation"}
                }
            }
        """)
        self.hashes = dict(re.findall(r"^    (\S+) ([a-f0-9]{64})$", PLAN.read_text(), re.M))
        self.assertEqual(set(self.hashes), {"route.odb", "route.spef", "extract.limits", "extract.timing"})
        for name, digest in self.hashes.items():
            self.tcl.setvar(f"hash({name})", digest)

    def test_only_one_change(self):
        self.tcl.call("source", str(PLAN))
        self.assertEqual(self.tcl.eval("set changes"), "_08203_ {AOI222_X1 AOI222_X2}")

    def test_rejects_changed_inputs(self):
        for name, digest in self.hashes.items():
            with self.subTest(name=name), self.assertRaisesRegex(tkinter.TclError, "Unreviewed"):
                self.tcl.setvar(f"hash({name})", "changed")
                self.tcl.call("source", str(PLAN))
            self.tcl.setvar(f"hash({name})", digest)

    def test_rejects_wrong_driver_and_net(self):
        for bad in ("driver", "input", "clock", "special"):
            with self.subTest(bad=bad), self.assertRaisesRegex(tkinter.TclError, "Unexpected BF16"):
                self.tcl.setvar("bad", bad)
                self.tcl.call("source", str(PLAN))

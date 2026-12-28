"""Run the real board functions of tt_ihp27a_pio_dma.py on a desktop, against stub machine/rp2/ttboard.

The stubs execute the @rp2.asm_pio programs themselves (not the *_SPEC copies), model PIO0 with
pio_sim_verify.PioStateMachineSim and DMA with one shared bus master, and record what the ASIC would
sample at each CLK rising edge on the board's GPIO numbers. This checks driver logic, not electrics.
"""
import ctypes
import importlib.util
import sys
import types
from pathlib import Path

import pio_sim_verify as sim

PIO0_CTRL, PIO0_TXF0 = 0x50200000, 0x50200010
GAP_TICKS = 50  # sys_clk ticks charged to each MicroPython call that touches the hardware


class Board:
    """GPIO-level model of PIO0 + DMA + the Tiny Tapeout pins."""

    def __init__(self, rp2350, clk, ui, uio, uo_out=None):
        self.rp2350, self.clk_pin, self.ui_pins, self.uio_pins = rp2350, clk, ui, uio
        self.uo_out = uo_out or []          # replayed RTL outputs, one per clock edge
        self.edges, self.gpio, self.sio = [], {}, {"ui": 0, "uio": 0, "clk": 0, "rst": 1}
        self.sms, self.enabled, self.dma, self.last = {}, 0, [], -1
        self.gpio_base, self.programs, self.prev = 0, set(), (0, 0, 0)
        self.max_programs = 0
        self.freq = 125_000_000

    def sample(self):
        """(clk, ui, uio): PIO-muxed pins win over SIO."""
        bits = lambda pins, v: sum(self.gpio.get(p, v >> i & 1) << i for i, p in enumerate(pins))
        return self.gpio.get(self.clk_pin, self.sio["clk"]), bits(self.ui_pins, self.sio["ui"]), bits(self.uio_pins, self.sio["uio"])

    def observe(self):
        now = self.sample()
        if now[0] and not self.prev[0]:
            self.edges.append((self.prev[1], self.prev[2], self.sio["rst"]))
        self.prev = now

    def run(self, ticks=GAP_TICKS):
        for _ in range(ticks):
            live = [d for d in self.dma if d.running]
            for i in range(1, len(live) + 1):
                d = live[(self.last + i) % len(live)]
                sm = self.sms[d.sm]
                if len(sm["sim"].tx_fifo) < 4:
                    sm["sim"].push_word(d.step())
                    self.last = (self.last + i) % len(live)
                    break
            for k, sm in self.sms.items():
                if self.enabled >> k & 1:
                    sm["sim"].tick()
                    for i in range(4):
                        self.gpio[sm["out"] + i] = sm["sim"].out_pins >> i & 1
                    if sm["side"] is not None:
                        self.gpio[sm["side"]] = sm["sim"].sideset_pin
            self.observe()


def make_modules(b):
    class Mem32:
        def __setitem__(self, addr, v):
            assert addr == PIO0_CTRL, f"non-portable register write {addr:#x}"
            b.enabled = v & 0xF
            b.run()

    class Pin:
        def __init__(self, n):
            self.n = n

    machine = types.ModuleType("machine")
    machine.mem32, machine.Pin = Mem32(), Pin
    machine.freq = lambda f=None: b.freq if f is None else setattr(b, "freq", f)

    def asm_pio(sideset_init=None, out_init=(), out_shiftdir=None, autopull=False, pull_thresh=32):
        def deco(f):
            ins, wrap = [], {}

            class Op:
                def side(self, v):
                    ins[-1] = (*ins[-1][:2], v)

            def emit(name):
                return lambda *a: (ins.append((name, a[-1] if a else 0, None)), Op())[1]

            env = {"out": emit("out_pins"), "nop": emit("nop"), "pins": "pins",
                   "wrap_target": lambda: wrap.update(t=len(ins)), "wrap": lambda: wrap.update(w=len(ins) - 1)}
            types.FunctionType(f.__code__, env)()
            f.spec = {"pull_thresh": pull_thresh, "autopull": autopull, "has_sideset": sideset_init is not None,
                      "out_shiftdir": out_shiftdir, "wrap_target": wrap["t"], "wrap": wrap["w"], "instructions": tuple(ins)}
            return f
        return deco

    class PIO:
        OUT_LOW, SHIFT_RIGHT = 0, "right"

        def __init__(self, n):
            assert n == 0

        def remove_program(self):
            b.programs.clear()

        def gpio_base(self, base):
            assert b.rp2350 and base in (0, 16) and not b.programs, "gpio_base must precede programs"
            b.gpio_base = base

    class StateMachine:
        def __init__(self, k, prog, freq, out_base, sideset_base=None):
            assert freq == b.freq == 100_000_000
            pins = list(range(out_base.n, out_base.n + 4)) + ([sideset_base.n] if sideset_base else [])
            assert all(b.gpio_base <= p < b.gpio_base + 32 for p in pins), "pin outside the PIO window"
            assert max(pins) <= (47 if b.rp2350 else 29)
            b.programs.add(prog)
            b.max_programs = max(b.max_programs, sum(len(p.spec["instructions"]) for p in b.programs))
            self.k = k
            b.sms[k] = {"sim": sim.PioStateMachineSim(prog.spec), "out": out_base.n,
                        "side": sideset_base.n if sideset_base else None}
            for p in pins:
                b.gpio[p] = 0

        def put(self, w):
            b.sms[self.k]["sim"].push_word(w)
            b.run()

    class DMA:
        def __init__(self):
            self.channel, self.running, self.closed = len(b.dma), False, False
            assert self.channel < 12
            b.dma.append(self)

        def pack_ctrl(self, enable=True, chain_to=None, **kw):
            return {"enable": enable, "chain_to": self.channel if chain_to is None else chain_to, **kw}

        def config(self, read, write, count, ctrl, trigger):
            assert not trigger and count < 1 << 28 and ctrl["size"] == 2 and not ctrl["inc_write"] and not ctrl["ring_sel"]
            assert read % (1 << ctrl["ring_size"]) == 0, "ring buffer not aligned"
            self.addr, self.count, self.ctrl = read, count, ctrl
            self.sm = (write - PIO0_TXF0) // 4
            assert ctrl["treq_sel"] == self.sm

        def step(self):
            v = ctypes.c_uint32.from_address(self.addr).value
            m = (1 << self.ctrl["ring_size"]) - 1
            self.addr = (self.addr & ~m) | ((self.addr + 4) & m)
            return v

        def active(self, v):
            if not v:
                assert self.ctrl["chain_to"] == self.channel and not self.ctrl["enable"], "abort may retrigger partner"
            self.running = bool(v)
            b.run()

        def close(self):
            self.closed = True

    rp2 = types.ModuleType("rp2")
    rp2.asm_pio, rp2.PIO, rp2.StateMachine, rp2.DMA = asm_pio, PIO, StateMachine, DMA
    upy = types.ModuleType("micropython")
    upy.const = lambda x: x
    uct = types.ModuleType("uctypes")
    uct.addressof = lambda buf: ctypes.addressof(ctypes.c_char.from_buffer(buf))
    plat = types.ModuleType("ttboard.util.platform")
    plat.IsRP2350 = b.rp2350
    mode = types.ModuleType("ttboard.mode")
    mode.RPMode = types.SimpleNamespace(ASIC_RP_CONTROL=1)
    mods = {"machine": machine, "rp2": rp2, "micropython": upy, "uctypes": uct, "ttboard.mode": mode, "ttboard.util.platform": plat}
    for name in ("ttboard", "ttboard.util"):
        mods[name] = types.ModuleType(name)
        mods[name].__path__ = []
    return mods


class FakeTT:
    """The slice of ttboard.DemoBoard the kit uses. Setting `mode` re-muxes every pin to SIO."""

    def __init__(self, b):
        self.__dict__["b"] = b
        port = lambda key: type("Port", (), {"value": property(lambda s: b.sio[key], lambda s, v: (b.sio.__setitem__(key, v), b.observe())[0])})()
        self.__dict__.update(
            ui_in=port("ui"), uio_in=port("uio"), uio_oe_pico=types.SimpleNamespace(value=0),
            uo_out=type("Out", (), {"value": property(lambda s: b.uo_out[len(b.edges) - 1] if b.uo_out else 0)})(),
            shuttle=types.SimpleNamespace(tt_um_kartar_r1_log8=types.SimpleNamespace(enable=lambda: True)),
            pins=types.SimpleNamespace(project_clk_driven_by_RP2=lambda on: None),
        )

    def __setattr__(self, name, v):
        assert name == "mode"
        self.b.gpio.clear()

    def clock_project_stop(self):
        pass

    def clk(self, v):
        self.b.sio["clk"] = v
        self.b.observe()

    def reset_project(self, on):
        self.b.sio["rst"] = 0 if on else 1


BOARD_PINS = {  # ttboard gpio_map_dbv3.py / platform/rp2040.py
    True: dict(clk=16, ui=list(range(17, 25)), uio=list(range(25, 33))),
    False: dict(clk=0, ui=[9, 10, 11, 12, 17, 18, 19, 20], uio=list(range(21, 29))),
}


def load_driver(rp2350, uo_out=None, path=None):
    """Import a fresh copy of the kit against the stubs. Returns (kit, tt, board)."""
    b = Board(rp2350, uo_out=uo_out, **BOARD_PINS[rp2350])
    mods = make_modules(b)
    saved = {k: sys.modules.get(k) for k in mods}
    sys.modules.update(mods)
    spec = importlib.util.spec_from_file_location("kit_on_stub", path or Path(__file__).with_name("tt_ihp27a_pio_dma.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)

    def restore():
        for k, v in saved.items():
            sys.modules.pop(k, None)
            if v is not None:
                sys.modules[k] = v
    return kit, FakeTT(b), b, restore


def run_selftest(rp2350, path=None):
    """Two passes: record the pin edges, get real RTL outputs for them, then let the driver judge."""
    vvp, binary = sim._compile_tt_rtl_tb()
    outs = None
    for _ in range(2):
        kit, tt, b, restore = load_driver(rp2350, outs, path)
        try:
            result = kit.selftest_pio(tt)
        except AssertionError as e:
            result = e
        finally:
            restore()
        outs = [r["uo_out"] for r in sim._run_tt_rtl(vvp, binary, b.edges, "stub")] if b.edges else []
        (sim.BUILD / "pio_wave_stub.txt").unlink(missing_ok=True)
    return result, b


def run_power(rp2350, idle=False, ticks=1000):
    kit, tt, b, restore = load_driver(rp2350)
    try:
        handle = (kit.start_idle_clock_50mhz if idle else kit.start_active_power_50mhz)(tt)
        n = len(b.edges)
        b.run(ticks)
        rate = (len(b.edges) - n) / ticks
        edges = list(b.edges)
        kit.stop_power_50mhz(handle)
    finally:
        restore()
    vvp, binary = sim._compile_tt_rtl_tb()
    rows = sim._run_tt_rtl(vvp, binary, edges, "stub")
    (sim.BUILD / "pio_wave_stub.txt").unlink()
    return {"edges_per_tick": rate, "rows": rows, "board": b, "kit": kit}

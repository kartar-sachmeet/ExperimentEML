"""Tests for R1 F2 RoPE cache (R1_ROM_ROPE_CACHE) and B=4 (R1_BATCH4) host/RTL readiness."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
F2 = ROOT / "hardware/r1_f2"
REPORT = ROOT / "docs/research/R1_F2_ROPE_CACHE_AND_B4_SIM.json"

B4_HOST_MOCK = r"""
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
typedef int pci_bar_handle_t;
enum { PCI_BAR_HANDLE_INIT=-1, FPGA_DMA_XDMA=0 };
static int launched, signature;
static const char *fault;
#define fail(s) (!strcmp(fault,s))
int fpga_mgmt_init(void){return 0;}
int fpga_pci_attach(int a,int b,int c,int d,int *bar){*bar=a+b+c+d;return 0;}
int fpga_pci_detach(int bar){return bar;}
int aws_clkgen_deassert_resets(int slot){return slot;}
int fpga_dma_open_queue(int driver,int slot,int ch,bool rd){
    assert(!driver && !slot && !ch && signature);
    return open("/dev/null",rd?O_RDONLY:O_WRONLY);
}
int fpga_pci_peek(int bar,uint64_t addr,uint32_t *v){
    assert(!bar);
    switch(addr-0x500){
        case 0:*v=launched?47:3;break;
        case 4:*v=692+fail("c0");break;
        case 8:*v=151649;break;
        case 12:*v=123;break;
        case 16:case 24:*v=0;break;
        case 20:*v=96672352;break;
        case 28:*v=0x52313634;break;
        case 32:
            *v=(fail("image") || (signature && fail("changed"))) ? 0x4c384433u : 0x4c384434u;
            signature=1;
            break;
        case 36:assert(launched);*v=UINT32_MAX;break;
        case 40:assert(launched);*v=92+fail("c1");break;
        case 44:assert(launched);*v=609;break;
        case 48:assert(launched);*v=16+fail("c2_first");break;
        case 52:assert(launched);*v=8+fail("c2_second");break;
        case 56:assert(launched);*v=13+fail("c3_first");break;
        case 60:assert(launched);*v=16+fail("c3_second");break;
        default:{
            assert(launched && addr>=0x540 && addr<=0x5bc && !(addr%4));
            unsigned p=(addr-0x540)/4;
            *v=(p<16 ? 3107636 : p<24 ? 2935156 : 2933616);
            break;
        }
    }
    return 0;
}
int fpga_dma_burst_write(int fd,uint8_t *buf,size_t n,size_t addr){(void)buf;(void)addr;assert(fd>=0 && n);return 0;}
int fpga_dma_burst_read(int fd,uint8_t *buf,size_t n,size_t addr){assert(fd>=0 && n);memset(buf,0xa0+(unsigned)((addr>>29)&31),n);return 0;}
int fpga_pci_poke(int bar,uint64_t addr,uint32_t v){assert(!bar && addr==0x500 && v==1);launched=1;return 0;}
static int host_main(int argc,char **argv);
#define main host_main
#include "host_patched.c"
#undef main
int main(int argc,char **argv){
    (void)argc;
    fault=argv[1];
    char *args[36];
    args[0]=argv[0];
    args[1]=(char*)"--run-slot-0";
    for(int i=0;i<33;i++) args[2+i]=(char*)"/dev/zero";
    args[35]=NULL;
    return host_main(35,args);
}
"""


def test_rtl_and_overlay_guards() -> None:
    rom = (F2 / "rom.sv").read_text()
    assert "`ifdef R1_ROM_ROPE_CACHE" in rom
    assert "rom_addr[7:3]" in rom
    assert "3'b010" in rom
    atg = (F2 / "atg.sv").read_text()
    assert "peer_first[1]==16 && peer_second[1]==8" in atg
    assert "peer_first[2]==13 && peer_second[2]==16" in atg
    ctrl = (F2 / "reset_candidate/control.svh").read_text()
    assert "`ifdef R1_BATCH4" in ctrl and "32'h4c384434" in ctrl
    # Ensure R1_BATCH4 precedes R1_BATCH2 in control.svh so reset guard emits 0x4c384434.
    assert ctrl.index("`ifdef R1_BATCH4") < ctrl.index("`elsif R1_BATCH2")
    ov = (F2 / "overlay.py").read_text()
    assert "rope_cache=False" in ov and "R1_ROM_ROPE_CACHE" in ov
    tctrl = (F2 / "test_r1_control.sv").read_text()
    assert "`ifdef R1_BATCH4" in tctrl and "32'h4c384434" in tctrl
    assert tctrl.index("`ifdef R1_BATCH4") < tctrl.index("`elsif R1_BATCH2")


def test_b4_cloud_signoff_and_prepare() -> None:
    import sys
    from hardware.r1_cloud import direct32_signoff as gate

    assert gate.ram("contexts\t4\tnarrow\t0\tultra\t78\t78\t78\t78\n") == {"ultra": [78, 78, 78, 78]}
    help_text = subprocess.run(
        [sys.executable, "-m", "hardware.r1_cloud.prepare", "-h"],
        capture_output=True, text=True, cwd=ROOT, check=True,
    ).stdout
    assert "direct32_log8_v2_b4" in help_text and "--rope-cache" in help_text
    build_sh = (ROOT / "hardware/r1_cloud/build_hbm32.sh").read_text()
    assert "direct32_log8_v2_b4" in build_sh and "R1_ROM_ROPE_CACHE" in build_sh
    board_sh = (ROOT / "hardware/r1_cloud/board.sh").read_text()
    assert "4:1) host_flags+=(-DR1_BATCH4)" in board_sh


def test_b4_host_checks_all_four_contexts(tmp_path: Path) -> None:
    if not shutil.which("gcc"):
        pytest.skip("needs gcc")
    src = tmp_path / "b4_host_test.c"
    exe = tmp_path / "b4_host_test"
    # Replace includes in host.c mock by creating stub headers in tmp_path.
    for hdr in ("fpga_mgmt.h", "fpga_dma.h", "fpga_clkgen.h"):
        (tmp_path / hdr).write_text("/* stub */\n")
    # Build a clean harness that overrides transfer() to avoid reading 8 GiB from /dev/zero.
    host_src = (F2 / "host.c").read_text()
    host_src = host_src.replace(
        "log8_ports(files,channel_bytes,verify);\n        transfer(files[32],CONSTANTS,constant_bytes,verify);",
        "for(unsigned p=0;p<32;p++) expected_beats[p]=(p<16 ? 3107636u : p<24 ? 2935156u : 2933616u); (void)files; (void)channel_bytes; (void)constant_bytes;",
    )
    (tmp_path / "host_patched.c").write_text(host_src)
    src.write_text(B4_HOST_MOCK)
    subprocess.run(
        [
            "gcc", "-O2", "-I", str(tmp_path), "-I", str(F2),
            "-DR1_HBM32", "-DR1_DIRECT32", "-DR1_LOG8", "-DR1_LOG8_V2",
            "-DR1_BATCH2", "-DR1_BATCH4",
            str(src), "-o", str(exe),
        ],
        check=True,
    )
    ok = subprocess.check_output([str(exe), ""], text=True)
    assert "R1 B=4 contexts: c0=692 151649 c1=92 609 c2=16 8 c3=13 16" in ok
    assert "R1 PASS" in ok
    for fault, expected_err in (
        ("image", "wrong Log8 v2 B=4 image"),
        ("c0", "self-test"),
        ("c1", "context 1 self-test"),
        ("c2_first", "context 2 self-test"),
        ("c2_second", "context 2 self-test"),
        ("c3_first", "context 3 self-test"),
        ("c3_second", "context 3 self-test"),
    ):
        res = subprocess.run([str(exe), fault], capture_output=True, text=True)
        assert res.returncode == 1 and expected_err in res.stderr
        assert "R1 PASS" not in res.stdout


def test_rope_cache_and_b4_report_if_present() -> None:
    if not REPORT.exists():
        pytest.skip("report JSON not yet written")
    d = json.loads(REPORT.read_text())
    assert d["spend_usd"] == 0.0
    assert d["rope_cache_unit"]["baseline_1line"]["diff_bits"] == 0
    assert d["rope_cache_unit"]["rope_cache_32line"]["diff_bits"] == 0
    assert d["rope_cache_unit"]["baseline_1line"]["trace_misses"] == 237651
    assert d["rope_cache_unit"]["rope_cache_32line"]["trace_misses"] == 37011
    assert d["rope_cache_unit"]["rope_cache_32line"]["rope_misses"] == 64
    b4_base = d["atg_runs"]["b4_baseline"]
    b4_rope = d["atg_runs"]["b4_rope_cache"]
    expected_tokens = [[692, 151649], [92, 609], [16, 8], [13, 16]]
    assert b4_base["tokens"] == expected_tokens
    assert b4_rope["tokens"] == expected_tokens
    assert b4_base["weight_beats"] == 96672352
    assert b4_rope["weight_beats"] == 96672352
    assert b4_base["kv_stores"] == 4 * 3584
    assert b4_rope["kv_stores"] == 4 * 3584
    assert b4_rope["constant_lines"] < b4_base["constant_lines"] * 0.20

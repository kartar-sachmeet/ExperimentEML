"""Rebuild and exercise the reviewed RTL, including the command and error paths."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "hardware/eml_training/b2_claude_hbm_streamer"
sys.path.insert(0,str(D))
import b2_model
import b2_roofline as roof


@pytest.fixture(scope="module")
def builds(tmp_path_factory):
    folder = tmp_path_factory.mktemp("b2_review")
    # YoWASP can only mount the current working directory. Copy the exact sources into the build.
    for name in ("eml_b2_channel.v","eml_hbm2_pingpong_streamer.v","cross_descriptor.cc","bench_hbm2_cxxrtl.cc"):
        (folder/name).write_bytes((D/name).read_bytes())
    yosys = ROOT/".venv/bin/yowasp-yosys"
    command = "read_verilog -sv -noautowire eml_hbm2_pingpong_streamer.v eml_b2_channel.v; hierarchy -check -top eml_b2_channel; proc; flatten; write_cxxrtl b2_cxxrtl.cc"
    subprocess.run([yosys,"-q","-p",command],cwd=folder,check=True,timeout=90)
    include, = (ROOT/".venv/lib").glob("python*/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime")
    for source,exe in (("cross_descriptor.cc","descriptor"),("bench_hbm2_cxxrtl.cc","stress")):
        subprocess.run(["g++","-O1","-std=c++17","-I",include,source,"-o",exe],cwd=folder,check=True,timeout=240)
    return folder


def test_long_stalls_ooo_page_splits(builds):
    out = builds/"stress.json"
    subprocess.run([builds/"stress",out],env=dict(os.environ,B2CROSS="1",B2LIM="150000"),check=True,timeout=60)
    r = json.loads(out.read_text())
    assert r["pass"] and r["aw"]==r["responses"]==30
    assert (r["ar_len_zero"],r["aw_len_zero"])==(10,9)
    assert min(r[k] for k in ("aw_only","w_only","interleaved","ooo","write_stalls"))>0
    assert r["max_out"]==8 and r["schedule_errors"]==r["bad_words"]==0


@pytest.mark.parametrize("mode",["invalid","invalid_write","restart","stray"])
def test_command_boundaries(builds,mode):
    text=subprocess.check_output([builds/"descriptor",mode],text=True,timeout=10)
    rows=[tuple(map(int,line.split())) for line in text.splitlines()]
    assert all(cycles<4096 for _,_,cycles,_ in rows)
    if mode.startswith("invalid"):
        assert [(r,o,e) for r,o,_,e in rows]==[(0,0,2)]
        with pytest.raises(ValueError):
            b2_model.bursts(0xffc,386,127)
    elif mode=="restart":
        assert [(r,o,e) for r,o,_,e in rows]==[(1,1,0)]*2
    else:
        assert [(r,o,e) for r,o,_,e in rows]==[(1,1,10)]


def test_uram_geometry_and_operators():
    for name in ("eml_b2_channel.v","eml_hbm2_pingpong_streamer.v"):
        rtl=(D/name).read_text()
        tokens=re.sub(r"//[^\n]*|\(\*.*?\*\)|@\*","",rtl,flags=re.S)
        assert not re.search(r"[*/]|\bcell\b",tokens)
    ram=(D/"eml_hbm2_pingpong_streamer.v").read_text().split("endmodule")[0]
    assert 'cascade_height = 1' in ram
    assert "if (we) mem[wa] <= wd;" in ram
    assert "if (re) q <= mem[ra];" in ram and "rd_pipe <= q;" in ram
    assert "posedge rst" not in ram and "if (rst)" not in ram


@pytest.mark.parametrize("size",["100M","350M","1B"])
@pytest.mark.parametrize("batch",[24,96,384,1536])
def test_per_update_cost(size,batch):
    historic=json.loads((D.parent/"debate/r1_b2_claude_thesis.json").read_text())
    sh=historic["roofline"]["models"][size]["shape"]
    g=historic["measured_gate_costs"]
    n,d,l,np=sh["N_total"],sh["width"],sh["layers"],sh["N_projection_weights"]
    for cards in (1,8):
        result=roof.training(sh,g,150,batch,cards)
        local=roof.G_BATCH//cards
        sums=0
        for start in range(0,local,batch):
            b=min(batch,local-start)
            sums+=16*n+8*d*l*b + 16*512*d*l*((b+511)//512)
        update=result["full_update"]
        assert update["pass_bytes"]==sums
        assert update["optimizer_bytes"]==32*((n+cards-1)//cards)+4*n
        network=2*(cards-1)*4*((n+cards-1)//cards)
        assert update["ring_sent_bytes_per_rank"]==update["ring_received_bytes_per_rank"]==network
        assert update["ring_seconds"]==pytest.approx(network/12e9+2*(cards-1)*2e-6)
        assert result["seconds"]==pytest.approx(result["full_steps"]*update["seconds"]+(result["last_update"] or {}).get("seconds",0))
        assert result["capacity_feasible"]==(size!="1B" or cards==8)


def test_native_registered_xcup_mapping():
    stats=json.loads((D/"native_xcup.json").read_text())["design"]["num_cells_by_type"]
    assert stats["URAM288"]==8 and stats.get("DSP48E2",0)==0
    # The native synthesis target asserts the parameter on all eight actual cells.
    assert "select -assert-count 8 t:URAM288 r:OREG_B=TRUE %i" in (D/"run_b2.sh").read_text()

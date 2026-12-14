"""Cross-check the live lane and independent high precision numerical expectations."""
import json
import math
from pathlib import Path
import re
import subprocess
import sys

import pytest

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"hardware/eml_training/fused_lse_unit"
sys.path.insert(0,str(D))
from review_schedule import campaign, projection_cycles


@pytest.fixture(scope="module")
def pin(tmp_path_factory):
    build=tmp_path_factory.mktemp("fused_lse")
    # YoWASP mounts its working directory. Keep the readmemh paths identical.
    local=build/D.relative_to(ROOT)
    local.mkdir(parents=True)
    for f in [*D.glob("*.hex"),D/"eml_fused_signed4_lane.v"]:
        (local/f.name).write_bytes(f.read_bytes())
    subprocess.run([ROOT/".venv/bin/yowasp-yosys","-q","-p",
                    f"read_verilog -sv {D.relative_to(ROOT)}/eml_fused_signed4_lane.v; hierarchy -check -top eml_fused_signed4_lane; proc; flatten; write_cxxrtl fused_lse_cxxrtl.cc"],
                   cwd=build,check=True,timeout=90)
    include,=(ROOT/".venv/lib").glob("python*/site-packages/yowasp_yosys/share/include/backends/cxxrtl/runtime")
    (build/"cross_lse.cc").write_bytes((D/"cross_lse.cc").read_bytes())
    subprocess.run(["g++","-std=c++17","-O1","-I",include,"cross_lse.cc","-o","bench"],cwd=build,check=True,timeout=180)
    lines=subprocess.check_output([build/"bench"],cwd=build,text=True,timeout=90).splitlines()
    return [line.split() for line in lines]


@pytest.mark.parametrize("width",[128,512,1024,1031,4096])
def test_full_signed_branch(pin,width):
    row=next(r for r in pin if r[:2]==["equal",str(width)])
    assert float(row[2])==2*width
    assert abs(float(row[3])-math.log(2*width))<4e-6


def test_wide_difference_and_cancel(pin):
    for _,u,m,total in (r for r in pin if r[0]=="extreme"):
        assert float(m)==2*float(u)
        assert float(total)==pytest.approx(math.exp(float(u)-500),abs=2**-22)
    for _,_,delta in (r for r in pin if r[0]=="cancel"):
        assert float(delta)==pytest.approx(1/1024,abs=2**-22)


def test_gradient_limits_and_control(pin):
    for _,g,actual in (r for r in pin if r[0]=="grad"):
        target=min(128-2**-24,max(-128,float(g)))
        assert abs(float(actual)-target)<max(2**-24,abs(target)*3e-7)
    assert ["zero_flag_forward","4194304"] in pin
    tail=next(float(r[1]) for r in pin if r[0]=="small_terms")
    assert abs(tail-math.log1p(8191*math.exp(-16)))<2e-6
    assert ["back_to_back","2"] in pin
    assert ["invalid_log","1","0"] in pin
    assert ["stalls","3205","2048"] in pin


def test_operator_and_accounting():
    src=(D/"eml_fused_signed4_lane.v").read_text()
    src=re.sub(r'//[^\n]*|/\*.*?\*/|"[^"]*"|`timescale[^\n]*',"",src,flags=re.S)
    assert not re.search(r"[*/]",src)
    assert projection_cycles(8,16,1,4096)==3*4096+32*(5*8+16+256)
    models=json.loads((D.parent/"debate/r1_b2_claude_thesis.json").read_text())["roofline"]["models"]
    for model in models.values():
        shape=model["shape"]
        r=campaign(shape,2300)
        assert r["tokens"]==20*shape["N_total"]
        assert r["components"]["projection"]>3*r["tokens"]*shape["N_projection_weights"]
        assert r["ASIC_proposal"]["seconds"]>=r["projection_only_ASIC"]["seconds"]

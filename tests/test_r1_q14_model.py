"""Exhaustive PE comparisons and checkpoint-free projection checks."""
import ctypes
import json
import runpy
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
import torch

from experiments.eml_lm_scaling import r1_q14_model as q

ROOT = q.pilot.ROOT
reference = runpy.run_path(str(ROOT/"tests/test_r1_tile.py"))["reference"]


@pytest.fixture(scope="module")
def dots():
    return q.kernel()


# These are the exact sources from the 19 December report, before acceleration.
FROZEN = ROOT/"tests/fixtures/q14"


@pytest.fixture(scope="module")
def original():
    fn = q.compile_kernel(FROZEN/"r1_q14_kernel.cpp").project_bytes
    fn.argtypes = [ctypes.c_void_p]*3 + [ctypes.c_int]*4
    fn.restype = None

    def run(x, w, mode):
        out = torch.empty(len(x), len(w), dtype=torch.int32)
        fn(x.data_ptr(), w.data_ptr(), out.data_ptr(), len(x), len(w), x.size(1), mode == "Log8")
        return out

    return run


@pytest.mark.parametrize("mode,op", [("Log8", 0), ("INT8", 1)])
def test_matrix_exact(dots, original, mode, op):
    # Independent tile oracle even on hosts without Icarus.
    table = np.array([[reference(op, [(a, b)], 0) for b in range(256)]
                      for a in range(256)], dtype=np.int32)

    def check(x, w, expected):
        expected = torch.from_numpy(expected)
        assert torch.equal(original(x, w, mode), expected)
        assert torch.equal(dots(x, w, mode), expected)
        packed = q.pack_weights(w, mode)
        assert torch.equal(dots(x, packed, mode), expected)

    for width in (1, 32, 65):
        codes = torch.arange(256).byte()[:, None].repeat(1, width)
        check(codes, codes, table*width)

    rng = np.random.default_rng(903)
    edges = np.array([0, 128, 1, 129, 127, 255, 113, 114, 241, 242], dtype=np.uint8)
    for k in [2, 7, 15, 16, 17, 31, 32, 33, 63, 95, 1536, 4097, 8960, 8961]:
        m, n = map(int, rng.integers([1, 2], [10, 39]))
        x, w = [rng.integers(256, size=(r, k), dtype=np.uint8) for r in (m, n)]
        x[0] = np.resize(edges, k)
        w[-1] = np.resize(edges[::-1], k)
        expected = table[x[:, None], w[None]].sum(-1, dtype=np.int32)
        check(torch.from_numpy(x), torch.from_numpy(w), expected)


@pytest.mark.parametrize("mode,code", [("Log8", 129), ("INT8", 128)])
def test_boundaries(dots, mode, code):
    for m, n, k in ((0, 3, 5), (2, 0, 7), (3, 4, 0), (1, 4097, 1), (5, 2, 131073)):
        x, w = [torch.full((r, k), code, dtype=torch.uint8) for r in (m, n)]
        packed = q.pack_weights(w, mode)
        expected = torch.full((m, n), k*16384, dtype=torch.int64).int()
        assert torch.equal(dots(x, w, mode), expected)
        w.zero_()
        assert torch.equal(dots(x, packed, mode), expected)
        with pytest.raises(ValueError, match="format mismatch"):
            dots(x, packed, "INT8" if mode == "Log8" else "Log8")


def test_rtl(dots, tmp_path):
    if not all(shutil.which(cmd) for cmd in ("iverilog", "vvp")):
        pytest.skip("source Icarus environment for exhaustive RTL qualification")
    # Clear loads the first product. Then accumulate contiguous 1536/8960-wide
    # vectors, comparing every final sum in addition to all individual terms.
    tb = tmp_path/"tb.sv"
    tb.write_text("""
module tb;
    reg clk=0, clear;
    reg [7:0] x,w;
    wire signed [31:0] a,b;
    log8 l(clk,clear,x,w,a);
    int8 i(clk,clear,x,w,b);
    integer j,k,n;
    initial begin
        for(j=0;j<65536;j=j+1) begin
            clear=1; x=j>>8; w=j;
            #1 clk=1; #1 clk=0;
            $display("%0d %0d",a,b);
        end
        for(j=0;j<8;j=j+1) begin
            n=(j<4)?1536:8960;
            for(k=0;k<n;k=k+1) begin
                clear=(k==0);
                x=(j%4==0)?128:((j%4==1)?129:(k*17+j));
                w=(j%4==0)?128:((j%4==1)?1:(k*3+(k>>4)+j));
                #1 clk=1; #1 clk=0;
            end
            $display("%0d %0d",a,b);
        end
    end
endmodule
""")
    exe = tmp_path/"sim"
    subprocess.run(["iverilog", "-g2012", "-s", "tb", "-o", exe, q.RTL, tb], check=True)
    result = subprocess.check_output(["vvp", exe], text=True)
    rtl = np.fromstring(result, sep=" ", dtype=np.int32).reshape(65544, 2)
    raw = torch.arange(256).byte()
    # Repeat each lane to drive both SIMD halves as well as the scalar tail.
    for col, mode in enumerate(("Log8", "INT8")):
        for width in (1, 33):
            matrix = raw[:, None].repeat(1, width)
            for weights in (matrix, q.pack_weights(matrix, mode)):
                actual = dots(matrix, weights, mode).flatten().numpy()
                np.testing.assert_array_equal(actual, rtl[:65536, col]*width)
        for j in range(8):
            k = torch.arange(1536 if j < 4 else 8960)
            x = [k*0+128, k*0+129, k*17+j, k*17+j][j%4]
            w = [k*0+128, k*0+1, k*3+(k>>4)+j, k*3+(k>>4)+j][j%4]
            assert dots(x.byte()[None], w.byte()[None], mode).item() == rtl[65536+j, col]


@pytest.mark.parametrize("mode,op", [("Log8", 0), ("INT8", 1)])
def test_full_projection(dots, mode, op):
    gen = torch.Generator().manual_seed(735)
    layer = torch.nn.Linear(1536, 1025, dtype=torch.bfloat16)
    x = torch.randn(2, 2, 1536, generator=gen)
    x[0, 0].zero_()
    x[1, 0, :4] = torch.tensor([8., -8., 2**-15, -2**-17])
    with torch.no_grad():
        layer.weight.normal_(generator=gen)
        layer.weight[1].zero_()
        layer.bias.normal_(generator=gen)
        y = q.project(layer, x, mode+"-Q14", dots)
        cache = {}
        for inputs in (x, -x):
            result = q.project(layer, inputs, mode+"-Q14", dots, cache)
            assert torch.equal(result, q.project(layer, inputs, mode+"-Q14", dots))
        assert len(cache) == 2
        proxy = q.project(layer, x, mode, dots)
        expected = torch.nn.functional.linear(q.study.decode(x, mode),
            q.study.decode(layer.weight.float(), mode), layer.bias.float())
        torch.testing.assert_close(proxy, expected)
        for i, row in enumerate(x.flatten(0, 1)):
            for j in (0, 1, 1023, 1024):
                def codes(t):
                    if not t.any():
                        return [0]*len(t), 1.
                    buf, scale = q.pilot.encode(t.numpy())
                    return ((np.frombuffer(buf, np.uint32) >> (8 if op == 0 else 0)) & 255).tolist(), scale
                u, sx = codes(row)
                v, sw = codes(layer.weight[j].float())
                total = reference(op, zip(u, v), 0)
                expected = torch.tensor(total).float()/16384*sx*sw + layer.bias[j].float()
                assert y.flatten(0, 1)[i, j] == expected


def summarize(state):
    """Reduce the atomic checkpoints and check agreement against saved top IDs."""
    batches = list(state["batches"].values())
    tokens = sum(doc["tokens"] for b in batches for doc in b["docs"])
    summary = {}
    for name in q.MODES:
        runs = [b["runs"][name] for b in batches]
        rows = [r for run in runs for r in run["rows"]]
        seconds = sum(run["seconds"] for run in runs)
        correct = sum(r["correct"] for r in rows)
        agree = sum(r["agree"] for r in rows)

        def matches(other):
            return sum(x == y for b in batches for a, c in zip(
                b["runs"][name]["rows"], b["runs"][other]["rows"], strict=True)
                for x, y in zip(a["pred"], c["pred"], strict=True))

        assert matches("BF16") == agree
        assert matches(name) == tokens
        summary[name] = dict(nll=sum(r["loss"] for r in rows)/tokens, correct=correct,
            accuracy=correct/tokens, agree=agree, agreement=agree/tokens,
            seconds=seconds, tokens_per_second=tokens/seconds)
        if name.endswith("-Q14"):
            proxy = name.split("-")[0]
            summary[name].update(proxy_matches=matches(proxy),
                                 delta_proxy=summary[name]["nll"]-summary[proxy]["nll"])
    return dict(tokens=tokens, scores=summary)


def test_evidence():
    report = json.loads((ROOT/"docs/research/R1_Q14_MODEL.json").read_text())
    assert summarize(report) == report["summary"]
    expanded = json.loads((ROOT/"docs/research/R1_LOG_EXPANDED.json").read_text())
    assert report["plan"]["checkpoint"] == expanded["checkpoint"] == q.pilot.r1.SHA
    for path in (Path(q.__file__), q.CPP, q.RTL, Path(q.study.__file__),
                 Path(q.pilot.__file__), Path(q.pilot.r1.__file__)):
        source = {q.CPP: FROZEN/q.CPP.name,
                  Path(q.__file__): FROZEN/"r1_q14_model.py.txt"}.get(path, path)
        assert report["plan"]["sources"][path.name] == q.study.digest(source.read_bytes())
    for i, batch in enumerate(report["batches"].values()):
        for doc, j in zip(batch["docs"], (i, 48+i), strict=True):
            assert doc == {k: v for k, v in expanded["documents"][j].items() if k != "scores"}
        assert set(batch["runs"]) == set(q.MODES)
        for run in batch["runs"].values():
            assert run["seconds"] > 0 and run["peak_kib"] < 7*1024**2
            for row in run["rows"]:
                assert len(row["pred"]) == 128 and 0 <= row["correct"] <= 128


@pytest.mark.parametrize("mode,op", [("Log8", 0), ("INT8", 1)])
def test_biasless_head_and_scaling(dots, mode, op):
    # Exercise the same head call site and a partial final output block.
    head = torch.nn.Linear(1536, 1027, bias=False, dtype=torch.bfloat16)
    x = torch.zeros(1, 2, 1536)
    x[0, 1, :3] = torch.tensor([-2., 1., 0.25])
    with torch.no_grad():
        head.weight.zero_()
        head.weight[-1, :3] = torch.tensor([-4., -1., 0.5])
        y = q.project(head, x, mode+"-Q14", dots)
        assert y.shape == (1, 2, 1027)
        assert torch.count_nonzero(y) == 1
        codes = ([(129, 129), (9, 145), (25, 25)] if op == 0
                 else [(128, 128), (64, 224), (16, 16)])
        assert y[0, 1, -1] == reference(op, codes, 0)*2*4/16384
        assert y[0, 1].argmax() == 1026


@pytest.mark.parametrize("mode", ["INT8", "Log8"])
def test_matched_operands(mode):
    # Include exact boundaries and adjacent values near the pilot zero cutoff.
    values = torch.linspace(-1, 1, 16385)
    tiny = torch.tensor([2**-16.75])
    x = torch.cat((values, tiny, -tiny, tiny.nextafter(torch.zeros_like(tiny))))[None]
    code, scale = q.encode(x, mode)
    if mode == "INT8":
        recovered = code.view(torch.int8).float()/128
    else:
        mag = (code & 127).float()
        recovered = ((1-mag)/8).exp2().masked_fill_(mag == 0, 0)
        recovered[code >= 128] *= -1
    torch.testing.assert_close(recovered*scale, q.study.decode(x, mode), rtol=0, atol=0)

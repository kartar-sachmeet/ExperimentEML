"""Exercise the C host with small real files and a file-backed mock XDMA device."""

from pathlib import Path
import random
import subprocess
from tempfile import TemporaryDirectory

import pytest

F2 = Path(__file__).resolve().parents[1] / "hardware/r1_f2"
SIZE = (1 << 20) + 3 * 256  # Cross a chunk, then finish on a half-line per port.

MOCK = r"""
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
static int launched, reading, signature;
static unsigned counters;
static const char *fault;
#define fail(s) (!strcmp(fault,s))
int fpga_mgmt_init(void){return 0;}
int fpga_pci_attach(int a,int b,int c,int d,int *bar){*bar=a+b+c+d;return 0;}
int fpga_pci_detach(int bar){return bar;}
int aws_clkgen_deassert_resets(int slot){return slot;}
int fpga_dma_open_queue(int driver,int slot,int ch,bool rd){
    assert(!driver && !slot && !ch);
#ifdef R1_HBM32
    assert(signature);
#endif
    return open("/dev/null",rd?O_RDONLY:O_WRONLY);
}
int fpga_pci_peek(int bar,uint64_t addr,uint32_t *v){
    assert(!bar);
    switch(addr-0x500){
        case 0:*v=launched?(47 | (fail("denied")?128:0) | (fail("fault")?64:0)):3;break;
        case 4:*v=692+fail("token");break;
        case 8:*v=151649;break;
        case 12:*v=123;break;
        case 16:case 24:*v=0;break;
#ifdef R1_LOG8
        case 20:*v=96672352+fail("beats");break;
#else
        case 20:*v=169027168;break;
#endif
        case 28:*v=0x52313634;break;
#ifdef R1_HBM32
#ifdef R1_LOG8
        case 32:
            *v=(fail("image") || (signature && fail("changed"))) ? (IMAGE^3) : IMAGE;
            signature=1;
            break;
#else
        case 32:signature=1;*v=fail("image")?0:0x48424d32;break;
#endif
        case 36:assert(launched);*v=fail("mask")?0x7fffffff:UINT32_MAX;break;
#ifdef R1_BATCH2
        case 40:assert(launched);*v=92+fail("peer");break;
        case 44:assert(launched);*v=609;break;
#endif
        default:{
            assert(launched && addr>=0x540 && addr<=0x5bc && !(addr%4));
            unsigned p=(addr-0x540)/4;
            counters|=1u<<p;
#ifdef R1_LOG8
            *v=(p<16 ? 3107636 : p<24 ? 2935156 : 2933616)+(p==31 && fail("total"));
#else
            *v=((p<16)==(p%8<4) ? 5288326 : 5275872)+(p==31 && fail("total"));
#endif
            if(fail("shift")) *v+=(p==0)-(p==1);
            if(fail("overflow")) *v+=1u<<27;
            break;
        }
#else
        case 32:*v=fail("image")?0x48424d32:0;break;
        default:abort();
#endif
    }
    return 0;
}
static size_t written[33],checked[33];
static int dma(int fd,uint8_t *data,size_t n,uint64_t addr,int rd){
    assert(fd>=0 && !launched && n && !(n%64) && !(addr%64));
    unsigned p=32;
    uint64_t off=addr-(1ull<<34);
    if(addr>=1ull<<36){
        p=(addr-(1ull<<36))>>29;
        off=addr% (1ull<<29);
    }
    assert(p<=32);
#ifdef R1_HBM32
    if(p<32 && !written[p] && !off && n==64){
        static uint8_t markers[32][64];
        if(rd) memcpy(data,markers[p],64);
        else memcpy(markers[fail("alias") ? p%16 : p],data,64);
        return 0;
    }
#endif
#ifdef R1_LOG8
    if(p<32){
        // Store each sparse test group as its unique 64-bit tag plus implicit zeros.
        static struct { uint64_t offset,tag; size_t length; } groups[32][2048];
        static const uint8_t zeros[143424];
        size_t i=rd ? checked[p]++ : written[p]++;
        assert(i<2048 && (n==24640 || n==143424));
        if(rd){
            reading=1;
            assert(written[32]==128 && i<written[p]);
            assert(groups[p][i].offset==off && groups[p][i].length==n);
            memset(data,0,n);
            memcpy(data,&groups[p][i].tag,8);
            if(p==31 && i==1 && fail("corrupt")) data[n-1]^=1;
        }else{
            assert(!reading && !memcmp(data+8,zeros,n-8));
            groups[p][i].offset=off;
            groups[p][i].length=n;
            memcpy(&groups[p][i].tag,data,8);
            assert(groups[p][i].tag==addr);
            if(!*fault) printf("span %u %llu %zu\n",p,(unsigned long long)off,n);
        }
        return 0;
    }
#endif
    char name[16];
    snprintf(name,sizeof name,"port%u",p);
    if(rd){
        reading=1;
        assert(written[32]==128 && checked[p]==off);
        FILE *f=fopen(name,"rb");
        assert(f && !fseek(f,off,SEEK_SET) && fread(data,1,n,f)==n);
        fclose(f);
        checked[p]+=n;
        if(p==32 && fail("ddr")) data[103]^=1;
        if(p==31 && off && fail("corrupt")) data[n-33]^=1;
    }else{
        assert(!reading && written[p]==off);
        FILE *f=fopen(name,"ab");
        assert(f && fwrite(data,1,n,f)==n);
        fclose(f);
        written[p]+=n;
    }
    return 0;
}
int fpga_dma_burst_write(int fd,uint8_t *buf,size_t n,uint64_t a){return dma(fd,buf,n,a,0);}
int fpga_dma_burst_read(int fd,uint8_t *buf,size_t n,uint64_t a){return dma(fd,buf,n,a,1);}
int fpga_pci_poke(int bar,uint64_t addr,uint32_t v){
    assert(!bar && addr==0x500 && v==1 && !launched && reading);
    assert(!memcmp(checked,written,sizeof checked));
    launched=1;
    return 0;
}
#define main host_main
#include "host.c"
#undef main
int main(int argc,char **argv){
    fault=argv[1];
#ifdef R1_LOG8
    assert(argc==35);
    int rc=run(argv+2,1352217344,104);
#else
    assert(argc==5);
    int rc=run(argv+2,(1<<20)+768,104);
#endif
#ifdef R1_HBM32
    assert(counters==UINT32_MAX);
#else
    assert(!counters && !signature);
#endif
    return rc;
}
"""


def compile_host(tmp_path_factory, flags):
    root = tmp_path_factory.mktemp("host")
    for header in ("fpga_mgmt.h", "fpga_dma.h", "fpga_clkgen.h"):
        (root / header).touch()
    (root / "mock.c").write_text(MOCK)
    subprocess.run(
        ["gcc", "-O2", "-Wall", "-Wextra", "-Werror", *flags, "-I.", f"-I{F2}",
         "mock.c", "-o", "host"], cwd=root, check=True,
    )
    return root / "host"


@pytest.fixture(scope="module", params=[False, True], ids=["legacy", "hbm32"])
def host(request, tmp_path_factory):
    binary = compile_host(tmp_path_factory, ["-DR1_HBM32"] if request.param else [])
    root = binary.parent
    rng = random.Random(32)
    files = [root / name for name in ("channel0", "channel1", "constants")]
    for path, size in zip(files, (SIZE, SIZE, 104)):
        path.write_bytes(rng.randbytes(size))
    return request.param, binary, files


def test_staging(host, tmp_path):
    striped, binary, files = host
    result = subprocess.run([binary, "", *files], cwd=tmp_path, capture_output=True, check=True)
    assert b"R1 PASS" in result.stdout
    assert (tmp_path / "port32").read_bytes() == files[2].read_bytes() + bytes(24)
    for c, path in enumerate(files[:2]):
        data = path.read_bytes()
        if not striped:
            assert (tmp_path / f"port{4*c}").read_bytes() == data
            continue
        for lane in range(8):
            expected = b"".join(data[i:i+32] for i in range(32*lane, SIZE, 256))
            for bank in range(2):
                port = 8*(c+2*bank)+lane
                assert (tmp_path / f"port{port}").read_bytes() == expected + bytes(32)


def test_guards(host, tmp_path):
    striped, binary, files = host
    if not striped:
        files = [files[2], *files[1:]]
    cases = {
        "image": "wrong HBM32 image",
        "corrupt": "DMA readback mismatch",
        "alias": "DMA readback mismatch",
        "shift": "HBM port beat distribution",
        "mask": "inactive HBM port",
        "total": "HBM port beat total",
        "overflow": "HBM port beat total",
    } if striped else {"size": "file size", "image": "legacy host requires a legacy image"}
    for fault, message in cases.items():
        with TemporaryDirectory(dir=tmp_path) as folder:
            result = subprocess.run([binary, fault, *files], cwd=folder, capture_output=True)
        assert result.returncode == 1 and message.encode() in result.stderr
        assert b"R1 PASS" not in result.stdout


@pytest.fixture(scope="module")
def log8_files(tmp_path_factory):
    from hardware.r1_f2.stage import STRIPE
    from hardware.r1_parallel.pack32 import layout

    root = tmp_path_factory.mktemp("log8")
    shapes = [(1536, 1536), (256, 1536), (256, 1536), (1536, 1536),
              (8960, 1536), (8960, 1536), (1536, 8960)] * 28 + [(151936, 1536)]
    entries = {}
    offset = 0
    for i, (rows, depth) in enumerate(shapes):
        entries[i] = dict(shape=(rows, depth), offset=offset)
        offset += rows // 32 * (64 + 28 * depth)
    groups = layout(entries, STRIPE)
    files, spans = [], []
    for p in range(32):
        path = root / f"port{p:02}.bin"
        files.append(path)
        with path.open("wb") as f:
            f.truncate(STRIPE >> 3)
            for _, local, size in groups[p // 2]:
                f.seek(local)
                f.write(((1 << 36) + (p << 29) + local).to_bytes(8, "little"))
                spans.append((p, local, {43072: 24640, 250944: 143424}[size]))
    files.append(root / "constants.bin")
    files[-1].write_bytes(bytes(range(104)))
    return files, spans


@pytest.fixture(scope="module", params=[1, 2])
def log8_host(request, tmp_path_factory):
    flags = ["-DR1_HBM32", "-DR1_DIRECT32", "-DR1_LOG8", f"-DIMAGE=0x4c38443{request.param}"]
    if request.param == 2:
        flags.append("-DR1_LOG8_V2")
    return compile_host(tmp_path_factory, flags)


def test_log8_staging(log8_host, log8_files, tmp_path):
    files, spans = log8_files
    output = subprocess.check_output([log8_host, "", *files], cwd=tmp_path, text=True)
    actual = [tuple(map(int, line.split()[1:])) for line in output.splitlines() if line.startswith("span ")]
    assert sorted(actual) == spans
    assert (tmp_path / "port32").read_bytes() == files[-1].read_bytes() + bytes(24)
    assert "R1 status 0x2f tokens 692 151649 weight_beats 96672352 cycles 123" in output
    assert all(key in output for key in ("upload_ms", "verify_ms", "launch_to_done_ms", "R1 PASS"))


@pytest.mark.parametrize("fault,message", [
    ("image", "wrong Log8"), ("changed", "signature changed"),
    ("alias", "DMA readback mismatch"),
    ("corrupt", "DMA readback mismatch"), ("ddr", "DMA readback mismatch"),
    ("beats", "weight traffic"), ("shift", "HBM port beat distribution"),
    ("total", "HBM port beat total"), ("denied", "command denied"),
    ("fault", "core or AXI fault"), ("token", "self-test"),
])
def test_log8_guards(log8_host, log8_files, tmp_path, fault, message):
    files, _ = log8_files
    result = subprocess.run([log8_host, fault, *files], cwd=tmp_path, text=True, capture_output=True)
    assert result.returncode == 1 and message in result.stderr
    assert "R1 PASS" not in result.stdout
    if fault == "image":
        assert not (tmp_path / "port32").exists()


def test_log8_manifest(tmp_path, monkeypatch):
    import json
    from hardware.r1_f2 import stage

    image = json.loads((F2.parents[1] / "docs/research/R1_DIRECT32_LOG8.json").read_text())["image"]
    manifest = tmp_path / "log8.json"
    manifest.write_text(json.dumps(image))
    # Accept the recorded manifest, then reject altered contents at the right size.
    monkeypatch.setattr(stage, "STRIPE", 512)
    (tmp_path / "port00.bin").write_bytes(bytes(64))
    with pytest.raises(ValueError, match="content mismatch"):
        stage.verify(tmp_path, tmp_path, log8=True)
    image["ports"]["port00.bin"] = stage.hashlib.sha256(bytes(64)).hexdigest()
    manifest.write_text(json.dumps(image))
    with pytest.raises(ValueError, match="manifest mismatch"):
        stage.verify(tmp_path, tmp_path, log8=True)

"""Reproduce the historical B12 UB and check the repaired header, in isolation."""

import json
import os
import subprocess
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
location = "EML-based Products/eml-fast-bilinear/c99/fast_bilinear_kernels.h"
probe = """
#include <stdio.h>
int main(void){
 int64_t a[4]={INT32_MIN,0,0,0}, out[4];
 cl20_7mult(a,a,out);
 printf("%lld\\n",(long long)out[0]);
 return 0;
}
"""
with tempfile.TemporaryDirectory(dir=here) as tmp:
    result = {}
    for rev in ("3954548^", "3954548", "working"):
        header = (
            (here.parents[1] / location).read_bytes()
            if rev == "working"
            else subprocess.check_output(["git", "show", rev + ":" + location])
        )
        exe = Path(tmp, "check")
        subprocess.run(
            [
                "gcc",
                "-std=c99",
                "-O2",
                "-fsanitize=undefined",
                "-fno-sanitize-recover=undefined",
                "-x",
                "c",
                "-",
                "-o",
                exe,
            ],
            input=header + probe.encode(),
            env=dict(os.environ, TMPDIR=tmp),
            check=True,
        )
        p = subprocess.run([exe], check=False, capture_output=True, text=True)
        result[rev] = {
            "code": p.returncode,
            "stdout": p.stdout.strip(),
            "stderr": p.stderr.strip(),
        }
        if rev.endswith("^"):
            assert p.returncode and "signed integer overflow" in p.stderr
        else:
            assert not p.returncode and int(p.stdout) == 2**62
    (here / "overflow.json").write_text(json.dumps(result, indent=2) + "\n")

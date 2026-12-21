"""Cross-check overlapped matrix reload against the original array schedule."""
import re
import shutil
import subprocess

import pytest

from hardware.r1_tile.array_bench import fixture, ROOT, RTL


@pytest.mark.parametrize("pipe", [False, True])
@pytest.mark.parametrize("mode", range(3), ids=["log8", "int8", "bf16"])
def test_matrix_reload(tmp_path, mode, pipe):
    if not (shutil.which("iverilog") and shutil.which("vvp")):
        pytest.skip("requires Icarus")
    fixture(tmp_path, mode)
    for early in (0, 1):
        cmd = ["iverilog", "-g2012", "-s", "reload_tb",
               f"-Preload_tb.FORMAT={mode}", f"-Preload_tb.EARLY={early}",
               "-o", "reload.vvp"]
        if pipe:
            cmd.append("-DPE_PIPE")
        cmd.extend([ROOT/"hardware/r1_local/pe.sv", RTL/"array.sv", RTL/"reload_tb.sv"])
        subprocess.run(cmd, cwd=tmp_path, capture_output=True, check=True, timeout=60)
        log = subprocess.check_output(["vvp", "reload.vvp"], cwd=tmp_path,
                                      text=True, timeout=120)
        runs = [[int(x) for x in re.findall(r"=(\d+)", line)]
                for line in log.splitlines() if line.startswith("reuse=")]
        print(f"format={mode} pipe={pipe} early={early}", runs)
        assert [(r, s) for r, s, *_ in runs] == [(1, 0), (4, 0), (32, 0), (2, 1)]
        for reuse, stress, clocks, shared, rows in runs:
            assert rows == 512*reuse
            if not stress:
                expected = 2*(256 + reuse*(16+pipe) + 17)
                assert shared == early*(17+pipe)
                assert clocks == expected - shared
            else:
                assert shared == early*256
                assert clocks == (683 if early else 956)

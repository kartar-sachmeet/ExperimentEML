"""Exercise host/RTL boundaries, especially the optional INT8 lane."""
import shutil
import pytest
from hardware.r1_chip import host
from hardware.r1_chip.replay import replay


@pytest.mark.parametrize("paired", [False, True])
def test_replay(paired):
    if not shutil.which("iverilog") or not shutil.which("vvp"):
        pytest.skip("requires Icarus")
    replay(paired)


def test_reject_stale_log8_result():
    chip = host.ReferenceChip(with_int8=False)
    chip.run(host.encode_dot_transaction(0, bytes(16), bytes(16)))
    commands = host.encode_dot_transaction(1, bytes(16), bytes(16), check_count=True)
    result = [p.uo_out for p in chip.run(commands)]
    assert result[-6:] == [0xA1, 16, 0, 0, 0, 0]
    with pytest.raises(ValueError, match="unexpected response"):
        host.decode_transaction_readback(commands, result)


@pytest.mark.parametrize("index,value", [(-6, 0xA0), (-6, 0xA3), (-5, 15)])
def test_reject_incomplete(index, value):
    commands = host.encode_dot_transaction(0, bytes(16), bytes(16), check_count=True)
    result = [p.uo_out for p in host.ReferenceChip().run(commands)]
    result[index] = value
    with pytest.raises(ValueError):
        host.decode_transaction_readback(commands, result)


def test_reject_count_only_and_conflicting_reads():
    chip = host.ReferenceChip(with_int8=False)
    chip.run(host.encode_dot_transaction(0, [1]*16, [1]*16))
    cmds = host.encode_dot_transaction(1, bytes(16), bytes(16), check_status=False, check_count=True)
    with pytest.raises(ValueError, match="completed result status"):
        host.decode_transaction_readback(cmds, [p.uo_out for p in chip.run(cmds)])
    cmds = host.encode_dot_transaction(0, bytes(16), bytes(16))
    pins = [p.uo_out for p in chip.run(cmds)]
    with pytest.raises(ValueError, match="conflicting"):
        host.decode_transaction_readback(cmds + [cmds[-1]], pins + [1])

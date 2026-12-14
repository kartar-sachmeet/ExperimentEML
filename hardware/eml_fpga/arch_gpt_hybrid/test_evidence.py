"""Verify the archived netlists, CXXRTL measurements and routed deliverable together."""
import hashlib
import json
from pathlib import Path
import subprocess

D = Path(__file__).resolve().parent
report = json.loads((D.parent/'debate/round1_gpt_rtl_thesis.json').read_text())


def test_archived_outputs_match_report():
    for name, expected in report['artifacts'].items():
        assert hashlib.sha256((D/name).read_bytes()).hexdigest() == expected


def test_multiplier_free_routed_core():
    for filename, primitive in [('ecp5_stat.json', 'MULT18X18D'), ('xcup_stat.json', 'DSP48E2')]:
        counts = json.loads((D/filename).read_text())['design']['num_cells_by_type']
        assert counts.get(primitive, 0) == 0
    assert report['ecp5']['packing']['pair_routed_MHz'] >= 25
    assert report['ecp5']['packing']['pair_EBR'] <= 208 < 3 * report['ecp5']['ebr']


def test_cycle_accurate_replay():
    run = subprocess.run([D/'bench', D/'vectors.txt'], capture_output=True, check=True)
    actual = json.loads(run.stdout)
    assert actual == json.loads((D/'cycles.json').read_text())
    assert actual['invalid_rhs_traps'] == 8
    assert sum(r['commits'] for r in actual['programs'].values()) == 191776
    for r in actual['programs'].values():
        assert r['last_commit_edge'] - r['first_commit_edge'] + 1 == r['commits']
    assert len(report['cycle_simulation']['rtx_domain_witnesses']) * 8 == actual['programs']['rtx_spheres5']['trap_count']


def test_board_command_transport():
    assert 'passed' in subprocess.check_output([D/'board_test'], text=True)

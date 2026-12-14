#!/usr/bin/env python3
"""Pytest verification suite for `eml-debate-ensemble`."""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import flint
import numpy as np
import pytest

from benchmark_debate_ensemble import (
    run_benchmark_1_pole_trap,
    run_benchmark_2_stiff_multiregime,
    run_benchmark_3_hardware_pareto,
)
from debate_engine import (
    AgentProposal,
    CounterArgument,
    DebateLedger,
    FalsificationEnsembleModel,
    HardwareParetoRouter,
    HardwareWorkload,
    WitnessEvidence,
    adjudicate_debate,
    arb_defect_256,
    arb_eval_256,
    compute_energy_accuracy_pareto_area,
    compute_pareto_frontier,
    default_hardware_workloads,
    epistemic_weight,
    ingest_debates_directory,
    naive_majority_vote,
    rung5_falsification_weighted_score,
)

PKG_DIR = Path(__file__).resolve().parent


def test_single_verified_counterexample_defeats_5_agent_unverified_consensus():
    """1 PROVED_LEAN4 / CERTIFIED_ARB_256B counterexample crushes 5-agent unverified consensus."""
    broken_agents = [
        AgentProposal(
            agent_id=f"unverified-agent-{i}",
            model_family=["claude", "codex", "gemini-neon"][i % 3],
            domain="branch-cut-identity",
            epistemic_grade="UNVERIFIED_PROSE",
            claims={"position": "global_log_identity"},
            consensus_group="broken_5_agent_consensus",
        )
        for i in range(5)
    ]
    verified_agent = AgentProposal(
        agent_id="verified-arb-agent",
        model_family="gemini-neon",
        domain="branch-cut-identity",
        epistemic_grade="PROVED_LEAN4",
        claims={"position": "principal_branch_mod_2pi_i"},
        consensus_group="verified_singleton",
    )
    proposals = broken_agents + [verified_agent]

    # Single verified Arb-256b witness falsifies all 5 agents sharing the broken claim
    counterarguments = [
        CounterArgument(
            challenger_id="verified-arb-agent",
            challenger_family="gemini-neon",
            target_id=f"unverified-agent-{i}",
            claim_attacked="log(exp(z)) == z globally",
            attack_type="POLE_SINGULARITY",
            witness_inputs={"z": "0 + 3*pi*i"},
            measured_defect=2.0 * math.pi,
            tolerance=1e-12,
            falsified=True,
            patch_applied=False,
            verified=True,
            witness_grade="PROVED_LEAN4",
        )
        for i in range(5)
    ]

    def replay(_target, claim):
        assert claim.witness_inputs == {"z": "0 + 3*pi*i"}
        with flint.ctx.workprec(256):
            z = flint.acb(0, 3*flint.arb.pi())
            # On the branch cut evaluate log(-1) directly at the exact -1.
            defect = abs(flint.acb(-1).log()-z)
            return WitnessEvidence(math.nextafter(float(defect.lower()),0.), 1e-12, "CERTIFIED_ARB_256B")
    verdict = adjudicate_debate(proposals, counterarguments, verify_witness=replay)
    assert verdict["naive_majority"]["winner_group"] == "broken_5_agent_consensus"
    assert verdict["naive_majority_picked_falsified"] is True
    assert verdict["rung5_winner_group"] == "verified_singleton"
    assert verdict["rung5_winner_agent"] == "verified-arb-agent"
    assert verdict["rung5_overturned_naive_majority"] is True
    assert verdict["rung5_group_weights"]["verified_singleton"] > 0.9999
    assert len(verdict["hard_vetoed"]) == 5


def test_epistemic_grade_hierarchy_ordering():
    """Epistemic priors strictly obey TRUST_BOUNDARY.md hierarchy."""
    grades = [
        "PROVED_LEAN4",
        "CERTIFIED_ARB_256B",
        "VERIFIED_EXACT_CLIFFORD",
        "BOUNDED_FINITE_CHECK",
        "OPTIMIZED_EMPIRICAL_FLOAT",
        "EMPIRICAL_BENCHMARK",
        "ANALYTICAL_HARDWARE_MODEL",
        "UNVERIFIED_PROSE",
    ]
    weights = [epistemic_weight(g) for g in grades]
    assert weights == sorted(weights, reverse=True)
    assert weights[0] == 1.0
    assert weights[-1] < 0.2


def test_patch_applied_recovers_weight_and_removes_hard_veto():
    """Applying a verified fix removes the hard veto and restores credibility weight."""
    prop = AgentProposal(
        agent_id="codex-kernel",
        model_family="codex",
        domain="translinear",
        epistemic_grade="BOUNDED_FINITE_CHECK",
    )
    ca_unpatched = CounterArgument(
        challenger_id="claude-auditor",
        challenger_family="claude",
        target_id="codex-kernel",
        claim_attacked="thermal drift < 1e-3",
        attack_type="THERMAL_DRIFT",
        witness_inputs={"dT_K": 40.0},
        measured_defect=0.142,
        tolerance=1e-3,
        falsified=True,
        patch_applied=False,
        verified=True,
        witness_grade="CERTIFIED_ARB_256B",
    )
    ca_patched = CounterArgument(
        challenger_id="claude-auditor",
        challenger_family="claude",
        target_id="codex-kernel",
        claim_attacked="thermal drift < 1e-3",
        attack_type="THERMAL_DRIFT",
        witness_inputs={"dT_K": 40.0},
        measured_defect=0.142,
        measured_defect_after_fix=0.00031,
        tolerance=1e-3,
        falsified=True,
        patch_applied=True,
        verified=True,
        witness_grade="CERTIFIED_ARB_256B",
    )
    def replay(slope, repaired):
        def verifier(_target, claim):
            with flint.ctx.workprec(256):
                drift = flint.arb(slope)*claim.witness_inputs["dT_K"]
                return WitnessEvidence(math.nextafter(float(drift.lower()),0.),1e-3,"CERTIFIED_ARB_256B",repaired)
        return verifier
    s_unpatched = rung5_falsification_weighted_score(prop,[ca_unpatched],verify_witness=replay(".00355",False))
    s_patched = rung5_falsification_weighted_score(prop,[ca_patched],verify_witness=replay(".00000775",True))

    assert s_unpatched["hard_vetoed"] is True
    assert s_patched["hard_vetoed"] is False
    assert s_patched["raw_weight"] > s_unpatched["raw_weight"] * 1e5


def test_unverified_prose_attack_does_not_veto_verified_model():
    """Unverified prose counterarguments (verified=False) carry zero veto power."""
    prop = AgentProposal(
        agent_id="arb-model",
        model_family="gemini-neon",
        domain="eml",
        epistemic_grade="CERTIFIED_ARB_256B",
    )
    prose_attack = CounterArgument(
        challenger_id="handwavy-critic",
        challenger_family="claude",
        target_id="arb-model",
        claim_attacked="precision",
        attack_type="GRADE_OVERCLAIM",
        witness_inputs="none",
        measured_defect=1e6,
        tolerance=1e-9,
        falsified=True,
        verified=False,
        witness_grade="UNVERIFIED_PROSE",
    )
    score = rung5_falsification_weighted_score(prop, [prose_attack])
    assert score["hard_vetoed"] is False
    assert math.isclose(score["raw_weight"], epistemic_weight("CERTIFIED_ARB_256B"))


def test_256bit_flint_arb_oracle_precision_and_radius():
    """256-bit flint.arb oracle certifies softplus(x) with interval radius < 1e-55."""
    fn = lambda ax: (flint.arb(1) + ax.exp()).log()
    mid, rad = arb_eval_256(fn, 1.73, prec=256)
    assert rad < 1e-55
    assert abs(mid - math.log1p(math.exp(1.73))) < 1e-15

    err, ref_mid, ref_rad = arb_defect_256(fn, 1.73, 100.0, prec=256)
    assert ref_rad < 1e-55
    assert err > 90.0
    assert math.isfinite(ref_mid)


def test_benchmark_1_pole_trap_beats_naive_ensembles_by_orders_of_magnitude():
    """Correlated pole trap: naive mean/median > 1e3 error, FalsificationEnsemble < 1e-12."""
    res = run_benchmark_1_pole_trap()
    ev = res["evaluation"]
    adj = res["adjudication"]

    assert adj["naive_majority"]["winner_group"] == "correlated_rational_pade"
    assert adj["rung5_winner_group"] == "branch_guarded_eml"
    assert adj["rung5_overturned_naive_majority"] is True
    assert ev["naive_mean_ensemble"]["l_inf_error"] > 1e3
    assert ev["naive_majority_median_ensemble"]["l_inf_error"] > 1e3
    assert ev["falsification_ensemble"]["l_inf_error"] < 1e-12
    assert ev["max_arb_oracle_radius"] < 1e-55


def test_benchmark_2_stiff_multiregime_beats_every_constituent_in_linf_and_pareto():
    """Stiff 8-decade physical law: ensemble strictly beats every constituent in L_inf & Pareto area."""
    res = run_benchmark_2_stiff_multiregime()
    ev = res["evaluation"]

    assert ev["beats_all_constituents_l_inf"] is True
    assert ev["beats_all_constituents_pareto_area"] is True
    assert ev["beats_naive_mean"] is True
    assert ev["beats_naive_median"] is True
    assert ev["falsification_ensemble"]["l_inf_error"] < ev["best_standalone_l_inf"] / 10.0
    assert ev["falsification_ensemble"]["mean_cost"] < ev["standalone_models"]["claude-generalist-fp32"]["mean_cost"]


def test_pairwise_counterexample_mining_detects_injected_pole():
    """Adversarial counterexample miner classifies injected pole as POLE_SINGULARITY."""
    proposals = [
        AgentProposal(
            agent_id="bad-pole-model",
            model_family="claude",
            domain="exp",
            epistemic_grade="EMPIRICAL_BENCHMARK",
            predictor=lambda x: math.exp(x) + 1.0 / ((x - 0.5) ** 2 + 1e-9),
            cost_per_eval=1.0,
        ),
        AgentProposal(
            agent_id="good-exp-model",
            model_family="codex",
            domain="exp",
            epistemic_grade="CERTIFIED_ARB_256B",
            predictor=math.exp,
            cost_per_eval=2.0,
        ),
    ]
    ens = FalsificationEnsembleModel(
        proposals,
        arb_oracle=lambda ax: ax.exp(),
        tolerance=1e-9,
        pole_slope_threshold=1e3,
        n_regimes=4,
    )
    ens.fit(np.linspace(0.0, 1.0, 51))
    assert len(ens.counterarguments) == 1
    ca = ens.counterarguments[0]
    assert ca.target_id == "bad-pole-model"
    assert ca.attack_type == "POLE_SINGULARITY"
    assert ca.falsified is True


def test_pareto_dominance_and_hypervolume_area():
    """Pareto frontier correctly filters dominated candidates and hypervolume rewards lower error/cost."""
    items = [
        {"id": "A", "energy": 1.0, "latency": 10.0, "coverage": 0.8},
        {"id": "B", "energy": 2.0, "latency": 15.0, "coverage": 0.6},  # dominated by A
        {"id": "C", "energy": 5.0, "latency": 8.0, "coverage": 1.0},   # non-dominated
    ]
    frontier = compute_pareto_frontier(
        items, minimize_keys=("energy", "latency"), maximize_keys=("coverage",)
    )
    frontier_ids = {f["id"] for f in frontier}
    assert frontier_ids == {"A", "C"}

    area_good = compute_energy_accuracy_pareto_area([(1e-12, 5.0)])
    area_bad = compute_energy_accuracy_pareto_area([(1e-2, 50.0)])
    assert area_good > area_bad > 0.0


def test_hardware_profile_proposal_e_schema_and_escalation():
    """Proposal E hardware_profile.json loads cleanly and supports hybrid spike->Arb escalation."""
    hw_path = PKG_DIR / "hardware_profile.json"
    assert hw_path.exists()
    with hw_path.open("r", encoding="utf-8") as fh:
        prof = json.load(fh)

    assert prof["proposal_id"] == "proposal_E_neuromorphic_spike_arb_hybrid"
    assert "hybrid_escalation" in prof
    assert prof["metrics"]["energy_pJ_per_op"] < 1.0
    assert prof["hybrid_escalation"]["escalated_enob_max"] >= 53.0

    router = HardwareParetoRouter([prof])
    res = router.route_workloads(default_hardware_workloads())
    assert res["standalone_architectures"][0]["feasibility_coverage"] >= 0.8


def test_benchmark_3_hardware_router_dominates_standalone_coverage():
    """Heterogeneous HardwareParetoRouter achieves 100% workload coverage on Pareto frontier."""
    res = run_benchmark_3_hardware_pareto()
    hw = res["hardware_routing"]
    assert hw["ensemble_router"]["feasibility_coverage"] == 1.0
    assert hw["router_on_pareto_frontier"] is True
    for arch in hw["standalone_architectures"]:
        assert arch["feasibility_coverage"] < 1.0


def test_json_directory_ingestion_round2_and_round3(tmp_path: Path):
    """Ingesting synthetic Round-2 audit and Round-3 chip debate JSONs works cleanly."""
    r2 = {
        "round": 2,
        "auditor_agent": "claude-1",
        "auditor_model_family": "claude",
        "target_product": "codex-chip-x",
        "target_author_family": "codex",
        "counterarguments": [
            {
                "id": "CA-1",
                "claim_attacked": "16-bit ENOB at 1 mW",
                "attack_type": "ADC_CONVERSION_WALL",
                "executable_witness": "ADC consumes 4.2 mW alone",
                "measured_defect_before": 3.2,
                "measured_defect_after_fix": None,
                "tolerance": 0.1,
                "witness_grade": "CERTIFIED_ARB_256B",
                "verdict": "FALSIFIED",
            }
        ],
    }
    r3 = {
        "round": 3,
        "architectures": [
            {
                "proposal_id": "codex-chip-x",
                "model_family": "codex",
                "epistemic_grade": "ANALYTICAL_HARDWARE_MODEL",
                "metrics": {
                    "enob_max": 12.0,
                    "latency_ns": 15.0,
                    "energy_pJ_per_op": 5.0,
                    "power_mW": 20.0,
                    "cascade_depth_max": 8,
                },
            },
            {
                "proposal_id": "neon-chip-y",
                "model_family": "gemini-neon",
                "epistemic_grade": "CERTIFIED_ARB_256B",
                "metrics": {
                    "enob_max": 53.0,
                    "latency_ns": 30.0,
                    "energy_pJ_per_op": 12.0,
                    "power_mW": 40.0,
                    "cascade_depth_max": 32,
                },
            },
        ],
    }
    (tmp_path / "round2_audit_test.json").write_text(json.dumps(r2), encoding="utf-8")
    (tmp_path / "round3_chip_debate_test.json").write_text(json.dumps(r3), encoding="utf-8")

    verdict = ingest_debates_directory(tmp_path)
    assert verdict["n_proposals"] == 2
    assert verdict["n_counterarguments"] == 1
    assert verdict["adjudication"]["rung5_winner_agent"] == "neon-chip-y"
    assert not verdict["adjudication"]["hard_vetoed"]
    assert verdict["submitted_counterarguments"][0]["verified"] is False
    assert verdict["hardware_routing"] is not None


def test_cross_family_audit_tracking_and_ledger_serialization():
    """DebateLedger tracks cross-family vs same-family audits and serializes cleanly to JSON."""
    ledger = DebateLedger(debate_id="test-cross-family")
    p = AgentProposal(agent_id="claude-prop", model_family="claude", domain="eml", epistemic_grade="EMPIRICAL_BENCHMARK")
    ca_cross = CounterArgument(
        challenger_id="codex-aud",
        challenger_family="codex",
        target_id="claude-prop",
        claim_attacked="bound",
        attack_type="CONSERVATION_DRIFT",
        witness_inputs={"x": 1.0},
        measured_defect=0.0,
        tolerance=1e-3,
        falsified=False,
    )
    ca_same = CounterArgument(
        challenger_id="claude-peer",
        challenger_family="claude",
        target_id="claude-prop",
        claim_attacked="bound",
        attack_type="CONSERVATION_DRIFT",
        witness_inputs={"x": 2.0},
        measured_defect=0.0,
        tolerance=1e-3,
        falsified=False,
    )
    ledger.add_proposal(p)
    ledger.add_counterargument(ca_cross)
    ledger.add_counterargument(ca_same)
    ledger.verdict = adjudicate_debate(ledger.proposals, ledger.counterarguments)

    score = ledger.verdict["scores"][0]
    assert score["cross_family_attacks"] == 1
    assert score["same_family_attacks"] == 1
    serialized = json.dumps(ledger.to_dict())
    assert "test-cross-family" in serialized


def test_cli_end_to_end_debates_dir_to_verdict_json(tmp_path: Path):
    """CLI `debate_engine.py --debates-dir debates/ --out ...` executes cleanly and writes JSON."""
    out_file = tmp_path / "cli_verdict.json"
    proc = subprocess.run(
        [
            sys.executable,
            str(PKG_DIR / "debate_engine.py"),
            "--debates-dir",
            str(PKG_DIR / "debates"),
            "--out",
            str(out_file),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    assert out_file.exists()
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert data["n_proposals"] >= 5
    assert data["n_counterarguments"] >= 2
    assert data["hardware_routing"]["ensemble_router"]["feasibility_coverage"] == 1.0
    assert "Rung-5 winner" in proc.stdout


class TestCrossModelAdversarialAudit:
    @staticmethod
    def proposal(i, family, predictor=lambda x:x):
        return AgentProposal(str(i),family,"identity","EMPIRICAL_BENCHMARK",
                             predictor=predictor,consensus_group=family.strip().lower())

    @staticmethod
    def attack(i, target):
        return CounterArgument(str(i),"critics",target,"identity","CONSERVATION_DRIFT",
                               {"x":.5},1e300,0.,True,verified=True,witness_grade="PROVED_LEAN4")

    def test_spoofed_defect_grade_threshold_and_patch(self):
        p=self.proposal("target","A")
        model=FalsificationEnsembleModel([p],arb_oracle=lambda x:x,tolerance=.01,n_regimes=1)
        model.fit([0.,1.])
        claim=self.attack("challenger",p.agent_id)
        for verifier in (None,model.verify_witness):
            score=rung5_falsification_weighted_score(p,[claim],verify_witness=verifier)
            assert score["log_penalty_sum"]==0 and not score["hard_vetoed"]
        p.predictor=lambda x:x+1
        claim.falsified=False
        claim.patch_applied=True
        claim.measured_defect_after_fix=0.
        assert rung5_falsification_weighted_score(p,[claim],verify_witness=model.verify_witness)["hard_vetoed"]
        claim.witness_inputs={"x":10}
        assert not rung5_falsification_weighted_score(p,[claim],verify_witness=model.verify_witness)["hard_vetoed"]

    def test_uncertain_interval_cannot_falsify(self):
        p=self.proposal("target","A")
        model=FalsificationEnsembleModel([p],arb_oracle=lambda x:x+flint.arb(0,.5),tolerance=.01)
        model.fit([0.,1.])
        assert not model.counterarguments

    def test_clone_votes_and_duplicate_attacks(self):
        ps=[self.proposal(i," ALPHA " if i%2 else "alpha") for i in range(5)]
        rival=self.proposal(5,"beta")
        weights=adjudicate_debate(ps+[rival],[])["rung5_group_weights"]
        assert weights==pytest.approx({"alpha":.5,"beta":.5})
        claims=[self.attack(i,rival.agent_id) for i in range(5)]
        model=FalsificationEnsembleModel([rival],arb_oracle=lambda x:2*x,tolerance=.01)
        model.fit([0.,1.])
        scores=[rung5_falsification_weighted_score(rival,records,verify_witness=model.verify_witness)
                for records in (claims[:1],claims)]
        assert scores[0]["raw_weight"]==scores[1]["raw_weight"]
        assert scores[0]["hard_veto_count"]==scores[1]["hard_veto_count"]==1

    @pytest.mark.parametrize("bad",[math.inf,math.nan,1e300])
    def test_boundary_routing_and_inactive_nonfinite(self,bad):
        active=self.proposal(0,"A")
        backup=self.proposal(1,"B")
        model=FalsificationEnsembleModel([active,backup],float_oracle=lambda x:x,n_regimes=2)
        model.fit([0.,.25,.5,.75,1.])
        model.regimes[1].primary_agent_id=backup.agent_id
        model.regimes[1].fallback_agent_id=active.agent_id
        active.predictor=lambda x:bad
        if not math.isfinite(bad):
            assert math.isnan(0.*bad)
        for x in (.5,math.nextafter(.5,0.),math.nextafter(.5,1.)):
            y,who,_,_=model.predict_with_trace(x)
            assert y==x and who==backup.agent_id
        backup.predictor=lambda x:bad
        with pytest.raises(FloatingPointError): model.predict(.5)

    def test_boundary_finite_jump_and_residual(self):
        a,b=self.proposal(0,"A"),self.proposal(1,"B")
        model=FalsificationEnsembleModel([a,b],float_oracle=lambda x:x,n_regimes=2,tolerance=1e-4)
        model.fit(np.linspace(0,1,11))
        a.predictor=lambda x:x+.25
        assert model.predict(.5)==.5
        model.regimes[0].residual_poly_coeffs=[math.nan]
        assert model.predict(.4)==.4

    def test_mixed_cli(self,tmp_path):
        files={
            "hardware_profile.json":{"name":"narrative","metrics":None,"assumptions":"one condition","operating_domain":[]},
            "round2_audit_x.json":[{"target_product":"chip","counterarguments":[None,
                    {"verified":True,"witness_grade":"PROVED_LEAN4","measured_defect":100,"falsified":True}]}],
            "round3_chip_x.json":{"proposals":None,"architectures":[{"proposal_id":"chip","metrics":{
                    "effective_enob":8,"latency_ns":"3","energy_pJ_per_op":1,"power_mW":2,
                    "cascade_depth_max":None},"hybrid_escalation":None}],"rebuttals":None},
            "other.json":None}
        for name,data in files.items(): (tmp_path/name).write_text(json.dumps(data))
        (tmp_path/"broken.json").write_text("{")
        out=tmp_path/"result.json"
        subprocess.run([sys.executable,str(PKG_DIR/"debate_engine.py"),"--debates-dir",str(tmp_path),
                        "--out",str(out)],check=True,capture_output=True)
        report=json.loads(out.read_text())
        assert report["n_counterarguments"]==1 and report["n_proposals"]==3
        assert not report["adjudication"]["hard_vetoed"]
        assert report["n_hardware_profiles"]==2  # includes the bundled reference architecture
        assert len(report["skipped_files"])==2

    def test_cli_replays_known_hardware_predicate(self,tmp_path):
        profile={"proposal_id":"unit","metrics":{"enob_max":4,"latency_ns":3,
                "power_mW":.5,"energy_pJ_per_op":1}}
        workload=default_hardware_workloads()[0]
        _,failures=__import__("debate_engine").evaluate_hardware_on_workload(profile,workload)
        attack=failures[0].to_dict()
        attack.update(measured_defect=0,patch_applied=True,verified=False)
        (tmp_path/"hardware_profile.json").write_text(json.dumps(profile))
        (tmp_path/"round3_chip_audit.json").write_text(json.dumps({"rebuttals":[attack]}))
        score=ingest_debates_directory(tmp_path)["adjudication"]["scores"][0]
        assert score["unpatched_falsifications"]==1
        assert score["log_penalty_sum"]>0 and not score["hard_vetoed"]

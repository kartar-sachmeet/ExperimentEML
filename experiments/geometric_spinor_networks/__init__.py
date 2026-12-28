"""Geometric Spinor Networks — Dirac/Clifford EML to Software and Chip.

This package grounds Direction 4 of ``docs/research/WAVE_DIRECTION.md``:
1. ``spinor_algebra``: Exact Pauli <-> Cl(3,0)+ isomorphism, Spin(3) rotors,
   2pi sign flip / 4pi return, relative-phase interference, and Cl(1,3)
   relativistic Dirac spinors compiled into Arb 256-bit EML circuits.
2. ``rotor_layer``: End-to-end traced Block-Quaternion / Hamilton linear layer
   and Rotor-Sandwich layer across typed API, EML DAG compiler lowering,
   multi-layer rotor fusion, quat_8mult factoring, CPU/PyTorch parity, and
   native ``LogMuP_Sinh2`` EML-LM integration.
3. ``quantization_and_chip``: Finite-precision quantization audit (Log8,
   W4-Log4-g32, INT8, INT4-g32, FP8-E4M3, R3 CLog8 Q10/Q14) and strict
   hardware cost accounting onto existing R1/R2 Real Log8 and R3 CLog8 silicon.
4. ``benchmarks``: $0 local CPU matched-budget multi-seed controls on both a
   3D non-abelian Spin(3) kinematics/equivariance benchmark and the
   decontaminated byte-level LM corpus ``b3_corpus_ctx128.npz``.
"""
from __future__ import annotations

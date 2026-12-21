#!/usr/bin/env bash
# run_remote_aws_f2_v2.sh -- Quota-Free Vendor Vivado 2025.2 VU47P Sign-Off Suite
# Runs on Standard 8-vCPU EC2 (r7i.2xlarge / c7i.2xlarge, L-1216C47A=8.0, ZERO F2 Quota Needed!)
# Covers:
#   1. Vivado xsim SAIF activity capture on eml_fused_signed4_lane (1,024 fwd + Mode-2 bwd terms)
#   2. Track B1 Fused-EML / Mode-2 Sinh Lane VU47P Post-Route + SAIF-annotated pJ/op (closes CA-CLAUDE-B3)
#   3. Track B1+B2 Integrated HBM2 Zero-Multiplier Trainer VU47P Post-Route Sign-Off
#   4. Round-4A 45-Bit Trap-Free Wavefront Core (ARCH_CHAMPION_V2_TRAPFREE45, N_LANES=4) VU47P Post-Route
#   5. Round-4A/4B 3-SLR AWS F2 v2 Barrel-SIMD URAM288 Shell (eml_f2_champion_axi_top, 3x4=12 lanes) VU47P Post-Route

set -euo pipefail

N_LANES="4"
OUT_DIR="hardware/eml_fpga/aws_f2_v2/vivado_out"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --n-lanes) N_LANES="$2"; shift 2 ;;
    --out-dir) OUT_DIR="$2"; shift 2 ;;
    *) shift ;;
  esac
done

mkdir -p "${OUT_DIR}"

locate_vivado() {
  if command -v vivado >/dev/null 2>&1; then
    return 0
  fi
  set +u
  shopt -s nullglob
  for s in /etc/profile.d/*.sh \
           /opt/Xilinx/*/Vivado/settings64.sh \
           /opt/Xilinx/Vivado/*/settings64.sh \
           /tools/Xilinx/*/Vivado/settings64.sh \
           /tools/Xilinx/Vivado/*/settings64.sh \
           /usr/local/xilinx/*/Vivado/settings64.sh; do
    if [[ -f "$s" ]]; then
      # shellcheck disable=SC1090
      source "$s" >/dev/null 2>&1 || true
      if command -v vivado >/dev/null 2>&1; then
        shopt -u nullglob
        set -u
        return 0
      fi
    fi
  done
  shopt -u nullglob
  local found
  found=$(find /opt /tools /usr -maxdepth 5 -name "settings64.sh" 2>/dev/null | grep -i vivado | head -n 1 || true)
  if [[ -n "$found" ]]; then
    # shellcheck disable=SC1090
    source "$found" >/dev/null 2>&1 || true
  fi
  set -u
  command -v vivado >/dev/null 2>&1
}

echo "=== Locating Xilinx Vivado on AWS FPGA Developer AMI ==="
if ! locate_vivado; then
  echo "ERROR: Could not locate vivado binary on host" >&2
  exit 1
fi
vivado -version | head -n 4

echo "=== [1/5] Vivado xsim SAIF Switching Activity Capture: eml_fused_signed4_lane ==="
SAIF_FILE="${OUT_DIR}/fused_lane_xsim.saif"
XSIM_TCL="${OUT_DIR}/run_saif_xsim.tcl"
cat > "${XSIM_TCL}" <<EOF
open_saif "${SAIF_FILE}"
log_saif [get_objects -r /tb_fused_lane_saif_xsim/dut/*]
run all
close_saif
quit
EOF
xvlog hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v \
      hardware/eml_fpga/aws_f2_v2/tb_fused_lane_saif_xsim.v
xelab tb_fused_lane_saif_xsim -debug typical -s fused_lane_saif_snap
xsim fused_lane_saif_snap -tclbatch "${XSIM_TCL}"
mv -f xsim_fused_lane_verification.json "${OUT_DIR}/xsim_fused_lane_verification.json"

echo "=== [2/5] VU47P Post-Route + SAIF Power: Track B1 Fused-EML / Mode-2 Training Lane ==="
mkdir -p "${OUT_DIR}/fused_lse_lane"
vivado -mode batch -nojournal -nolog \
  -source hardware/eml_fpga/aws_f2_v2/build_vu47p_b1_b2_and_trapfree_vivado.tcl \
  -tclargs fused_lse_lane "${OUT_DIR}/fused_lse_lane" 1 "${SAIF_FILE}"

echo "=== [3/5] VU47P Post-Route Sign-Off: Track B1+B2 Integrated HBM2 Zero-Multiplier Trainer ==="
mkdir -p "${OUT_DIR}/integrated_b1_b2"
vivado -mode batch -nojournal -nolog \
  -source hardware/eml_fpga/aws_f2_v2/build_vu47p_b1_b2_and_trapfree_vivado.tcl \
  -tclargs integrated_b1_b2 "${OUT_DIR}/integrated_b1_b2" 1 ""

echo "=== [4/5] VU47P Post-Route Sign-Off: 45-Bit Trap-Free URAM288 Core (N_LANES=${N_LANES}) ==="
mkdir -p "${OUT_DIR}/trapfree45_n${N_LANES}"
vivado -mode batch -nojournal -nolog \
  -source hardware/eml_fpga/aws_f2_v2/build_vu47p_b1_b2_and_trapfree_vivado.tcl \
  -tclargs trapfree45 "${OUT_DIR}/trapfree45_n${N_LANES}" "${N_LANES}" ""

echo "=== [5/5] VU47P Post-Route Sign-Off: 3-SLR AWS F2 v2 Barrel-SIMD URAM288 Shell (3x${N_LANES} lanes) ==="
mkdir -p "${OUT_DIR}/aws_f2_v2_3slr_n${N_LANES}"
F2_V2_RC=0
vivado -mode batch -nojournal -nolog \
  -source hardware/eml_fpga/aws_f2_v2/build_vu47p_v2_vivado.tcl \
  -tclargs 3 "${N_LANES}" "${OUT_DIR}/aws_f2_v2_3slr_n${N_LANES}" "" 0 || F2_V2_RC=$?

python3 - <<PYEOF
import json
from pathlib import Path

out = Path("${OUT_DIR}")
summary = {
    "campaign": "vivado_2025_2_vu47p_v2_and_track_b_signoff",
    "f2_quota_required": False,
    "aws_f2_v2_vivado_rc": int("${F2_V2_RC}"),
    "xsim_fused_lane": json.loads((out / "xsim_fused_lane_verification.json").read_text()),
    "fused_lse_lane": json.loads((out / "fused_lse_lane" / "vu47p_postroute_metrics.json").read_text()),
    "integrated_b1_b2": json.loads((out / "integrated_b1_b2" / "vu47p_postroute_metrics.json").read_text()),
    "trapfree45": json.loads((out / "trapfree45_n${N_LANES}" / "vu47p_postroute_metrics.json").read_text()),
    "aws_f2_v2_3slr": json.loads((out / "aws_f2_v2_3slr_n${N_LANES}" / "vu47p_v2_postroute_metrics.json").read_text()),
}
(out / "vu47p_v2_and_b1_b2_collated_metrics.json").write_text(json.dumps(summary, indent=2) + "\n")
PYEOF

tar -czf "/tmp/vu47p_v2_reports_bundle.tar.gz" -C "${OUT_DIR}" --exclude="*.dcp" --exclude="*.saif" --exclude="*.tar.gz" .
mv -f "/tmp/vu47p_v2_reports_bundle.tar.gz" "${OUT_DIR}/vu47p_v2_reports_bundle.tar.gz"
echo "=== All 5 Quota-Free VU47P Sign-Off Runs Complete: ${OUT_DIR}/vu47p_v2_and_b1_b2_collated_metrics.json ==="

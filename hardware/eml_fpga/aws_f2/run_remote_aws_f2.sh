#!/usr/bin/env bash
# run_remote_aws_f2.sh -- Remote Execution Script for AWS EC2 Vivado 2025.2 VU47P & F2 Hardware
# Usage:
#   bash hardware/eml_fpga/aws_f2/run_remote_aws_f2.sh --mode <vivado-build|f2-hardware> [--agfi agfi-...] [--n-lanes 16] [--out-dir DIR]

set -euo pipefail

MODE="vivado-build"
AGFI_ID=""
N_LANES="16"
OUT_DIR="hardware/eml_fpga/aws_f2/vivado_out"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mode)    MODE="$2"; shift 2 ;;
    --agfi)    AGFI_ID="$2"; shift 2 ;;
    --n-lanes) N_LANES="$2"; shift 2 ;;
    --out-dir) OUT_DIR="$2"; shift 2 ;;
    *) echo "Unknown arg: $1" >&2; exit 2 ;;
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

if [[ "${MODE}" == "vivado-build" ]]; then
  echo "=== Locating Xilinx Vivado on FPGA Developer AMI ==="
  if ! locate_vivado; then
    echo "ERROR: Could not locate vivado binary on host" >&2
    exit 1
  fi
  vivado -version | head -n 4

  echo "=== [Run 1/5] Vivado xsim Hardware AXI4-Lite Verification (jepa_dim4, 4 lanes) ==="
  xvlog hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v \
        hardware/eml_fpga/aws_f2/eml_f2_axi_wrapper.v \
        hardware/eml_fpga/aws_f2/tb_vu47p_xsim.v
  xelab tb_vu47p_xsim -s eml_f2_xsim_snap
  xsim eml_f2_xsim_snap -runall
  mv -f xsim_axi_jepa_verification.json "${OUT_DIR}/xsim_axi_jepa_verification.json"

  echo "=== [Run 2/5] Vivado Post-Route VU47P Build: AXI-Neon SIMD Cluster (N_LANES=${N_LANES}) ==="
  mkdir -p "${OUT_DIR}/axi_neon_n${N_LANES}"
  vivado -mode batch -nojournal -nolog \
    -source hardware/eml_fpga/aws_f2/build_vu47p_vivado.tcl \
    -tclargs "${N_LANES}" "${OUT_DIR}/axi_neon_n${N_LANES}" 0 axi_neon
  cp -f "${OUT_DIR}/axi_neon_n${N_LANES}/vu47p_postroute_metrics.json" "${OUT_DIR}/vu47p_postroute_metrics.json"

  if [[ -f hardware/eml_fpga/ensemble_champion/top.v ]]; then
    echo "=== [Run 3/5] Vivado Post-Route VU47P Build: R2 Ensemble Champion (N_LANES=4, 16 contexts = 64 streams) ==="
    mkdir -p "${OUT_DIR}/champion_n4"
    vivado -mode batch -nojournal -nolog \
      -source hardware/eml_fpga/aws_f2/build_vu47p_vivado.tcl \
      -tclargs 4 "${OUT_DIR}/champion_n4" 0 ensemble_champion

    echo "=== [Run 4/5] Vivado Post-Route VU47P Build: R2 Ensemble Champion (N_LANES=16, 16 contexts = 256 streams) ==="
    mkdir -p "${OUT_DIR}/champion_n16"
    vivado -mode batch -nojournal -nolog \
      -source hardware/eml_fpga/aws_f2/build_vu47p_vivado.tcl \
      -tclargs 16 "${OUT_DIR}/champion_n16" 0 ensemble_champion
  fi

  if [[ -f hardware/eml_fpga/arch_claude_lns/top.v ]]; then
    echo "=== [Run 5/5] Vivado Post-Route VU47P Build: Claude 36-Stage Signed-LNS Core ==="
    mkdir -p "${OUT_DIR}/claude_lns_1c"
    vivado -mode batch -nojournal -nolog \
      -source hardware/eml_fpga/aws_f2/build_vu47p_vivado.tcl \
      -tclargs 1 "${OUT_DIR}/claude_lns_1c" 0 claude_lns
  fi

  # Package all JSON metrics and RPT summaries (excluding multi-hundred-MB .dcp files) for instant SCP download
  tar -czf "${OUT_DIR}/vu47p_reports_bundle.tar.gz" -C "${OUT_DIR}" \
      --exclude="*.dcp" .
  echo "=== All 5 Vivado VU47P Runs Complete: ${OUT_DIR}/vu47p_reports_bundle.tar.gz ==="

elif [[ "${MODE}" == "f2-hardware" ]]; then
  echo "=== Loading AFI (${AGFI_ID}) onto AWS EC2 f2.6xlarge Slot 0 ==="
  if [[ -z "${AGFI_ID}" ]]; then
    echo "ERROR: --agfi is required for --mode f2-hardware" >&2
    exit 2
  fi
  sudo fpga-clear-local-image -S 0
  sudo fpga-load-local-image -S 0 -I "${AGFI_ID}"
  sudo fpga-describe-local-image -S 0 -R -H

  echo "=== Compiling and Running C99 Host BAR0 Benchmark ==="
  gcc -O2 -std=c99 -Wall -Wextra -Werror -DUSE_AWS_FPGA_PCI \
      hardware/eml_fpga/aws_f2/host_f2_benchmark.c -lfpga_mgmt -lm \
      -o "${OUT_DIR}/host_f2_benchmark"
  sudo "${OUT_DIR}/host_f2_benchmark" \
      hardware/eml_fpga/arch_neon_array/jepa_dim4.prog.txt \
      hardware/eml_fpga/arch_neon_array/transformer_s3.prog.txt \
      hardware/eml_fpga/arch_neon_array/rtx_spheres5.prog.txt
  mv -f f2_benchmark_results.json "${OUT_DIR}/f2_benchmark_results.json"
  echo "=== AWS F2 Hardware Benchmark Complete: ${OUT_DIR}/f2_benchmark_results.json ==="
else
  echo "Unsupported mode: ${MODE}" >&2
  exit 2
fi

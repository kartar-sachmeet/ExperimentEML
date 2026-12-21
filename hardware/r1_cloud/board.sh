#!/bin/bash
# Run on a dedicated, fresh F2 only after confirming the private AFI is available.
set -eo pipefail
agfi=${1:?expected global image id}
[[ $agfi =~ ^agfi-[a-f0-9]+$ ]] || exit 2
# R1_HBM32=1 stripes the inputs. Add R1_DIRECT32=1 for per-wave placement.
host_flags=()
case ${R1_HBM32:-0}:${R1_DIRECT32:-0} in
    0:0) ;;
    1:0) host_flags+=(-DR1_HBM32) ;;
    1:1) host_flags+=(-DR1_HBM32 -DR1_DIRECT32) ;;
    *) echo "Use 0 or 1 for both flags. R1_DIRECT32=1 requires R1_HBM32=1" >&2; exit 2 ;;
esac
src=$(cd "$(dirname "$0")/.." && pwd)
files=$(realpath "${2:?directory containing both stripes and constants}")
python3 "$src/r1_f2/stage.py" "$files" "$files"
cd "${AWS_FPGA_REPO_DIR:?checkout required}"
[[ $(git rev-parse HEAD) == c0671419010779e0ebcc136987ba2c8fd167b063 ]]
source sdk_setup.sh
gcc -O2 "${host_flags[@]}" -I"$SDK_DIR/userspace/include" "$src/r1_f2/host.c" -lfpga_mgmt -o "$HOME/r1host"
sudo fpga-load-local-image -S 0 -I "$agfi"
status=$(sudo fpga-describe-local-image -S 0 -H)
echo "$status"
grep -F "$agfi" <<<"$status" |grep -iw loaded
grep -iw '0xf004' <<<"$status"
sudo bash developer_resources/runtime_ami_builder/scripts/install_xdma_driver.sh -d 0xf004
sudo fpga-describe-local-image -S 0 -H -M
sudo timeout 360 "$HOME/r1host" --run-slot-0 "$files/channel0.bin" "$files/channel1.bin" "$files/constants.bin"

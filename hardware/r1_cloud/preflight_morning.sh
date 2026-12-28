#!/usr/bin/env bash
# Dry-run only. Never execute the launch/cleanup text below.
set -euo pipefail
offline=0
if [[ ${1:-} == --offline ]]; then offline=1; shift; fi
if [[ $# != 2 || ! $1 =~ ^(build|board)$ ]]; then
    echo "usage: $0 [--offline] build|board /path/to/aws-fpga/hdk" >&2
    exit 2
fi
mode=$1
hdk=$(realpath -e "$2")
cd "$(dirname "$0")/../.."
pin=$(python3 -c 'from hardware.r1_f2.overlay import PIN; print(PIN)')
for file in hardware/r1_cloud/{build_hbm32.sh,board.sh,signoff.tcl,direct32_signoff.py} \
            hardware/r1_f2/{check_native.sh,host.c,stage.py,reset_candidate/{guard.sv,kernel.svh}}; do
    [[ -s $file ]] || { echo "Missing $file" >&2; exit 1; }
    if [[ $file == *.sh ]]; then bash -n "$file"; fi
done
# Exercise pinned file hashes and all staging edits in a disposable copy.
scratch=$(mktemp -d)
trap 'rm -r -- "$scratch"' EXIT
mkdir -p "$scratch/hdk/cl/examples"
cp -a "$hdk/cl/examples/cl_mem_perf" "$scratch/hdk/cl/examples/"
python3 -m hardware.r1_cloud.prepare "$scratch/hdk" direct32_log8_v2
echo "Overlay inputs match $pin"
if [[ $mode == board ]]; then
    python3 hardware/r1_f2/stage.py --log8 "${PORTS:?set PORTS}" "${FIXTURE:?set FIXTURE}" >/dev/null
    echo "Verified 32 Log8 ports and constants"
    type=f2.6xlarge
    minutes=45
else
    type=r7i.4xlarge
    minutes=240
fi
if (( offline )); then
    echo "OFFLINE ONLY: skipping full checkout, AWS identity and launch settings"
else
    status=$(git -C "$hdk" status --porcelain)
    [[ $(git -C "$hdk" rev-parse HEAD) == "$pin" && -f $hdk/../hdk_setup.sh &&
       -f $hdk/../sdk_setup.sh && ! -e $hdk/cl/examples/cl_r1_64 && ! -e $hdk/cl/r1stage &&
       -z $status ]] || { echo "Need fresh aws-fpga $pin" >&2; exit 1; }
    : "${AWS_REGION:?}" "${ACCOUNT:?}" "${AMI:?}" "${SUBNET:?}" "${SG:?}" "${KEY_NAME:?}"
    export AWS_PAGER=""
    account=$(aws sts get-caller-identity --region "$AWS_REGION" --query Account --output text)
    [[ $account == "$ACCOUNT" ]] || { echo "Unexpected AWS account" >&2; exit 1; }
    if [[ $mode == board ]]; then
        : "${AFI:?}" "${AGFI:?}"
        image=$(aws ec2 describe-fpga-images --region "$AWS_REGION" --owners self \
            --fpga-image-ids "$AFI" --query 'FpgaImages[0].[State.Code,FpgaImageGlobalId]' --output text)
        [[ $image == $'available\t'"$AGFI" ]] || { echo "AFI unavailable or mismatched" >&2; exit 1; }
    fi
    echo "Identity matched $account in $AWS_REGION. Review $AMI $SUBNET $SG $KEY_NAME"
fi
echo "Dry run for $mode. Paid commands below are printed only."
printf 'TYPE=%q MINUTES=%q && ' "$type" "$minutes"
cat <<'COMMANDS'
ID=$(aws ec2 run-instances --region "${AWS_REGION:?}" --image-id "${AMI:?}" --instance-type "$TYPE" --count 1 --subnet-id "${SUBNET:?}" --security-group-ids "${SG:?}" --key-name "${KEY_NAME:?}" --metadata-options HttpTokens=required --instance-initiated-shutdown-behavior terminate --user-data "$(printf '#!/bin/bash\nshutdown -h +%d\n' "$MINUTES")" --query 'Instances[0].InstanceId' --output text) && echo "$ID"
# Explicit early cleanup or fallback if cloud-init fails
aws ec2 terminate-instances --region "${AWS_REGION:?}" --instance-ids "${ID:?}" && aws ec2 wait instance-terminated --region "$AWS_REGION" --instance-ids "$ID"
COMMANDS

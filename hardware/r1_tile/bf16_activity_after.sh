#!/usr/bin/env bash
# Queue the matched trace after the single-driver repair on the SSB volume.
set -euo pipefail
disk=/run/media/sachmeet/SSB
root=$disk/R1-20261220/bf16-final
out=$root/results
check_disk() {
    [[ $(findmnt -M "$disk" -no UUID) == 6A9F-FE67 ]]
}
check_disk
exec 8>>"$root/activity.lock"
flock -n 8
echo "Waiting for the BF16 physical verification marker"
while [[ ! -f $out/verified.done ]]; do
    check_disk
    if flock -n "$root/busy" true && [[ ! -f $out/verified.done ]]; then
        echo "Repair ended without a verified layout. See $out/verification.log" >&2
        exit 1
    fi
    sleep 30
done
check_disk
(
    cd "$out"
    sha256sum -c archive.sha256
    test -f extract.limits && test ! -s extract.limits
    grep -Fx 'PASS electrical violations 0' verification.log
    ! grep -q '^FAIL' verification.log || exit 1
    record=$(mktemp ./physical-report.XXXXXXXX)
    cat route.odb.sha256 route.spef.sha256 > "$record"
    grep '^Design area ' route.log | tail -1 >> "$record"
    cat verification.log >> "$record"
    mv -n "$record" bf16-repaired.txt
    if [[ -f $record ]]; then cmp "$record" bf16-repaired.txt; rm "$record"; fi
)
source "$HOME/.local/share/r1-direct32/20261219-timing/env"
source <(head -1 "$HOME/.local/share/r1-array/20261218-log8-direct/env")
for tool in openroad yosys iverilog vvp; do command -v "$tool"; done
while (( $(df -B1 --output=avail /tmp | tail -1) < 9500000000 ||
         $(awk '/MemAvailable:/{print $2}' /proc/meminfo) < 23800000 )); do
    sleep 60
done
check_disk
(( $(df -B1 --output=avail "$disk" | tail -1) > 20000000000 ))
exec systemd-run --user --scope -p MemoryMax=16500M -p MemorySwapMax=0 -p CPUQuota=250% nice -n 15 ionice -c3 bash hardware/r1_tile/array_activity.sh bf16

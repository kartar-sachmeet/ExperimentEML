#!/usr/bin/env bash
# From repo root. Put public platform files in TILE_DIR before invoking.
set -euo pipefail
export TILE_DIR=$(realpath "${TILE_DIR:?scratch directory}")
export TILE_LIB=$(realpath "${TILE_LIB:?Nangate45 typical Liberty}")
export TMPDIR="$TILE_DIR"
(
    cd "$TILE_DIR"
    sha256sum -c <<'HASHES'
834a79295054cd4209178d1bade67c353863c47bb4b3c22ee38b862b7cec37f2  NangateOpenCellLibrary.tech.lef
a43aea339f12a57a63497783e508ba16f3da2dc056d3247dec7d99707c2dedef  NangateOpenCellLibrary.macro.mod.lef
521df813bf4da9d7400df33e3f680c9a328cc720830dbfca1188083741503fa5  setRC.tcl
2f65fafbe2c704b378563c53a680b93cef080c2799997019d43df7d1e5a563e9  rcx_patterns.rules
HASHES
)
echo "8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1  $TILE_LIB" | sha256sum -c -
if (( $# == 0 )); then set -- map floorplan place cts global route extract; fi
for stage in "$@"; do
    echo "Running $stage"
    case "$stage" in
        map)
            case ${TILE_MODE:-runtime} in
                *-*) hardware/r1_tile/array_map.sh "$TILE_LIB" "$TILE_DIR/map" "$TILE_MODE" ;;
                *) hardware/r1_tile/map.sh "$TILE_LIB" "$TILE_DIR/map" ;;
            esac
            continue ;;
        floorplan) script=floorplan; threads=2 ;;
        place|cts|global|route|extract|power|eco) script=physical; threads=${TILE_THREADS:-6} ;;
        *) echo "Unknown stage $stage" >&2; exit 2 ;;
    esac
    TILE_STAGE=$stage openroad -no_init -threads "$threads" -exit \
        "hardware/r1_tile/$script.tcl" 2>&1 | tee "$TILE_DIR/$stage.log"
done

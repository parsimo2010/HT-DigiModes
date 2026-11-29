#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Build privately from an existing pinned RadioFoundry checkout and its initialized submodules.
set -euo pipefail
umask 077

if [[ $# != 1 || -z ${M17_CALLSIGN:-} || -z ${RADIOFOUNDRY:-} ]]; then
    echo "Set RADIOFOUNDRY and M17_CALLSIGN, then run this script with a new private build directory." >&2
    exit 2
fi
lab=$(cd "$(dirname "$0")/.." && pwd)
dest=$(realpath -m -- "$1")
case "$dest/" in "$lab/"*) echo "Select a private build directory outside the lab repository." >&2; exit 2;; esac
upstream=$(realpath -- "$RADIOFOUNDRY")
export RFOUNDRY_THIRD_PARTY="${RFOUNDRY_THIRD_PARTY:-$upstream/third_party}"
codec_revision=7c334283794fa6304dc014f12df70afc8393143a
mkdir -- "$dest"
mkdir "$dest/station" "$dest/codec-objects"
PYTHONPATH="$lab" python3 - "$dest/station/m17_station.h" <<'PY'
import os, sys
from pathlib import Path
from scripts.m17_tx import address

station = address(os.environ["M17_CALLSIGN"])
if station == b"\xff" * 6:
    raise ValueError("The source must be an individual station")
Path(sys.argv[1]).write_text("#define M17_STATION_BYTES {" +
                             ", ".join(hex(octet) for octet in station) + "}\n")
PY
git -C "$upstream" worktree add --detach "$dest/src" bac4b209cd8ade5de3040ed7df11753b9e0ceacc
patches=()
for patch in frame-test ptt-test rx-test rx-budget rx-clock rx-tap rx-matched voice voice-recovery; do
    patches+=("$lab/firmware/radiofoundry/m17-$patch.patch")
done
git -C "$dest/src" -c user.name='HT DigiModes Lab' -c user.email='lab@localhost' am \
    --committer-date-is-author-date "${patches[@]}"
git clone --quiet "${M17_CODEC_SOURCE:-https://github.com/M17-Project/Codec2-mod.git}" "$dest/mincodec"
git -C "$dest/mincodec" -c advice.detachedHead=false checkout --quiet "$codec_revision"
(
    cd "$dest/codec-objects"
    arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard -Os \
        -ffunction-sections -fdata-sections -fstack-usage -std=gnu11 -I../mincodec/inc -c ../mincodec/src/*.c
    arm-none-eabi-ar rcs libcodec2_3200.a ./*.o
)
export SOURCE_DATE_EPOCH=$(git -C "$dest/src" show -s --format=%ct HEAD)
make -C "$dest/src" -j"${JOBS:-4}" BOARD=dm1701 BUILD="$dest/build" \
    CONFIG_M17_FRAME_TEST=y CONFIG_M17_RX_TEST=y CONFIG_M17_VOICE=y CONFIG_AIR_RAW=y \
    CONFIG_USB_NETWORK=n CONFIG_APRS=n CONFIG_HOTSPOT=n CONFIG_DMR_TRUNK=n CONFIG_P25=n CONFIG_NXDN=y \
    CONFIG_BEEP=n CONFIG_AUDIO_PROBE=n 'OPT=-Os -frandom-seed=dm1701' \
    'HOT_SRC=core/dmr/fec/dmrFec.c core/dmr/fec/dmrSoftBptc.c core/m17/m17_pcm.c core/m17/m17_rx.c' \
    M17_CODEC_INC="$dest/mincodec/inc" M17_CODEC_LIB="$dest/codec-objects/libcodec2_3200.a" \
    M17_STATION_INC="$dest/station" all stack-check
if [[ -n ${STOCK_CSV:-} ]]; then
    merged="$dest/rfoundry_dm1701_m17_voice_codec.bin"
    python3 "$dest/src/tools/codec_extract.py" --board dm1701 --stock "$STOCK_CSV" \
        --image "$dest/build/rfoundry_dm1701.bin" -o "$merged"
    sha256sum "$merged"
fi

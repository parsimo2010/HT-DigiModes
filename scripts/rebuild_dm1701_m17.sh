#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Rebuild/relink a DM-1701 M17 application from its complete release source archive.
set -euo pipefail

if [[ $# != 1 || ! -f "$1/radiofoundry/Makefile" || ! -f "$1/codec2-mod/LICENSE" || ! -f "$1/SOURCE-REVISIONS.txt" ]]; then
    echo "Usage: $0 <extracted release source directory>" >&2
    exit 2
fi

root=$(cd "$1" && pwd)
radiofoundry="$root/radiofoundry"
codec="$root/codec2-mod"
build="$root/build"
build_id=$(sed -n 's/^Build ID //p' "$root/SOURCE-REVISIONS.txt")
if [[ -z $build_id ]]; then
    revision=$(sed -n 's/^RadioFoundry, patched //p' "$root/SOURCE-REVISIONS.txt")
    if [[ $revision =~ ^[[:xdigit:]]{40}$ ]]; then
        build_id=${revision:0:8}
    fi
fi
epoch=$(sed -n 's/^Source date epoch //p' "$root/SOURCE-REVISIONS.txt")
if [[ ! $build_id =~ ^[[:xdigit:]]{8}$ || ! $epoch =~ ^[0-9]+$ ]]; then
    echo "Missing firmware build ID or source date epoch in SOURCE-REVISIONS.txt." >&2
    exit 2
fi

mkdir -p "$build/codec-objects"
(
    cd "$build/codec-objects"
    rm -f -- ./*.o libcodec2_3200.a
    arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard -Os \
        -ffunction-sections -fdata-sections -fstack-usage -std=gnu11 -I"$codec/inc" \
        "-ffile-prefix-map=$codec/=../mincodec/" -c "$codec"/src/*.c
    arm-none-eabi-ar rcs libcodec2_3200.a ./*.o
)

export SOURCE_DATE_EPOCH="$epoch"
make -C "$radiofoundry" -j"${JOBS:-4}" BOARD=dm1701 BUILD="$build" \
    "RFOUNDRY_THIRD_PARTY=$radiofoundry/third_party" \
    "RFOUNDRY_VERSION=$build_id" "RFOUNDRY_GIT_TIME=$SOURCE_DATE_EPOCH" RELEASE= \
    BUILD_SOURCE=local BUILD_SOURCE_REPO=RadioFoundry/RadioFoundry \
    CONFIG_M17_FRAME_TEST=y CONFIG_M17_RX_TEST=y CONFIG_M17_VOICE=y CONFIG_AIR_RAW=y \
    CONFIG_USB_NETWORK=n CONFIG_APRS=n CONFIG_HOTSPOT=n CONFIG_DMR_TRUNK=n CONFIG_P25=n CONFIG_NXDN=y \
    CONFIG_BEEP=y CONFIG_AUDIO_PROBE=n 'OPT=-Os -frandom-seed=dm1701' \
    'HOT_SRC=core/dmr/fec/dmrFec.c core/dmr/fec/dmrSoftBptc.c core/m17/m17_pcm.c core/m17/m17_rx.c' \
    M17_CODEC_INC="$codec/inc" M17_CODEC_LIB="$build/codec-objects/libcodec2_3200.a" all stack-check

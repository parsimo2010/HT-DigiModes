#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Rebuild/relink the v0.1 application from the release's complete source archive.
set -euo pipefail

if [[ $# != 1 || ! -f "$1/radiofoundry/Makefile" || ! -f "$1/codec2-mod/LICENSE" ]]; then
    echo "Usage: $0 <extracted v0.1 source directory>" >&2
    exit 2
fi

root=$(cd "$1" && pwd)
radiofoundry="$root/radiofoundry"
codec="$root/codec2-mod"
build="$root/build"
mkdir -p "$build/codec-objects"
(
    cd "$build/codec-objects"
    rm -f -- ./*.o libcodec2_3200.a
    arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard -Os \
        -ffunction-sections -fdata-sections -fstack-usage -std=gnu11 -I"$codec/inc" \
        "-ffile-prefix-map=$codec/=../mincodec/" -c "$codec"/src/*.c
    arm-none-eabi-ar rcs libcodec2_3200.a ./*.o
)

# Match the exact image already smoke-tested on hardware. No stock codec is read or merged.
export SOURCE_DATE_EPOCH=1796004065
make -C "$radiofoundry" -j"${JOBS:-4}" BOARD=dm1701 BUILD="$build" \
    "RFOUNDRY_THIRD_PARTY=$radiofoundry/third_party" \
    RFOUNDRY_VERSION=d34a98ab "RFOUNDRY_GIT_TIME=$SOURCE_DATE_EPOCH" RELEASE= \
    BUILD_SOURCE=local BUILD_SOURCE_REPO=RadioFoundry/RadioFoundry \
    CONFIG_M17_FRAME_TEST=y CONFIG_M17_RX_TEST=y CONFIG_M17_VOICE=y CONFIG_AIR_RAW=y \
    CONFIG_USB_NETWORK=n CONFIG_APRS=n CONFIG_HOTSPOT=n CONFIG_DMR_TRUNK=n CONFIG_P25=n CONFIG_NXDN=y \
    CONFIG_BEEP=y CONFIG_AUDIO_PROBE=n 'OPT=-Os -frandom-seed=dm1701' \
    'HOT_SRC=core/dmr/fec/dmrFec.c core/dmr/fec/dmrSoftBptc.c core/m17/m17_pcm.c core/m17/m17_rx.c' \
    M17_CODEC_INC="$codec/inc" M17_CODEC_LIB="$build/codec-objects/libcodec2_3200.a" all stack-check

#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Build privately from an existing pinned RadioFoundry checkout and its initialized submodules.
set -euo pipefail
umask 077

if [[ $# != 1 || -z ${RADIOFOUNDRY:-} ]]; then
    echo "Set RADIOFOUNDRY, then run this script with a new private build directory." >&2
    echo "Set M17_CANDIDATE=3 for v0.1.4 (0, 1 and 2 select earlier builds)." >&2
    exit 2
fi
case "${M17_CANDIDATE:-0}" in
    0|1|2|3) ;;
    *) echo "M17_CANDIDATE must be 0, 1, 2 or 3." >&2; exit 2;;
esac
lab=$(cd "$(dirname "$0")/.." && pwd)
dest=$(realpath -m -- "$1")
case "$dest/" in "$lab/"*) echo "Select a private build directory outside the lab repository." >&2; exit 2;; esac
upstream=$(realpath -- "$RADIOFOUNDRY")
export RFOUNDRY_THIRD_PARTY="${RFOUNDRY_THIRD_PARTY:-$upstream/third_party}"
codec_revision=7c334283794fa6304dc014f12df70afc8393143a
mkdir -- "$dest"
mkdir "$dest/codec-objects"
git -C "$upstream" worktree add --detach "$dest/src" bac4b209cd8ade5de3040ed7df11753b9e0ceacc
patches=()
for patch in frame-test ptt-test rx-test rx-budget rx-clock rx-tap rx-matched voice voice-recovery menus operating-controls startup-settings reflector-rx gateway-rx wpsd-broadcast; do
    patches+=("$lab/firmware/radiofoundry/m17-$patch.patch")
done
git -C "$dest/src" -c user.name='HT DigiModes Lab' -c user.email='lab@localhost' am \
    --committer-date-is-author-date "${patches[@]}"
# Keep the same build ID as the on-air-tested image, which was built before publication.
policy="$lab/firmware/radiofoundry/m17-receive-policy.patch"
git -C "$dest/src" apply "$policy"
policy_sha=$(sha256sum -- "$policy")
build_id=${policy_sha:0:8}
if [[ ${M17_CANDIDATE:-0} != 0 ]]; then
    candidate="$lab/firmware/radiofoundry/m17-test-candidate.patch"
    git -C "$dest/src" apply "$candidate"
    candidate_sha=$(sha256sum -- "$candidate")
    build_id=${candidate_sha:0:8}
fi
if [[ ${M17_CANDIDATE:-0} -ge 2 ]]; then
    comms="$lab/firmware/radiofoundry/m17-comms-candidate.patch"
    git -C "$dest/src" apply "$comms"
    comms_sha=$(sha256sum < "$comms")
    ext_src_sha=$(sha256sum < "$lab/firmware/codec2-mod/codec2_1600.c")
    ext_hdr_sha=$(sha256sum < "$lab/firmware/codec2-mod/codec2_1600.h")
    digests=("${candidate_sha:0:64}" "${comms_sha:0:64}" "${ext_src_sha:0:64}" "${ext_hdr_sha:0:64}")
    if [[ ${M17_CANDIDATE:-0} == 3 ]]; then
        accessory="$lab/firmware/radiofoundry/m17-accessory-mode.patch"
        git -C "$dest/src" apply "$accessory"
        accessory_sha=$(sha256sum < "$accessory")
        digests+=("${accessory_sha:0:64}")
    fi
    combined_sha=$(printf '%s\n' "${digests[@]}" | sha256sum)
    build_id=${combined_sha:0:8}
fi
git clone --quiet "${M17_CODEC_SOURCE:-https://github.com/M17-Project/Codec2-mod.git}" "$dest/mincodec"
git -C "$dest/mincodec" -c advice.detachedHead=false checkout --quiet "$codec_revision"
(
    if [[ ${M17_CANDIDATE:-0} -ge 2 ]]; then
        cp -- "$lab/firmware/codec2-mod/codec2_1600.c" "$dest/mincodec/src/"
        cp -- "$lab/firmware/codec2-mod/codec2_1600.h" "$dest/mincodec/inc/"
    fi
    cd "$dest/codec-objects"
    arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard -Os \
        -ffunction-sections -fdata-sections -fstack-usage -std=gnu11 -I../mincodec/inc -c ../mincodec/src/*.c
    arm-none-eabi-ar rcs libcodec2_3200.a ./*.o
)
export SOURCE_DATE_EPOCH=$(git -C "$dest/src" show -s --format=%ct HEAD)
make -C "$dest/src" -j"${JOBS:-4}" BOARD=dm1701 BUILD="$dest/build" \
    "RFOUNDRY_VERSION=$build_id" "RFOUNDRY_GIT_TIME=$SOURCE_DATE_EPOCH" RELEASE= \
    BUILD_SOURCE=local BUILD_SOURCE_REPO=RadioFoundry/RadioFoundry \
    CONFIG_M17_FRAME_TEST=y CONFIG_M17_RX_TEST=y CONFIG_M17_VOICE=y CONFIG_AIR_RAW=y \
    CONFIG_USB_NETWORK=n CONFIG_APRS=n CONFIG_HOTSPOT=n CONFIG_DMR_TRUNK=n CONFIG_P25=n CONFIG_NXDN=y \
    CONFIG_BEEP=y CONFIG_AUDIO_PROBE=n 'OPT=-Os -frandom-seed=dm1701' \
    'HOT_SRC=core/dmr/fec/dmrFec.c core/dmr/fec/dmrSoftBptc.c core/m17/m17_pcm.c core/m17/m17_rx.c' \
    M17_CODEC_INC="$dest/mincodec/inc" M17_CODEC_LIB="$dest/codec-objects/libcodec2_3200.a" all stack-check
if [[ -n ${STOCK_CSV:-} ]]; then
    merged="$dest/rfoundry_dm1701_m17_menu_codec.bin"
    python3 "$dest/src/tools/codec_extract.py" --board dm1701 --stock "$STOCK_CSV" \
        --image "$dest/build/rfoundry_dm1701.bin" -o "$merged"
    sha256sum "$merged"
fi

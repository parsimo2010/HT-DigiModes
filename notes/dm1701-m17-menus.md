# DM-1701 M17 menu build | installed, ready for testing

**This is the historical install record for firmware 67eb376f.** See the [current operating-controls build](dm1701-m17-operating.md) for selectable M17 power and normal TX timeout. The radio rebooted into the expected version, and its factory calibration matched the private backup. Keypad acceptance and RF checks are **NOT RUN ON HARDWARE** for this build. Revision 1d27b1a3 is the last image verified for standalone M17 voice and the six-frame bench data stream in both directions. [Previous bench results and fallback](dm1701-m17-voice.md).

The [GitHub Wiki operator guide](https://github.com/parsimo2010/HT-DigiModes/wiki) covers the exact paths and explains every M17 setup item for a first-time operator. Its [tracked source](../docs/wiki/Home.md) includes screens rendered with the same UI code and the DM-1701 display geometry.

## Build the test image

Initialize the pinned RadioFoundry checkout and its submodules as in the [toolchain record](dm1701-build.md). Use the supported private stock image from the recovery kit to merge the DMR/NXDN voice codec, and use a new output directory outside the repository. Enter your M17 callsign on the handset, not at build time. To reproduce this historical image, use the build script from lab commit c5e5411 rather than the current script.

```bash
export RADIOFOUNDRY="$HOME/ht-m17/RadioFoundry"
export STOCK_CSV="$HOME/ht-m17-private/radio/radioddity-v0203-csv.bin"
git worktree add --detach "$HOME/ht-m17/lab-m17-menu-history" c5e5411
"$HOME/ht-m17/lab-m17-menu-history/scripts/build_dm1701_m17.sh" \
  "$HOME/ht-m17-private/radio/dm1701-m17-menu-rc2"
```

| Output | Bytes | SHA-256 |
| --- | ---: | --- |
| Private candidate, rfoundry_dm1701_m17_menu_codec.bin | 999,424 | `e721dcd8b4ee8ba8d17765c187d87ec491995267feef130132450c455c8af131` |
| Build product without stock codec, build/rfoundry_dm1701.bin | 525,516 | `44d81da1d1c8c33fe29a091333e5f434b0fb0ed89e003087a574940269ddf58b` |

Two fresh detached worktrees built both images byte for byte with GCC 14.2.1 and the pinned Codec2-mod revision 7c334283794fa6304dc014f12df70afc8393143a. Application flash use is 525,516 / 737,280 B, main RAM 110,184 / 131,068 B and CCM RAM 65,280 / 65,536 B. All 12 tasks pass the static stack check. The 32-byte minimum is additional headroom after the tool's required 128-byte margin, on the idle task.

The offline command `python3 tools/stm32_dfu.py --model dm1701 --dry-run <candidate>` planned 976 one-KiB blocks in nine sectors from 0x0800C000 up to, but not including, 0x08100000. It did not use a key, enumerate a device, or write. No bootloader bytes or external SPI calibration sectors are in the write plan. Verify against the unit's loader and retain the known-good recovery image before installing. [DM-1701 write and recovery record](dm1701-bench.md).

## Installation verification

The AnyRoad DFU interface reported an application region starting at 0x0800C000 and a separate SPI interface. After matching both clean builds and checking the known-good 1d27b1a3 recovery image, the model-checked keyed writer completed all 976 blocks without forcing the loader. On USB re-enumeration, the debug link reported revision 67eb376f. Two read-only CPS passes across the three factory security registers returned 768 bytes each, byte-for-byte identical to the previous private readback. No settings were changed and no RF was transmitted during installation and verification. The image, preview, write log and calibration readbacks stay in the private candidate directory.

## Menu audit and checks

| Surface | Resolution |
| --- | --- |
| Mode and PTT | A dedicated **M17** VFO starts Codec2 receive. Analog FM is no longer relabeled or routed through the M17 transmitter. DMR and conventional NXDN remain enabled. Their voice path uses the privately merged codec. M17 only accepts the physical handset PTT and refuses TX with no callsign. The programming connector's accessory PTT remains disabled for the entire candidate. |
| Callsign, addressing and CAN | The radio stores the four M17 fields in its settings, separate from the codeplug. The transmitted link header carries the configured address and CAN. RX accepts broadcasts and calls to the local address, and optionally checks CAN. This does not add encrypted voice, messaging, or a reflector client. |
| Scan, dual watch and memory channels | Selecting M17 stops active watch or scan. The quick tile, side key, Tools action, boot resume and radio-core requests can't start watch or scan with an M17 VFO, on either pane. **New from current** is unavailable in M17 because this build has no M17 codeplug channel format. |
| Mode-specific and unavailable controls | M17's Quick Settings offers **Setup** instead of analog squelch and dims the tone, bandwidth, VOX, power and dual-watch controls. **TX freq** remains available for split operation. DMR-specific controls stay available where they are used. Hotspot, USB networking and APRS are omitted from Tools when compiled out. Tools presents Single-freq repeater as unavailable in M17. Disabled tone settings cannot be changed. |
| Source vs. hardware evidence | The lab's device has only been tested over RF with the earlier M17 firmware. The candidate boot and calibration were verified on the unit, but functional tests were host-only. Upstream RadioFoundry reports conventional NXDN on the DM-1701, but this candidate still needs FM, DMR and NXDN smoke tests on the actual unit. |

The lab Python suite covers 16 cases, including nonzero CAN in the link and LICH. The M17 UI simulator exercises 14 DM-1701 keypad flows, including setting/editing, broadcast restore, and disabled watch/scan. Radio-core simulation covers 24 checks, including switching to M17 with a watch running, refusing an M17 secondary VFO, returning to FM/DMR and refusing injected M17 PTT. The settings journal and legacy M17 RX/PTT tests also pass. A separate host loop using the actual firmware framing, audio callbacks and Codec2 library processed 104 microphone blocks and 53 voice frames with zero drops. The independent review cross-checked 4,096 link-filter combinations and reported the keypad-delete and remembered-VFO issues fixed here.

The full RadioFoundry `make -j6 -C tests/host` suite passed with tshark reading generated captures over standard input because direct file reads were denied on this host. Its optional private Tier III replay and standard SNMP MIB validation were skipped because the inputs were not installed. The firmware's UI strings and source-document links also passed validation.

## Next bench pass

1. Keep the verified 1d27b1a3 fallback and private calibration backup. If testing this historical image, select it deliberately. Check the firmware revision under **Settings → My radio → About** before testing.
2. Enter M17 without a callsign. Receive a broadcast and check that PTT reports **No M17 callsign** without keying. Set your own callsign and a nonzero CAN. Restart and check the callsign, destination, CAN, receive-check setting, and VFO mode.
3. Check broadcast voice and the known six-frame diagnostic in both directions using the existing LibreSDR setup. Test a directed call to your callsign and one to a different callsign. Check receive with matching and nonmatching CAN, and with **CAN RX check** off. The existing SDR generator (`scripts/m17_tx.py`) now accepts `--destination` and `--can`; include `--voice-bits` when checking speaker playback. A known M17 peer works too.
4. Start dual watch on two eligible non-M17 selections, switch the selected VFO to M17, and check that the display becomes a single VFO. Confirm that tile 7, long SK2 and Tools Scan cannot restart it. Switch out of M17 and confirm normal scan and dual watch work again. Repeat after restarting in M17.
5. Smoke-test ordinary analog FM, DMR, and conventional NXDN on the private codec-merged image. Start with simplex. Check repeater split with a known compatible peer later. Log results separately from the host checks.

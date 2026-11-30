# DM-1701 M17 operating-controls build

**Firmware revision a9d2fc38 is installed on the lab DM-1701.** The [startup and settings candidate](dm1701-m17-startup-settings.md) is its unflashed successor. Use the [pinned Linux toolchain](dm1701-build.md) and the build script from lab commit `c0ff190` to reproduce this historical image. The [Wiki operator guide](https://github.com/parsimo2010/HT-DigiModes/wiki) has the exact keypad paths. The [README TODO list](../README.md#todo--m17-firmware-and-bench-verification) separates missing implementation from tests still to run.

## Bench assumptions removed

| Control | What changed |
| --- | --- |
| **TX power** | The first menu firmware reused the raw test transmitter, which passed hardware preset 0 for every over. Both the **1 Power** Quick Settings tile and **SK3** now step through every calibrated preset. The chosen preset is retained with the VFO and passed to the board for M17 voice and the front-panel data diagnostic. This does not change symbol deviation or filtering. |
| **TX timeout** | Voice no longer has a firmware-imposed 30-second bench cap. It uses the normal **Settings → Talk & listen → TX timeout** value. **Off** has no software duration limit while PTT is held. PTT release, the modem's end/fault notification, and the usual radio transmit protections still apply. The six-frame diagnostic has its own end marker and remains bounded, as does the older raw debug test. |
| **Monitor** | Hold **SK1** to bypass destination and CAN filtering for a newly received M17 link. This does not bypass framing, CRC or voice-format checks. Holding SK1 no longer stops receive or ends a manual voice over. **SK1 + PTT** still starts the finite data diagnostic when pressed in that order. |
| **VOX** | **6 VOX** uses the existing microphone-level detector and the normal quiet tail. M17 has its own enable flag and is initially off. Installing the update does not turn existing FM VOX preferences into permission for M17 to key. Physical PTT can take over a voice-activated transmission. |
| **Changes while listening** | Power, volume, monitor and UI feedback no longer unnecessarily shut down the active M17 receiver session. Ordinary menu and alert tone support was restored. |

The M17 PHY uses a fixed 4FSK waveform on the radio's narrow profile. The analog **Width** and **Tone** tiles do not change it. Scan and dual watch remain an implementation gap, not a rule in the M17 spec. The current decoder takes exclusive ownership of the receive tap and cannot preserve or resume a call across receiver hops. The radio also cannot distinguish a held external PTT from the programming connector grounding that input during insertion. The current build uses handset PTT and the independently enabled M17 VOX.

Conventional FM, DMR and NXDN remain in the test profile. A trial with the full upstream feature set plus M17 exceeded application flash by 9,912 bytes and main RAM by 23,132 bytes before this revision. Dropping P25 alone still left main RAM 17,124 bytes over. The test profile therefore keeps the previous omissions of P25, DMR Tier III, USB networking, hotspot and APRS. Those are build choices, not M17 operating restrictions. [M17 physical layer specification](https://spec.m17project.org/files/M17_spec.pdf).

## Repeat the build

```bash
export RADIOFOUNDRY="$HOME/ht-m17/RadioFoundry"
export STOCK_CSV="$HOME/ht-m17-private/radio/radioddity-v0203-csv.bin"
git worktree add --detach "$HOME/ht-m17/lab-m17-operating-history" c0ff190
"$HOME/ht-m17/lab-m17-operating-history/scripts/build_dm1701_m17.sh" \
  "$HOME/ht-m17-private/radio/dm1701-m17-operating-rc2"
```

Both clean builds produced these SHA-256 values using GCC 14.2.1.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Private codec-merged test image, rfoundry_dm1701_m17_menu_codec.bin | 999,424 | `8e0edfa9f44d6eaa3cdc79e5a4b36f7f1c5e638aa48b5466624615f77e5559cc` |
| Plain application, build/rfoundry_dm1701.bin | 533,820 | `b8fe905071a951ddf07fb09625b862ba7e44e0ee78cd4da337bf314505bb4afa` |

The linker used 533,820 B of 737,280 B application flash, 110,904 B of 131,068 B main RAM and 65,280 B of 65,536 B CCM RAM. The static stack check passed for all 12 tasks.
The script applies the additional [operating controls patch](../firmware/radiofoundry/m17-operating-controls.patch). The older menu build and the known-good voice/data image are retained privately for rollback. [Earlier menu release](dm1701-m17-menus.md) · [Earlier RF-verified release](dm1701-m17-voice.md).

## Host verification

The lab Python suite passed 16 cases. The UI simulator passed 17 M17 flows, including both ways of stepping power and access to VOX. The M17 radio-core simulator passed 42 checks. It exercised all fake-board power presets, continued past 30 seconds with a longer configured timeout, stopped at 45 seconds, and continued beyond ten simulated minutes with timeout Off. It also verified physical release, monitor and volume changes without stopping RX, safe VOX upgrade defaults, and the finite diagnostic's cap. The legacy diagnostic PTT and RX suites passed 45 and 26 checks.

The full RadioFoundry host suite also exited 0 with tshark reading captures from standard input. Its optional private Tier III replay and SNMP MIB validation were skipped because the inputs were unavailable. The firmware document-link and translation checks passed.

The actual Codec2 microphone-to-speaker and link-filter host loop processed 104 microphone blocks and 53 voice frames with zero dropped audio blocks. It also checked the CAN bypass in monitor. No higher-power RF output, duration, VOX triggering or RF performance is asserted from the host simulation.

## Installation verification

The AnyRoad loader showed one internal application region starting at 0x0800C000 and a separate SPI flash interface. The keyed dry run identified the application-and-codec range through 0x08100000 exclusive. The model-checked writer completed all 976 blocks without forcing the loader. USB re-enumerated and the debug link reported a9d2fc38. Two read-only CPS passes returned the same 768 bytes as the existing private calibration backup. No settings were changed. The private directory named by `m17-operating-current` holds the images, SHA-256 file, preview, write log and both readbacks.

## On-radio tests

**Functional tests NOT RUN ON HARDWARE for this revision.** Boot and calibration were verified; no RF was transmitted.

Use the [README bench checklist](../README.md#features-ready-for-bench-or-usability-checks). In particular, start with **VOX Off**, select the power intentionally, and verify on a permitted test frequency or a suitable conducted fixture. No RF runs were authorized during this software and installation turn.

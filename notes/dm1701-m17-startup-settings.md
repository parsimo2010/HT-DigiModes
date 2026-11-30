# DM-1701 M17 v0.1 startup and settings build

**Superseded by [v0.1.3](dm1701-m17-rx-policy.md)** for reflector, WPSD and hotspot ECHO receive. The results and image below describe the original v0.1.

**The operator installed firmware `d34a98ab` on the DM-1701 through the RadioFoundry web flasher.** Starting from [`a9d2fc38`](dm1701-m17-operating.md), the browser handled update mode without a manual DFU key sequence and produced a full backup. The operator reported an M17 echo test pass through an MMDVM modem and heard other users on an M17 reflector. This is a single-setup smoke test. No separate handset power-cycle check, calibration comparison, or full RF regression was reported for this revision. [Experimental v0.1 prerelease](https://github.com/parsimo2010/HT-DigiModes/releases/tag/v0.1)

## What changed

- **Quick 4 is Mode**, including when Home starts on an FM memory. It cycles FM → DMR → NXDN → M17 → FM. The first press from a memory opens the VFO in the next mode without copying or editing the memory. It keeps an already configured VFO's frequencies and settings.
- **M17 and ordinary radio settings use the same persistent store.** The handset's backed-up stock codeplug occupied all ten sectors normally used for settings and the codeplug journal. RadioFoundry's protection correctly refused to touch them, but the previous build silently kept edits in RAM. This DM-1701 build can save settings in the separately reserved 32 KiB SPI range `0xF40000–0xF47FFF` when the original area is foreign. The existing primary ring still takes precedence when RadioFoundry owns it. The fallback does not erase the foreign area, repurpose the codeplug journal, or touch factory calibration. If neither settings area is usable, M17 setup warns that edits won't survive power-off.
- The review also fixed an unreadable journal being treated as writable or claimable, an SK1 release that could leave monitor latched, M17 receive reopening during shutdown, a stale M17 signal meter, and stale VOX state after a forced stop. After a forced VOX stop, sustained sound can't immediately rekey the radio. Handset PTT still works.

## Flash your local build

1. If the radio is on factory firmware, install regular RadioFoundry and retain a full private backup first. Once that build boots, use the **Baofeng DM-1701** route in the [RadioFoundry web flasher](https://radiofoundry.org/flash/). In the **Install** build step, expand **Use my own firmware build**, then choose **Firmware file (.bin)** and select the plain application. The normal **Update** action selects an upstream RadioFoundry build, not this M17 build.
2. Start with the radio powered on normally. Select **RadioFoundry** at **Current Firmware** and keep the existing codec if the flasher recognizes it. The browser handled the update-mode transition in the tested install. Follow its prompts if it asks for manual update mode. If it asks for a manufacturer image, provide your supported private DM-1701 stock file. The plain application does not contain the proprietary DMR/NXDN codec. Do not select the codec-merged private file in the browser's plain binary picker.
3. Keep the existing recovery and calibration backups. This candidate does not need **Prepare Radio** to retain its settings. That upstream action deliberately reclaims the stock-overlapping SPI area after backup and is only needed if you want RadioFoundry to write the codeplug there.
4. After boot, confirm `d34a98ab` in **Settings → My radio → About**. Open Quick Settings from a saved FM channel if available, and make sure **4 Mode** is already present. Cycle to M17.
5. Save your callsign, destination, and a nonzero CAN. Toggle **CAN RX check** and change a harmless preference such as display brightness. Turn the radio off with the knob, turn it back on, and recheck the mode, frequency and values. No transmission is needed to verify either reported bug.

[Operator guide](https://github.com/parsimo2010/HT-DigiModes/wiki) · [Upstream installer and codec documentation](https://radiofoundry.org/docs/user/02-installing) · [Previous on-radio voice/data fallback](dm1701-m17-voice.md)

## Reproduce and verify

Use the [pinned GCC 14.2.1 toolchain](dm1701-build.md), RadioFoundry at `bac4b209cd8ade5de3040ed7df11753b9e0ceacc` with its submodules, and the build script from this revision. The script pins Codec2-mod at `7c334283794fa6304dc014f12df70afc8393143a`. Leave `STOCK_CSV` unset to produce only the application.

```bash
export RADIOFOUNDRY="$HOME/ht-m17/RadioFoundry"
scripts/build_dm1701_m17.sh "$HOME/ht-m17-private/radio/dm1701-m17-startup-settings-rc1"
```

| Output | Bytes | SHA-256 |
| --- | ---: | --- |
| Plain application, `build/rfoundry_dm1701.bin` | 534,268 | `fd294b32e87141aa64baf03412566125b620374d4ec3a4a70d8b1e9c2a992f02` |
| Optional private codec-merged image, `rfoundry_dm1701_m17_menu_codec.bin` | 999,424 | `5fcae1ac61c6f7a5a2eb7bdc31d9afa936a4818a999a2543dae597efd66ba685` |

The build used 534,268 of 737,280 B application flash, 110,904 of 131,068 B main RAM, and 65,280 of 65,536 B CCM RAM. The static stack check passed for all 12 tasks.

Host tests cover the full mode cycle and 20 M17 UI flows, 61 M17 radio-core checks, and simulated NOR reloads with both settings layouts. The tests cover normal debounce, immediate shutdown flush, preservation of stock-region bytes, and refusing writes on an unreadable or foreign fallback. The lab Python suite passed 16 tests.

Two fresh worktrees reproduced both binaries byte for byte. The model-checked `rfoundry flash --board dm1701 --codec keep --no-probe --dry-run` preview for the plain application planned 522 blocks in internal sectors 3–8. It left the bootloader and codec sectors 10–11 out of the plan. The preview did not connect to or write a radio.

Verification commands were `python3 -m unittest discover -s tests -v` in the lab repository, `make test` in the patched RadioFoundry checkout, and `python3 tools/check_doc_links.py` and `python3 tools/i18n_test.py` in the same checkout. The complete host suite passed after letting tshark read generated packet captures through standard input to work around this host's file access restriction. The optional private Tier III replay and standard SNMP MIB validation were skipped because their inputs were not installed. A private host rerun also loaded the occupied sectors from the lab handset's factory codeplug backup and verified that the new settings survived a simulated reboot without changing those sectors.

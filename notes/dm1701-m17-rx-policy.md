# DM-1701 M17 v0.1.3 receive policy

**The operator installed build `3f24247a`, confirmed that the receive fix worked, and reported an on-air contact with another station.** The release uses the exact binary from that test. This is an operator-confirmed smoke test, not a full receiver or feature regression on hardware. [v0.1.3 download and installation](https://github.com/parsimo2010/HT-DigiModes/releases/tag/v0.1.3)

## What the RF trace showed

On v0.1.2 the operator reported that handheld TX reached DroidStar and a hotspot ECHO reply played. DroidStar through WPSD did not play in normal receive. In a controlled trace at 425.525 MHz with SK1 released, the handset saw a strong carrier and received samples without a new tap gap. It accepted no link or voice frames. The receive-only LibreSDR capture independently decoded 3200 Voice, CAN 0, and the literal Base40 destination `000000004CE1` (`ALL`). It was not the spec's all-ones broadcast. The gateway alternated plain and extended-callsign metadata while retaining this destination.

With SK1 held before a new call, v0.1.2 accepted one link at the original 425.525 MHz and passed 420 frames to the voice decoder, which rendered 840 PCM blocks. No retune was needed. That wired trace does not assert what came out of the speaker. Capture bytes, logs and identifiers stay private. Late entry and changing metadata across a stream are separate limitations.

## Receive policy

- Normal receive accepts the standard broadcast and the literal `ALL` compatibility alias, the local callsign, `ECHO`, `INFO`, and the recognized `M17-XXX`, `XLX-XXX`, and `URFXXX` reflector module formats. The **transmit** destination and default broadcast encoding are unchanged.
- **Hear all** in `*` → **2 Setup** accepts other and custom destinations for new calls. It saves separately from **CAN RX check** and is off by default, including on upgrade. SK1 still temporarily bypasses both filters. Neither adjustment bypasses frame validity or codec checks.
- Start a fresh WPSD/DroidStar call with **Hear all Off** and SK1 released to test normal receive. Turn **Hear all On** to test a directed call to a different destination. Separate handset checks of Hear all persistence and CAN mismatch behavior remain open. Unplug the programming cable when judging the speaker. [Operator guide](https://github.com/parsimo2010/HT-DigiModes/wiki)

## Build and checks

- `rfoundry_dm1701_m17_3f24247a.bin`, 534,700 bytes. SHA-256 `b9772330e817fec4ea1e58b9fcc06223752f2491df9accc474bc9056ba11bc3a`. The build ID is derived from the [receive-policy patch](../firmware/radiofoundry/m17-receive-policy.patch), not a Git commit. The release source includes the pinned dependencies, base revision, patch hash and `./rebuild.sh .` for ARM GCC 14.2.1.
- `make -C tests/host m17RxTest m17RxTestVoice settingsTest uiFlowTestM17` and the four executables passed. That includes 40 framed M17 cases and 23 M17 UI flows. Settings simulation verified upgrade from an old record, persistence, and protection of foreign sectors.
- The Codec2 loop reached the simulated speaker for literal ALL, an M17 module, ECHO, INFO, a URF module, and an XLX module. The lab's 16 Python tests and the RadioFoundry documentation and translation checks passed.
- The full RadioFoundry host suite passed with `make -j2 test TSHARK=/tmp/htm17-tshark-read` (the local wrapper reads captures through standard input). The optional private Tier III replay and SNMP MIB validation were skipped because their inputs were not installed. Compiling from the extracted source archive reproduced the binary byte for byte.
- The loader dry run, with no hardware probing, planned 523 blocks in application sectors 3–8 and preserved the bootloader and codec sectors. The 12-task static stack check passed.

To rebuild from this repository, use the pinned [RadioFoundry checkout and toolchain](dm1701-build.md) and leave `STOCK_CSV` unset for the plain application.

```bash
export RADIOFOUNDRY="$HOME/ht-m17/RadioFoundry"
scripts/build_dm1701_m17.sh "$HOME/ht-m17-private/radio/dm1701-m17-v0.1.3"
```

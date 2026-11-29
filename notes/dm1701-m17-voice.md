# M17 voice on the DM-1701

This note records the earlier, hardware-verified bench image. For the new, explicit M17 VFO mode, see the [menu candidate](dm1701-m17-menus.md) and [operator guide](https://github.com/parsimo2010/HT-DigiModes/wiki).

The handheld runs Codec2 3200 directly on its STM32F405. In the M17 voice build, select an FM simplex VFO. The mode label reads M17, receive starts automatically, and the physical PTT keys the microphone at the lowest power setting. Each stream identifies the station using the source address compiled into the private image. Releasing PTT queues the stream end and returns the handset to receive. The firmware uses the radio's normal transmit checks and a 30-second maximum transmission.

The encoder and decoder come from the M17 Project's Codec2-mod revision `7c334283794fa6304dc014f12df70afc8393143a`. The separately compiled library carries LGPL-2.1. The lab patch and glue use MIT. Keep the library source and corresponding relinkable objects available when redistributing a linked image under the library's terms. The private build also contains this unit's station identity and the separately recovered stock codec. [Codec2-mod source and license](https://github.com/M17-Project/Codec2-mod/tree/7c334283794fa6304dc014f12df70afc8393143a) · [M17 protocol](https://github.com/M17-Project/M17_spec).

## Installed build and bench results

Revision `1d27b1a3` runs independently of the programming computer. On an FM simplex VFO the screen labels the mode **M17**. Turn the volume up to listen. Hold the handset’s built-in PTT to speak and release it to return to receive. For the six-frame data test, hold the monitor key just above PTT, then hold PTT as well for a second and release both. The firmware sends this data burst once and automatically unkeys. It uses the built-in PTT contact so inserting a programming plug cannot key the accessory PTT input in this build.

| Test on 425.525 MHz | Measured result |
|---|---|
| SDR voice to DM-1701 | At +45 dB SDR gain, the handset received 82/82 frames, reconstructed all 1,312 Codec2 bytes (FNV-1a `3f85f584`), and played 164 audio blocks with zero queue or DMA drops. With the cable unplugged the operator heard “blue bicycle, seven, four, two” and identified the digits blind. The separate SDR observer recovered all 82 frames. |
| DM-1701 microphone to SDR | Across the room, A RX2 at 0 dB gain and a −750 Hz replay correction recovered 114/114 numbered voice frames, the expected station ID and the flagged final frame. The stream yielded 4.56 seconds of speech. The operator confirmed the independently recovered words and digits. |
| SDR data to DM-1701 | At +45 dB SDR gain, the radio verified all 96 expected bytes in six frames and saw the stream end. |
| DM-1701 data to SDR | The physical monitor-plus-PTT gesture sent one bounded burst. The receiver identified the expected source, plain data type, all six frames, all 96 expected bytes and the flagged final frame. |

These were functional indoor radiated tests with separate short antennas. One +40 dB run recovered 81/82 voice frames and another recovered 5/6 data frames. Receiver sensitivity, range and performance on other channels are unmeasured. The dedicated build implements plain broadcast Codec2 3200 voice and the known six-frame data test.

### Reproducing the private image

Use the initialized RadioFoundry checkout, its submodules and the ARM toolchain in the DM-1701 build notes. The build below uses the lab revision that was pushed before the menu changes. The current main branch builds the menu candidate instead and no longer embeds a callsign. Keep the older personalized image and station header private. [Linux toolchain](dm1701-build.md).

```bash
source ~/ht-m17/env.sh
export RADIOFOUNDRY="$HOME/ht-m17/RadioFoundry"
export STOCK_CSV="$KIT/radio/radioddity-v0203-csv.bin"
read -r -p 'Station callsign: ' M17_CALLSIGN
export M17_CALLSIGN
git worktree add --detach "$HOME/ht-m17/lab-m17-voice-history" 11ce7a2
"$HOME/ht-m17/lab-m17-voice-history/scripts/build_dm1701_m17.sh" \
  "$HOME/ht-m17/dm1701-m17-private-build"
```

With the same private inputs and GCC 14.2.1, the fresh build reproduced the installed SHA-256 `b33fc5cdc82a74ac9c8cae6b83a17490294bf0312fd9925359ed1e1c9001b477`. The AnyRoad loader wrote 976 blocks from application base `0x0800C000`. The expected firmware revision booted and two reads of all three factory calibration registers matched the private backup.

### Receive dropout and regression checks

The first speaker test delivered exactly the first 33 of 82 frame payloads, verified against the handset’s running hash. Replaying a clean capture of that phrase on a computer recovered all 82. In a modeled test, removing one 32 ms block of modem samples reproduced the permanent loss of the rest of the stream. The fix increases room for samples while the speaker task runs, keeps the 40 ms frame clock through short sync fades, and uses the timestamps to resume after a missing hardware block. On the same fault-injected recording the new decoder recovered 80/82 frames including the end. Only the two frames overlapping the missing input differed from the complete recording, and all surviving bytes matched.

The lab suite passed 15 tests. The radio-state simulator passed 26 checks and the HR_C6000 modem simulator passed 126,686 checks. The receiver passed 24 modeled inputs and silence rejection in the final regression run. Static task stack checks passed. A simulated microphone-to-speaker run and physically keyed data tests protect the two frame types separately.

## First voice build on 2026-11-29

The host reference transported 75 M17 voice frames and recovered all 1,200 Codec2 bytes. A separate host run exercised the firmware's actual audio callbacks, frame packer, 144-symbol modem chunks, receive decoder and speaker callbacks. The first 24,000 recovered PCM samples matched the Codec2 reference decoder output for the same input.

The first installed voice build was `f6f81b17`, private image SHA-256 `cb065e075463249372a3609fe690aac64de93c16063644deca472b5c29e3dd6e`. All 976 application blocks completed. Two post-boot calibration readbacks matched the private backup. At 425.525 MHz, the radio received 73 of 75 frames at +40 dB LibreSDR gain. Its audio task played all 146 accepted 20 ms speech blocks without queue or DMA drops. A second run at +45 dB acquired 61 frames before losing the stream. The unplugged speaker reproduced the two opening words of a separate phrase that the operator identified blind. Its three closing digits were inaudible. The independent SDR observer recovered all 82 frames of that phrase.

In the reverse direction the unplugged DM-1701 used its built-in microphone and physical PTT. Across the room, the LibreSDR on A RX2, 0 dB gain, received a complete voice stream including its end. GNU Radio decoded 153 frames. Codec2 produced 6.12 seconds of audio at 8 kHz, and local speech recognition recovered speech, including spoken digits and a phonetic word. The recording, station identifier and transcript stay in the private bench folder.

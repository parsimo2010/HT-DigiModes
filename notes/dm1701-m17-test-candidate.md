# DM-1701 M17 local test candidate

Build `7a8d9eb9`, 539,396 bytes. SHA-256
`3994c2362967ea73cdd96afb7063802ca1319b98e298a4e8ff67384fe0eb3390`.
This is a plain application for the **Baofeng DM-1701**. It was not pushed or published. After delivery, the
operator confirmed dual watch and TX on the expected VFO, late voice entry, and saving and recalling a split
memory. DroidStar SMS appeared in **Last M17 text**, but this build had neither a receive notification nor
a Messages inbox. See the [new communications candidate](dm1701-m17-comms-candidate.md) for that fix.

## What changed

- FM/DMR/NXDN and M17 can share a scan or a two-pane dual watch. The DM-1701 listens to one frequency at a
  time. It resets the decoder on a hop, gives an M17 signal time to recover its header, and transmits on
  the selected dual-watch pane. A band scan can miss a short call while tuned elsewhere.
- The receiver can join an in-progress Codec2 3200 call from six consecutive link fragments. It checks
  the complete header and normal destination/CAN policy before playing late audio. A validated metadata
  update does not reset the voice decoder or change the call's addresses, access number, or codec. Home
  shows the last received source, destination and CAN on the current tune. Extended callsign metadata can
  supply the original caller rather than the gateway callsign.
- **Channels → New from current** can save an M17 VFO. Set the name, split, power, CAN and destination in
  the channel editor. Add it to a zone if it is not shown in the active zone. Memory CAN and destination
  are edited in **Channels**. The global callsign and receive filter choices still come from **M17 setup**.
  The patched local RadioFoundry Codeplug Editor also has the M17 channel kind. An older codeplug reader
  sees a receive-only stand-in, not an ordinary transmit-enabled DMR channel.
- **Quick 2 Setup → Contacts** has six persistent destination slots independent of DMR contacts. With
  an M17 destination set, highlight a slot and hold OK to save it. Short OK recalls it on a VFO and
  **#** clears the highlighted slot.
- **Quick 2 Setup → Last M17 text** shows the last CRC-checked plaintext M17 SMS and caller. It keeps
  a 120-character preview in RAM, with unsupported glyphs shown as question marks. It does not send
  texts or store an inbox across power cycles.

## Handset checklist

1. **Install and recover.** With the existing RadioFoundry install, pick **Baofeng DM-1701 → Install →
   Use my own firmware build** in the browser flasher and keep the existing codec. Confirm build
   `7a8d9eb9` and compare the factory calibration readback with the private backup before changing
   settings or using RF. Keep the known-good [v0.1.3 image](dm1701-m17-rx-policy.md) for rollback by the
   same application-only route. Do not use the legacy `stm32_dfu.py` writer for this update, as it plans
   to erase codec sectors. [Tested browser workflow](dm1701-m17-startup-settings.md).
2. **ECHO, filters and late entry.** First try a normal ECHO and ordinary WPSD voice with the cable
   unplugged, Hear all Off, and SK1 released. Then tune in after a long call starts. Listen for a clean
   join and verify source, destination and CAN on Home. Try a private call to someone else, Hear all,
   matching and mismatched CAN, and SK1 monitor. Confirm changing gateway metadata doesn't mute the call.
3. **Scan and dual watch.** Try a band scan or a small zone, then pair an M17 VFO with an FM channel.
   Verify each side can hold and resume. While listening on the other side, use handset PTT and verify
   that the selected pane's TX frequency is used. Try once with the M17 VFO selected and once with FM
   selected. Repeat with a split channel and the appropriate CAN.
4. **Memories and text.** Save a named split M17 memory with distinctive power, CAN and destination.
   Recall it and power-cycle. Check the settings and an existing FM/DMR/NXDN memory. Save and recall a
   contact on the VFO. Send the handset a short M17 packet text from an SMS-capable peer or hotspot, then
   read **Last M17 text**. A text to a different station should not replace it with Hear all Off.
5. **Controls and smoke test.** Try each Power preset via Quick and SK3, a short TX timeout and timeout
   Off, then test VOX quiet tail and manual PTT takeover. Change volume and power during incoming voice.
   Confirm no callsign means no M17 TX and that inserting the programming plug never keys the radio.
   Return to FM, DMR and NXDN and check normal RX/TX. Use the qualified setup separately for deviation,
   occupied bandwidth, frequency error, sensitivity, thermal or fade-recovery measurements.

## Limits and verification

The board input supplies no qualified early plug-detection signal to distinguish the accessory PTT switch
from the programming-plug short. An enumerated-USB check would happen too late to enable this safely.
The candidate therefore still uses handset PTT or opt-in VOX. Receiver power saving was not enabled.
An optimistic model with zero wake-up delay lost the two-frame packet at all 20 start phases for each of
10, 20 and 40 ms of periodic receiver blanking per 100 ms. That is a test of these schedules, not a
measurement of battery life or a claim about all possible wake strategies.

The system Codec2 1600 reference encoded and decoded 14 synthetic 40 ms payloads. Each carried 8 bytes
of voice and 8 bytes of data. The handset decoder correctly did not treat them as Codec2 3200. The pinned
embedded library has no 1600 mode. Packet encoding is exercised by the host tools, but handset SMS
transmit, other packet protocols and authenticated/encrypted streams are not enabled. The [M17 air
interface specification](https://spec.m17project.org/files/M17_spec.pdf) is the wire-format reference.

The ARM linker used 539,396 B of 737,280 B application flash, 112,296 B of 131,068 B main RAM and 65,280 B
of 65,536 B CCM RAM. Static stack checks passed for all 12 tasks. Two clean builds matched byte for byte. The model-checked keep-codec preview
planned 527 blocks in application sectors 3–8, with no changes to the bootloader, sectors 10–11, or
external SPI calibration. No device was probed.

Host checks passed, including 17 lab unit tests, 77 M17 radio-state checks, 26 M17 keypad flows, 42
modeled 8 kHz data inputs, and 24 synthetic late-entry and SMS inputs. The full RadioFoundry host suite
passed. The optional private Tier III recordings and system SNMP MIB checks were skipped. On this
host tshark reads synthetic captures from stdin through a local wrapper. The site JavaScript run
passed 819 tests with six skips. Translation, doc-link and channel-registry checks passed.
ARM emulation of the exact image recovered six diagnostic frames for each of the three signal models
and none for silence or white noise. Peak work in those cases was 262,841 Thumb instructions per
64-sample slice. This is not a radio timing or sensitivity measurement.

### Repeat the build

Use ARM GCC 14.2.1 and the [pinned checkout and toolchain](dm1701-build.md). The final patch and both
dependency pins are free of stock firmware and calibration. The build ID is the first eight hex digits
of the candidate patch's SHA-256. The build script without `M17_CANDIDATE=1` still reproduces v0.1.3.

```bash
export RADIOFOUNDRY="$HOME/ht-m17/RadioFoundry"
out="$HOME/ht-m17/m17-test-rebuild"
env -u STOCK_CSV M17_CANDIDATE=1 scripts/build_dm1701_m17.sh "$out"
sha256sum "$out/build/rfoundry_dm1701.bin"
(cd "$out/src" && make -j6 test TSHARK=tshark)
(cd "$out/src" && site/tests/run.sh && python3 tools/i18n.py --check && python3 tools/check_doc_links.py && python3 tools/check_modes.py)
python3 -m unittest discover -s tests -v
python3 scripts/check_m17_candidate.py "$out/src/tests/host/m17RxTestVoice" --codec2
python3 scripts/check_m17_rx_offline.py "$out/src/tests/host/m17RxTestVoice"
python3 scripts/check_m17_rx_image.py "$out/build/rfoundry_dm1701.bin" "$out/build/rfoundry_dm1701.elf" --pcm-only
(cd "$out/src" && PYTHONPATH=tools/rfoundry python3 -m rfoundry flash "$out/build/rfoundry_dm1701.bin" --board dm1701 --codec keep --no-probe --dry-run)
```

The lab patch order, receive policy and firmware build profile are unchanged except for the opt-in
[candidate patch](../firmware/radiofoundry/m17-test-candidate.patch). The lab also extends the independent
host framer and PCM checks, adds a PCM-only ARM harness option for builds that inline the symbol entry,
and updates this checklist and the handoff.

# Ham Digital Modes Lab

A research lab to develop standalone M17 on a Baofeng DM-1701 and host-assisted RADE BBFM on a verified compatible handheld, using a LibreSDR reference station. The second radio is confirmed as a DM-1801 Pro, but its board revision and cable still need verification.

**DM-1701 M17 v0.1.3 fixes WPSD and reflector receive without holding SK1.** Normal receive accepts both broadcast encodings, common reflector destinations, and hotspot replies. The saved **Hear all** option opens other destinations without disabling CAN checking. The operator confirmed the fix on a handheld and reported an on-air contact with another station. This is experimental firmware with one operator-confirmed setup. [v0.1.3 download and installation](https://github.com/parsimo2010/HT-DigiModes/releases/tag/v0.1.3) · [Operator guide](https://github.com/parsimo2010/HT-DigiModes/wiki) · [Build and test record](notes/dm1701-m17-rx-policy.md)

For a first install, start with regular RadioFoundry on the DM-1701, then install this release's **.bin** using the browser flasher. The tested RadioFoundry-to-M17 path started with the radio on normally and did not need a manual DFU key sequence. [RadioFoundry online flasher](https://radiofoundry.org/flash/)

**Standalone M17 voice and data passed on the earlier DM-1701 bench image.** On 425.525 MHz, the unplugged handheld played an entire spoken phrase, including three digits the operator identified blind. In the reverse direction the LibreSDR received all 114 voice frames and recovered the operator’s words and digits. That image also passed the six-frame data test in both directions. Normal PTT uses the radio’s microphone. [Operating instructions and firmware build](notes/dm1701-m17-voice.md) · [Current handoff](notes/next-session.md)

## TODO — M17 firmware and bench verification

An unchecked bench test is not a reason to hide a working control. The implementation list below is separate from features the firmware already exposes for testing.

### Local DM-1701 candidate

The [unpublished test build](notes/dm1701-m17-test-candidate.md) adds scan and dual watch with an M17 VFO, late
entry and validated metadata updates, caller display, named M17 memories, six saved M17 contacts, and incoming
packet text. Host checks passed. The candidate has not been flashed or tested on a handset.

### Work still open

- [ ] **Packet transmit and Codec2 1600 voice+data.** This candidate receives plaintext SMS packets. It does
  not send SMS and does not play Codec2 1600. The reference 1600 framing and codec worked on Linux, but the
  pinned embedded codec only implements 3200. The diagnostic burst remains a separate stream test.
- [ ] **Accessory PTT.** The programming plug and an accessory switch can assert the same GPIO. Leave
  accessory PTT disabled until a cable or hardware signal can distinguish the two before a press can key.
- [ ] **M17 low-power receive.** Simple periodic RF sleep lost packets in a host model even without hardware
  wake-up delays. Keep the receiver awake until a carrier-triggered or otherwise measured alternative can
  preserve short transmissions.

### Features ready for bench or usability checks

- [ ] **New candidate features.** Verify late entry, WPSD metadata changes, caller display, scan and dual watch,
  M17 codeplug memories, contacts and incoming SMS. Use the [short handset checklist](notes/dm1701-m17-test-candidate.md#handset-checklist).
- [ ] **Power and timeout.** Step through every preset with Quick **1 Power** and **SK3**. Verify that the preset persists, measure output and modulation at each level, test a configured TX timeout, and confirm that **Off** leaves voice controlled by PTT release.
- [ ] **M17 voice and addressing.** The operator confirmed that v0.1.3 fixed the receive problem and made an on-air contact. Systematically test **ECHO**, calls to your callsign, calls to another callsign, matching and mismatched CAN, **Hear all**, and **SK1** monitor on the handset. Confirm **No M17 callsign** leaves TX off until setup. [Bugfix and test record](notes/dm1701-m17-rx-policy.md)
- [ ] **VOX and controls during receive.** Check attack, quiet tail and manual PTT takeover. Play an incoming call while changing power or volume and confirm the audio keeps playing. Check tone prompts and volume behavior on the physical radio.
- [ ] **Simplex, split and repeater operation.** Verify RX/TX frequencies and CAN against a real M17 repeater or another implementation, and compare uplink and downlink audio.
- [ ] **RF and sustained operation.** Measure deviation, occupied bandwidth, receive sensitivity, frequency error, thermal behavior at each power preset and recovery after faded or dropped frames.
- [ ] **Mode and power-cycle persistence.** From a memory channel, open Quick Settings and cycle **4 Mode** through FM, DMR, NXDN and M17. Save M17 callsign, destination, CAN, CAN RX check and Hear all, then turn the radio off and back on. Confirm the setup, mode and frequency before smoke-testing FM, DMR and NXDN.
- [ ] **Build and recovery.** Keep reproducible checksums, document the flash and rollback path, and validate calibration after flashing new candidates.

## Host-only quick start

From the checkout root, run with Python 3.8+ (use `python` on Windows).

```bash
python3 scripts/lab.py status
python3 -m unittest discover -s tests -v
```

The [GNU Radio reference vectors](notes/m17-reference.md), [RadioFoundry build](notes/dm1701-build.md) and [LibreSDR qualification](hardware/libresdr/qualification.md) document the pieces used for the live test. Factory firmware, proprietary codecs, backups, station identifiers and RF recordings stay in private storage.

**Upstream references:** <https://github.com/RadioFoundry/RadioFoundry>, <https://github.com/M17-Project/gr-m17>, <https://github.com/drowe67/radae>.

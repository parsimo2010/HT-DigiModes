# Ham Digital Modes Lab

A research lab to develop standalone M17 on a Baofeng DM-1701 and host-assisted RADE BBFM on a verified compatible handheld, using a LibreSDR reference station. The second radio is confirmed as a DM-1801 Pro, but its board revision and cable still need verification.

**DM-1701 M17 v0.1.4 adds two-way text messages, Codec2 1600 voice+data, and hold-to-talk accessory PTT.**
It also includes dual watch, late voice entry, saved split memories, and the v0.1.3 WPSD and reflector receive fix.
The operator also verified the new accessory PTT session and external audio on a DM-1701 after release.
[Experimental v0.1.4 download](https://github.com/parsimo2010/HT-DigiModes/releases/tag/v0.1.4) ·
[Operator guide](https://github.com/parsimo2010/HT-DigiModes/wiki) · [Build and test record](notes/dm1701-m17-v0.1.4.md)

**License.** The original lab code and RadioFoundry patches are MIT. The Codec2-derived 1600 extension is LGPL-2.1-only, and the release binary statically links the separate LGPL-2.1 Codec2-mod library. The [license and notices](LICENSE.md) identify each component and link the matching release source and relink instructions.

For a first install, start with regular RadioFoundry on the DM-1701, then install this release's **.bin** using the browser flasher. The tested RadioFoundry-to-M17 path started with the radio on normally and did not need a manual DFU key sequence. [RadioFoundry online flasher](https://radiofoundry.org/flash/)

**Standalone M17 voice and data passed on the earlier DM-1701 bench image.** On 425.525 MHz, the unplugged handheld played an entire spoken phrase, including three digits the operator identified blind. In the reverse direction the LibreSDR received all 114 voice frames and recovered the operator’s words and digits. That image also passed the six-frame data test in both directions. Normal PTT uses the radio’s microphone. [Operating instructions and firmware build](notes/dm1701-m17-voice.md) · [Current handoff](notes/next-session.md)

## TODO — M17 firmware and bench verification

### Remaining RF bench work

- [ ] **RF and sustained operation.** Measure calibrated TX output at each power preset, RX sensitivity,
  thermal behavior and recovery after faded or dropped frames. [Current bench handoff](notes/next-session.md)

**Short-burst TX measurements are complete.** On v0.1.4, offset-tuned captures measured ±2.17–2.18 kHz
outer deviation, 9.71 kHz of 99% occupied bandwidth for the full burst, and a carrier about 830 Hz
below the LibreSDR's reference. All 36 expected data payloads decoded. [RF bench report and plots](notes/dm1701-m17-v0.1.4-rf.md)

### Completed handset and usability checks

- [x] **Accessory PTT session mode.** The operator confirmed repeat calls, release, manual Off and Off
  after a reboot. Re-enable it after each power cycle when you need it.
- [x] **Accessory audio.** Transmitted through an external microphone and received through an external earbud.
- [x] **Power presets.** All settings worked in use. Calibrated RF output is still pending.
- [x] **M17 voice and addressing.** Confirmed working on the handset.
- [x] **VOX.** Confirmed working on the handset.
- [x] **Simplex, split and repeater operation.** All three worked in use.
- [x] **Mode and power-cycle persistence.** Mode and saved settings persisted across a power cycle.

**Current design limits.** M17 keeps the receiver awake because periodic sleep missed packets in
host modeling. Accessory PTT is explicitly enabled because the accessory switch and programming plug
can ground the same input. Turn it off before swapping cables.

## Host-only quick start

From the checkout root, run with Python 3.8+ (use `python` on Windows).

```bash
python3 scripts/lab.py status
python3 -m unittest discover -s tests -v
```

The [GNU Radio reference vectors](notes/m17-reference.md), [RadioFoundry build](notes/dm1701-build.md) and [LibreSDR qualification](hardware/libresdr/qualification.md) document the pieces used for the live test. Factory firmware, proprietary codecs, backups, station identifiers and RF recordings stay in private storage.

**Upstream references:** <https://github.com/RadioFoundry/RadioFoundry>, <https://github.com/M17-Project/gr-m17>, <https://github.com/drowe67/radae>.

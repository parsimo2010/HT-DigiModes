# Ham Digital Modes Lab

A research lab to develop standalone M17 on a Baofeng DM-1701 and host-assisted RADE BBFM on a verified compatible handheld, using a LibreSDR reference station. The second radio is confirmed as a DM-1801 Pro, but its board revision and cable still need verification.

**Standalone M17 voice and data passed on the DM-1701.** On 425.525 MHz, the unplugged handheld played an entire spoken phrase, including three digits the operator identified blind. In the reverse direction the LibreSDR received all 114 voice frames and recovered the operator’s words and digits. The same installed image also passed the six-frame data test in both directions. Normal PTT uses the radio’s microphone. [Operating instructions and firmware build](notes/dm1701-m17-voice.md) · [Current handoff](notes/next-session.md).

## Host-only quick start

From the checkout root, run with Python 3.8+ (use `python` on Windows).

```bash
python3 scripts/lab.py status
python3 -m unittest discover -s tests -v
```

The [GNU Radio reference vectors](notes/m17-reference.md), [RadioFoundry build](notes/dm1701-build.md) and [LibreSDR qualification](hardware/libresdr/qualification.md) document the pieces used for the live test. Firmware, factory backups, station identifiers and RF recordings stay in private storage.

**Upstream references:** <https://github.com/RadioFoundry/RadioFoundry>, <https://github.com/M17-Project/gr-m17>, <https://github.com/drowe67/radae>.

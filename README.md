# Ham Digital Modes Lab

A research lab to develop standalone M17 on a Baofeng DM-1701 and host-assisted RADE BBFM on a verified compatible handheld, using a LibreSDR reference station. The second radio is confirmed as a DM-1801 Pro, but its board revision and cable still need verification.

**Handheld transmit proved on air.** On 425.525 MHz the DM-1701 sent six M17 data frames to the LibreSDR. GNU Radio decoded all 96 expected bytes. The personalized RadioFoundry PTT build and tested Radioddity V02.03 CSV stock fallback are backed up privately. [Bench report and measurements](notes/dm1701-m17-first-rf.md).

**M17 data has passed over the air in both directions on the DM-1701.** The handheld received all six LibreSDR frames and verified the 96 expected bytes on its own. In the other direction, GNU Radio decoded all six frames transmitted by the handheld. The two tests used separate firmware builds. Standalone Codec2 voice is in development. [Receive measurements](notes/dm1701-m17-rx.md) · [Handheld transmission](notes/dm1701-m17-first-rf.md) · [Current handoff](notes/next-session.md).

## Host-only quick start

From the checkout root, run with Python 3.8+ (use `python` on Windows).

```bash
python3 scripts/lab.py status
python3 -m unittest discover -s tests -v
```

The [GNU Radio reference vectors](notes/m17-reference.md), [RadioFoundry build](notes/dm1701-build.md) and [LibreSDR qualification](hardware/libresdr/qualification.md) document the pieces used for the live test. Firmware, factory backups, station identifiers and RF recordings stay in private storage.

**Upstream references:** <https://github.com/RadioFoundry/RadioFoundry>, <https://github.com/M17-Project/gr-m17>, <https://github.com/drowe67/radae>.

# DM-1701 M17 communications candidate

Build `ef8ed428`, 545,576 bytes. SHA-256
`904ae38dd9a5f0601858b16ed03420616ec0106390d65dc0875b61956ec57f53`.
Baofeng DM-1701 application only. This was a private test image. The operator confirmed SMS receive and
send, Codec2 1600 voice, and the interlocked accessory PTT on the handset. The extra handset confirmation
was functional but inconvenient. [v0.1.4](dm1701-m17-v0.1.4.md) replaces it with a one-time accessory mode.

The previous candidate decoded the operator's DroidStar packets, as **Last M17 text** showed. It had no
proper inbox or alert, which was a handset limitation. WPSD's lingering TX display did not correspond
to continued RF in the operator's separate FM monitor. The display's cause was not reproduced or changed.
The operator identified the switch back to module C as the hotspot's return to its startup module after
inactivity. Setting the startup module to Z is the operator's WPSD-side change.
[WPSD M17 manual](https://manual.wpsd.radio/modes/m17/)

## Handset checklist

1. **Install and smoke test.** In the RadioFoundry browser flasher, select **Baofeng DM-1701 → Install →
   Use my own firmware build**. Keep the existing codec. Confirm the new build ID and compare calibration
   with the private backup. Recall your saved M17 split and make one ordinary 3200 call. Keep
   [7a8d9eb9](dm1701-m17-test-candidate.md) or [v0.1.3](dm1701-m17-rx-policy.md) as an application-only rollback.
   The legacy `stm32_dfu.py` writer is not the keep-codec update path.
2. **Receive SMS.** From DroidStar via the same hotspot setup, send two different texts while on the
   handset's M17 home screen. Check the **M17 text from …** banner and sender, press **#** while it is up,
   and check that **OK → 2 Messages** lists both. Try one message longer than 21 characters. The unread
   count should drop when opened. The inbox holds eight messages in RAM and clears at power-off.
3. **Send SMS.** With the M17 channel idle and scan and dual watch off, open **OK → 2 Messages →
   New M17 text**. Check the destination, edit **Message**, press **OK** to save the draft, and select
   **Send M17 text**. The send row shows the TX frequency. Try one short message and one 30–60 character
   message. Have the packet-capable peer confirm receipt. **M17 text sent over RF** means the handset
   finished the burst, not that the peer acknowledged it. The composer sends printable ASCII and uses a
   separate M17 packet, independent of the voice mode. If WPSD still shows TX after the burst, check the
   peer's message list and the independent FM monitor separately.
4. **Codec2 1600.** On *** Quick → 2 Setup → TX voice**, toggle to **1600 voice+data**. With a
   known 1600-capable peer, speak and listen in both directions, once starting RX after the other party
   has keyed. Then try a 3200 call and confirm RX still works without changing a setting. The toggle is
   for TX and persists. The 64-bit V/D data field is idle on transmit and isn't surfaced on receive.
5. **Accessory PTT.** Unplug the programming cable. With the accessory button released, open
   *** Quick → 2 Setup → Accessory PTT**. When prompted, hold accessory PTT. It must **not** key
   until you press handset **OK** at **OK to transmit** within the 15-second arm window. Speak into
   the radio mic, then release accessory PTT and verify that RF stops. Each over requires a fresh arm
   and confirmation. Try opening it with the accessory already held, and plugging in the programming
   cable without pressing OK. Neither should key. **Back** cancels. Normal handset PTT is unchanged.

The DM-1701 programming plug and accessory switch share the same input. A grounded line alone cannot
tell them apart, so the accessory can't key by itself. USB enumeration is an additional interlock, not
proof that the cable is absent. The accessory microphone has not been qualified. Low-power receive was
not changed.

## Rebuild and offline verification

From the lab checkout, choose a new private build directory outside the repository. The script keeps
the earlier `M17_CANDIDATE=0` and `1` recipes unchanged.

```bash
env -u STOCK_CSV RADIOFOUNDRY=/path/to/RadioFoundry M17_CANDIDATE=2 \
  scripts/build_dm1701_m17.sh /path/to/private/build
```

The new RadioFoundry patch covers M17 framing and audio, an inbox and transmit state machine, menus,
notifications, and accessory GPIO handling. The separate LGPL Codec2 1600 unit uses the scalar codebooks
from Codec2 1.2.0 and the existing pinned Codec2-mod base. No stock or AMBE files are included.
[M17 protocol specification](https://spec.m17project.org/files/M17_spec.pdf) ·
[Codec2 1.2.0 source](https://github.com/drowe67/codec2/tree/1.2.0)

- `make -j8 test TSHARK=/tmp/htm17-tshark-read` in RadioFoundry passed. The wrapper lets tshark read
  the host-generated captures on stdin. This includes 116 M17 radio-core checks and 34 DM-1701 M17 UI flows.
- `python3 tools/i18n.py --check` in RadioFoundry passed, with 1,188 strings and four catalogs.
- `python3 scripts/check_m17_comms.py BUILD/src BUILD/mincodec` passed. Ten packet bursts matched
  the independent Python encoder bit for bit, including exact last-frame boundaries, and looped
  through inbox rollover and read state. The 3200 and 1600 audio paths each played 54 blocks without
  drops. A synthetic tone cross-decode passed in both directions against the system Codec2 library.
- `python3 scripts/check_m17_candidate.py BUILD/src/tests/host/m17RxTestVoice --codec2-radio` passed
  after building the host decoder. The checks include full and late 1600 entry, late 3200 and two-frame
  SMS at six sample phases in both polarities, and rejecting a late-joined private call for another station.

- `python3 scripts/check_m17_comms.py BUILD/src BUILD/mincodec --arm BIN ELF` also ran the linked
  Codec2 1600 functions in the ARM emulator. Up to 570,229 encode and 698,355 decode instructions
  per frame on the synthetic input. This is an instruction count, not a radio timing measurement.
- `python3 scripts/check_m17_rx_image.py BIN ELF --pcm-only` passed on the linked image. It decoded all six
  frames in flat, modeled-tap and inverted modeled-tap cases and no frames in silence or white noise.
  `python3 scripts/check_m17_image.py BIN ELF` matched the frozen M17 debug vectors.
- `python3 -m unittest discover -s tests` in the lab checkout passed all 17 tests.
- Two independent ARM GCC 14.2.1 builds matched with `cmp` and passed `stack-check`. The tool
  estimated 3,000 bytes of free audio-task stack and 188 bytes of free UI-task stack after its margin.
- In `BUILD/src`, `PYTHONPATH=tools/rfoundry python3 -m rfoundry flash BIN --board dm1701 --codec keep --no-probe --dry-run`
  planned only application sectors 3–8 and kept both codec sectors and the bootloader. Nothing was written
  and no codec condition or calibration was read from a device.

# DM-1701 M17 v0.1.1 reflector receive bugfix

**Superseded by [v0.1.2](dm1701-m17-gateway-rx.md)**, which also fixes ECHO replies.

**Firmware `d74204fd` fixes a receive filter that rejected reflector-addressed M17 voice.** The operator reported that v0.1 transmitted through an MMDVM hotspot on M17-M17 module Z, but incoming DroidStar audio played only while SK1 was held. The reflector dashboard showed the DroidStar destination as `M17-M17 Z` and the handheld's outgoing destination as broadcast. That is network evidence, not a capture of the hotspot's RF header. [v0.1.1 prerelease](https://github.com/parsimo2010/HT-DigiModes/releases/tag/v0.1.1)

## Why SK1 made a difference

SK1 bypasses the receive address and CAN filters. It does not bypass framing, CRC, or voice format checks. The audio heard with SK1 held showed that the decoder could recover the stream. The v0.1 filter accepted only the all-ones broadcast address and calls to the handset's own callsign. When a hotspot keeps a destination like `M17-M17 Z`, it is neither of those. The handset's `#ALL` is its **transmit** destination and has no effect on receive.

Normal receive now also accepts shared legacy destinations in the form `M17-XXX M`, with a three-character alphanumeric reflector ID and an A–Z module. Other stations' directed calls stay muted without monitor. The optional **CAN RX check** and the existing frame, CRC and codec checks are unchanged. [Firmware patch](../firmware/radiofoundry/m17-reflector-rx.patch) · [M17 address specification, Appendix A](https://spec.m17project.org/files/M17_spec.pdf)

## Retest on the radio

1. Install the release's plain **.bin** for the Baofeng DM-1701 using the browser flasher's **Install → Use my own firmware build** path. Confirm `d74204fd` in **Settings → My radio → About**. [Operator guide](https://github.com/parsimo2010/HT-DigiModes/wiki)
2. In M17 mode on the hotspot's transmit frequency, leave transmit **Destination** at `#ALL` and set **CAN RX check Off** under **\*** → **2 Setup** for the first test.
3. Release SK1 before the start of a new transmission. Send plain Codec2 **3200 Voice** from DroidStar on M17-M17 module Z. Check that the handset plays the over without SK1 and mutes at the end. Then check the known-working reverse direction.
4. If using **CAN RX check On**, match the hotspot's **RF transmit CAN**. If normal receive still needs SK1 with CAN checking off, save the hotspot's transmitted destination, TYPE and CAN or capture the RF downlink LSF so the remaining difference can be isolated.

**NOT RUN ON HARDWARE.** No install or RF transmission was performed for this build in this session.

## Build and verification

From this checkout, use ARM GCC 14.2.1, pinned RadioFoundry `bac4b209cd8ade5de3040ed7df11753b9e0ceacc` with initialized submodules, and the normal build script. Leave `STOCK_CSV` unset for the plain application. Alternatively, extract the complete source archive from the release and run `./rebuild.sh .` from that directory. No stock image or proprietary DMR/NXDN codec is included.

```bash
export RADIOFOUNDRY="$HOME/ht-m17/RadioFoundry"
scripts/build_dm1701_m17.sh "$HOME/ht-m17-private/radio/dm1701-m17-reflector-rx-v0.1.1"
```

- Application `rfoundry_dm1701_m17_d74204fd.bin`, 534,396 bytes. SHA-256 `bfcf96fd6eb974633e5653b1ca3457f82939b312e385f2786624cb0c09f3fd36`. All 12 firmware tasks passed the static stack check. Rebuilding from the extracted corresponding source produced a byte-for-byte match.
- `make test` in the patched RadioFoundry checkout passed. The new `m17RxTestVoice` failed on the original filter with zero accepted links for `M17-M17 Z`, then passed 12 framed checks after the fix. It covers module destinations, broadcast, directed calls, CAN mismatches, monitor, malformed module addresses and an unsupported codec.
- The real Codec2 `m17VoiceLoopTest`, compiled against the pinned Codec2-mod sources, passed 104 microphone blocks, 53 reflector-addressed voice frames and 106 speaker blocks with zero dropped audio blocks. It also passed the existing six-frame data diagnostic.
- `python3 -m unittest discover -s tests -v` passed 16 lab tests. RadioFoundry's `python3 tools/check_doc_links.py` and `python3 tools/i18n_test.py` passed. The full host suite used a wrapper to let tshark read the generated packet captures through standard input. The optional private Tier III replay and standard SNMP MIB check were skipped because their inputs were not installed.
- `python3 -m rfoundry flash --board dm1701 --codec keep --no-probe --dry-run` planned 522 blocks in application sectors 3–8 and no bootloader or codec writes. The preview did not contact or write a radio.

[v0.1 startup/settings and recovery record](dm1701-m17-startup-settings.md) · [Earlier RF-verified fallback](dm1701-m17-voice.md)

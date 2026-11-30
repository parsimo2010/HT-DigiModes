# DM-1701 M17 v0.1.2 gateway receive bugfix

**Historical build, superseded by [v0.1.3](dm1701-m17-rx-policy.md).** Use that release instead. The v0.1.2 source tag remains for reproduction.

**Firmware `9f41cee7` added reflector and ECHO receive support.** On v0.1, the operator could send through the MMDVM hotspot on M17-M17 module Z. Incoming DroidStar audio and an ECHO reply both played only while holding SK1. The reflector dashboard showed the DroidStar destination as `M17-M17 Z`. It did not show the address, CAN, or TYPE on the hotspot's RF downlink. [v0.1.2 source tag](https://github.com/parsimo2010/HT-DigiModes/tree/v0.1.2)

## Diagnosis and fix

The radio was decoding M17 while in monitor. SK1 bypasses the destination and CAN filters, not framing, CRC, or voice format checks. The normal receive allowlist in v0.1 recognized only the all-ones broadcast address and the handset's callsign. Host replays reproduced the mute with both module and ECHO destinations. The `#ALL` shown on the handheld selects broadcast **for transmit** and isn't a receive setting.

v0.1.2 accepts legacy reflector module destinations and the defined `ECHO` and `INFO` gateway destinations. Broadcast and directed calls still behave as before, and the optional CAN check applies to all of them. Some gateway replies also carry an extended callsign in their link header. Reception now accepts supported metadata types on plain Codec2 3200 voice without attempting to display the metadata or relaxing encryption, signature, or CRC checks. [Reflector filter patch](../firmware/radiofoundry/m17-reflector-rx.patch) · [Gateway receive patch](../firmware/radiofoundry/m17-gateway-rx.patch) · [M17 specification, TYPE and META](https://spec.m17project.org/files/M17_spec.pdf) · [Legacy repeater/gateway addresses, Table 3.3](https://spec.m17project.org/pdf/M17_spec.pdf)

## Retest on the radio

1. Install the **DM-1701** application `rfoundry_dm1701_m17_9f41cee7.bin` using **Install → Use my own firmware build** in the RadioFoundry browser flasher. Confirm `9f41cee7` in **Settings → My radio → About**. [Operator guide](https://github.com/parsimo2010/HT-DigiModes/wiki)
2. In M17 mode on the hotspot's transmit frequency, set **CAN RX check Off** in **\*** → **2 Setup** for the first test. Set transmit **Destination** to `ECHO` if the hotspot offers it. Make a short call, release PTT and leave SK1 released before and during playback.
3. Clear transmit Destination back to `#ALL`. Start a new DroidStar **3200 Voice** transmission through M17-M17 module Z with SK1 already released. Confirm that the audio plays and mutes at the end.
4. If using **CAN RX check On**, match the hotspot's **RF transmit CAN**. If SK1 is still required with CAN checking off, capture the hotspot's RF link setup header or save the transmitted destination, CAN and TYPE so the over-the-air difference can be isolated.

**Later handset test:** The v0.1.2 operator reported a working ECHO reply but no normal receive from DroidStar through WPSD. The downlink captured during that test contained the literal Base40 `ALL` address, which v0.1.2 still rejected. [Capture and v0.1.3 fix](dm1701-m17-rx-policy.md)

## Build and verification

Build from the v0.1.2 source tag with ARM GCC 14.2.1 and the pinned RadioFoundry checkout at `bac4b209cd8ade5de3040ed7df11753b9e0ceacc` with initialized submodules. Leave `STOCK_CSV` unset. No stock firmware, proprietary DMR/NXDN codec, or radio backup is included.

```bash
export RADIOFOUNDRY="$HOME/ht-m17/RadioFoundry"
scripts/build_dm1701_m17.sh "$HOME/ht-m17-private/radio/dm1701-m17-gateway-rx-v0.1.2"
```

- The 534,472-byte application passed the static stack check for all 12 tasks. Its SHA-256 is `81f6ba2cfdb6fc45811764dbeefe32089b9a944e563f696b7cbd0901b08e8f01`. The extracted source archive rebuilt the application byte for byte.
- RadioFoundry `make -j2 test TSHARK=/tmp/htm17-tshark-read` passed, including 22 framed receive cases in `m17RxTestVoice`. The local wrapper let tshark read packet captures on standard input. The optional private Tier III replay and standard SNMP MIB check were skipped because their inputs weren't installed.
- `m17VoiceLoopTest` with the pinned Codec2-mod sources played 53 frames and 106 speaker blocks without drops for each of `M17-M17 Z` and `ECHO`. Each run also passed the six-frame data diagnostic.
- `python3 -m unittest discover -s tests -v` passed 16 lab tests. RadioFoundry's doc link and i18n tests passed.
- The no-probe loader dry run planned 522 blocks in application sectors 3–8 and no bootloader or codec writes. It did not contact or write a radio.

[v0.1 startup/settings and recovery record](dm1701-m17-startup-settings.md) · [Earlier RF-verified fallback](dm1701-m17-voice.md)

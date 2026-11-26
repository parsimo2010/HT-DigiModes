# Native Linux development bench

**Use this setup for subsequent DM-1701 and LibreSDR development.** It was verified on 2026-11-25 on native Ubuntu 26.04 x86-64, Python 3.14.4, GNU Radio 3.10.12.0, host UHD 4.11.0.0-0ubuntu1~noble3, and ARM GCC 14.2.1. The GNU Radio M17 checkout is pinned at `c6ec482121f964d446fab4e247916b0942f6d4b2`, installed under `~/ht-m17/prefix`. Run `source ~/ht-m17/env.sh` and use the distro Python.

- **Git:** work in `~/HT-DigiModes/HT-DigiModes`. Its `main` tracks `origin/main` on `parsimo2010/HT-DigiModes`. Do not clone over this copy. The sibling `HT-DigiModes-Private` and extracted `~/ht-m17-private` are outside the checkout. Keep firmware binaries, model keys, backups, and live captures there.
- **DM-1701:** normal RadioFoundry mode enumerated as `1fc9:0094` and exposed `/dev/ttyACM0` to the `dialout` group. Reloads may change the node number. USB is native on the radio cable, not CH340. The handoff records the personalized M17 transmit build as installed, and this session did not overwrite it. Preserve it as the tested TX fallback alongside the stock Radioddity V02.03 CSV recovery image.
- **LibreSDR:** use the loose file `~/HT-DigiModes/libresdr_b210.bin` and the private handoff's `uhd/usrp_b200_fw.hex`. This is the qualified B210 combination, not the 200T ZIP member. On direct USB port `2-5`, the unit first appeared as WestBridge `2500:0020` on USB 2 at 480 Mb/s. After UHD loaded the FX3 runtime image it re-enumerated on the same physical port at USB 3 SuperSpeed (5 Gb/s) and initialized with FPGA version 16.0. Check the speed **after** firmware initialization.
- **RF baseline:** the earlier operator-selected radiated arrangement used separate stub antennas and 425.525 MHz simplex. Its LibreSDR capture used channel A/RX2, 960 ksample/s and 0 dB RX gain. The −750 Hz correction belongs to the earlier handheld-to-SDR capture. It is not a frequency correction for SDR TX. This session's USB qualification used receive only, without a new handheld RF test.

## Reproduce the read-only receive qualification

From any Bash shell, with the LibreSDR on the same direct port:

```bash
source ~/ht-m17/env.sh
fpga="$HOME/HT-DigiModes/libresdr_b210.bin"
fx3="$UHD_IMAGES_DIR/usrp_b200_fw.hex"
sha256sum "$fpga" "$fx3"
args="type=b200,fw=$fx3,fpga=$fpga"
timeout 40 uhd_usrp_probe --args "$args"
lsusb -t
timeout 25 /usr/libexec/uhd/examples/benchmark_rate --args "$args" --rx_rate 960000 --duration 5
```

FPGA SHA-256 `7322a2a9052520c8a50646e773bd7359e683cc9bdcf159ee9068753751246ce5`; FX3 SHA-256 `cc8e4bc968d91d1a67c63871ce5b2c1613c49676fe363bf2f6e336059899ae5c`. The probe passed both register loopback tests. The five-second run received 4,798,290 samples. Drops, overruns, sequence errors, timeouts, and transmitted samples were zero. Full UHD logs remain under `$KIT/rf/native-sdr-check.*`.

The extracted handoff passed all 13 checksum checks. Known-capture replay decoded six exact frames (96 bytes, SHA-256 `6c6b011011c3e8b3086372c9e52bdc83294796bf7b9150ab099e9314052c106f`). The installed toolchain also built the prior DM-1701 firmware from source without sudo. [Receive-candidate handoff](dm1701-m17-rx.md).

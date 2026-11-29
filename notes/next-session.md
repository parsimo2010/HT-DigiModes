# Native Linux bench handoff

The live data receiver on the DM-1701 passed at revision `8c338aef`. With the radios about a foot apart on 425.525 MHz, the LibreSDR sent a 280 ms preamble at +50 dB device gain. The handheld acquired the link, decoded six frames, verified all 96 bytes and saw the end marker. Its matching private firmware and trace are under the directory named in `$KIT/radio/m17-trace-current`. The previous transmit image `4c6a56e5` remains the six-frame handheld TX fallback. [Receiver measurements](dm1701-m17-rx.md) · [Transmitter measurements](dm1701-m17-first-rf.md).

Standalone voice is the active milestone. The host encoder produced 150 standard Codec2 3200 blocks for a three-second speech fixture. GNU Radio recovered all 1,200 bytes from a 75-frame M17 voice stream. On-radio testing must cover real microphone input, speaker playback, PTT release and speech in both directions.

## Historical setup and known reference replay

The current native Linux checkout and kit are already available. For a fresh host, clone the repository and connect both devices directly over USB. Bring the separate **private** archive `HT-DigiModes-Private/native-linux-handoff.zip` from the previous Windows computer. It contains the qualified UHD runtime images, a short raw IQ recording, the personalized vector, expected decoder output, capture helper, installed firmware, stock fallback, codeplug and factory calibration backup. Keep it in operator-controlled storage outside the checkout. The existing Windows and WSL backup copies share one physical computer.

From the checkout, unpack the archive once into a new private directory using Bash:

```bash
umask 077
export KIT="$HOME/ht-m17-private"
mkdir -m 700 "$KIT"
python3 -m zipfile -e "$HOME/Downloads/native-linux-handoff.zip" "$KIT"
(cd "$KIT" && sha256sum -c SHA256SUMS)
export UHD_IMAGES_DIR="$KIT/uhd"
```

On Ubuntu/Debian, the receive and analysis tools use GNU Radio 3.10, UHD, NumPy and SciPy. The build also needs a C++ compiler, CMake and GNU Radio development files. Use the distro Python for its GNU Radio bindings. Install missing packages as needed:

```bash
sudo apt install git build-essential cmake doxygen gnuradio gnuradio-dev uhd-host python3-numpy python3-scipy python3-serial
```

Build gr-m17 at `c6ec482121f964d446fab4e247916b0942f6d4b2` with its submodules using the [Linux build recipe](m17-reference.md#repeat-on-linux) through the environment exports. Use the new machine's Python version and library directory. The previous `~/ht-m17/env.sh` contained WSL installation paths. Keep the exports in the native shell or its own environment file. Reserve the [ARM firmware toolchain](dm1701-build.md) and [RadioFoundry patches](dm1701-m17-ptt.md#repeat-on-the-computer) for work on the handheld receiver.

## First result on the new host

From the lab checkout, replay the captured RF once. This exercises the complete decoder before the USB devices enter the picture.

```bash
python3 scripts/m17_rx.py --iq "$KIT/rf/m17-rf-burst.cf32" --rate 960000 --seconds 2 \
  --carrier-offset-hz=-750 --check-ramp --expect-frames 6
```

Expect six payloads and SHA-256 `6c6b011011c3e8b3086372c9e52bdc83294796bf7b9150ab099e9314052c106f`. For a live repeat after separately restoring the TX fallback, use the qualified B210 image from the kit, USB 3, channel A RX2, 960 ksample/s and 0 dB receive gain. The −750 Hz correction worked for the earlier capture. A new capture can establish the current offset. [SDR qualification](../hardware/libresdr/qualification.md).

The kit includes the receive-only helper used for the successful run. In one terminal, choose a fresh capture name and run:

```bash
run="native-$(date -u +%Y%m%dT%H%M%SZ)"
python3 "$KIT/rf/capture.py" "$run"
```

On an operator-agreed live test, wait for `READY`, then hold SK1 and press PTT for one to two seconds. The firmware sends one bounded burst. Key within the first 20 seconds so the receiver can replay it with the 30-second command below. The helper ends automatically after 90 seconds, or when a second terminal creates `$KIT/rf/<capture-name>.stop`. Back in the first terminal:

```bash
python3 scripts/m17_rx.py --iq "$KIT/rf/$run.cf32" --rate 960000 --seconds 30 \
  --carrier-offset-hz=-750 --check-ramp --expect-frames 6
```

## Make the next on-air test count

Use short, operator-keyed indoor tests at the handheld's low setting with separate stub antennas for functional checks. The operator describes the setup as nominally 1 W and prefers it for these brief tests. The first capture measured received samples, timing and spectrum. Transmitter output in watts and effects outside the house were unmeasured.

Keep the saved 8 kHz samples and frontend B IQ for offline comparisons. A live hardware pass still requires the handheld itself to report the link, six numbered matching payloads and the end of stream. Keep the working native transmitter for the subsequent Codec2 voice milestone. The DM-1801 Pro and RADE remain a separate track.

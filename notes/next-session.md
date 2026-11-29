# Next session on native Linux

**Start with the installed radio.** The DM-1701 runs receive-only RadioFoundry `a1b6fc4c`. The timestamp fix kept the 8 kHz tap running with only the expected startup gap. The LibreSDR sent one 0.382 s burst on 425.525 MHz, but the handheld decoded zero of six payloads. Capture the actual 8 kHz samples around a known RF stimulus next. Noise syncs and a full-window peak do not establish that the burst reached the tap. [Receive evidence and revised firmware](dm1701-m17-rx.md).

The next RF target remains **LibreSDR transmits a known burst → DM-1701 decodes it**. Use the [verified native Linux setup](native-linux-bench.md) and the [receive test procedure](dm1701-m17-rx.md). The backed-up TX build `4c6a56e5` previously sent all six frames correctly to the LibreSDR. It is a tested TX fallback, alongside the Radioddity V02.03 CSV stock recovery image. Neither reverse-link reception nor Codec2 voice has been demonstrated on the handheld. [First RF capture, measurements and checksums](dm1701-m17-first-rf.md).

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

For the next authorized RF run, record the handheld's discriminator samples and timestamps before, during and after a finite reference burst. Start with evidence that the signal reached the tap. Check its level, spectrum, frequency offset and polarity, then replay the measured samples through the modem offline. A matching link setup and six matching ramp payloads on the handheld remain the first pass. Keep the working native transmitter for the subsequent Codec2 voice milestone. The DM-1801 Pro and RADE remain a separate track.

#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Exercise the handheld decoder with synthesized 8 kHz discriminator recordings."""

import argparse
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy.signal import butter, resample_poly, sosfilt

from m17_tx import discriminator


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decoder", type=Path, help="RadioFoundry tests/host/m17RxTest executable")
    args = parser.parse_args()
    decoder = args.decoder.resolve()
    subprocess.run([decoder], check=True)
    samples = discriminator("AB1CDE", "@ALL", 48000)
    noise = np.random.default_rng(24).normal(0, 90, size=samples.size)
    high_pass = sosfilt(butter(1, 300, fs=48000, btype="highpass", output="sos"), samples)
    low_pass = butter(1, 3400, fs=48000, output="sos")
    shelf = sosfilt(low_pass, 0.9 * high_pass + 0.1 * samples)
    models = {
        "flat": samples, "negative": -samples, "carrier-offset": samples + 750,
        "noise": samples + noise, "high-pass": high_pass, "high-pass-inverted": -high_pass,
        "tap-band-model": shelf,
    }
    cases = 0
    with tempfile.TemporaryDirectory() as directory:
        scratch = Path(directory) / "input.pcm"
        for name, signal in models.items():
            for phase in range(6):
                pcm = resample_poly(np.pad(signal, (phase, 4800)), 1, 6) * 3.5
                pcm.clip(-32768, 32767).astype("<i2").tofile(scratch)
                result = subprocess.run([decoder, scratch], capture_output=True, text=True)
                if result.returncode:
                    raise SystemExit(f"{name} phase {phase} failed\n{result.stdout}{result.stderr}")
                cases += 1
            print(f"{name}: all six input sampling phases decoded all six payloads")
        # A no-signal input cannot satisfy the pass criteria.
        np.zeros(4096, dtype="<i2").tofile(scratch)
        silence = subprocess.run([decoder, scratch], capture_output=True, text=True)
        if silence.returncode != 1 or "lsf=0" not in silence.stdout or "frames=0" not in silence.stdout:
            raise SystemExit("Silence did not produce the expected negative result")
    print(f"PASS: {cases} modeled 8 kHz inputs and no false decode on silence")


if __name__ == "__main__":
    main()

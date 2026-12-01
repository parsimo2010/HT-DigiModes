#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Host-only M17 candidate checks. Generates short synthetic 8 kHz captures, never opens a device."""

import argparse
import ctypes as c
from ctypes.util import find_library
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy.signal import resample_poly

from m17_tx import address, m17, shape_symbols

RATE = 8000
MESSAGE = b"This text spans two packet frames."
SOURCE = "AB1CDE"
EOT = m17.symbols(m17.bits(b"\x55\x5d" * 24))


def lsf(type_low, destination="@ALL", can=0):
    data = address(destination) + address(SOURCE) + (can << 7 | type_low).to_bytes(2, "big") + bytes(14)
    return data + m17.crc16(data).to_bytes(2, "big")


def voice_frames(link, first=0, last=20):
    symbols = []
    for n in range(first, last):
        index = n % 6
        data = bytes((17 * n + i * 29) % 256 for i in range(16))
        symbols += m17.symbols(m17.stream_bits(link[5 * index : 5 * index + 5], index,
                                               n | (0x8000 if n == last - 1 else 0), data))
    return symbols + EOT


def packet_frames():
    wire = b"\x05" + MESSAGE + b"\x00"
    wire += m17.crc16(wire).to_bytes(2, "big")
    return (m17.symbols(m17.packet_bits(wire[:25], frame_number=0)) +
            m17.symbols(m17.packet_bits(wire[25:])) + EOT)


def synth(symbols, phase=0, sign=1, noise=False):
    wave = shape_symbols(symbols, 48000)
    if noise:
        rng = np.random.default_rng(1701 + phase)
        wave = np.concatenate((rng.normal(0, 600, 2400), wave))
        wave += rng.normal(0, 60, wave.size)
    wave = sign * resample_poly(np.pad(wave, (phase, 4800)), 1, 6) * 3.5
    return wave.clip(-32768, 32767).astype("<i2")


def run(decoder, scratch, samples, expect):
    samples.tofile(scratch)
    result = subprocess.run([decoder, scratch, "64", "flat", expect], capture_output=True, text=True)
    if result.returncode:
        raise SystemExit(f"{expect}: unexpected decoder result {result.returncode}\n{result.stdout}{result.stderr}")


def codec2_1600():
    name = find_library("codec2")
    if name is None:
        raise SystemExit("libcodec2 not found (install the system Codec2 library for --codec2)")
    lib = c.CDLL(name)
    lib.codec2_create.argtypes = [c.c_int]
    lib.codec2_create.restype = c.c_void_p
    lib.codec2_destroy.argtypes = [c.c_void_p]
    lib.codec2_destroy.restype = None
    lib.codec2_samples_per_frame.argtypes = lib.codec2_bits_per_frame.argtypes = [c.c_void_p]
    lib.codec2_encode.argtypes = [c.c_void_p, c.POINTER(c.c_ubyte), c.POINTER(c.c_short)]
    lib.codec2_decode.argtypes = [c.c_void_p, c.POINTER(c.c_short), c.POINTER(c.c_ubyte)]
    lib.codec2_encode.restype = lib.codec2_decode.restype = None
    # Mode 2, the Codec2 public API's 1600 bps mode. Use independent encoder/decoder state.
    enc, dec = lib.codec2_create(2), lib.codec2_create(2)
    if not enc or not dec or (lib.codec2_samples_per_frame(enc), lib.codec2_bits_per_frame(enc)) != (320, 64):
        raise SystemExit("Codec2 1600 mode not available")
    try:
        t = np.arange(320 * 20) / RATE
        signal = (3000 * np.sin(2 * np.pi * 160 * t) + 1200 * np.sin(2 * np.pi * 480 * t)).astype(np.int16)
        peak, on_air = 0, []
        check_data = b"ABCD1234"
        for start in range(0, len(signal), 320):
            bits, decoded = (c.c_ubyte * 8)(), (c.c_short * 320)()
            lib.codec2_encode(enc, bits, (c.c_short * 320)(*signal[start : start + 320]))
            payload = bytes(bits) + check_data
            assert len(payload) == 16 and payload[8:] == check_data
            on_air.append(payload)
            lib.codec2_decode(dec, decoded, (c.c_ubyte * 8).from_buffer_copy(payload[:8]))
            peak = max(peak, max(abs(s) for s in decoded))
        if not peak:
            raise SystemExit("Codec2 1600 output was silent")
        print(f"Codec2 1600 host loop: {len(on_air)} frames, 320 samples / 8 voice bytes + 8 data bytes per frame")
        return on_air
    finally:
        lib.codec2_destroy(enc)
        lib.codec2_destroy(dec)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decoder", type=Path, help="RadioFoundry host tests/host/m17RxTestVoice")
    parser.add_argument("--codec2", action="store_true", help="also measure the system Codec2 1600 reference")
    parser.add_argument("--codec2-radio", action="store_true", help="expect the communications candidate to accept 1600")
    args = parser.parse_args()
    decoder = args.decoder.resolve()
    with tempfile.TemporaryDirectory() as directory:
        scratch = Path(directory) / "candidate.s16"
        # Deliberately omit all preamble, the LSF, and the first three stream frames.
        late = voice_frames(lsf(5), first=3)
        packet = [3, -3] * 96 + m17.symbols(m17.link_setup_bits(lsf(0)[:28])) + packet_frames()
        for phase in range(6):
            for sign in (1, -1):
                run(decoder, scratch, synth(late, phase, sign, noise=True), "late")
                run(decoder, scratch, synth(packet, phase, sign), "sms")
        print("PASS: late voice and two-frame text each decoded at six sample phases and both polarities")
        run(decoder, scratch, synth(voice_frames(lsf(5, "AB3CDE"), first=3)), "quiet")
        print("PASS: a late-joined private call to another station stayed muted")

        # Blanking an ideal RF path is optimistic: no AGC, chip restart or retuning cost.
        pulse = synth(packet)
        for sleep_ms, wake_ms in ((10, 90), (20, 80), (40, 60)):
            samples = np.arange(len(pulse))
            misses = 0
            for shift in range(0, sleep_ms + wake_ms, 5):
                heard = pulse.copy()
                heard[(samples + shift * 8) % ((sleep_ms + wake_ms) * 8) < sleep_ms * 8] = 0
                heard.tofile(scratch)
                check = subprocess.run([decoder, scratch, "64", "flat", "sms"], capture_output=True)
                if check.returncode not in (0, 1):
                    raise SystemExit("sleep model decoder failed")
                misses += check.returncode != 0
            print(f"Ideal RF blanking {sleep_ms} ms off / {wake_ms} ms on: {misses}/20 packet phase placements lost")
        if args.codec2 or args.codec2_radio:
            payloads = codec2_1600()
            link = lsf(7)
            frames = [3, -3] * 96 + m17.symbols(m17.link_setup_bits(link[:28]))
            stream = []
            for i, data in enumerate(payloads):
                at = i % 6 * 5
                number = i | (0x8000 if i + 1 == len(payloads) else 0)
                stream += m17.symbols(m17.stream_bits(link[at:at + 5], i % 6, number, data))
            run(decoder, scratch, synth(frames + stream + EOT), "1600" if args.codec2_radio else "quiet")
            if args.codec2_radio:
                run(decoder, scratch, synth(stream[3 * 192:] + EOT, 4, -1, noise=True), "1600")
                print("PASS: reference Codec2 1600 framing accepted from the header and on late entry")
            else:
                print("PASS: the candidate did not mistake Codec2 1600 voice+data for Codec2 3200 audio")


if __name__ == "__main__":
    main()

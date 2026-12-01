#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Exercise the communications candidate with synthetic audio and local Codec2. No device I/O."""

import argparse
import ctypes as c
from ctypes.util import find_library
from pathlib import Path
import subprocess
import tempfile

import numpy as np

from check_m17_candidate import lsf, m17


def lib1600_check(library, signal):
    ref = c.CDLL(find_library("codec2") or "libcodec2.so.1.2")
    target = c.CDLL(str(library), mode=c.RTLD_LOCAL)
    target.encoder_size.restype = target.decoder_size.restype = c.c_size_t
    enc = (c.c_uint64 * ((target.encoder_size() + 7) // 8))()
    dec = (c.c_uint64 * ((target.decoder_size() + 7) // 8))()
    for fn in target.codec2_encoder_init, target.codec2_decoder_init:
        fn.argtypes = [c.c_void_p]
        fn.restype = None
    target.codec2_encoder_init(enc)
    target.codec2_decoder_init(dec)
    pcm, octets = c.c_short * 320, c.c_ubyte * 8
    make = [c.c_void_p, c.POINTER(c.c_ubyte), c.POINTER(c.c_short)]
    play = [c.c_void_p, c.POINTER(c.c_short), c.POINTER(c.c_ubyte)]
    for encoder, decoder in ((ref.codec2_encode, ref.codec2_decode),
                             (target.codec2_mod_encode_1600, target.codec2_mod_decode_1600)):
        encoder.argtypes, decoder.argtypes = make, play
        encoder.restype = decoder.restype = None
    ref.codec2_create.argtypes = [c.c_int]
    ref.codec2_create.restype = c.c_void_p
    ref.codec2_destroy.argtypes = [c.c_void_p]
    ref.codec2_destroy.restype = None
    ref_enc, ref_dec = ref.codec2_create(2), ref.codec2_create(2)
    assert ref_enc and ref_dec, "System libcodec2 must support 1600"
    recordings = [[], []]
    try:
        for start in range(0, len(signal), 320):
            frame = pcm(*signal[start:start + 320])
            for i, (encode, e, decode, d) in enumerate((
                    (ref.codec2_encode, ref_enc, target.codec2_mod_decode_1600, dec),
                    (target.codec2_mod_encode_1600, enc, ref.codec2_decode, ref_dec))):
                bits, audio = octets(), pcm()
                encode(e, bits, frame)
                decode(d, audio, bits)
                recordings[i].extend(audio)
    finally:
        ref.codec2_destroy(ref_enc)
        ref.codec2_destroy(ref_dec)
    for desc, samples in zip(("reference → candidate", "candidate → reference"), recordings):
        a = np.asarray(samples, dtype=np.float64)
        peak = int(np.max(np.abs(a)))
        assert 300 < peak < 32767, (desc, peak)
        # The source switches pitch at 400 ms. Disregard startup and the boundary.
        pitches = []
        for first, last in ((1200, 3000), (4800, 8000)):
            window = a[first:last]
            window = window - window.mean()
            offset = max(range(31, 75), key=lambda lag: np.dot(window[lag:], window[:-lag]))
            pitches.append(8000 / offset)
        assert abs(pitches[0] - 160) < 16 and abs(pitches[1] - 213) < 22, (desc, pitches)
        print(f"Codec2 1600 {desc}: peak {peak}, pitches {pitches[0]:.0f}/{pitches[1]:.0f} Hz")


def bytes_for(bits):
    return np.packbits(bits).tobytes()


def packet_check(directory):
    lengths = (1, 21, 22, 46, 47, 60)
    for i in range(10):
        text = bytes([ord("A") + i]) * lengths[i % len(lengths)]
        packet = b"\x05" + text + b"\0"
        packet += m17.crc16(packet).to_bytes(2, "big")
        chunks = [packet[n:n + 25] for n in range(0, len(packet), 25)]
        expected = (b"\x77" * 144 + bytes_for(m17.link_setup_bits(lsf(0, "AB2CDE", can=13)[:28]))
                    + b"".join(bytes_for(m17.packet_bits(chunk, frame_number=n if n < len(chunks) - 1 else None))
                               for n, chunk in enumerate(chunks))
                    + b"\x55\x5d" * 24)
        assert (directory / f"packet-{i}.bin").read_bytes() == expected, f"Packet {i} differs from reference"
    print("SMS TX: 10 bursts match independent Python frames bit for bit, including 25-byte final chunks")


def check_arm_codec(image, elf, signal):
    from unicorn.arm_const import UC_ARM_REG_C1_C0_2, UC_ARM_REG_FPEXC
    from check_m17_rx_image import Firmware, RAM

    fw = Firmware(image, elf, profile=True)
    fw.cpu.reg_write(UC_ARM_REG_C1_C0_2, 0xf00000)
    fw.cpu.reg_write(UC_ARM_REG_FPEXC, 0x40000000)
    enc, dec, source, target, bits = (RAM + n for n in (0x4000, 0xa000, 0x10000, 0x10400, 0x11000))
    fw.call("codec2_encoder_init", enc)
    fw.call("codec2_decoder_init", dec)
    max_tx = max_rx = 0
    decoded = []
    for start in range(0, len(signal), 320):
        fw.cpu.mem_write(source, signal[start:start + 320].tobytes())
        fw.call("codec2_mod_encode_1600", enc, bits, source)
        max_tx = max(max_tx, fw.instructions)
        fw.call("codec2_mod_decode_1600", dec, target, bits)
        max_rx = max(max_rx, fw.instructions)
        decoded.extend(np.frombuffer(fw.cpu.mem_read(target, 640), dtype="<i2"))
    peak = int(np.max(np.abs(np.asarray(decoded, dtype=np.int32))))
    assert 300 < peak < 32767, peak
    print(f"ARM Codec2 1600: peak {peak}, up to {max_tx:,}/{max_rx:,} encode/decode instructions per frame")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("firmware", type=Path, help="patched RadioFoundry source directory")
    parser.add_argument("mincodec", type=Path, help="build's Codec2-mod directory with the 1600 extension")
    parser.add_argument("--arm", nargs=2, type=Path, metavar=("BIN", "ELF"), help="also exercise the linked ARM codec")
    args = parser.parse_args()
    fw, lib = args.firmware.resolve(), args.mincodec.resolve()
    sources = sorted((lib / "src").glob("*.c"))
    assert (lib / "src/codec2_1600.c").is_file()
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        shared = out / "mod.so"
        sizes = out / "sizes.c"
        sizes.write_text('#include <stddef.h>\n#include "codec2_mod.h"\n'
                         'size_t encoder_size(void) { return sizeof(codec2_encoder_t); }\n'
                         'size_t decoder_size(void) { return sizeof(codec2_decoder_t); }\n')
        subprocess.run(["cc", "-O2", "-fPIC", "-shared", "-Wl,-Bsymbolic", f"-I{lib / 'inc'}",
                        *sources, sizes, "-lm", "-o", shared], check=True)
        loop = out / "loop"
        subprocess.run(["cc", "-O2", "-DCONFIG_M17_VOICE=1", f"-I{fw / 'core'}", f"-I{fw / 'hal'}",
                        f"-I{lib / 'inc'}", fw / "tests/host/m17VoiceLoopTest.c",
                        *(fw / "core" / f for f in ("m17/m17_voice.c", "m17/m17_rx.c", "m17/m17_frame.c",
                                                    "fec/conv.c", "fec/golay.c")),
                        shared, "-lm", "-o", loop], check=True)
        subprocess.run([loop, "--packets", out], check=True)
        packet_check(out)
        t = np.arange(8320) / 8000
        phase = np.cumsum(np.where(t < 0.4, 160, 213)) * (2 * np.pi / 8000)
        signal = (3600 * np.sin(phase) + 1400 * np.sin(2 * phase) + 750 * np.sin(4 * phase)).astype("<i2")
        signal.tofile(out / "in.s16")
        for rate in ("3200", "1600"):
            subprocess.run([loop, out / "in.s16", out / f"out-{rate}.s16", "M17-M17 Z", rate], check=True)
        lib1600_check(shared, signal)
        if args.arm:
            check_arm_codec(*args.arm, signal)


if __name__ == "__main__":
    main()

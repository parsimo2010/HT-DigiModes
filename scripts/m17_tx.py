#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Generate one M17 data burst, offline by default, or send it once via UHD."""

import argparse
from contextlib import contextmanager, nullcontext
import hashlib
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.modems import m17

SYMBOL_RATE = 4800
TX_RATE = 960000
PAYLOAD = bytes(range(16))
FRAMES = 6
ALPHABET = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-/."


def address(text):
    if text == "@ALL":
        return b"\xff" * 6
    if not 1 <= len(text) <= 9 or text.strip() != text or any(c not in ALPHABET for c in text):
        raise ValueError("M17 address must be 1–9 uppercase base-40 characters or @ALL")
    number = 0
    for char in reversed(text):
        number = 40 * number + ALPHABET.index(char)
    return number.to_bytes(6, "big")


def burst_symbols(source, destination, preamble_ms=40, voice=None, *, can=0):
    if preamble_ms not in (40, 280):
        raise ValueError("supported preamble durations are 40 and 280 ms")
    if voice is not None and (not voice or len(voice) % 16 or len(voice) > 4000):
        raise ValueError("provide 1 to 250 complete pairs of 8-byte Codec2 3200 frames")
    if not 0 <= can <= 15:
        raise ValueError("M17 CAN must be 0–15")
    content = PAYLOAD * FRAMES if voice is None else voice
    stream_type = (can << 7) | (3 if voice is None else 5)
    link = address(destination) + address(source) + stream_type.to_bytes(2, "big") + bytes(14)
    lsf = link + m17.crc16(link).to_bytes(2, "big")
    burst = [3, -3] * (SYMBOL_RATE * preamble_ms // 2000) + m17.symbols(m17.link_setup_bits(link))
    for index in range(len(content) // 16):
        fragment = index % 6
        start = fragment * 5
        number = index | (0x8000 if (index + 1) * 16 == len(content) else 0)
        burst += m17.symbols(m17.stream_bits(lsf[start:start+5], fragment, number, content[16*index:16*index+16]))
    burst += m17.symbols(m17.bits(b"\x55\x5d" * 24))
    return burst


def discriminator(source, destination, rate, preamble_ms=40, voice=None, *, can=0):
    """RRC-shaped deviation in Hz, with short zero-deviation guards."""
    return shape_symbols(burst_symbols(source, destination, preamble_ms, voice, can=can), rate)


def shape_symbols(symbols, rate):
    """Pulse-shape an in-memory M17 reference burst for host analysis."""
    import numpy as np

    if rate < SYMBOL_RATE or rate % SYMBOL_RATE:
        raise ValueError("sample rate must be an integer multiple of the symbol rate")
    sps = rate // SYMBOL_RATE
    beta = 0.5
    t = np.arange(-6 * sps, 6 * sps + 1) / sps
    taps = np.empty_like(t)
    center = t == 0
    singular = np.abs(t) == 1 / (4 * beta)
    regular = ~(center | singular)
    z = t[regular]
    taps[regular] = (np.sin(np.pi * z * (1 - beta)) +
                     4 * beta * z * np.cos(np.pi * z * (1 + beta))) / (
                         np.pi * z * (1 - (4 * beta * z)**2))
    taps[center] = 1 - beta + 4 * beta / np.pi
    taps[singular] = beta / np.sqrt(2) * (
        (1 + 2 / np.pi) * np.sin(np.pi / (4 * beta)) +
        (1 - 2 / np.pi) * np.cos(np.pi / (4 * beta)))
    taps *= sps / taps.sum()
    # Polyphase pulse shaping avoids a dense 960 ksample/s convolution.
    from scipy.signal import upfirdn
    deviation = upfirdn(taps, np.asarray(symbols, dtype=float), up=sps)
    return np.pad(800 * deviation, rate // 100)


def waveform(source, destination, rate, preamble_ms=40, voice=None, *, can=0):
    import numpy as np

    deviation = discriminator(source, destination, rate, preamble_ms, voice, can=can)
    iq = (0.25 * np.exp(2j * np.pi * np.cumsum(deviation) / rate)).astype("<c8")
    # Taper RF amplitude over the first and last millisecond inside the guards.
    edge = np.sin(np.linspace(0, np.pi / 2, rate // 1000))**2
    iq[:len(edge)] *= edge
    iq[-len(edge):] *= edge[::-1]
    return iq


@contextmanager
def observe_burst(device, path, frequency, duration=2):
    """Record frontend B before, during and after the finite frontend A transmission."""
    from gnuradio import blocks, gr, uhd

    receiver = uhd.usrp_source(device, uhd.stream_args(cpu_format="fc32", channels=[0]))
    receiver.set_subdev_spec("A:B", 0)
    receiver.set_samp_rate(TX_RATE)
    receiver.set_antenna("RX2", 0)
    receiver.set_gain(45, 0)
    # Keep the signal away from the observer's DC spur. Replay at -100 kHz.
    center = frequency + 100000
    receiver.set_center_freq(center, 0)
    if (receiver.get_subdev_spec(0) != "A:B" or receiver.get_antenna(0) != "RX2"
            or abs(receiver.get_samp_rate() - TX_RATE) > 1 or abs(receiver.get_gain(0) - 45) > 0.1
            or abs(receiver.get_center_freq(0) - center) > 1):
        raise RuntimeError("UHD observer settings differ from the requested values")
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    graph = gr.top_block("Monitor on frontend B")
    graph.connect(receiver, blocks.head(gr.sizeof_gr_complex, int(duration * TX_RATE)),
                  blocks.file_descriptor_sink(gr.sizeof_gr_complex, fd))
    graph.start()
    try:
        def wait_samples(count):
            deadline = time.monotonic() + 3
            while path.stat().st_size < count * gr.sizeof_gr_complex:
                if time.monotonic() >= deadline:
                    raise TimeoutError("Timed out waiting for observer IQ")
                time.sleep(.008)

        wait_samples(int(.35 * TX_RATE))
        if path.stat().st_size > TX_RATE * gr.sizeof_gr_complex:
            raise RuntimeError("Insufficient observer time left for the burst")
        yield
        wait_samples(int(duration * TX_RATE))
    finally:
        graph.stop()
        graph.wait()


def transmit(iq, fpga, fx3, frequency, antenna, gain_db=None, observe_iq=None):
    import pmt
    from gnuradio import blocks, gr, uhd

    tag = gr.tag_t()
    tag.offset, tag.key, tag.value = 0, pmt.intern("packet_len"), pmt.from_long(len(iq))
    graph = gr.top_block("One finite M17 burst", catch_exceptions=True)
    source = blocks.vector_source_c(iq.tolist(), False, 1, [tag])
    device = f"type=b200,fw={fx3},fpga={fpga}"
    sink = uhd.usrp_sink(device,
                         uhd.stream_args(cpu_format="fc32", channels=[0]), "packet_len")
    if observe_iq is not None:
        sink.set_subdev_spec("A:A", 0)
        if sink.get_subdev_spec(0) != "A:A":
            raise RuntimeError("UHD did not select transmit frontend A")
    sink.set_samp_rate(TX_RATE)
    if abs(sink.get_samp_rate() - TX_RATE) > 1:
        raise RuntimeError("UHD did not accept the burst sample rate")
    sink.set_antenna(antenna, 0)
    if sink.get_antenna(0) != antenna:
        raise RuntimeError("UHD did not accept the requested antenna")
    gain_range = sink.get_gain_range(0)
    gain = gain_range.start() if gain_db is None else gain_db
    if not gain_range.start() <= gain <= gain_range.stop():
        raise ValueError("Requested transmit gain is outside the SDR hardware range")
    sink.set_gain(gain, 0)
    if abs(sink.get_gain(0) - gain) > 0.1:
        raise RuntimeError("UHD did not accept the requested transmit gain")
    sink.set_center_freq(frequency, 0)
    if abs(sink.get_center_freq(0) - frequency) > 1:
        raise RuntimeError("UHD did not accept the requested frequency")
    graph.connect(source, sink)
    observer = observe_burst(device, observe_iq, frequency, max(2, len(iq)/TX_RATE + 1.3)) if observe_iq is not None else nullcontext()
    with observer:
        print(f"Sending one {len(iq)/TX_RATE:.3f} s burst at {frequency} Hz, {gain:g} dB gain", flush=True)
        graph.run()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--iq-out", type=Path, help="write a new private complex float32 file")
    mode.add_argument("--transmit-once", action="store_true", help="explicitly enable one RF burst")
    parser.add_argument("--source", help="actual station callsign for live RF")
    parser.add_argument("--voice-bits", type=Path, help="paired 8-byte Codec2 3200 frames for a voice stream")
    parser.add_argument("--destination", default="@ALL")
    parser.add_argument("--can", type=int, choices=range(16), default=0, help="M17 Channel Access Number (0–15)")
    parser.add_argument("--preamble-ms", type=int, choices=(40, 280), default=40,
                        help="use 280 ms to check for a weak or missing start of transmission")
    parser.add_argument("--frequency-hz", type=int)
    parser.add_argument("--gain-db", type=int, help="explicit transmit gain in dB, checked against the SDR range, default minimum")
    parser.add_argument("--observe-iq", type=Path, help="record frontend B RX2 to a new private file during TX")
    parser.add_argument("--antenna", choices=("TX/RX",))
    parser.add_argument("--fpga", type=Path)
    parser.add_argument("--fx3", type=Path)
    args = parser.parse_args()
    if args.transmit_once:
        if (not args.source or args.source == "@ALL" or not args.frequency_hz or args.frequency_hz <= 0
                or not args.antenna or not args.fpga or not args.fx3):
            parser.error("live RF requires --source, --frequency-hz, --antenna, --fpga and --fx3")
        for name, path in (("FPGA", args.fpga), ("FX3", args.fx3)):
            if not path.resolve().is_file() or "," in str(path.resolve()):
                parser.error(f"{name} path must be a file with no comma")
    elif any(x is not None for x in (args.frequency_hz, args.antenna, args.fpga, args.fx3, args.gain_db, args.observe_iq)):
        parser.error("RF tuning and image options require --transmit-once")
    try:
        voice = args.voice_bits.read_bytes() if args.voice_bits else None
        content = PAYLOAD * FRAMES if voice is None else voice
        iq = waveform(args.source or "AB1CDE", args.destination, TX_RATE, args.preamble_ms, voice, can=args.can)
    except ValueError as exc:
        parser.error(str(exc))
    if args.transmit_once:
        transmit(iq, args.fpga.resolve(), args.fx3.resolve(), args.frequency_hz, args.antenna,
                 args.gain_db, args.observe_iq)
    else:
        fd = os.open(args.iq_out, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, "wb") as output:
            iq.tofile(output)
    print(f"{len(iq)} samples at {TX_RATE} sample/s. Expected {len(content)//16} frames, "
          f"payload SHA-256 {hashlib.sha256(content).hexdigest()}.")


if __name__ == "__main__":
    main()

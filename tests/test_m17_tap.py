# SPDX-License-Identifier: MIT
import tempfile
import unittest
from pathlib import Path

from scripts.capture_m17_tap import capture


class FakeTap:
    def __init__(self, broken=None):
        self.now = 0
        self.seq = 0
        self.broken = broken
        self.stopped = False

    def air_tap_start(self, bits, shift):
        assert (bits, shift) == (16, 0)
        return {"rate_hz": 8000, "channels": 1}

    def air_tap_stop(self):
        self.stopped = True

    def air_tap_read(self, bits):
        start = self.seq
        self.now += .032
        self.seq += 256
        if start and self.broken == "timeout":
            raise TimeoutError
        gap = int(bool(start and self.broken == "gap"))
        return start, (0xffff8000 + (start + gap * 256) * 125) % 2**32, gap, bytes(512)


class CaptureTest(unittest.TestCase):
    def test_sequence_clock_wrap_and_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "capture"
            tap = FakeTap()
            total = capture(tap, out, 6, lambda: tap.now)
            self.assertEqual((out / "samples.s16le").stat().st_size, total * 2)
            self.assertEqual(total, tap.seq)
            self.assertTrue(tap.stopped)

    def test_failure_always_stops_tap(self):
        for fault, error in [("gap", ValueError), ("timeout", TimeoutError)]:
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as tmp:
                tap = FakeTap(fault)
                with self.assertRaises(error):
                    capture(tap, Path(tmp) / "capture", 6, lambda: tap.now)
                self.assertTrue(tap.stopped)

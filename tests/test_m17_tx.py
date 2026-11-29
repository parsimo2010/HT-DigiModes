"""Host-only checks. No GNU Radio or attached device needed for these tests."""
import subprocess
import sys
import unittest
from pathlib import Path

from scripts import m17_tx
from src.modems import m17

ROOT = Path(__file__).resolve().parents[1]


class BurstTests(unittest.TestCase):
    def test_addresses(self):
        self.assertEqual(m17_tx.address("AB1CDE").hex(), "00001f245d51")
        self.assertEqual(m17_tx.address("@ALL"), bytes([255]) * 6)
        for address in ("", "bad", " A", "A@B", "ABCDEFGHIJ"):
            with self.subTest(address=address), self.assertRaises(ValueError):
                m17_tx.address(address)

    def test_burst_framing(self):
        source, destination = "AB1CDE", "AB2CDE"
        link = bytes.fromhex("00001f24639100001f245d510003") + bytes(14)
        lsf = link + m17.crc16(link).to_bytes(2, "big")
        result = m17_tx.burst_symbols(source, destination)
        self.assertEqual(len(result), 9 * 192)
        self.assertEqual(result[:192], [3, -3] * 96)
        self.assertEqual(result[192:384], m17.symbols(m17.link_setup_bits(link)))
        for i in range(6):
            number = i if i != 5 else 0x8005
            start = (2 + i) * 192
            self.assertEqual(result[start:start+192], m17.symbols(
                m17.stream_bits(lsf[5*i:5*i+5], i, number, bytes(range(16)))))
        self.assertEqual(result[-192:], m17.symbols(m17.bits(b"\x55\x5d" * 24)))

    def test_voice_lich_wrap_and_release(self):
        audio = bytes(range(128))
        link = m17_tx.address("@ALL") + m17_tx.address("AB1CDE") + b"\x00\x05" + bytes(14)
        lsf = link + m17.crc16(link).to_bytes(2, "big")
        result = m17_tx.burst_symbols("AB1CDE", "@ALL", voice=audio)
        self.assertEqual(result[192:384], m17.symbols(m17.link_setup_bits(link)))
        for index in range(8):
            part = index % 6
            bits = m17.stream_bits(lsf[5*part:5*part+5], part, index | (0x8000 if index == 7 else 0),
                                   audio[16*index:16*index+16])
            self.assertEqual(result[(2+index)*192:(3+index)*192], m17.symbols(bits))
        for bad in (b"", bytes(8), bytes(4016)):
            with self.subTest(length=len(bad)), self.assertRaises(ValueError):
                m17_tx.burst_symbols("AB1CDE", "@ALL", voice=bad)

    def test_nonzero_can_in_link_and_lich(self):
        link = bytes.fromhex("ffffffffffff00001f245d510683") + bytes(14)
        lsf = link + m17.crc16(link).to_bytes(2, "big")
        result = m17_tx.burst_symbols("AB1CDE", "@ALL", can=13)
        self.assertEqual(result[192:384], m17.symbols(m17.link_setup_bits(link)))
        self.assertEqual(result[768:960], m17.symbols(m17.stream_bits(lsf[10:15], 2, 2, bytes(range(16)))))
        for invalid in (-1, 16):
            with self.assertRaises(ValueError):
                m17_tx.burst_symbols("AB1CDE", "@ALL", can=invalid)

    def test_extended_preamble_preserves_all_frames(self):
        normal = m17_tx.burst_symbols("AB1CDE", "@ALL")
        extended = m17_tx.burst_symbols("AB1CDE", "@ALL", 280)
        self.assertEqual(extended, [3, -3] * 576 + normal)
        with self.assertRaises(ValueError):
            m17_tx.burst_symbols("AB1CDE", "@ALL", 3000)

    def test_live_path_demands_explicit_settings(self):
        tool = str(ROOT / "scripts/m17_tx.py")
        for args in ([], ["--transmit-once"],
                     ["--iq-out", "unused.cf32", "--antenna", "TX/RX"],
                     ["--iq-out", "unused.cf32", "--gain-db", "10"],
                     ["--iq-out", "unused.cf32", "--observe-iq", "monitor.cf32"],
                     ["--transmit-once", "--gain-db", "20"]):
            process = subprocess.run([sys.executable, tool, *args], capture_output=True)
            self.assertEqual(process.returncode, 2, process.stderr)


if __name__ == "__main__":
    unittest.main()

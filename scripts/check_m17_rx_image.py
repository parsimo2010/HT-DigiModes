#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Exercise the exact candidate firmware in an ARM emulator, without hardware."""

import argparse
import hashlib
from pathlib import Path
import struct
import subprocess

from unicorn import Uc, UC_ARCH_ARM, UC_HOOK_BLOCK, UC_MODE_MCLASS, UC_MODE_THUMB
from unicorn.arm_const import (
    UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3,
    UC_ARM_REG_SP,
)

from m17_tx import PAYLOAD, burst_symbols, discriminator

FLASH = 0x0800C000
RAM = 0x20000000
RAM_SIZE = 0x20000
RETURN = RAM + 0x1000
CHUNK = RAM + 0x200
SOFT = RAM + 0x300
STATS = (
    "active", "samples", "peak", "gaps", "syncs", "links", "link_rejects",
    "frames", "rejects", "ends", "mask", "ramp", "path", "flat_syncs", "equalized_syncs",
)


class Firmware:
    def __init__(self, image, elf, profile=False):
        syms = subprocess.check_output(["arm-none-eabi-nm", "--defined-only", elf], text=True)
        self.symbols = {row[2]: int(row[0], 16) for line in syms.splitlines()
                        if len(row := line.split()) == 3 and row[1] in "tTrR"}
        self.code = image.read_bytes()
        self.cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
        self.cpu.mem_map(FLASH, 0xF4000)
        self.cpu.mem_write(FLASH, self.code)
        self.cpu.mem_map(RAM, RAM_SIZE)
        self.instructions = 0
        self.blocks = {}
        if profile:
            self.cpu.hook_add(UC_HOOK_BLOCK, self.count_block, begin=FLASH, end=FLASH + len(self.code))

    def count_block(self, _cpu, address, size, _context):
        key = (address, size)
        if key not in self.blocks:
            at, end = address - FLASH, address - FLASH + size
            count = 0
            while at < end:
                # Thumb-2's first halfword begins 11101, 11110, or 11111 for a 32-bit instruction.
                at += 4 if self.code[at + 1] >= 0xE8 else 2
                count += 1
            if at != end:
                raise ValueError(f"Unexpected Thumb block length at {address:#x}")
            self.blocks[key] = count
        self.instructions += self.blocks[key]

    def call(self, name, *args):
        self.cpu.reg_write(UC_ARM_REG_SP, RAM + RAM_SIZE)
        self.cpu.reg_write(UC_ARM_REG_LR, RETURN | 1)
        for reg, value in zip((UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3), args):
            self.cpu.reg_write(reg, value)
        self.instructions = 0
        self.cpu.emu_start(self.symbols[name] | 1, RETURN, count=1_000_000)
        if self.cpu.reg_read(UC_ARM_REG_PC) != RETURN:
            raise ValueError(f"ARM {name} exceeded the instruction bound")
        return self.cpu.reg_read(UC_ARM_REG_R0)


def read_result(cpu, location):
    counters = struct.unpack("<15I", cpu.mem_read(location, 60))
    return dict(zip(STATS, counters)), bytes(cpu.mem_read(location + 60, 96))


def check_payload(stats, data):
    if (stats["links"], stats["frames"], stats["ends"], stats["mask"], stats["ramp"]) != (1, 6, 1, 63, 63):
        raise ValueError(f"Unexpected ARM decoder counters: {stats}")
    if data != PAYLOAD * 6:
        raise ValueError("ARM decoded bytes did not match the six ramp payloads")


def emulated_payload(image, elf, inverted):
    firmware = Firmware(image, elf)
    cpu = firmware.cpu
    stream = burst_symbols("AB1CDE", "@ALL")
    for frame in range(1, 9):
        # Each M17 frame has one sync, except the stream's separate repeated end marker.
        kind = 3 if frame == 8 else (1 if (frame == 1) != inverted else 2)
        values = stream[frame * 192:(frame + 1) * 192]
        for start in range(0, 192, 48):
            pcm = [(-32 if inverted else 32) * sym for sym in values[start:start + 48]]
            cpu.mem_write(SOFT, struct.pack("<48b", *pcm))
            # ARM32 air_chunk_t: t_us, nsyms, sync_at, sync_id, flags, RSSI, hard*, soft*.
            cpu.mem_write(CHUNK, struct.pack("<IHhBBhII", 0, len(pcm), -1 if start else 0,
                                             kind, 0, 0, 0, SOFT))
            firmware.call("m17_rx_chunk", CHUNK, RAM)
    stats, data = read_result(cpu, RAM)
    check_payload(stats, data)
    return data


def emulated_pcm(image, elf):
    import numpy as np
    from scipy.signal import butter, resample_poly, sosfilt

    firmware = Firmware(image, elf, profile=True)
    state, pcm, result = (RAM + address for address in (0x2000, 0x4000, 0x5000))
    deviation = discriminator("AB1CDE", "@ALL", 48000)
    high = sosfilt(butter(1, 300, btype="highpass", fs=48000, output="sos"), deviation)
    low_pass = butter(1, 3400, fs=48000, output="sos")
    shelf = sosfilt(low_pass, 0.9 * high + 0.1 * deviation)
    ideal, filtered = (3.5 * resample_poly(np.pad(wave, (0, 4800)), 1, 6) for wave in (deviation, shelf))
    noisy = np.random.default_rng(17).normal(0, 6000, 4096)
    # The real radio processes 64 samples at a time. This gate is against the ARM
    # code's work, not a claim about elapsed cycles or interrupt load on the bench.
    max_mean_instructions = 260_000
    max_slice_instructions = 490_000
    for name, signal, expect_burst, equalized in (
        ("flat control", ideal, True, False), ("modeled tap", filtered, True, True),
        ("modeled tap inverted", -filtered, True, True),
        ("silence", np.zeros_like(noisy), False, True), ("white noise", noisy, False, True),
    ):
        if not firmware.call("m17_pcm_start", state, 8000, 0, int(equalized)):
            raise ValueError("ARM PCM receiver refused the 8 kHz tap")
        samples = signal.clip(-32768, 32767).astype("<i2")
        costs = []
        for at in range(0, len(samples), 64):
            batch = samples[at:at + 64]
            firmware.cpu.mem_write(pcm, batch.tobytes())
            firmware.call("m17_pcm_feed", state, pcm, len(batch), at * 125)
            costs.append(firmware.instructions)
        firmware.call("m17_pcm_stats", state, 0, result)
        stats, data = read_result(firmware.cpu, result)
        if stats["samples"] != len(samples):
            raise ValueError(f"ARM {name} PCM sample count mismatch: {stats}")
        if expect_burst:
            check_payload(stats, data)
        elif stats["links"] or stats["frames"]:
            raise ValueError(f"ARM {name} unexpectedly decoded frames: {stats}")
        average, peak = sum(costs) // len(costs), max(costs)
        print(f"ARM PCM {name}: {stats['frames']} frames, {average:,} mean / {peak:,} peak "
              "Thumb block instructions per 64-sample slice", flush=True)
        if average > max_mean_instructions or peak > max_slice_instructions:
            raise ValueError(f"ARM {name} work exceeded its instruction budget")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("elf", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pcm", action="store_true", help="also exercise and profile the 8 kHz DSP path")
    mode.add_argument("--pcm-only", action="store_true",
                      help="profile the real 8 kHz entry points when LTO inlines the direct symbol wrapper")
    args = parser.parse_args()
    if not args.pcm_only:
        for inverted in (False, True):
            data = emulated_payload(args.image, args.elf, inverted)
            print(f"ARM {'inverted' if inverted else 'normal'}: 6 frames, SHA-256 {hashlib.sha256(data).hexdigest()}")
    if args.pcm or args.pcm_only:
        emulated_pcm(args.image, args.elf)


if __name__ == "__main__":
    main()

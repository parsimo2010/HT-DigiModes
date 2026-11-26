#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Feed reference M17 symbols to the exact candidate firmware in an ARM emulator."""

import argparse
import hashlib
from pathlib import Path
import struct
import subprocess

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_MCLASS, UC_MODE_THUMB
from unicorn.arm_const import (
    UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1,
    UC_ARM_REG_SP,
)

from m17_tx import PAYLOAD, burst_symbols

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


def emulated_payload(image, elf, inverted):
    symbols = subprocess.check_output(["arm-none-eabi-nm", "--defined-only", elf], text=True)
    entry = next(int(row[0], 16) for line in symbols.splitlines()
                 if len(row := line.split()) == 3 and row[2] == "m17_rx_chunk")
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
    cpu.mem_map(FLASH, 0xF4000)
    cpu.mem_write(FLASH, image.read_bytes())
    cpu.mem_map(RAM, RAM_SIZE)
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
            cpu.reg_write(UC_ARM_REG_R0, CHUNK)
            cpu.reg_write(UC_ARM_REG_R1, RAM)
            cpu.reg_write(UC_ARM_REG_SP, RAM + RAM_SIZE)
            cpu.reg_write(UC_ARM_REG_LR, RETURN | 1)
            cpu.emu_start(entry | 1, RETURN, count=1_000_000)
            if cpu.reg_read(UC_ARM_REG_PC) != RETURN:
                raise ValueError("ARM decoder exceeded the instruction bound")
    counters = struct.unpack("<15I", cpu.mem_read(RAM, 60))
    stats = dict(zip(STATS, counters))
    if (stats["links"], stats["frames"], stats["ends"], stats["mask"], stats["ramp"]) != (1, 6, 1, 63, 63):
        raise ValueError(f"Unexpected ARM decoder counters: {stats}")
    data = bytes(cpu.mem_read(RAM + 60, 96))
    if data != PAYLOAD * 6:
        raise ValueError("ARM decoded bytes did not match the six ramp payloads")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("elf", type=Path)
    args = parser.parse_args()
    for inverted in (False, True):
        data = emulated_payload(args.image, args.elf, inverted)
        print(f"ARM {'inverted' if inverted else 'normal'}: 6 frames, SHA-256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()

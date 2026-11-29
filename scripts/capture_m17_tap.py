#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Save timestamped 16-bit handheld receive samples. Requires RadioFoundry tools on PYTHONPATH."""

import argparse
import json
import os
from pathlib import Path
import time


def capture(link, directory, seconds, clock=time.monotonic):
    """Create a new private run. Emit READY only after five continuous seconds."""
    directory.mkdir(mode=0o700)
    total = 0
    previous_end = None
    ready = False
    with (directory / "samples.s16le").open("xb") as pcm, (directory / "blocks.tsv").open("x") as log:
        log.write("host_monotonic_s\tfirst_sample\tradio_us\tgaps\tcount\n")
        info = link.air_tap_start(16, 0)
        try:
            (directory / "tap.json").write_text(json.dumps(info) + "\n")
            if (info["rate_hz"], info["channels"]) != (8000, 1):
                raise ValueError("Expected one 8 kHz receive channel")
            start = clock()
            while clock() - start < seconds:
                seq, radio_us, gaps, block = link.air_tap_read(16)
                now = clock()
                if seq != total or len(block) % 2:
                    raise ValueError(f"Malformed tap reply at sample {total}")
                if block:
                    count = len(block) // 2
                    pcm.write(block)
                    log.write(f"{now:.7f}\t{seq}\t{radio_us}\t{gaps}\t{count}\n")
                    total += count
                    if previous_end is not None:
                        delta = (radio_us - previous_end + 2**31) % 2**32 - 2**31
                        if abs(delta) > 125 or gaps:
                            raise ValueError(f"Radio timestamp gap at sample {seq}, delta {delta} us, counter {gaps}")
                    previous_end = (radio_us + 125 * count) % 2**32
                elapsed = now - start
                if elapsed >= 5 and not ready:
                    if not 7600 <= total / elapsed <= 8400:
                        raise ValueError(f"Measured {total/elapsed:.0f} samples/s at the quiet preflight")
                    ready = True
                    print(f"READY {total} continuous samples in {elapsed:.3f} s", flush=True)
            if not ready or not 7600 <= total / (clock() - start) <= 8400:
                raise ValueError(f"Incomplete tap capture, {total} samples")
        finally:
            link.air_tap_stop()
    return total


def main():
    from rfoundry_debug import DebugLink

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="new private directory")
    parser.add_argument("--port", required=True)
    parser.add_argument("--seconds", type=float, default=14)
    parser.add_argument("--frequency-hz", type=int, required=True)
    parser.add_argument("--revision", required=True, help="expected installed receive-only revision")
    args = parser.parse_args()
    if not 6 <= args.seconds <= 120:
        parser.error("choose a duration between 6 and 120 seconds")
    os.umask(0o077)
    with DebugLink(args.port) as link:
        version = link.version()
        if (version.get("board"), version.get("git")) != ("DM-1701", args.revision):
            raise RuntimeError("Unexpected handheld or firmware revision")
        expected = dict(mode="fm", vfo="1", scan="off", rx_hz=str(args.frequency_hz), tx_hz=str(args.frequency_hz))
        state = link.view(["core", "features", "m17_rx"])
        if state.get("m17_rx.active") != "0" or any(state.get(k) != v for k, v in expected.items()):
            raise RuntimeError("Check FM simplex VFO, scan and physical receive window")
        air = link.air_status()
        if any(air.get(k) != v for k, v in {"air.state": "idle", "air.tap": "1", "air.core": "1", "air.keyed": "0"}.items()):
            raise RuntimeError("Handheld tap unavailable or already active")
        total = capture(link, args.out, args.seconds)
        print(f"Saved {total} samples", flush=True)


if __name__ == "__main__":
    main()

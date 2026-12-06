#!/usr/bin/env python3
"""Hand over the front page for Sunday 6 December 2026.

The picture this program ships sits beside it as entry.png: a
1024x1024 newspaper front page summing up the day's world news, every
headline checked against same-day reporting. This script copies that
file to /output/entry.png and does nothing else. It makes no network
calls, reads no input and uses no randomness, so any two runs produce
identical bytes. Before writing it confirms the file really is a PNG
inside the competition's size limits, and after writing it reads the
copy back and compares it byte for byte.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

FRONT_PAGE = Path(__file__).resolve().parent / "entry.png"
DEST_DIR = Path("/output")
DEST_FILE = DEST_DIR / "entry.png"

MAX_BYTES = 1024 * 1024
MAX_EDGE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def abort(reason):
    sys.exit("front-page check failed: " + reason)


def check_image(payload):
    """Confirm `payload` is a PNG within the 1 MiB / 1024x1024 limits."""
    if len(payload) > MAX_BYTES:
        abort(f"entry is {len(payload)} bytes, over the 1 MiB limit")
    if payload[:8] != PNG_MAGIC:
        abort("entry.png does not start with the PNG signature")
    if payload[12:16] != b"IHDR":
        abort("entry.png is missing its IHDR chunk")
    wide, tall = struct.unpack(">II", payload[16:24])
    if wide > MAX_EDGE or tall > MAX_EDGE:
        abort(f"entry is {wide}x{tall}, over the 1024x1024 limit")
    return wide, tall


def ensure_writable(directory):
    """Create `directory` if needed and confirm it can take a file.

    The scoring environment is read-only where the script lives, so the
    only place this program may write is the output directory; fail
    with a clear message here instead of halfway through the copy.
    """
    directory.mkdir(parents=True, exist_ok=True)
    if not os.access(directory, os.W_OK):
        abort(f"{directory} is not writable")


def hand_over():
    payload = FRONT_PAGE.read_bytes()
    wide, tall = check_image(payload)
    ensure_writable(DEST_DIR)
    DEST_FILE.write_bytes(payload)
    if DEST_FILE.read_bytes() != payload:
        abort("the file written to /output differs from entry.png")
    fingerprint = hashlib.sha256(payload).hexdigest()
    print(f"handed over {DEST_FILE} ({wide}x{tall}, {len(payload)} bytes)")
    print(f"sha256 {fingerprint}")


if __name__ == "__main__":
    hand_over()
